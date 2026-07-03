"""Return mocked price trend data for a property listing."""

from __future__ import annotations

from property_agent.data.loader import get_price_histories, get_properties
from property_agent.models.property import PriceHistory


def get_price_history(property_id: str) -> PriceHistory:
    """Return historical price points and trend label for a listing."""
    known_ids = {p.id for p in get_properties()}
    if property_id not in known_ids:
        raise ValueError(f"Unknown property_id: '{property_id}'")

    histories = get_price_histories()
    if property_id not in histories:
        raise ValueError(f"No price history available for property_id: '{property_id}'")

    return histories[property_id]
