"""Rank property candidates using a transparent weighted multi-signal score."""

from __future__ import annotations

from datetime import date

from property_agent.data.loader import get_neighbourhoods, get_properties
from property_agent.models.preferences import PriorityWeights
from property_agent.models.ranking import RankPropertiesInput, RankedProperty, ScoreBreakdown
from property_agent.models.property import Property
from property_agent.tools.get_commute_time import get_commute_time
from property_agent.tools.get_neighbourhood_info import get_neighbourhood_info


def _clamp(value: float, low: float = 0.0, high: float = 100.0) -> float:
    return max(low, min(high, value))


def _score_price_fit(price: float, budget_min: float | None, budget_max: float | None) -> float:
    if budget_min is not None and budget_max is not None:
        if budget_min <= price <= budget_max:
            return 100.0
        if price < budget_min:
            gap = budget_min - price
            return _clamp(100.0 - (gap / max(budget_min, 1)) * 80)
        gap = price - budget_max
        return _clamp(100.0 - (gap / max(budget_max, 1)) * 120)

    if budget_max is not None:
        if price <= budget_max:
            return 100.0
        overshoot = (price - budget_max) / max(budget_max, 1)
        return _clamp(100.0 - overshoot * 150)

    if budget_min is not None:
        if price >= budget_min:
            return 100.0
        undershoot = (budget_min - price) / max(budget_min, 1)
        return _clamp(100.0 - undershoot * 100)

    return 70.0


def _score_bedroom_fit(bedrooms: int, target: int | None) -> float:
    if target is None:
        return 75.0
    diff = abs(bedrooms - target)
    if diff == 0:
        return 100.0
    if diff == 1:
        return 65.0
    return 35.0


def _score_safety(crime_index: float) -> float:
    return _clamp(100.0 - crime_index)


def _score_commute(minutes: int | None, max_minutes: int | None) -> float:
    if minutes is None:
        return 60.0
    if max_minutes is not None:
        if minutes <= max_minutes:
            return 100.0
        overrun = minutes - max_minutes
        return _clamp(100.0 - overrun * 2.5)
    if minutes <= 20:
        return 100.0
    if minutes <= 35:
        return 85.0
    if minutes <= 50:
        return 65.0
    return _clamp(100.0 - (minutes - 50) * 2)


def _score_recency(listing_date: date, today: date | None = None) -> float:
    today = today or date.today()
    age_days = (today - listing_date).days
    if age_days <= 30:
        return 100.0
    if age_days <= 90:
        return 85.0
    if age_days <= 180:
        return 70.0
    if age_days <= 365:
        return 55.0
    return 35.0


def _normalized_weights(priorities: PriorityWeights) -> dict[str, float]:
    raw = {
        "price_fit": priorities.price_fit,
        "bedroom_fit": priorities.bedroom_fit,
        "school_rating": priorities.school_rating,
        "safety": priorities.safety,
        "commute": priorities.commute,
        "amenities": priorities.amenities,
        "quietness": priorities.quietness,
        "recency": priorities.recency,
    }
    total = sum(raw.values()) or 1.0
    return {key: value / total for key, value in raw.items()}


def _build_breakdown(
    prop: Property,
    *,
    budget_min: float | None,
    budget_max: float | None,
    target_bedrooms: int | None,
    commute_minutes: int | None,
    max_commute_minutes: int | None,
    quietness_score: float,
) -> ScoreBreakdown:
    return ScoreBreakdown(
        price_fit=round(_score_price_fit(prop.price_lakhs, budget_min, budget_max), 1),
        bedroom_fit=round(_score_bedroom_fit(prop.bedrooms, target_bedrooms), 1),
        school_rating=round(prop.school_rating * 10, 1),
        safety=round(_score_safety(prop.crime_index), 1),
        commute=round(_score_commute(commute_minutes, max_commute_minutes), 1),
        amenities=round(prop.amenities_score * 10, 1),
        quietness=round(quietness_score, 1),
        recency=round(_score_recency(prop.listing_date), 1),
    )


def _overall_score(breakdown: ScoreBreakdown, weights: dict[str, float]) -> float:
    components = {
        "price_fit": breakdown.price_fit,
        "bedroom_fit": breakdown.bedroom_fit,
        "school_rating": breakdown.school_rating,
        "safety": breakdown.safety,
        "commute": breakdown.commute,
        "amenities": breakdown.amenities,
        "quietness": breakdown.quietness,
        "recency": breakdown.recency,
    }
    score = sum(components[key] * weights[key] for key in components)
    return round(score, 1)


def _label_for_dimension(key: str, value: float) -> str:
    labels = {
        "price_fit": "strong value for your budget",
        "bedroom_fit": "matches your bedroom requirement",
        "school_rating": "well-rated schools nearby",
        "safety": "relatively low crime index",
        "commute": "convenient commute",
        "amenities": "good local amenities",
        "quietness": "quieter neighbourhood",
        "recency": "recently listed",
    }
    qualifier = "excellent" if value >= 85 else "good" if value >= 70 else "moderate"
    return f"{qualifier.capitalize()} {labels[key]}"


def _generate_pros(breakdown: ScoreBreakdown, prop: Property, commute_minutes: int | None) -> list[str]:
    scores = breakdown.model_dump()
    ranked_dims = sorted(scores.items(), key=lambda item: item[1], reverse=True)
    pros: list[str] = []
    for key, value in ranked_dims:
        if value < 70 or len(pros) >= 3:
            continue
        pros.append(_label_for_dimension(key, value))

    if commute_minutes is not None and commute_minutes <= 30 and len(pros) < 3:
        pros.append(f"~{commute_minutes} min commute to your destination")
    if prop.amenities_score >= 8.0 and len(pros) < 3:
        pros.append(f"High amenities score ({prop.amenities_score}/10)")

    if not pros:
        pros.append(f"Solid overall fit in {prop.locality}")
    return pros[:3]


def _generate_cons(breakdown: ScoreBreakdown, prop: Property, commute_minutes: int | None) -> list[str]:
    scores = breakdown.model_dump()
    ranked_dims = sorted(scores.items(), key=lambda item: item[1])
    cons: list[str] = []
    for key, value in ranked_dims:
        if value >= 60 or len(cons) >= 2:
            continue
        if key == "price_fit":
            cons.append(f"Price ({prop.price_lakhs}L) may stretch your budget")
        elif key == "commute" and commute_minutes is not None:
            cons.append(f"Commute is ~{commute_minutes} min, which may be long")
        elif key == "safety":
            cons.append(f"Crime index ({prop.crime_index}) is higher than ideal")
        elif key == "quietness":
            cons.append("Area may be noisier than you prefer")
        else:
            cons.append(f"Weaker on {key.replace('_', ' ')}")

    if not cons:
        cons.append("No major drawbacks identified in mock data")
    return cons[:2]


def _generate_reason(
    prop: Property,
    breakdown: ScoreBreakdown,
    overall: float,
    commute_minutes: int | None,
    commute_destination: str | None,
) -> str:
    top_dim = max(breakdown.model_dump().items(), key=lambda item: item[1])[0]
    locality_bit = f"in {prop.locality}"
    commute_bit = (
        f" with ~{commute_minutes} min commute to {commute_destination}"
        if commute_minutes is not None and commute_destination
        else ""
    )
    return (
        f"{prop.name} ({prop.bedrooms}BHK, {prop.price_lakhs}L) {locality_bit}{commute_bit} "
        f"scores {overall}/100, led by {top_dim.replace('_', ' ')}."
    )


def rank_properties(params: RankPropertiesInput | dict) -> list[RankedProperty]:
    """
    Rank candidate properties using weighted multi-signal scoring.

    Weights come from buyer-stated priorities; scores are 0–100 per signal.
    """
    if isinstance(params, dict):
        params = RankPropertiesInput.model_validate(params)

    by_id = {p.id: p for p in get_properties()}
    candidates: list[Property] = []
    for pid in params.property_ids:
        if pid in by_id:
            candidates.append(by_id[pid])

    if not candidates:
        return []

    weights = _normalized_weights(params.priorities)
    ranked: list[RankedProperty] = []

    for prop in candidates:
        commute_minutes: int | None = None
        if params.commute_destination:
            try:
                commute_minutes = get_commute_time(
                    prop.locality,
                    params.commute_destination,
                ).minutes
            except ValueError:
                commute_minutes = None

        if (
            params.max_commute_minutes is not None
            and commute_minutes is not None
            and commute_minutes > params.max_commute_minutes
        ):
            continue

        try:
            neighbourhood = get_neighbourhood_info(prop.locality)
            quietness_score = _clamp(100.0 - neighbourhood.noise_level * 10)
        except ValueError:
            quietness_score = 60.0

        breakdown = _build_breakdown(
            prop,
            budget_min=params.budget_min_lakhs,
            budget_max=params.budget_max_lakhs,
            target_bedrooms=params.target_bedrooms,
            commute_minutes=commute_minutes,
            max_commute_minutes=params.max_commute_minutes,
            quietness_score=quietness_score,
        )
        overall = _overall_score(breakdown, weights)

        ranked.append(
            RankedProperty(
                property=prop,
                overall_score=overall,
                score_breakdown=breakdown,
                commute_minutes=commute_minutes,
                pros=_generate_pros(breakdown, prop, commute_minutes),
                cons=_generate_cons(breakdown, prop, commute_minutes),
                reason=_generate_reason(
                    prop,
                    breakdown,
                    overall,
                    commute_minutes,
                    params.commute_destination,
                ),
            )
        )

    ranked.sort(key=lambda item: item.overall_score, reverse=True)
    return ranked[: params.top_n]
