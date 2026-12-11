"""Read-only access to the public France scope of the Snap Ads Gallery."""

import json
from datetime import UTC, date, datetime, timedelta
from typing import Annotated, Literal
from urllib.error import HTTPError, URLError
from urllib.parse import parse_qs, urlencode, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener
from uuid import UUID

from mcp.server.fastmcp import FastMCP
from pydantic import BaseModel, Field

BASE_URL = "https://adsapi.snapchat.com/v1/ads_library/ads"
SEARCH_URL = f"{BASE_URL}/search"
MAX_BYTES = 1_000_000

server = FastMCP("Snap Ads Gallery France")


class Ad(BaseModel):
    id: UUID
    paying_advertiser_name: str | None = None
    profile_name: str | None = None
    start_date: datetime | None = None
    end_date: datetime | None = None
    status: str | None = None
    ad_type: str | None = None
    creative_type: str | None = None
    top_snap_media_type: str | None = None
    headline: Annotated[str, Field(max_length=1024)] | None = None
    call_to_action: str | None = None
    impressions_total: int | None = None
    impressions_fr: int | None = None


class SourceAd(Ad):
    impressions_map: dict[str, int] | None = None

    def project(self) -> Ad:
        fields = self.model_dump(exclude={"impressions_map", "impressions_fr"})
        return Ad(**fields, impressions_fr=(self.impressions_map or {}).get("fr"))


class Preview(BaseModel):
    sub_request_status: str
    ad_preview: SourceAd | None = None


class Paging(BaseModel):
    next_link: str | None = None


class SourceResponse(BaseModel):
    request_status: Literal["SUCCESS"]
    request_id: str | None = None
    ad_previews: Annotated[list[Preview], Field(max_length=100)] = Field(
        default_factory=list
    )
    paging: Paging | None = None
    ad_preview: SourceAd | None = None


class AdPage(BaseModel):
    source: str
    request_id: str | None
    advertiser_query: str
    start_date: date
    end_date: date
    source_rows: int
    unreadable_rows: int
    has_more: bool
    next_cursor: str | None
    ads: list[Ad]


class AdDetail(BaseModel):
    source: str
    request_id: str | None
    ad: Ad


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


def read_source(
    url: str, body: dict[str, str | list[str]] | None = None
) -> SourceResponse:
    headers = {"Accept": "application/json", "User-Agent": "AI-Factory-Hermes/0.1"}
    data = None
    if body is not None:
        data = json.dumps(body).encode()
        headers["Content-Type"] = "application/json"
    try:
        with build_opener(NoRedirect()).open(
            Request(url, data, headers), timeout=12
        ) as response:
            payload = response.read(MAX_BYTES + 1)
    except HTTPError as exc:
        if exc.code == 429:
            retry = exc.headers.get("Retry-After", "")
            delay = (
                f" Retry-After: {retry} seconds."
                if retry.isascii() and retry.isdecimal() and len(retry) < 8
                else ""
            )
            raise ValueError(
                f"Snap Ads Gallery returned HTTP 429. Stop calls for this run.{delay}"
            ) from None
        raise ValueError(f"Snap Ads Gallery returned HTTP {exc.code}") from None
    except (URLError, TimeoutError):
        raise ValueError("Snap Ads Gallery unavailable") from None
    if len(payload) > MAX_BYTES:
        raise ValueError("Snap Ads Gallery response exceeds the size limit")
    try:
        return SourceResponse.model_validate_json(payload)
    except ValueError:
        raise ValueError(
            "Snap Ads Gallery returned an unsuccessful or incompatible response"
        ) from None


def next_cursor(link: str | None) -> str | None:
    if not link:
        return None
    parsed = urlsplit(link)
    if (
        f"{parsed.scheme}://{parsed.netloc}{parsed.path}" != SEARCH_URL
        or parsed.fragment
    ):
        return None
    if "&" in parsed.query:
        return None
    query = parse_qs(parsed.query, max_num_fields=1)
    values = query.get("cursor", [])
    if set(query) == {"cursor"} and len(values) == 1 and 0 < len(values[0]) <= 2048:
        return values[0]
    return None


@server.tool()
def search_fr_ads(
    advertiser: Annotated[
        str,
        Field(min_length=2, max_length=50, pattern=r"^[\p{L}\p{M}\p{N} .&’'()_-]+$"),
    ],
    start_date: date,
    end_date: date,
    cursor: Annotated[str, Field(min_length=1, max_length=2048)] | None = None,
) -> AdPage:
    """POST one page of the public Snap brand search. Times encode a requested UTC window, not a guarantee of matching ad dates."""
    if not timedelta(0) < end_date - start_date <= timedelta(days=180):
        raise ValueError("Supply an increasing date window of up to 180 days")
    if end_date > datetime.now(UTC).date():
        raise ValueError("Search end date is in the future")
    url = f"{SEARCH_URL}?{urlencode({'cursor': cursor})}" if cursor else SEARCH_URL
    result = read_source(
        url,
        {
            "paying_advertiser_name": advertiser,
            "countries": ["fr"],
            "start_date": f"{start_date}T00:00:00.000Z",
            "end_date": f"{end_date}T00:00:00.000Z",
        },
    )
    ads = [
        row.ad_preview.project()
        for row in result.ad_previews
        if row.sub_request_status == "SUCCESS" and row.ad_preview is not None
    ]
    link = result.paging.next_link if result.paging else None
    return AdPage(
        source=SEARCH_URL,
        request_id=result.request_id,
        advertiser_query=advertiser,
        start_date=start_date,
        end_date=end_date,
        source_rows=len(result.ad_previews),
        unreadable_rows=len(result.ad_previews) - len(ads),
        has_more=bool(link),
        next_cursor=next_cursor(link),
        ads=ads,
    )


@server.tool()
def get_ad_original(ad_id: UUID) -> AdDetail:
    """Read an original public ad by stable ID. Impression counters are source-reported lifetime totals."""
    url = f"{BASE_URL}/{ad_id}"
    result = read_source(url)
    if result.ad_preview is None or result.ad_preview.id != ad_id:
        raise ValueError("The source did not return the requested original")
    return AdDetail(
        source=url, request_id=result.request_id, ad=result.ad_preview.project()
    )


if __name__ == "__main__":
    server.run(transport="stdio")
