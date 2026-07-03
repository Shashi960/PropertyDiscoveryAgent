"""Validate that seed data loads correctly."""

from property_agent.data.loader import (
    get_neighbourhoods,
    get_price_histories,
    get_properties,
)


def test_properties_load():
    properties = get_properties()
    assert 40 <= len(properties) <= 60
    localities = {p.locality for p in properties}
    expected = {
        "Whitefield",
        "Koramangala",
        "Indiranagar",
        "Electronic City",
        "HSR Layout",
        "Marathahalli",
        "JP Nagar",
        "Hebbal",
    }
    assert expected.issubset(localities)


def test_neighbourhoods_load():
    neighbourhoods = get_neighbourhoods()
    assert len(neighbourhoods) == 8
    assert "Koramangala" in neighbourhoods


def test_price_history_load():
    histories = get_price_histories()
    assert len(histories) >= 40
    sample = next(iter(histories.values()))
    assert len(sample.points) >= 3
