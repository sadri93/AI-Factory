import asyncio
from collections import Counter
from datetime import UTC, datetime
from time import monotonic
from typing import Protocol

from aiohttp import ClientSession, ClientTimeout, DummyCookieJar, TCPConnector
from pydantic import HttpUrl

from mission_engine.contracts import AgentResult, Candidate, Issue, Mission, Termination
from mission_engine.ecommerce_models import (
    MIN_SITES,
    CollectionMetrics,
    EcommerceResult,
    EcommerceSettings,
    SiteResult,
    SiteStatus,
)
from mission_engine.product_data import extract_products
from mission_engine.public_web import (
    USER_AGENT,
    PublicOnlyResolver,
    PublicPage,
    PublicWeb,
    product_path,
    store_domain,
)

SITE_DEADLINE = 20
NON_STORE_TITLES = (
    "comparer les offres",
    "comparateur",
    "prix comparés",
    "achat ou location",
)


class Discovery(Protocol):
    async def discover(self, mission: Mission) -> AgentResult: ...


class SiteFetcher(Protocol):
    async def fetch(self, candidate: HttpUrl) -> PublicPage: ...


def _store_candidates(candidates: list[Candidate]) -> dict[str, HttpUrl]:
    stores: dict[str, HttpUrl] = {}
    for candidate in candidates:
        domain = store_domain(candidate.url)
        if (
            domain
            and product_path(candidate.url)
            and not any(term in candidate.title.casefold() for term in NON_STORE_TITLES)
        ):
            stores.setdefault(domain, candidate.url)
    return stores


def _measurements(
    sites: list[SiteResult],
    discovered: int,
    discovery_seconds: float,
    collection_seconds: float,
    peak_concurrency: int,
) -> CollectionMetrics:
    statuses = Counter(site.status for site in sites)
    products = [product for site in sites for product in site.products]
    return CollectionMetrics(
        discovery_seconds=round(discovery_seconds, 3),
        collection_seconds=round(collection_seconds, 3),
        domains_discovered=discovered,
        sites_selected=len(sites),
        sites_attempted=sum(site.latency_seconds is not None for site in sites),
        sites_collected=statuses[SiteStatus.COLLECTED],
        sites_without_products=statuses[SiteStatus.NO_PRODUCT],
        sites_blocked=statuses[SiteStatus.BLOCKED],
        sites_failed=statuses[SiteStatus.FAILED],
        sites_timed_out=statuses[SiteStatus.TIMED_OUT],
        sites_truncated=sum(site.truncated for site in sites),
        peak_concurrency=peak_concurrency,
        products=len(products),
        prices_observed=sum(product.price is not None for product in products),
        promotions_observed=sum(product.promotion is not None for product in products),
    )


async def _collect_site(site: str, url: HttpUrl, fetcher: SiteFetcher) -> SiteResult:
    started = monotonic()
    try:
        async with asyncio.timeout(SITE_DEADLINE):
            page = await fetcher.fetch(url)
    except TimeoutError:
        return SiteResult(
            site=site,
            requested_url=url,
            status=SiteStatus.TIMED_OUT,
            latency_seconds=round(monotonic() - started, 3),
            error="The site deadline was exceeded.",
        )
    except Exception as error:
        return SiteResult(
            site=site,
            requested_url=url,
            status=SiteStatus.FAILED,
            latency_seconds=round(monotonic() - started, 3),
            error=f"Public collection failed ({type(error).__name__}).",
        )
    observed_at = datetime.now(UTC) if page.status == 200 and not page.error else None
    error = page.error
    products = []
    if observed_at:
        try:
            products = await asyncio.to_thread(
                extract_products,
                page.body,
                page.url,
                truncated=page.truncated,
                encoding=page.encoding,
            )
        except Exception as failure:
            error = f"Product extraction failed ({type(failure).__name__})."
    if page.blocked:
        status = SiteStatus.BLOCKED
    elif error:
        status = SiteStatus.FAILED
    elif products:
        status = SiteStatus.COLLECTED
    else:
        status = SiteStatus.NO_PRODUCT
        error = "No supported product data was observed in the public HTML."
    return SiteResult(
        site=site,
        requested_url=url,
        resolved_url=page.url,
        status=status,
        http_status=page.status,
        observed_at=observed_at,
        truncated=page.truncated,
        latency_seconds=round(monotonic() - started, 3),
        products=products,
        error=error,
    )


async def _collect_sites(
    stores: list[tuple[str, HttpUrl]],
    fetcher: SiteFetcher,
    concurrency: int,
    remaining: float,
) -> tuple[list[SiteResult], int, bool]:
    if not stores:
        return [], 0, False
    semaphore = asyncio.Semaphore(concurrency)
    started: dict[str, float] = {}
    active = peak = 0

    async def collect(site: str, url: HttpUrl) -> SiteResult:
        nonlocal active, peak
        async with semaphore:
            started[site] = monotonic()
            active += 1
            peak = max(active, peak)
            try:
                return await _collect_site(site, url, fetcher)
            finally:
                active -= 1

    tasks = (
        {site: asyncio.create_task(collect(site, url)) for site, url in stores}
        if remaining > 0
        else {}
    )
    try:
        done, pending = (
            await asyncio.wait(tasks.values(), timeout=remaining)
            if tasks
            else (set(), set())
        )
        results = []
        for site, url in stores:
            task = tasks.get(site)
            if task is not None and task in done:
                results.append(task.result())
                continue
            latency = round(monotonic() - started[site], 3) if site in started else None
            results.append(
                SiteResult(
                    site=site,
                    requested_url=url,
                    status=SiteStatus.TIMED_OUT,
                    latency_seconds=latency,
                    error="The mission deadline was exceeded.",
                )
            )
        return results, peak, bool(pending) or not tasks
    finally:
        for task in tasks.values():
            if not task.done():
                task.cancel()
        await asyncio.gather(*tasks.values(), return_exceptions=True)


class EcommerceAgent:
    name = "hermes+public-web"

    def __init__(
        self, discovery: Discovery, fetcher: SiteFetcher | None = None
    ) -> None:
        self.discovery = discovery
        self.fetcher = fetcher

    async def execute(self, mission: Mission) -> AgentResult:
        settings = mission.ecommerce or EcommerceSettings()
        started = monotonic()
        discovery_budget = max(1, mission.timeout_seconds * 2 // 3)
        discovery = await self.discovery.discover(
            mission.model_copy(update={"timeout_seconds": discovery_budget})
        )
        discovery_seconds = monotonic() - started
        stores = _store_candidates(discovery.candidates)
        selected = list(stores.items())[: settings.site_limit]
        remaining = mission.timeout_seconds - discovery_seconds
        if self.fetcher is not None:
            sites, peak, timed_out = await _collect_sites(
                selected, self.fetcher, settings.concurrency, remaining
            )
        else:
            async with ClientSession(
                timeout=ClientTimeout(total=10, connect=5),
                connector=TCPConnector(
                    resolver=PublicOnlyResolver(), limit=settings.concurrency
                ),
                cookie_jar=DummyCookieJar(),
                headers={"User-Agent": USER_AGENT},
                trust_env=False,
            ) as session:
                sites, peak, timed_out = await _collect_sites(
                    selected,
                    PublicWeb(session),
                    settings.concurrency,
                    mission.timeout_seconds - (monotonic() - started),
                )
        collection_seconds = monotonic() - started - discovery_seconds
        metrics = _measurements(
            sites, len(stores), discovery_seconds, collection_seconds, peak
        )
        if metrics.sites_collected < MIN_SITES:
            discovery.issues.append(
                Issue(
                    stage="extraction",
                    message=f"Collected product evidence from {metrics.sites_collected} of {MIN_SITES} required sites.",
                )
            )
        if timed_out or (remaining <= 0 and not sites):
            discovery.termination = Termination.TIMED_OUT
            discovery.issues.append(
                Issue(stage="runtime", message="The mission deadline was exceeded.")
            )
        elif discovery.termination == Termination.TIMED_OUT:
            discovery.termination = Termination.FAILED
        discovery.report = None
        discovery.ecommerce = EcommerceResult(sites=sites, metrics=metrics)
        return discovery
