from pydantic import BaseModel, Field

from .preferences import PriorityWeights
from .property import Property


class ScoreBreakdown(BaseModel):
    price_fit: float = Field(..., ge=0, le=100)
    bedroom_fit: float = Field(..., ge=0, le=100)
    school_rating: float = Field(..., ge=0, le=100)
    safety: float = Field(..., ge=0, le=100)
    commute: float = Field(..., ge=0, le=100)
    amenities: float = Field(..., ge=0, le=100)
    quietness: float = Field(..., ge=0, le=100)
    recency: float = Field(..., ge=0, le=100)


class RankedProperty(BaseModel):
    property: Property
    overall_score: float = Field(..., ge=0, le=100)
    score_breakdown: ScoreBreakdown
    commute_minutes: int | None = None
    pros: list[str] = Field(..., min_length=1, max_length=5)
    cons: list[str] = Field(..., min_length=1, max_length=3)
    reason: str


class RankPropertiesInput(BaseModel):
    property_ids: list[str]
    priorities: PriorityWeights
    commute_destination: str | None = None
    max_commute_minutes: int | None = None
    budget_min_lakhs: float | None = None
    budget_max_lakhs: float | None = None
    target_bedrooms: int | None = None
    top_n: int = Field(default=5, ge=1, le=20)
