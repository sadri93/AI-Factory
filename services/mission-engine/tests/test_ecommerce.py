import asyncio
from pathlib import Path

import pytest
from mission_engine.artifacts import (
    Artifact,
    ArtifactStore,
    CaptureStatus,
    LocalArtifactStore,
)
from mission_engine.public_web import PublicPage
from mission_engine_demos.ecommerce import workflow
from mission_engine_demos.ecommerce.models import SiteStatus
from mission_engine_demos.ecommerce.workflow import _collect_sites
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
async def test_mission_deadline_keeps_completed_sites_and_marks_pending_sites(
    tmp_path: Path,
) -> None:
    fast = ("fast.tn", HttpUrl("https://fast.tn/phone"))
    slow = ("slow.tn", HttpUrl("https://slow.tn/phone"))
    queued = ("queued.tn", HttpUrl("https://queued.tn/phone"))
    store = LocalArtifactStore(tmp_path)
    sites, peak, timed_out = await _collect_sites(
        [fast, slow, queued], SlowAndFastPages(), store, 1, 0.2
    )
    assert timed_out and peak == 1
    assert sites[0].status == SiteStatus.COLLECTED
    assert sites[0].products[0].name == "Phone"
    assert sites[0].artifact_id is not None
    assert b"Phone" in store.read(sites[0].artifact_id)
    assert (
        sites[1].status == SiteStatus.TIMED_OUT and sites[1].latency_seconds is not None
    )
    assert sites[2].status == SiteStatus.TIMED_OUT and sites[2].latency_seconds is None


@pytest.mark.asyncio
async def test_extraction_failure_keeps_successful_acquisition(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def broken_extractor(_artifact: Artifact, _store: ArtifactStore) -> None:
        raise ValueError("Invalid product markup.")

    monkeypatch.setattr(workflow, "extract_products", broken_extractor)
    store = LocalArtifactStore(tmp_path)
    sites, _, _ = await _collect_sites(
        [("fast.tn", HttpUrl("https://fast.tn/phone"))], SlowAndFastPages(), store, 1, 2
    )
    (site,) = sites
    assert site.status == SiteStatus.FAILED
    assert site.artifact_id is not None
    assert store.get(site.artifact_id).status == CaptureStatus.CAPTURED
    assert b"Phone" in store.read(site.artifact_id)
