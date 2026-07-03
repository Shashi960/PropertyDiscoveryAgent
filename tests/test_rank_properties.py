from property_agent.models.preferences import PriorityWeights
from property_agent.models.ranking import RankPropertiesInput
from property_agent.tools.rank_properties import rank_properties
from property_agent.tools.search_properties import search_properties
from property_agent.models.property import PropertySearchFilters


def test_rank_properties_returns_sorted_shortlist():
    candidates = search_properties(
        PropertySearchFilters(locality="Whitefield", max_price_lakhs=100, limit=10)
    )
    assert candidates

    ranked = rank_properties(
        RankPropertiesInput(
            property_ids=[p.id for p in candidates],
            priorities=PriorityWeights(
                price_fit=0.3,
                school_rating=0.2,
                commute=0.3,
                safety=0.2,
            ),
            commute_destination="ITPL",
            budget_max_lakhs=100,
            target_bedrooms=3,
            top_n=3,
        )
    )

    assert 1 <= len(ranked) <= 3
    scores = [r.overall_score for r in ranked]
    assert scores == sorted(scores, reverse=True)
    for item in ranked:
        assert item.pros
        assert item.cons
        assert item.reason
        assert 0 <= item.overall_score <= 100
        assert item.score_breakdown.price_fit is not None


def test_rank_filters_by_max_commute():
    candidates = search_properties(PropertySearchFilters(limit=20))
    ranked = rank_properties(
        RankPropertiesInput(
            property_ids=[p.id for p in candidates],
            priorities=PriorityWeights(commute=1.0),
            commute_destination="Electronic City",
            max_commute_minutes=5,
            top_n=10,
        )
    )
    assert ranked == []


def test_rank_accepts_dict():
    candidates = search_properties(PropertySearchFilters(locality="JP Nagar", limit=5))
    ranked = rank_properties(
        {
            "property_ids": [p.id for p in candidates],
            "priorities": {"price_fit": 0.5, "safety": 0.5},
            "top_n": 2,
        }
    )
    assert len(ranked) <= 2
