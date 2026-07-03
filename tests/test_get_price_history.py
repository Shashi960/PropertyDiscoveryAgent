import pytest

from property_agent.tools.get_price_history import get_price_history


def test_price_history_for_known_property():
    history = get_price_history("BLR-001")
    assert history.property_id == "BLR-001"
    assert len(history.points) >= 3
    assert history.trend in {"rising", "stable", "falling"}


def test_price_history_unknown_property():
    with pytest.raises(ValueError, match="Unknown property_id"):
        get_price_history("BLR-999")
