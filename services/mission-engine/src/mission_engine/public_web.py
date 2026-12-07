import asyncio
import socket
from dataclasses import dataclass
from ipaddress import ip_address
from time import monotonic
from urllib.parse import unquote, urljoin, urlsplit

from aiohttp import ClientError, ClientSession
from aiohttp.abc import ResolveResult
from aiohttp.resolver import ThreadedResolver
from protego import Protego
from pydantic import HttpUrl, ValidationError

USER_AGENT = "AIFactory"
PAGE_LIMIT = 2 * 1024 * 1024
ROBOTS_LIMIT = 512 * 1024
REDIRECTS = {301, 302, 303, 307, 308}
DENIED = {401, 403, 407, 429, 451}
RESTRICTED_PATHS = {
    "account",
    "cart",
    "checkout",
    "connexion",
    "login",
    "mon-compte",
    "panier",
}


def store_domain(url: HttpUrl) -> str | None:
    labels = (url.host or "").lower().rstrip(".").split(".")
    default_port = 443 if url.scheme == "https" else 80
    if (
        len(labels) < 2
        or labels[-1] != "tn"
        or url.username is not None
        or url.password is not None
        or url.port != default_port
    ):
        return None
    suffix = ".".join(labels[-2:])
    if suffix in {"com.tn", "net.tn", "org.tn"}:
        return ".".join(labels[-3:]) if len(labels) >= 3 else None
    return suffix


def product_path(url: HttpUrl) -> bool:
    segments = set(unquote(url.path or "").lower().split("/")) - {""}
    return bool(segments) and not (segments & RESTRICTED_PATHS)


class PublicOnlyResolver(ThreadedResolver):
    async def resolve(
        self, host: str, port: int = 0, family: socket.AddressFamily = socket.AF_INET
    ) -> list[ResolveResult]:
        records = await super().resolve(host, port, family)
        public = [
            record
            for record in records
            if (address := ip_address(record["host"])).is_global
            and not address.is_multicast
        ]
        if not public:
            raise OSError("The host has no public IP address.")
        return public


@dataclass(frozen=True)
class Response:
    status: int
    media_type: str
    location: str | None = None
    body: bytes = b""
    truncated: bool = False
    encoding: str | None = None


@dataclass(frozen=True)
class PublicPage:
    url: HttpUrl
    status: int | None = None
    body: bytes = b""
    truncated: bool = False
    blocked: bool = False
    error: str | None = None
    encoding: str | None = None


def _redirect(source: str, destination: str | None, domain: str) -> HttpUrl | None:
    if not destination:
        return None
    try:
        target = HttpUrl(urljoin(source, destination))
    except (ValueError, ValidationError):
        return None
    if store_domain(target) != domain or (
        source.startswith("https:") and target.scheme != "https"
    ):
        return None
    return target


class PublicWeb:
    def __init__(self, session: ClientSession) -> None:
        self.session = session

    async def _get(self, url: str, max_bytes: int, accept: str) -> Response:
        async with self.session.get(
            url, allow_redirects=False, headers={"Accept": accept}
        ) as response:
            body = bytearray()
            if response.status == 200 and response.content_type in accept.split(", "):
                async for chunk in response.content.iter_chunked(64 * 1024):
                    body.extend(chunk)
                    if len(body) > max_bytes:
                        break
            return Response(
                status=response.status,
                media_type=response.content_type,
                location=response.headers.get("Location"),
                body=bytes(body[:max_bytes]),
                truncated=len(body) > max_bytes,
                encoding=response.charset,
            )

    async def _robots(self, origin: str, domain: str) -> Protego | None:
        url = f"{origin}/robots.txt"
        for _ in range(3):
            response = await self._get(url, ROBOTS_LIMIT, "text/plain")
            if response.status in (404, 410):
                return Protego.parse("")
            if (
                response.status == 200
                and response.media_type == "text/plain"
                and not response.truncated
            ):
                try:
                    return Protego.parse(response.body.decode("utf-8-sig"))
                except UnicodeDecodeError:
                    return None
            destination = _redirect(url, response.location, domain)
            if (
                response.status not in REDIRECTS
                or destination is None
                or destination.path != "/robots.txt"
            ):
                return None
            url = str(destination)
        return None

    async def fetch(self, candidate: HttpUrl) -> PublicPage:
        domain = store_domain(candidate)
        if domain is None or not product_path(candidate):
            return PublicPage(
                candidate,
                blocked=True,
                error="URL is outside the public product scope.",
            )
        current = candidate
        policies: dict[str, Protego] = {}
        last_fetch: dict[str, float] = {}
        accept = "text/html, application/xhtml+xml"
        for _ in range(4):
            parts = urlsplit(str(current))
            origin = f"{parts.scheme}://{parts.netloc}"
            try:
                policy = policies.get(origin)
                if policy is None:
                    policy = await self._robots(origin, domain)
                    if policy is None:
                        return PublicPage(
                            current,
                            blocked=True,
                            error="robots.txt could not be verified.",
                        )
                    policies[origin] = policy
                if not policy.can_fetch(str(current), USER_AGENT):
                    return PublicPage(
                        current, blocked=True, error="robots.txt disallows this URL."
                    )
                rate = policy.request_rate(USER_AGENT)
                if policy.visit_time(USER_AGENT) is not None or (
                    rate and (rate.start_time or rate.end_time or rate.requests <= 0)
                ):
                    return PublicPage(
                        current,
                        blocked=True,
                        error="robots.txt specifies a restricted visit window or rate.",
                    )
                delay = max(
                    policy.crawl_delay(USER_AGENT) or 0,
                    rate.seconds / rate.requests if rate else 0,
                )
                if (
                    origin in last_fetch
                    and (pause := last_fetch[origin] + delay - monotonic()) > 0
                ):
                    await asyncio.sleep(pause)
                last_fetch[origin] = monotonic()
                response = await self._get(str(current), PAGE_LIMIT, accept)
            except TimeoutError:
                raise
            except (ClientError, OSError, ValueError):
                return PublicPage(current, error="The public HTTP request failed.")
            if response.status not in REDIRECTS:
                if response.status != 200:
                    return PublicPage(
                        current,
                        response.status,
                        blocked=response.status in DENIED,
                        error=f"HTTP {response.status}.",
                    )
                if response.media_type not in accept.split(", "):
                    return PublicPage(
                        current,
                        response.status,
                        error="The response is not an HTML page.",
                    )
                return PublicPage(
                    current,
                    response.status,
                    response.body,
                    response.truncated,
                    encoding=response.encoding,
                )
            target = _redirect(str(current), response.location, domain)
            if target is None or not product_path(target):
                return PublicPage(
                    current,
                    response.status,
                    blocked=True,
                    error="Redirect leaves the public product scope.",
                )
            current = target
        return PublicPage(current, error="The redirect limit was reached.")
