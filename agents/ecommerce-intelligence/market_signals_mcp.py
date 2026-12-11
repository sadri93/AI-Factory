"""Read two public trend and readership feeds with explicit provenance."""

import json
from datetime import UTC, date, datetime, timedelta
from email.utils import parsedate_to_datetime
from typing import Annotated, Literal
from urllib.error import URLError
from urllib.parse import quote
from urllib.request import HTTPRedirectHandler, Request, build_opener
from xml.etree import ElementTree

from mcp.server.fastmcp import FastMCP
from pydantic import BaseModel, Field

TRENDS = "https://trends.google.com/trending/rss?geo=FR"
WIKIMEDIA = "https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article"
MAX_BYTES = 500_000
server = FastMCP("Public market signals")


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(
        self,
        req: Request,
        fp: object,
        code: int,
        msg: str,
        headers: object,
        newurl: str,
    ) -> None:
        return None


class Trend(BaseModel):
    query: str
    published_at: datetime
    traffic_band: str | None


class Snapshot(BaseModel):
    source: str = TRENDS
    geography: Literal["FR"] = "FR"
    observed_at: datetime
    entries: list[Trend]


class Views(BaseModel):
    timestamp: Annotated[str, Field(pattern=r"^\d{10}$")]
    views: Annotated[int, Field(ge=0)]


class Series(BaseModel):
    source: str
    observed_at: datetime
    scope: Literal["French Wikipedia edition, all geographies"] = (
        "French Wikipedia edition, all geographies"
    )
    article: str
    observations: list[Views]


def read(url: str) -> bytes:
    request = Request(
        url,
        headers={
            "User-Agent": "AI-Factory-Hermes/0.4 (https://github.com/sadri93/AI-Factory)"
        },
    )
    try:
        with build_opener(NoRedirect()).open(request, timeout=12) as result:
            content = result.read(MAX_BYTES + 1)
    except URLError as exc:
        raise ValueError(f"Public source unavailable: {url}") from exc
    if len(content) > MAX_BYTES:
        raise ValueError("Public source response exceeds the size limit")
    return content


@server.tool()
def trends_fr_snapshot() -> Snapshot:
    """Get today's public France Trending Now feed. Traffic bands are estimates for this snapshot."""
    document = ElementTree.fromstring(read(TRENDS))
    observations = []
    for item in document.findall("./channel/item")[:25]:
        query, publication = item.findtext("title"), item.findtext("pubDate")
        if not query or not publication:
            continue
        band = next(
            (node.text for node in item if node.tag.endswith("}approx_traffic")), None
        )
        observations.append(
            Trend(
                query=query,
                published_at=parsedate_to_datetime(publication).astimezone(UTC),
                traffic_band=band,
            )
        )
    return Snapshot(observed_at=datetime.now(UTC), entries=observations)


@server.tool()
def pageviews_fr_wikipedia(
    article: Annotated[
        str, Field(min_length=2, max_length=90, pattern=r"^[^/\\?#\x00-\x1f]+$")
    ],
    start: date,
    end: date,
    granularity: Literal["daily", "monthly"] = "monthly",
) -> Series:
    """Read comparable public French Wikipedia article readership. Geography and purchase intent are unknown."""
    limit = 120 if granularity == "daily" else 730
    if (
        not timedelta(0) < end - start <= timedelta(days=limit)
        or end >= datetime.now(UTC).date()
    ):
        raise ValueError(f"Supply a completed increasing range of at most {limit} days")
    name = quote(article.strip().replace(" ", "_"), safe="")
    url = f"{WIKIMEDIA}/fr.wikipedia/all-access/user/{name}/{granularity}/{start:%Y%m%d}00/{end:%Y%m%d}00"
    data = json.loads(read(url))
    return Series(
        source=url,
        observed_at=datetime.now(UTC),
        article=article,
        observations=data["items"],
    )


if __name__ == "__main__":
    server.run(transport="stdio")
