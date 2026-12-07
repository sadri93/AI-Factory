import asyncio
from datetime import UTC, datetime
from time import monotonic
from typing import Protocol

from pydantic import HttpUrl

from mission_engine.artifacts import Artifact, ArtifactStore, Capture, CaptureStatus
from mission_engine.public_web import PublicPage


class PageFetcher(Protocol):
    async def fetch(self, candidate: HttpUrl) -> PublicPage: ...


async def acquire_page(
    url: HttpUrl, fetcher: PageFetcher, store: ArtifactStore, deadline_seconds: int
) -> Artifact:
    started = monotonic()
    try:
        async with asyncio.timeout(deadline_seconds):
            page = await fetcher.fetch(url)
    except TimeoutError:
        page = PublicPage(url, error="The site deadline was exceeded.")
        status = CaptureStatus.TIMED_OUT
        resolved_ref = None
    except Exception as error:
        page = PublicPage(
            url, error=f"Public collection failed ({type(error).__name__})."
        )
        status = CaptureStatus.FAILED
        resolved_ref = None
    else:
        resolved_ref = str(page.url)
        if page.blocked:
            status = CaptureStatus.BLOCKED
        elif page.error:
            status = CaptureStatus.FAILED
        else:
            status = CaptureStatus.CAPTURED

    capture = Capture(
        producer="http",
        requested_ref=str(url),
        resolved_ref=resolved_ref,
        captured_at=datetime.now(UTC),
        status=status,
        media_type=page.media_type
        or ("text/html" if status == CaptureStatus.CAPTURED else None),
        encoding=page.encoding,
        truncated=page.truncated,
        latency_seconds=round(monotonic() - started, 3),
        http_status=page.status,
        error=page.error,
    )
    return await asyncio.to_thread(
        store.save, capture, page.body if status == CaptureStatus.CAPTURED else None
    )
