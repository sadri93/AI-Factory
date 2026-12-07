from __future__ import annotations

from enum import StrEnum
from typing import Annotated, Literal
from uuid import UUID

from pydantic import (
    AwareDatetime,
    BaseModel,
    ConfigDict,
    Field,
    HttpUrl,
    StringConstraints,
    model_validator,
)

from mission_engine.ecommerce_models import EcommerceResult, EcommerceSettings

type NonBlank = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]


class Mission(BaseModel, extra="forbid"):
    name: Annotated[NonBlank, Field(max_length=120)]
    objective: Annotated[NonBlank, Field(max_length=10_000)]
    language: Annotated[NonBlank, Field(max_length=40)] = "fr"
    reference_urls: tuple[HttpUrl, ...] = Field(default=(), max_length=2)
    timeout_seconds: int = Field(default=120, ge=1, le=600, strict=True)
    max_turns: int = Field(default=6, ge=1, le=12, strict=True)
    max_output_tokens: int = Field(default=2048, ge=256, le=4096, strict=True)
    ecommerce: EcommerceSettings | None = None

    @model_validator(mode="after")
    def check_discovery_only(self) -> Mission:
        if self.ecommerce is not None and self.reference_urls:
            raise ValueError("An e-commerce mission discovers its own URLs.")
        return self


class Candidate(BaseModel):
    url: HttpUrl
    title: str = ""


class Source(BaseModel):
    requested_url: str
    resolved_url: HttpUrl | None = None
    title: str = ""
    text: str = ""
    truncated: bool = False
    error: str | None = None

    @property
    def usable(self) -> bool:
        return (
            self.error is None
            and self.resolved_url is not None
            and bool(self.text.strip())
        )


class Issue(BaseModel):
    stage: Literal["runtime", "search", "extraction", "report"]
    message: NonBlank


class Usage(BaseModel):
    model_config = ConfigDict(allow_inf_nan=False)

    model: str | None = None
    llm_calls: int | None = Field(default=None, ge=0)
    input_tokens: int | None = Field(default=None, ge=0)
    output_tokens: int | None = Field(default=None, ge=0)
    reasoning_tokens: int | None = Field(default=None, ge=0)
    estimated_cost_usd: float | None = Field(default=None, ge=0)


class Termination(StrEnum):
    COMPLETED = "completed"
    FAILED = "failed"
    TIMED_OUT = "timed_out"


class AgentResult(BaseModel):
    termination: Termination
    report: str | None = None
    candidates: list[Candidate] = Field(default_factory=list)
    sources: list[Source] = Field(default_factory=list)
    issues: list[Issue] = Field(default_factory=list)
    search_calls: int = Field(default=0, ge=0)
    extraction_calls: int = Field(default=0, ge=0)
    usage: Usage = Field(default_factory=Usage)
    ecommerce: EcommerceResult | None = None


class MissionStatus(StrEnum):
    SUCCEEDED = "succeeded"
    PARTIAL = "partial"
    FAILED = "failed"
    TIMED_OUT = "timed_out"


class Metrics(BaseModel):
    duration_seconds: float = Field(ge=0)
    search_calls: int = Field(ge=0)
    extraction_calls: int = Field(ge=0)
    candidates: int = Field(ge=0)
    sources_requested: int = Field(ge=0)
    sources_usable: int = Field(ge=0)
    sources_failed: int = Field(ge=0)
    sources_truncated: int = Field(ge=0)
    usage: Usage


class MissionResult(BaseModel):
    schema_version: Literal[1] = 1
    run_id: UUID
    mission: Mission
    runtime: NonBlank
    status: MissionStatus
    started_at: AwareDatetime
    finished_at: AwareDatetime
    report: str | None
    candidates: list[Candidate]
    sources: list[Source]
    issues: list[Issue]
    metrics: Metrics
    ecommerce: EcommerceResult | None = None
