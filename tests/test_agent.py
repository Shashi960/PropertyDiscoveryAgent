from property_agent.agent.runner import merge_preferences, update_session_candidates
from property_agent.agent.tools_registry import get_agent_tools
from property_agent.data.session_store import get_session
from property_agent.models.agent import AgentSessionState
from property_agent.models.preferences import BuyerPreferences


def test_agent_tools_registered():
    tools = get_agent_tools()
    names = {tool.name for tool in tools}
    assert names == {
        "search_properties",
        "get_neighbourhood_info",
        "get_commute_time",
        "rank_properties",
        "get_price_history",
    }


def test_merge_preferences_from_search():
    current = BuyerPreferences()
    updated = merge_preferences(
        current,
        [
            {
                "tool_name": "search_properties",
                "arguments": {
                    "max_price_lakhs": 80,
                    "min_bedrooms": 3,
                    "locality": "Whitefield",
                },
            }
        ],
    )
    assert updated.budget_max_lakhs == 80
    assert updated.bedrooms == 3
    assert "Whitefield" in updated.preferred_localities


def test_merge_preferences_from_rank():
    current = BuyerPreferences()
    updated = merge_preferences(
        current,
        [
            {
                "tool_name": "rank_properties",
                "arguments": {
                    "budget_max_lakhs": 90,
                    "target_bedrooms": 4,
                    "commute_destination": "ITPL",
                    "max_commute_minutes": 30,
                },
            }
        ],
    )
    assert updated.budget_max_lakhs == 90
    assert updated.bedrooms == 4
    assert updated.commute_destination == "ITPL"
    assert updated.max_commute_minutes == 30


def test_update_session_candidates():
    session = AgentSessionState(session_id="test")
    update_session_candidates(
        session,
        [{"tool_name": "search_properties", "property_ids": ["BLR-001", "BLR-002"]}],
        [],
    )
    assert session.candidate_property_ids == ["BLR-001", "BLR-002"]


def test_session_persists_message_history_field():
    session = get_session("history-test")
    assert session.message_history == []
