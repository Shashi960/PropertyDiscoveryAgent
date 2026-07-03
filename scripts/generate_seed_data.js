const fs = require("fs");
const path = require("path");

const DATA_DIR = path.join(__dirname, "..", "data");

const LOCALITIES = {
  Whitefield: {
    lat: 12.9698, lng: 77.7499, price_base: 85,
    school_rating: 8.2, crime_index: 22, amenities_score: 7.8,
    noise_level: 5.5, green_cover_score: 6.5,
    summary: "IT corridor hub with tech parks, malls, and international schools. Well-connected via Outer Ring Road but traffic peaks during rush hour.",
  },
  Koramangala: {
    lat: 12.9352, lng: 77.6245, price_base: 120,
    school_rating: 8.5, crime_index: 28, amenities_score: 9.0,
    noise_level: 7.0, green_cover_score: 5.5,
    summary: "Vibrant central neighbourhood popular with young professionals. Excellent cafes, restaurants, and startup offices; premium pricing.",
  },
  Indiranagar: {
    lat: 12.9784, lng: 77.6408, price_base: 135,
    school_rating: 8.8, crime_index: 25, amenities_score: 9.2,
    noise_level: 6.8, green_cover_score: 6.0,
    summary: "Upscale residential and commercial area with metro access. Strong dining scene and reputed schools; among the priciest pockets.",
  },
  "Electronic City": {
    lat: 12.8456, lng: 77.6603, price_base: 55,
    school_rating: 7.0, crime_index: 18, amenities_score: 6.5,
    noise_level: 4.0, green_cover_score: 7.0,
    summary: "Large IT hub in south Bengaluru with relatively affordable housing. Quieter than central areas; NICE Road improves connectivity.",
  },
  "HSR Layout": {
    lat: 12.9116, lng: 77.6389, price_base: 95,
    school_rating: 8.0, crime_index: 24, amenities_score: 8.5,
    noise_level: 5.0, green_cover_score: 7.2,
    summary: "Planned layout favoured by families and IT workers. Good parks, cafes on 27th Main, and proximity to Koramangala.",
  },
  Marathahalli: {
    lat: 12.9591, lng: 77.6974, price_base: 75,
    school_rating: 7.5, crime_index: 30, amenities_score: 7.0,
    noise_level: 6.5, green_cover_score: 5.8,
    summary: "Busy junction area bridging east Bengaluru. Affordable mid-segment apartments; ORR access but congested.",
  },
  "JP Nagar": {
    lat: 12.9068, lng: 77.5850, price_base: 90,
    school_rating: 8.3, crime_index: 20, amenities_score: 8.0,
    noise_level: 4.5, green_cover_score: 8.0,
    summary: "Established south Bengaluru locality with tree-lined avenues. Family-friendly, good schools, and metro on the Purple Line.",
  },
  Hebbal: {
    lat: 12.9915, lng: 77.5946, price_base: 80,
    school_rating: 7.8, crime_index: 22, amenities_score: 7.5,
    noise_level: 4.8, green_cover_score: 8.5,
    summary: "North Bengaluru gateway with lake views and airport proximity. Growing commercial activity; quieter residential pockets available.",
  },
};

let seed = 42;
function rand() {
  seed = (seed * 1664525 + 1013904223) >>> 0;
  return seed / 0x100000000;
}
function choice(arr) { return arr[Math.floor(rand() * arr.length)]; }
function jitter(v, spread, low, high) {
  let r = v + (rand() * 2 - 1) * spread;
  if (low != null) r = Math.max(low, r);
  if (high != null) r = Math.min(high, r);
  return Math.round(r * 10) / 10;
}

const PROPERTY_TYPES = ["apartment", "villa", "independent_house", "penthouse"];
const TYPE_WEIGHTS = [0.55, 0.15, 0.20, 0.10];
const BEDROOM_OPTIONS = [2, 3, 3, 3, 4, 4, 5];
const BUILDER_PREFIXES = ["Prestige", "Brigade", "Sobha", "Puravankara", "Godrej", "Assetz", "Mahindra", "Sumadhura"];
const BUILDING_SUFFIXES = ["Heights", "Residency", "Enclave", "Park", "Greens", "Square", "Vista", "Orchard"];
const LANDMARKS = {
  Whitefield: ["Phoenix Marketcity", "ITPL", "Vydehi Hospital"],
  Koramangala: ["Forum Mall", "Sony World Junction", "5th Block"],
  Indiranagar: ["100 Feet Road", "CMH Road", "Indiranagar Metro"],
  "Electronic City": ["Infosys Campus", "Wipro Gate", "Neo Mall"],
  "HSR Layout": ["Agara Lake", "27th Main", "HSR BDA Complex"],
  Marathahalli: ["ORR Junction", "Kundalahalli Gate", "Spirit Mall"],
  "JP Nagar": ["Mini Forest", "Sarakki Lake", "JP Nagar Metro"],
  Hebbal: ["Hebbal Lake", "Manyata Tech Park", "Esteem Mall"],
};
const EXTRAS = [
  "clubhouse and swimming pool", "power backup and 24/7 security",
  "children's play area and gym", "proximity to metro station",
  "east-facing with balcony garden", "recently renovated interiors",
  "Vaastu-compliant layout", "rainwater harvesting and solar panels",
];
const FACINGS = ["east", "west", "north", "south", "north-east"];

function weightedType() {
  const r = rand();
  let acc = 0;
  for (let i = 0; i < PROPERTY_TYPES.length; i++) {
    acc += TYPE_WEIGHTS[i];
    if (r <= acc) return PROPERTY_TYPES[i];
  }
  return PROPERTY_TYPES[0];
}

function isoDate(daysAgo) {
  const d = new Date();
  d.setDate(d.getDate() - daysAgo);
  return d.toISOString().slice(0, 10);
}

function monthDate(monthsAgo) {
  const d = new Date();
  d.setDate(1);
  d.setMonth(d.getMonth() - monthsAgo);
  return d.toISOString().slice(0, 10);
}

function generateProperties(count = 52) {
  const properties = [];
  const localityNames = Object.keys(LOCALITIES);
  let per = Math.floor(count / localityNames.length);
  let rem = count % localityNames.length;
  let idx = 1;

  for (const locality of localityNames) {
    const meta = LOCALITIES[locality];
    const n = per + (rem-- > 0 ? 1 : 0);
    for (let i = 0; i < n; i++) {
      const bedrooms = choice(BEDROOM_OPTIONS);
      const ptype = weightedType();
      const typeMult = { apartment: 1.0, villa: 1.6, independent_house: 1.4, penthouse: 1.8 }[ptype];
      const bedroomMult = 0.75 + (bedrooms - 2) * 0.22;
      const price = jitter(meta.price_base * typeMult * bedroomMult, 15, 35, 250);
      const sqft = Math.floor(bedrooms * (380 + Math.floor(rand() * 140)) * typeMult);
      const name = `${choice(BUILDER_PREFIXES)} ${choice(BUILDING_SUFFIXES)}`;
      const landmark = choice(LANDMARKS[locality]);
      const description = `${bedrooms}BHK ${ptype.replace(/_/g, " ")} near ${landmark} in ${locality}. ${sqft} sqft, ${choice(FACINGS)} facing, ${choice(EXTRAS)}.`;

      properties.push({
        id: `BLR-${String(idx).padStart(3, "0")}`,
        name,
        price_lakhs: price,
        bedrooms,
        property_type: ptype,
        locality,
        city: "Bengaluru",
        lat: Math.round((meta.lat + (rand() * 0.03 - 0.015)) * 1e6) / 1e6,
        lng: Math.round((meta.lng + (rand() * 0.03 - 0.015)) * 1e6) / 1e6,
        school_rating: jitter(meta.school_rating, 0.6, 5, 10),
        crime_index: jitter(meta.crime_index, 5, 8, 45),
        amenities_score: jitter(meta.amenities_score, 0.8, 4, 10),
        listing_date: isoDate(5 + Math.floor(rand() * 395)),
        description,
        sqft,
      });
      idx++;
    }
  }
  return properties;
}

function generateNeighbourhoods() {
  return Object.entries(LOCALITIES).map(([name, meta]) => ({
    locality: name,
    city: "Bengaluru",
    school_rating: meta.school_rating,
    crime_index: meta.crime_index,
    amenities_score: meta.amenities_score,
    noise_level: meta.noise_level,
    green_cover_score: meta.green_cover_score,
    summary: meta.summary,
  }));
}

function generatePriceHistories(properties) {
  return properties.map((prop) => {
    const months = 4 + Math.floor(rand() * 5);
    const trendRoll = rand();
    let trend, drift;
    if (trendRoll < 0.35) { trend = "rising"; drift = 0.3 + rand() * 0.9; }
    else if (trendRoll < 0.75) { trend = "stable"; drift = -0.2 + rand() * 0.5; }
    else { trend = "falling"; drift = -1.0 + rand() * 0.8; }

    let price = prop.price_lakhs;
    const points = [];
    for (let i = months - 1; i >= 0; i--) {
      points.push({ date: monthDate(i), price_lakhs: Math.round(Math.max(price, prop.price_lakhs * 0.85) * 10) / 10 });
      price -= drift + (rand() * 1 - 0.5);
    }
    points[points.length - 1].price_lakhs = prop.price_lakhs;
    return { property_id: prop.id, points, trend };
  });
}

fs.mkdirSync(DATA_DIR, { recursive: true });
const properties = generateProperties();
const neighbourhoods = generateNeighbourhoods();
const priceHistories = generatePriceHistories(properties);

fs.writeFileSync(path.join(DATA_DIR, "properties.json"), JSON.stringify(properties, null, 2));
fs.writeFileSync(path.join(DATA_DIR, "neighbourhoods.json"), JSON.stringify(neighbourhoods, null, 2));
fs.writeFileSync(path.join(DATA_DIR, "price_history.json"), JSON.stringify(priceHistories, null, 2));

console.log(`Wrote ${properties.length} properties, ${neighbourhoods.length} neighbourhoods, ${priceHistories.length} price histories`);
