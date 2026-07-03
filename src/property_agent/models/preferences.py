from typing import Optional

from pydantic import BaseModel, Field


class BuyerPreferences(BaseModel):
    budget_min_lakhs: Optional[float] = None
    budget_max_lakhs: Optional[float] = None
    bedrooms: Optional[int] = None
    property_type: Optional[str] = None
    preferred_localities: list[str] = Field(default_factory=list)
    commute_destination: Optional[str] = None
    max_commute_minutes: Optional[int] = None
    must_haves: list[str] = Field(default_factory=list)
    nice_to_haves: list[str] = Field(default_factory=list)
    deal_breakers: list[str] = Field(default_factory=list)
    freeform_notes: Optional[str] = None


class PriorityWeights(BaseModel):
    price_fit: float = 0.2
    bedroom_fit: float = 0.1
    school_rating: float = 0.15
    safety: float = 0.15
    commute: float = 0.2
    amenities: float = 0.1
    quietness: float = 0.05
    recency: float = 0.05
