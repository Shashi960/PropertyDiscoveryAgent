"""Search mock property listings by structured filters."""

from __future__ import annotations

from property_agent.data.loader import get_properties
from property_agent.models.property import Property, PropertySearchFilters


def _locality_matches(property_locality: str, filter_locality: str) -> bool:
    prop = property_locality.lower().strip()
    filt = filter_locality.lower().strip()
    return filt in prop or prop in filt


def search_properties(filters: PropertySearchFilters | dict) -> list[Property]:
    """
    Query the mock dataset by price range, bedrooms, locality, and property type.

    Returns properties matching all supplied filters, up to `limit`.
    """
    if isinstance(filters, dict):
        filters = PropertySearchFilters.model_validate(filters)

    results: list[Property] = []
    for prop in get_properties():
        if filters.city and prop.city.lower() != filters.city.lower():
            continue
        if filters.min_price_lakhs is not None and prop.price_lakhs < filters.min_price_lakhs:
            continue
        if filters.max_price_lakhs is not None and prop.price_lakhs > filters.max_price_lakhs:
            continue
        if filters.min_bedrooms is not None and prop.bedrooms < filters.min_bedrooms:
            continue
        if filters.max_bedrooms is not None and prop.bedrooms > filters.max_bedrooms:
            continue
        if filters.locality and not _locality_matches(prop.locality, filters.locality):
            continue
        if filters.property_type is not None and prop.property_type != filters.property_type:
            continue
        results.append(prop)

    return results[: filters.limit]
