from __future__ import annotations

from decimal import Decimal
from enum import StrEnum
from typing import Annotated, Literal
from uuid import UUID

from pydantic import (
    AwareDatetime,
    BaseModel,
    Field,
    HttpUrl,
    StringConstraints,
    model_validator,
)

from mission_engine.contracts import Mission, MissionResult

MIN_SITES = 5
type EvidenceField = Literal[
    "name", "sku", "price", "currency", "original_price", "original_currency"
]


class EcommerceSettings(BaseModel, extra="forbid"):
    site_limit: int = Field(default=12, ge=MIN_SITES, le=15, strict=True)
    concurrency: int = Field(default=5, ge=1, le=8, strict=True)
    search_queries: tuple[
        Annotated[
            str, StringConstraints(strip_whitespace=True, min_length=1, max_length=250)
        ],
        ...,
    ] = Field(default=(), max_length=5)


class EcommerceMission(Mission):
    ecommerce: EcommerceSettings

    @model_validator(mode="after")
    def check_discovery_only(self) -> EcommerceMission:
        if self.reference_urls:
            raise ValueError("An e-commerce mission discovers its own URLs.")
        return self


class Evidence(BaseModel):
    field: EvidenceField
    locator: str
    observed: str
    artifact_id: UUID | None = Field(default=None, exclude=True)


class Promotion(BaseModel):
    original_price: Decimal
    currency: str


class Product(BaseModel):
    name: str
    url: HttpUrl | None = None
    sku: str | None = None
    price: Decimal | None = None
    currency: str | None = None
    promotion: Promotion | None = None
    evidence: list[Evidence]


class SiteStatus(StrEnum):
    COLLECTED = "collected"
    NO_PRODUCT = "no_product"
    BLOCKED = "blocked"
    FAILED = "failed"
    TIMED_OUT = "timed_out"


class SiteResult(BaseModel):
    site: str
    requested_url: HttpUrl
    resolved_url: HttpUrl | None = None
    status: SiteStatus
    http_status: int | None = None
    observed_at: AwareDatetime | None = None
    latency_seconds: float | None = Field(default=None, ge=0)
    truncated: bool = False
    products: list[Product] = Field(default_factory=list)
    error: str | None = None
    artifact_id: UUID | None = Field(default=None, exclude=True)


class CollectionMetrics(BaseModel):
    discovery_seconds: float = Field(ge=0)
    collection_seconds: float = Field(ge=0)
    domains_discovered: int = Field(ge=0)
    sites_selected: int = Field(ge=0)
    sites_attempted: int = Field(ge=0)
    sites_collected: int = Field(ge=0)
    sites_without_products: int = Field(ge=0)
    sites_blocked: int = Field(ge=0)
    sites_failed: int = Field(ge=0)
    sites_timed_out: int = Field(ge=0)
    sites_truncated: int = Field(ge=0)
    peak_concurrency: int = Field(ge=0)
    products: int = Field(ge=0)
    prices_observed: int = Field(ge=0)
    promotions_observed: int = Field(ge=0)
    web_search_cost_usd: float | None = None


class EcommerceResult(BaseModel):
    sites: list[SiteResult]
    metrics: CollectionMetrics


class EcommerceMissionResult(MissionResult):
    mission: EcommerceMission
    ecommerce: EcommerceResult | None = None
