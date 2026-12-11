"""Protect France scope, full-page counts and provenance of public ad lookups."""

from datetime import date
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
from uuid import UUID, uuid4

import pytest

SPEC = spec_from_file_location(
    "snap_ads_mcp", Path(__file__).parents[1] / "snap_ads_mcp.py"
)
assert SPEC is not None and SPEC.loader is not None
snap = module_from_spec(SPEC)
SPEC.loader.exec_module(snap)


def test_return_full_page_and_encode_cursor(monkeypatch: pytest.MonkeyPatch) -> None:
    def read_page(url: str, body: dict[str, str | list[str]]) -> object:
        assert url == f"{snap.SEARCH_URL}?cursor=a%26b"
        assert body == {
            "paying_advertiser_name": "A brand",
            "countries": ["fr"],
            "start_date": "2025-08-01T00:00:00.000Z",
            "end_date": "2025-09-01T00:00:00.000Z",
        }
        records = [
            snap.Preview(
                sub_request_status="SUCCESS",
                ad_preview=snap.SourceAd(
                    id=uuid4(),
                    impressions_map={"de": 51, "fr": 12},
                    impressions_total=63,
                ),
            )
            for _ in range(10)
        ]
        return snap.SourceResponse(
            request_status="SUCCESS",
            ad_previews=[*records, snap.Preview(sub_request_status="ERROR")],
            paging=snap.Paging(next_link=f"{snap.SEARCH_URL}?cursor=z%2Bw"),
        )

    monkeypatch.setattr(snap, "read_source", read_page)
    page = snap.search_fr_ads("A brand", date(2025, 8, 1), date(2025, 9, 1), "a&b")
    assert page.source == snap.SEARCH_URL
    assert (page.source_rows, len(page.ads), page.unreadable_rows) == (11, 10, 1)
    assert (page.has_more, page.next_cursor) == (True, "z+w")
    assert {ad.impressions_fr for ad in page.ads} == {12}


@pytest.mark.parametrize(
    "link",
    [
        "https://example.test/v1/ads_library/ads/search?cursor=a",
        "https://adsapi.snapchat.com/v1/ads_library/ads/search?cursor=a&cursor=b",
        "https://adsapi.snapchat.com/v1/ads_library/ads/search?cursor=a#other",
    ],
)
def test_ignore_unexpected_pagination_links(link: str) -> None:
    assert snap.next_cursor(link) is None


def test_reject_incorrect_original(monkeypatch: pytest.MonkeyPatch) -> None:
    requested = UUID("8a91233c-4cfd-4545-b72c-ce6e7582628f")

    def read_wrong_ad(url: str) -> object:
        assert url == f"{snap.BASE_URL}/{requested}"
        return snap.SourceResponse(
            request_status="SUCCESS", ad_preview=snap.SourceAd(id=uuid4())
        )

    monkeypatch.setattr(snap, "read_source", read_wrong_ad)
    with pytest.raises(ValueError, match="requested original"):
        snap.get_ad_original(requested)
