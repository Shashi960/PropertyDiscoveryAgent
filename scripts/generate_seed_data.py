#!/usr/bin/env python3
"""Generate mock Bengaluru property, neighbourhood, and price-history datasets."""

from __future__ import annotations

import json
import random
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
random.seed(42)

LOCALITIES = {
    "Whitefield": {
        "lat": 12.9698,
        "lng": 77.7499,
        "price_base": 85,
        "school_rating": 8.2,
        "crime_index": 22,
        "amenities_score": 7.8,
        "noise_level": 5.5,
        "green_cover_score": 6.5,
        "summary": (
            "IT corridor hub with tech parks, malls, and international schools. "
            "Well-connected via Outer Ring Road but traffic peaks during rush hour."
        ),
    },
    "Koramangala": {
        "lat": 12.9352,
        "lng": 77.6245,
        "price_base": 120,
        "school_rating": 8.5,
        "crime_index": 28,
        "amenities_score": 9.0,
        "noise_level": 7.0,
        "green_cover_score": 5.5,
        "summary": (
            "Vibrant central neighbourhood popular with young professionals. "
            "Excellent cafes, restaurants, and startup offices; premium pricing."
        ),
    },
    "Indiranagar": {
        "lat": 12.9784,
        "lng": 77.6408,
        "price_base": 135,
        "school_rating": 8.8,
        "crime_index": 25,
        "amenities_score": 9.2,
        "noise_level": 6.8,
        "green_cover_score": 6.0,
        "summary": (
            "Upscale residential and commercial area with metro access. "
            "Strong dining scene and reputed schools; among the priciest pockets."
        ),
    },
    "Electronic City": {
        "lat": 12.8456,
        "lng": 77.6603,
        "price_base": 55,
        "school_rating": 7.0,
        "crime_index": 18,
        "amenities_score": 6.5,
        "noise_level": 4.0,
        "green_cover_score": 7.0,
        "summary": (
            "Large IT hub in south Bengaluru with relatively affordable housing. "
            "Quieter than central areas; NICE Road improves connectivity."
        ),
    },
    "HSR Layout": {
        "lat": 12.9116,
        "lng": 77.6389,
        "price_base": 95,
        "school_rating": 8.0,
        "crime_index": 24,
        "amenities_score": 8.5,
        "noise_level": 5.0,
        "green_cover_score": 7.2,
        "summary": (
            "Planned layout favoured by families and IT workers. "
            "Good parks, cafes on 27th Main, and proximity to Koramangala."
        ),
    },
    "Marathahalli": {
        "lat": 12.9591,
        "lng": 77.6974,
        "price_base": 75,
        "school_rating": 7.5,
        "crime_index": 30,
        "amenities_score": 7.0,
        "noise_level": 6.5,
        "green_cover_score": 5.8,
        "summary": (
            "Busy junction area bridging east Bengaluru. "
            "Affordable mid-segment apartments; ORR access but congested."
        ),
    },
    "JP Nagar": {
        "lat": 12.9068,
        "lng": 77.5850,
        "price_base": 90,
        "school_rating": 8.3,
        "crime_index": 20,
        "amenities_score": 8.0,
        "noise_level": 4.5,
        "green_cover_score": 8.0,
        "summary": (
            "Established south Bengaluru locality with tree-lined avenues. "
            "Family-friendly, good schools, and metro on the Purple Line."
        ),
    },
    "Hebbal": {
        "lat": 12.9915,
        "lng": 77.5946,
        "price_base": 80,
        "school_rating": 7.8,
        "crime_index": 22,
        "amenities_score": 7.5,
        "noise_level": 4.8,
        "green_cover_score": 8.5,
        "summary": (
            "North Bengaluru gateway with lake views and airport proximity. "
            "Growing commercial activity; quieter residential pockets available."
        ),
    },
}

PROPERTY_TYPES = ["apartment", "villa", "independent_house", "penthouse"]
TYPE_WEIGHTS = [0.55, 0.15, 0.20, 0.10]
BEDROOM_OPTIONS = [2, 3, 3, 3, 4, 4, 5]
BUILDER_PREFIXES = [
    "Prestige",
    "Brigade",
    "Sobha",
    "Puravankara",
    "Godrej",
    "Assetz",
    "Mahindra",
    "Sumadhura",
]
BUILDING_SUFFIXES = [
    "Heights",
    "Residency",
    "Enclave",
    "Park",
    "Greens",
    "Square",
    "Vista",
    "Orchard",
]
DESCRIPTION_TEMPLATES = [
    "{bedrooms}BHK {ptype} in {locality} with {sqft} sqft, {facing} facing, "
    "modular kitchen, and covered parking. {extra}",
    "Spacious {bedrooms}-bedroom {ptype} near {landmark} in {locality}. "
    "{sqft} sqft, {floor} floor, {extra}",
    "Well-ventilated {bedrooms}BHK {ptype} in a gated community at {locality}. "
    "Features include {extra}",
]
LANDMARKS = {
    "Whitefield": ["Phoenix Marketcity", "ITPL", "Vydehi Hospital"],
    "Koramangala": ["Forum Mall", "Sony World Junction", "5th Block"],
    "Indiranagar": ["100 Feet Road", "CMH Road", "Indiranagar Metro"],
    "Electronic City": ["Infosys Campus", "Wipro Gate", "Neo Mall"],
    "HSR Layout": ["Agara Lake", "27th Main", "HSR BDA Complex"],
    "Marathahalli": ["ORR Junction", "Kundalahalli Gate", "Spirit Mall"],
    "JP Nagar": ["Mini Forest", "Sarakki Lake", "JP Nagar Metro"],
    "Hebbal": ["Hebbal Lake", "Manyata Tech Park", "Esteem Mall"],
}
EXTRAS = [
    "clubhouse and swimming pool",
    "power backup and 24/7 security",
    "children's play area and gym",
    "proximity to metro station",
    "east-facing with balcony garden",
    "recently renovated interiors",
    "Vaastu-compliant layout",
    "rainwater harvesting and solar panels",
]
FACINGS = ["east", "west", "north", "south", "north-east"]
TRENDS = ["rising", "stable", "falling"]


def jitter(value: float, spread: float, low: float | None = None, high: float | None = None) -> float:
    result = value + random.uniform(-spread, spread)
    if low is not None:
        result = max(low, result)
    if high is not None:
        result = min(high, result)
    return round(result, 1) if isinstance(value, float) else result


def generate_properties(count: int = 52) -> list[dict]:
    properties: list[dict] = []
    locality_names = list(LOCALITIES.keys())
    per_locality = count // len(locality_names)
    remainder = count % len(locality_names)
    idx = 1

    for locality in locality_names:
        meta = LOCALITIES[locality]
        n = per_locality + (1 if remainder > 0 else 0)
        remainder -= 1

        for _ in range(n):
            bedrooms = random.choice(BEDROOM_OPTIONS)
            ptype = random.choices(PROPERTY_TYPES, weights=TYPE_WEIGHTS, k=1)[0]
            type_multiplier = {
                "apartment": 1.0,
                "villa": 1.6,
                "independent_house": 1.4,
                "penthouse": 1.8,
            }[ptype]
            bedroom_multiplier = 0.75 + (bedrooms - 2) * 0.22
            price = jitter(
                meta["price_base"] * type_multiplier * bedroom_multiplier,
                spread=15,
                low=35,
                high=250,
            )
            sqft = int(bedrooms * random.randint(380, 520) * type_multiplier)
            days_ago = random.randint(5, 400)
            listing_date = date.today() - timedelta(days=days_ago)

            name = (
                f"{random.choice(BUILDER_PREFIXES)} {random.choice(BUILDING_SUFFIXES)}"
            )
            template = random.choice(DESCRIPTION_TEMPLATES)
            description = template.format(
                bedrooms=bedrooms,
                ptype=ptype.replace("_", " "),
                locality=locality,
                sqft=sqft,
                facing=random.choice(FACINGS),
                floor=random.randint(1, 18),
                landmark=random.choice(LANDMARKS[locality]),
                extra=random.choice(EXTRAS),
            )

            properties.append(
                {
                    "id": f"BLR-{idx:03d}",
                    "name": name,
                    "price_lakhs": round(price, 1),
                    "bedrooms": bedrooms,
                    "property_type": ptype,
                    "locality": locality,
                    "city": "Bengaluru",
                    "lat": round(meta["lat"] + random.uniform(-0.015, 0.015), 6),
                    "lng": round(meta["lng"] + random.uniform(-0.015, 0.015), 6),
                    "school_rating": jitter(meta["school_rating"], 0.6, 5.0, 10.0),
                    "crime_index": jitter(meta["crime_index"], 5, 8, 45),
                    "amenities_score": jitter(meta["amenities_score"], 0.8, 4.0, 10.0),
                    "listing_date": listing_date.isoformat(),
                    "description": description,
                    "sqft": sqft,
                }
            )
            idx += 1

    return properties


def generate_neighbourhoods() -> list[dict]:
    return [
        {
            "locality": name,
            "city": "Bengaluru",
            "school_rating": meta["school_rating"],
            "crime_index": meta["crime_index"],
            "amenities_score": meta["amenities_score"],
            "noise_level": meta["noise_level"],
            "green_cover_score": meta["green_cover_score"],
            "summary": meta["summary"],
        }
        for name, meta in LOCALITIES.items()
    ]


def generate_price_histories(properties: list[dict]) -> list[dict]:
    histories: list[dict] = []
    for prop in properties:
        current_price = prop["price_lakhs"]
        months = random.randint(4, 8)
        points = []
        price = current_price
        trend_roll = random.random()
        if trend_roll < 0.35:
            trend = "rising"
            drift = random.uniform(0.3, 1.2)
        elif trend_roll < 0.75:
            trend = "stable"
            drift = random.uniform(-0.2, 0.3)
        else:
            trend = "falling"
            drift = random.uniform(-1.0, -0.2)

        for i in range(months - 1, -1, -1):
            point_date = date.today().replace(day=1) - timedelta(days=30 * i)
            points.append(
                {
                    "date": point_date.isoformat(),
                    "price_lakhs": round(max(price, current_price * 0.85), 1),
                }
            )
            price -= drift + random.uniform(-0.5, 0.5)

        points[-1]["price_lakhs"] = current_price
        histories.append(
            {
                "property_id": prop["id"],
                "points": points,
                "trend": trend,
            }
        )
    return histories


def main() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    properties = generate_properties()
    neighbourhoods = generate_neighbourhoods()
    price_histories = generate_price_histories(properties)

    (DATA_DIR / "properties.json").write_text(
        json.dumps(properties, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    (DATA_DIR / "neighbourhoods.json").write_text(
        json.dumps(neighbourhoods, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    (DATA_DIR / "price_history.json").write_text(
        json.dumps(price_histories, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    print(f"Wrote {len(properties)} properties to {DATA_DIR / 'properties.json'}")
    print(f"Wrote {len(neighbourhoods)} neighbourhoods to {DATA_DIR / 'neighbourhoods.json'}")
    print(f"Wrote {len(price_histories)} price histories to {DATA_DIR / 'price_history.json'}")


if __name__ == "__main__":
    main()
