from enum import StrEnum
from hashlib import sha256
from pathlib import Path
from typing import Literal, Protocol
from uuid import UUID, uuid4

from pydantic import AwareDatetime, BaseModel, Field, model_validator

from mission_engine.local_files import publish_bytes
from mission_engine.redaction import redact_bytes, redact_text


class CaptureStatus(StrEnum):
    CAPTURED = "captured"
    BLOCKED = "blocked"
    FAILED = "failed"
    TIMED_OUT = "timed_out"


class Capture(BaseModel, frozen=True, extra="forbid"):
    producer: str
    requested_ref: str
    resolved_ref: str | None = None
    captured_at: AwareDatetime
    status: CaptureStatus
    media_type: str | None = None
    encoding: str | None = None
    normalized_text: str | None = None
    truncated: bool = False
    latency_seconds: float | None = Field(default=None, ge=0, allow_inf_nan=False)
    http_status: int | None = Field(default=None, ge=100, le=599)
    error: str | None = None
    parent_id: UUID | None = None


class Artifact(Capture):
    schema_version: Literal[1] = 1
    id: UUID
    content_ref: str | None = None
    content_sha256: str | None = Field(default=None, pattern=r"^[a-f0-9]{64}$")
    content_size: int | None = Field(default=None, ge=0)
    redacted: bool = False

    @model_validator(mode="after")
    def check_content(self) -> "Artifact":
        if self.content_ref is None:
            if self.content_sha256 is not None or self.content_size is not None:
                raise ValueError("Content metadata requires a content reference.")
        elif (
            self.content_ref != f"{self.id}/content.bin"
            or self.content_sha256 is None
            or self.content_size is None
        ):
            raise ValueError(
                "An artifact references its own content, size, and SHA-256."
            )
        return self


class ArtifactStore(Protocol):
    def save(self, capture: Capture, content: bytes | None) -> Artifact: ...

    def get(self, artifact_id: UUID) -> Artifact: ...

    def read(self, artifact_id: UUID) -> bytes: ...


class LocalArtifactStore:
    def __init__(self, directory: Path) -> None:
        self.directory = directory

    def _manifest(self, artifact_id: UUID) -> Path:
        return self.directory / str(artifact_id) / "artifact.json"

    def save(self, capture: Capture, content: bytes | None) -> Artifact:
        artifact_id = uuid4()
        fields = capture.model_dump()
        safe_fields = {
            key: redact_text(value)
            if isinstance(value, str) and key != "status"
            else value
            for key, value in fields.items()
        }
        safe_content = None if content is None else redact_bytes(content)
        manifest = self._manifest(artifact_id)
        artifact = Artifact(
            id=artifact_id,
            content_ref=f"{artifact_id}/content.bin"
            if safe_content is not None
            else None,
            content_sha256=sha256(safe_content).hexdigest()
            if safe_content is not None
            else None,
            content_size=len(safe_content) if safe_content is not None else None,
            redacted=safe_fields != fields or safe_content != content,
            **safe_fields,
        )
        manifest.parent.mkdir(mode=0o700, parents=True)
        if safe_content is not None:
            publish_bytes(manifest.with_name("content.bin"), safe_content)
        publish_bytes(manifest, (artifact.model_dump_json(indent=2) + "\n").encode())
        return artifact

    def get(self, artifact_id: UUID) -> Artifact:
        manifest = self._manifest(artifact_id)
        artifact = Artifact.model_validate_json(manifest.read_bytes())
        if artifact.id != artifact_id:
            raise ValueError("Artifact identifier does not match the manifest path.")
        return artifact

    def read(self, artifact_id: UUID) -> bytes:
        artifact = self.get(artifact_id)
        if artifact.content_ref is None:
            raise ValueError("The artifact contains no captured content.")
        content = self._manifest(artifact_id).with_name("content.bin").read_bytes()
        if (
            len(content) != artifact.content_size
            or sha256(content).hexdigest() != artifact.content_sha256
        ):
            raise ValueError("Artifact content failed SHA-256 verification.")
        return content
