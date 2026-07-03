from enum import Enum

from pydantic import BaseModel, Field


class CommuteMode(str, Enum):
    DRIVING = "driving"
    TRANSIT = "transit"
    WALKING = "walking"


class CommuteRequest(BaseModel):
    origin: str
    destination: str
    mode: CommuteMode = CommuteMode.DRIVING


class CommuteResult(BaseModel):
    origin: str
    destination: str
    mode: CommuteMode
    minutes: int = Field(..., ge=0)
    is_mocked: bool = True
    note: str = "Estimated via deterministic mock formula"
