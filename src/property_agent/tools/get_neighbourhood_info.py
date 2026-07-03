"""Return mocked neighbourhood metadata for a Bengaluru locality."""

from __future__ import annotations

from property_agent.data.loader import get_neighbourhoods
from property_agent.models.neighbourhood import NeighbourhoodInfo


def _find_locality_key(locality: str) -> str | None:
    query = locality.lower().strip()
    neighbourhoods = get_neighbourhoods()
    for name in neighbourhoods:
        norm = name.lower()
        if query == norm or query in norm or norm in query:
            return name
    return None


def get_neighbourhood_info(locality: str) -> NeighbourhoodInfo:
    """Return school ratings, safety, amenities, and summary for a locality."""
    key = _find_locality_key(locality)
    if key is None:
        raise ValueError(
            f"Unknown locality '{locality}'. "
            f"Known localities: {', '.join(sorted(get_neighbourhoods()))}"
        )
    return get_neighbourhoods()[key]
