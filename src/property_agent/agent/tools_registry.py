"""LangChain tool wrappers exposing typed functions to the LLM."""

from __future__ import annotations

import json
from typing import Any

from langchain_core.tools import StructuredTool
from pydantic import BaseModel, Field

from property_agent.models.commute import CommuteMode
from property_agent.models.preferences import PriorityWeights
from property_agent.models.property import PropertySearchFilters, PropertyType
from property_agent.tools import (
    get_commute_time,
    get_neighbourhood_info,
    get_price_history,
    rank_properties,
    search_properties,
)


class SearchPropertiesInput(BaseModel):
    min_price_lakhs: float | None = Field(None, description="Minimum price in lakhs INR")
    max_price_lakhs: float | None = Field(None, description="Maximum price in lakhs INR")
    min_bedrooms: int | None = Field(None, description="Minimum bedrooms")
    max_bedrooms: int | None = Field(None, description="Maximum bedrooms")
    locality: str | None = Field(None, description="Locality name, partial match OK")
    city: str | None = Field("Bengaluru", description="City name")
    property_type: PropertyType | None = Field(None, description="apartment, villa, etc.")
    limit: int = Field(50, description="Max results to return")


class RankPropertiesToolInput(BaseModel):
    property_ids: list[str] = Field(..., description="Property IDs to rank")
    priorities: PriorityWeights = Field(
        default_factory=PriorityWeights,
        description="Weighted scoring priorities summing roughly to 1",
    )
    commute_destination: str | None = Field(None, description="Buyer's commute destination")
    max_commute_minutes: int | None = Field(None, description="Hard commute ceiling in minutes")
    budget_min_lakhs: float | None = None
    budget_max_lakhs: float | None = None
    target_bedrooms: int | None = None
    top_n: int = Field(5, description="Number of top properties to return")


def _serialize(obj: Any) -> str:
    if hasattr(obj, "model_dump"):
        return json.dumps(obj.model_dump(), default=str)
    if isinstance(obj, list) and obj and hasattr(obj[0], "model_dump"):
        return json.dumps([item.model_dump() for item in obj], default=str)
    return json.dumps(obj, default=str)


def _tool_search_properties(**kwargs: Any) -> str:
    filters = PropertySearchFilters.model_validate(kwargs)
    results = search_properties(filters)
    return _serialize(results)


def _tool_get_neighbourhood_info(locality: str) -> str:
    return _serialize(get_neighbourhood_info(locality))


def _tool_get_commute_time(
    origin: str,
    destination: str,
    mode: CommuteMode = CommuteMode.DRIVING,
) -> str:
    return _serialize(get_commute_time(origin, destination, mode))


def _tool_rank_properties(**kwargs: Any) -> str:
    results = rank_properties(kwargs)
    return _serialize(results)


def _tool_get_price_history(property_id: str) -> str:
    return _serialize(get_price_history(property_id))


def get_agent_tools() -> list[StructuredTool]:
    """Return LangChain tools bound to pure functions."""
    return [
        StructuredTool.from_function(
            func=_tool_search_properties,
            name="search_properties",
            description=(
                "Search mock Bengaluru property listings by price, bedrooms, locality, "
                "and property type. Call when you need candidate properties."
            ),
            args_schema=SearchPropertiesInput,
        ),
        StructuredTool.from_function(
            func=_tool_get_neighbourhood_info,
            name="get_neighbourhood_info",
            description=(
                "Get school rating, crime index, amenities, noise level, and summary "
                "for a Bengaluru locality. Use to evaluate neighbourhood fit."
            ),
        ),
        StructuredTool.from_function(
            func=_tool_get_commute_time,
            name="get_commute_time",
            description=(
                "Estimate commute minutes between two localities or landmarks in Bengaluru. "
                "Modes: driving, transit, walking. Data is mocked."
            ),
        ),
        StructuredTool.from_function(
            func=_tool_rank_properties,
            name="rank_properties",
            description=(
                "Rank property IDs using weighted multi-signal scoring. Provide priority "
                "weights reflecting buyer emphasis, plus budget/bedroom/commute context."
            ),
            args_schema=RankPropertiesToolInput,
        ),
        StructuredTool.from_function(
            func=_tool_get_price_history,
            name="get_price_history",
            description="Get mocked price trend history for a property ID.",
        ),
    ]
