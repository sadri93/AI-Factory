import socket
from datetime import UTC, datetime
from hashlib import sha256
from pathlib import Path

import pytest
from lxml.html import fromstring
from mission_engine.acquisition import acquire_page
from mission_engine.artifacts import (
    Artifact,
    ArtifactStore,
    Capture,
    CaptureStatus,
    LocalArtifactStore,
)
from mission_engine.public_web import PublicPage
from mission_engine_demos.ecommerce.extraction import extract_products
from pydantic import HttpUrl, ValidationError

URL = HttpUrl("https://store.tn/catalogue")
PAGE = b"""<html><head><title>Catalogue</title></head><body>
<article class="product-miniature">
  <h2 class="product-title"><a href="/detail/phone">Phone</a></h2>
  <span class="regular-price">649,000 DT</span><span class="price">599,000 DT</span>
</article>
<script>throw new Error("Untrusted script");</script>
</body></html>"""


class OnePage:
    def __init__(self) -> None:
        self.calls = 0

    async def fetch(self, candidate: HttpUrl) -> PublicPage:
        self.calls += 1
        assert self.calls == 1
        return PublicPage(
            candidate, 200, PAGE, encoding="utf-8", media_type="text/html"
        )


def title_and_links(artifact: Artifact, store: ArtifactStore) -> tuple[str, list[str]]:
    document = fromstring(store.read(artifact.id))
    return document.xpath("string(//title)"), document.xpath("//a/@href")


def reject_network(*_args: object, **_kwargs: object) -> None:
    pytest.fail("Offline consumers cannot open a network connection.")


@pytest.mark.asyncio
async def test_two_consumers_replay_one_persisted_capture_without_network(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    fetcher = OnePage()
    captured = await acquire_page(URL, fetcher, LocalArtifactStore(tmp_path), 2)
    assert fetcher.calls == 1
    assert captured.content_sha256 == sha256(PAGE).hexdigest()

    monkeypatch.setattr(socket, "getaddrinfo", reject_network)
    monkeypatch.setattr(socket.socket, "connect", reject_network)
    store = LocalArtifactStore(tmp_path)
    artifact = store.get(captured.id)
    (product,) = extract_products(artifact, store)
    title, links = title_and_links(artifact, store)
    assert title == "Catalogue"
    assert links == ["/detail/phone"]
    assert product.name == "Phone"
    assert product.promotion and str(product.promotion.original_price) == "649.000"
    assert all(proof.artifact_id == artifact.id for proof in product.evidence)
    price = next(proof for proof in product.evidence if proof.field == "price")
    document = fromstring(store.read(artifact.id))
    assert document.xpath(f"string({price.locator})") == price.observed
    assert fetcher.calls == 1
    assert store.read(artifact.id) == PAGE


def _capture(reference: str = str(URL)) -> Capture:
    return Capture(
        producer="http",
        requested_ref=reference,
        captured_at=datetime.now(UTC),
        status=CaptureStatus.CAPTURED,
        media_type="text/html",
    )


def test_hash_verifies_content_and_identical_captures_keep_distinct_ids(
    tmp_path: Path,
) -> None:
    store = LocalArtifactStore(tmp_path)
    first = store.save(_capture(), PAGE)
    second = store.save(_capture(), PAGE)
    assert first.schema_version == 1
    assert first.id != second.id
    assert first.content_sha256 == second.content_sha256
    assert first.content_ref is not None
    content = tmp_path / first.content_ref
    assert content.stat().st_mode & 0o077 == 0
    content.write_bytes(PAGE.replace(b"Phone", b"Tablet"))
    with pytest.raises(ValueError, match="SHA-256"):
        store.read(first.id)
    assert store.read(second.id) == PAGE
    with pytest.raises(ValidationError, match="frozen"):
        first.content_sha256 = None


def test_store_masks_authentication_before_hashing_and_publishing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("OPENROUTER_API_KEY", "provider-value")
    store = LocalArtifactStore(tmp_path)
    case = store.save(
        _capture("https://user:password-value@store.tn/detail?access_token=url-value"),
        b'<script>{"api_key":"inline-value"}</script> Authorization: Bearer bearer-value provider-value',
    )
    saved = store.read(case.id)
    assert case.content_sha256 == sha256(saved).hexdigest()
    assert case.redacted
    for secret in (
        "provider-value",
        "url-value",
        "password-value",
        "inline-value",
        "bearer-value",
    ):
        assert secret not in saved.decode()
        assert secret not in store.get(case.id).model_dump_json()
