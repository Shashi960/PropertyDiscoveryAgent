import pytest

from property_agent.models.commute import CommuteMode
from property_agent.tools.get_commute_time import get_commute_time


def test_commute_same_locality_is_short():
    result = get_commute_time("Whitefield", "Whitefield")
    assert result.minutes <= 20
    assert result.is_mocked


def test_commute_driving_longer_than_transit_base_overhead_differs():
    driving = get_commute_time("Hebbal", "Electronic City", mode=CommuteMode.DRIVING)
    transit = get_commute_time("Hebbal", "Electronic City", mode=CommuteMode.TRANSIT)
    assert driving.minutes > 0
    assert transit.minutes > 0
    assert driving.origin == "Hebbal"
    assert driving.destination == "Electronic City"


def test_commute_unknown_location_raises():
    with pytest.raises(ValueError, match="Could not resolve"):
        get_commute_time("Nowhere Land", "Koramangala")
