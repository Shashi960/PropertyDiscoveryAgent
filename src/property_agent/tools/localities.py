"""Shared locality coordinate lookup for commute estimation."""

from __future__ import annotations

from property_agent.data.loader import get_neighbourhoods, get_properties

# Canonical Bengaluru locality centroids used by the mock commute model.
LOCALITY_COORDS: dict[str, tuple[float, float]] = {
    "whitefield": (12.9698, 77.7499),
    "koramangala": (12.9352, 77.6245),
    "indiranagar": (12.9784, 77.6408),
    "electronic city": (12.8456, 77.6603),
    "hsr layout": (12.9116, 77.6389),
    "marathahalli": (12.9591, 77.6974),
    "jp nagar": (12.9068, 77.5850),
    "hebbal": (12.9915, 77.5946),
    # Common commute destinations / landmarks
    "manyata tech park": (12.9962, 77.6182),
    "mg road": (12.9750, 77.6063),
    "whitefield itpl": (12.9848, 77.7372),
    "itpl": (12.9848, 77.7372),
    "electronic city phase 1": (12.8399, 77.6550),
    "sarjapur road": (12.9020, 77.6720),
    "bellandur": (12.9260, 77.6760),
    "airport": (13.1986, 77.7066),
    "kempegowda international airport": (13.1986, 77.7066),
}


def _normalize(name: str) -> str:
    return " ".join(name.lower().strip().split())


def resolve_location(name: str) -> tuple[float, float] | None:
    """Resolve a locality or landmark string to lat/lng coordinates."""
    key = _normalize(name)
    if key in LOCALITY_COORDS:
        return LOCALITY_COORDS[key]

    for locality_key, coords in LOCALITY_COORDS.items():
        if locality_key in key or key in locality_key:
            return coords

    neighbourhoods = get_neighbourhoods()
    for locality in neighbourhoods:
        norm = _normalize(locality)
        if norm in key or key in norm:
            props = [p for p in get_properties() if _normalize(p.locality) == norm]
            if props:
                avg_lat = sum(p.lat for p in props) / len(props)
                avg_lng = sum(p.lng for p in props) / len(props)
                return avg_lat, avg_lng

    return None
