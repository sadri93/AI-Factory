import asyncio
from collections import Counter
from dataclasses import dataclass
from time import monotonic
from typing import Protocol

from aiohttp import ClientSession, ClientTimeout, DummyCookieJar, TCPConnector
from mission_engine.acquisition import PageFetcher, acquire_page
from mission_engine.artifacts import Artifact, ArtifactStore, CaptureStatus
from mission_engine.contracts import (
    AgentResult,
    Candidate,
    Issue,
    MissionStatus,
    Termination,
)
from mission_engine.public_urls import is_public_url
from mission_engine.public_web import (
    USER_AGENT,
    PublicOnlyResolver,
    PublicWeb,
)
from mission_engine.runner import Outcome
from pydantic import HttpUrl

from mission_engine_demos.ecommerce.extraction import extract_products
from mission_engine_demos.ecommerce.models import (
    MIN_SITES,
    CollectionMetrics,
    EcommerceMission,
    EcommerceResult,
    SiteResult,
    SiteStatus,
)
from mission_engine_demos.ecommerce.scope import product_path, store_domain

SITE_DEADLINE = 20
NON_STORE_TITLES = (
    "comparer les offres",
    "comparateur",
    "prix comparés",
    "achat ou location",
)


class Discovery(Protocol):
    async def discover(
        self, mission: EcommerceMission, *, prompt: str, queries: tuple[str, ...]
    ) -> AgentResult: ...


def _discovery_prompt(mission: EcommerceMission) -> str:
    return (
        "Use web_search to discover public retail product pages for the objective below. "
        "Search with three distinct concrete product terms, requesting 12 results at a time "
        "to find at least ten different Tunisian .tn stores. Prefer product detail pages and "
        "retailer category pages showing the requested products. Skip home pages, rental "
        "offers, comparison sites, news, ads, directories and login pages. "
        "Use search only. End with a short summary of the discovery.\n\n"
        f"Objective: {mission.objective}"
    )


def _store_candidates(candidates: list[Candidate]) -> dict[str, HttpUrl]:
    stores: dict[str, HttpUrl] = {}
    for candidate in candidates:
        domain = store_domain(candidate.url)
        if (
            domain
            and is_public_url(candidate.url)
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


async def _collect_site(
    site: str,
    url: HttpUrl,
    fetcher: PageFetcher,
    store: ArtifactStore,
    captures: dict[str, Artifact],
) -> SiteResult:
    started = monotonic()
    try:
        artifact = await acquire_page(url, fetcher, store, SITE_DEADLINE)
    except Exception as error:
        return SiteResult(
            site=site,
            requested_url=url,
            status=SiteStatus.FAILED,
            latency_seconds=round(monotonic() - started, 3),
            error=f"Could not persist the captured page ({type(error).__name__}).",
        )
    captures[site] = artifact
    captured = artifact.status == CaptureStatus.CAPTURED
    observed_at = artifact.captured_at if captured else None
    error = artifact.error
    products = []
    if captured:
        try:
            products = await asyncio.to_thread(extract_products, artifact, store)
        except Exception as failure:
            error = f"Product extraction failed ({type(failure).__name__})."
    if not captured:
        status = SiteStatus(artifact.status.value)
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
        resolved_url=HttpUrl(artifact.resolved_ref) if artifact.resolved_ref else None,
        status=status,
        http_status=artifact.http_status,
        observed_at=observed_at,
        truncated=artifact.truncated,
        latency_seconds=round(monotonic() - started, 3),
        products=products,
        error=error,
        artifact_id=artifact.id,
    )


async def _collect_sites(
    stores: list[tuple[str, HttpUrl]],
    fetcher: PageFetcher,
    store: ArtifactStore,
    concurrency: int,
    remaining: float,
) -> tuple[list[SiteResult], int, bool]:
    if not stores:
        return [], 0, False
    semaphore = asyncio.Semaphore(concurrency)
    started: dict[str, float] = {}
    captures: dict[str, Artifact] = {}
    active = peak = 0

    async def collect(site: str, url: HttpUrl) -> SiteResult:
        nonlocal active, peak
        async with semaphore:
            started[site] = monotonic()
            active += 1
            peak = max(active, peak)
            try:
                return await _collect_site(site, url, fetcher, store, captures)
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
                    artifact_id=captures[site].id if site in captures else None,
                )
            )
        return results, peak, bool(pending) or not tasks
    finally:
        for task in tasks.values():
            if not task.done():
                task.cancel()
        await asyncio.gather(*tasks.values(), return_exceptions=True)


@dataclass(frozen=True)
class EcommerceExecution:
    discovery: AgentResult
    collection: EcommerceResult


class EcommerceWorkflow:
    name = "hermes+public-web"

    def __init__(
        self,
        discovery: Discovery,
        store: ArtifactStore,
        fetcher: PageFetcher | None = None,
    ) -> None:
        self.discovery = discovery
        self.store = store
        self.fetcher = fetcher

    async def execute(self, mission: EcommerceMission) -> Outcome[EcommerceExecution]:
        settings = mission.ecommerce
        started = monotonic()
        discovery_budget = max(1, mission.timeout_seconds * 2 // 3)
        discovery = await self.discovery.discover(
            mission.model_copy(update={"timeout_seconds": discovery_budget}),
            prompt=_discovery_prompt(mission),
            queries=settings.search_queries,
        )
        discovery_seconds = monotonic() - started
        stores = _store_candidates(discovery.candidates)
        selected = list(stores.items())[: settings.site_limit]
        remaining = mission.timeout_seconds - discovery_seconds
        if self.fetcher is not None:
            sites, peak, timed_out = await _collect_sites(
                selected, self.fetcher, self.store, settings.concurrency, remaining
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
                    PublicWeb(
                        session, scope_key=store_domain, allows_page=product_path
                    ),
                    self.store,
                    settings.concurrency,
                    mission.timeout_seconds - (monotonic() - started),
                )
        collection_seconds = monotonic() - started - discovery_seconds
        metrics = _measurements(
            sites, len(stores), discovery_seconds, collection_seconds, peak
        )
        issues = list(discovery.issues)
        termination = discovery.termination
        if metrics.sites_collected < MIN_SITES:
            issues.append(
                Issue(
                    stage="extraction",
                    message=f"Collected product evidence from {metrics.sites_collected} of {MIN_SITES} required sites.",
                )
            )
        if timed_out or (remaining <= 0 and not sites):
            termination = Termination.TIMED_OUT
            issues.append(
                Issue(stage="runtime", message="The mission deadline was exceeded.")
            )
        elif termination == Termination.TIMED_OUT:
            termination = Termination.FAILED

        if not metrics.sites_collected:
            status = MissionStatus.FAILED
        elif (
            termination == Termination.FAILED
            or issues
            or metrics.sites_collected < metrics.sites_selected
            or metrics.sites_truncated
        ):
            status = MissionStatus.PARTIAL
        else:
            status = MissionStatus.SUCCEEDED
        return Outcome(
            termination,
            status,
            EcommerceExecution(
                discovery, EcommerceResult(sites=sites, metrics=metrics)
            ),
            issues,
        )
