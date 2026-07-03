import pytest

from property_agent.tools.get_neighbourhood_info import get_neighbourhood_info


def test_get_neighbourhood_info_exact():
    info = get_neighbourhood_info("Koramangala")
    assert info.locality == "Koramangala"
    assert 0 <= info.school_rating <= 10
    assert info.summary


def test_get_neighbourhood_info_partial():
    info = get_neighbourhood_info("electronic")
    assert info.locality == "Electronic City"


def test_get_neighbourhood_info_unknown():
    with pytest.raises(ValueError, match="Unknown locality"):
        get_neighbourhood_info("Unknownville")
