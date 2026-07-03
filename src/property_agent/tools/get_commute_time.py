"""Estimate commute time using a deterministic mock formula."""

from __future__ import annotations

import math

from property_agent.models.commute import CommuteMode, CommuteRequest, CommuteResult
from property_agent.tools.localities import resolve_location

MODE_MINUTES_PER_KM: dict[CommuteMode, float] = {
    CommuteMode.DRIVING: 2.8,
    CommuteMode.TRANSIT: 3.6,
    CommuteMode.WALKING: 12.0,
}

MODE_BASE_MINUTES: dict[CommuteMode, int] = {
    CommuteMode.DRIVING: 12,
    CommuteMode.TRANSIT: 18,
    CommuteMode.WALKING: 0,
}


def _haversine_km(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    radius_km = 6371.0
    d_lat = math.radians(lat2 - lat1)
    d_lng = math.radians(lng2 - lng1)
    a = (
        math.sin(d_lat / 2) ** 2
        + math.cos(math.radians(lat1))
        * math.cos(math.radians(lat2))
        * math.sin(d_lng / 2) ** 2
    )
    return radius_km * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def get_commute_time(
    origin: str,
    destination: str,
    mode: CommuteMode | str = CommuteMode.DRIVING,
) -> CommuteResult:
    """
    Return estimated commute minutes between two localities or landmarks.

    Uses haversine distance × mode-specific speed + base overhead (mocked).
    """
    if isinstance(mode, str):
        mode = CommuteMode(mode)

    request = CommuteRequest(origin=origin, destination=destination, mode=mode)
    origin_coords = resolve_location(request.origin)
    dest_coords = resolve_location(request.destination)

    if origin_coords is None:
        raise ValueError(f"Could not resolve origin location: '{request.origin}'")
    if dest_coords is None:
        raise ValueError(f"Could not resolve destination location: '{request.destination}'")

    distance_km = _haversine_km(*origin_coords, *dest_coords)
    minutes = int(
        round(
            distance_km * MODE_MINUTES_PER_KM[mode] + MODE_BASE_MINUTES[mode]
        )
    )

    return CommuteResult(
        origin=request.origin,
        destination=request.destination,
        mode=mode,
        minutes=max(minutes, 5),
    )
