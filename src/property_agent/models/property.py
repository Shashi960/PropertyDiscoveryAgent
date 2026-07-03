from datetime import date
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class PropertyType(str, Enum):
    APARTMENT = "apartment"
    VILLA = "villa"
    INDEPENDENT_HOUSE = "independent_house"
    PENTHOUSE = "penthouse"


class Property(BaseModel):
    id: str
    name: str
    price_lakhs: float = Field(..., ge=0, description="Price in lakhs (INR)")
    bedrooms: int = Field(..., ge=1, le=10)
    property_type: PropertyType
    locality: str
    city: str = "Bengaluru"
    lat: float
    lng: float
    school_rating: float = Field(..., ge=0, le=10)
    crime_index: float = Field(..., ge=0, le=100, description="Lower is safer")
    amenities_score: float = Field(..., ge=0, le=10)
    listing_date: date
    description: str
    sqft: Optional[int] = None


class PropertySearchFilters(BaseModel):
    min_price_lakhs: Optional[float] = None
    max_price_lakhs: Optional[float] = None
    min_bedrooms: Optional[int] = None
    max_bedrooms: Optional[int] = None
    locality: Optional[str] = None
    city: Optional[str] = "Bengaluru"
    property_type: Optional[PropertyType] = None
    limit: int = Field(default=50, le=100)


class PriceHistoryPoint(BaseModel):
    date: date
    price_lakhs: float


class PriceHistory(BaseModel):
    property_id: str
    points: list[PriceHistoryPoint]
    trend: str
