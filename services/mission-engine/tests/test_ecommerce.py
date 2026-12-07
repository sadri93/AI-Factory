import asyncio

import pytest
from mission_engine.ecommerce import _collect_sites
from mission_engine.ecommerce_models import SiteStatus
from mission_engine.public_web import PublicPage
from pydantic import HttpUrl


class SlowAndFastPages:
    async def fetch(self, candidate: HttpUrl) -> PublicPage:
        if candidate.host == "slow.tn":
            await asyncio.Event().wait()
        return PublicPage(
            candidate,
            200,
            b'<script type="application/ld+json">{'
            b'"@type":"Product","name":"Phone","offers":{"price":500,"priceCurrency":"TND"}}'
            b"</script>",
        )


@pytest.mark.asyncio
async def test_mission_deadline_keeps_completed_sites_and_marks_pending_sites() -> None:
    fast = ("fast.tn", HttpUrl("https://fast.tn/phone"))
    slow = ("slow.tn", HttpUrl("https://slow.tn/phone"))
    queued = ("queued.tn", HttpUrl("https://queued.tn/phone"))
    sites, peak, timed_out = await _collect_sites(
        [fast, slow, queued], SlowAndFastPages(), 1, 0.2
    )
    assert timed_out and peak == 1
    assert sites[0].status == SiteStatus.COLLECTED
    assert sites[0].products[0].name == "Phone"
    assert (
        sites[1].status == SiteStatus.TIMED_OUT and sites[1].latency_seconds is not None
    )
    assert sites[2].status == SiteStatus.TIMED_OUT and sites[2].latency_seconds is None
