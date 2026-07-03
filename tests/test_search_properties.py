from property_agent.models.property import PropertySearchFilters
from property_agent.tools.search_properties import search_properties


def test_search_by_bedrooms_and_max_price():
    results = search_properties(
        PropertySearchFilters(min_bedrooms=3, max_price_lakhs=80, locality="Whitefield")
    )
    assert results
    assert all(p.bedrooms >= 3 for p in results)
    assert all(p.price_lakhs <= 80 for p in results)
    assert all("whitefield" in p.locality.lower() for p in results)


def test_search_locality_partial_match():
    results = search_properties(PropertySearchFilters(locality="hsr"))
    assert results
    assert all("hsr" in p.locality.lower() for p in results)


def test_search_respects_limit():
    results = search_properties(PropertySearchFilters(limit=3))
    assert len(results) == 3


def test_search_accepts_dict():
    results = search_properties({"min_bedrooms": 4, "limit": 10})
    assert results
    assert all(p.bedrooms >= 4 for p in results)
