from pydantic import BaseModel, Field


class NeighbourhoodInfo(BaseModel):
    locality: str
    city: str
    school_rating: float = Field(..., ge=0, le=10)
    crime_index: float = Field(..., ge=0, le=100)
    amenities_score: float = Field(..., ge=0, le=10)
    noise_level: float = Field(..., ge=0, le=10, description="Lower is quieter")
    green_cover_score: float = Field(..., ge=0, le=10)
    summary: str
