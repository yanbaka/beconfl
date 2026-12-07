# Scoring rubric (1–5, where 5 is always the favourable end)

The same idea should get the same score from any reader. Use the anchors below, pick the closest one, and write a one-line reason. Show scores as numbers plus stars, e.g. `4 ★★★★☆`.

## Cost (5 = cheapest to build and run)
Think about the monthly run cost at roughly 10k MAU, plus the up-front cost.

| Score | Anchor |
|---|---|
| 5 | Runs almost free: open stack (MapLibre/PMTiles/OSM), static hosting, few or no paid API calls |
| 4 | Mostly free tiers, with paid APIs only on rare actions. Under about $50/month at 10k MAU |
| 3 | Regular paid API use (geocoding, routing, Places search) with caching. About $50–500/month |
| 2 | Heavy Places Details/Photos, routing matrices or real-time traffic. $500+/month, growing with users |
| 1 | Needs proprietary data purchases, navigation-grade SDKs, hardware or field operations |

## Solo-dev fit (5 = one person can ship and run it)
Consider build scope, data acquisition, operations, sales motion and moderation load.

| Score | Anchor |
|---|---|
| 5 | MVP in 1–2 weeks. No marketplace cold-start, no moderation, self-serve sales |
| 4 | MVP in about a month. A small data pipeline or light user-generated content |
| 3 | 1–3 months. Needs some community seeding or a niche B2B sales motion |
| 2 | Two-sided marketplace, heavy content moderation, regulated data, or enterprise sales |
| 1 | Needs a team: field data collection, partnerships, compliance, 24/7 operations |

## AI fit (5 = AI is core to the value and works reliably)

| Score | Anchor |
|---|---|
| 5 | The core value *is* an AI capability that current models handle well (summarise, extract, plan, classify) and that a map makes concrete |
| 4 | AI clearly improves the main flow (natural-language search, auto-tagging), with a non-AI fallback |
| 3 | AI is helpful in side features, such as content generation or onboarding |
| 2 | AI is mostly decoration, or the task needs precision that LLMs often get wrong (exact geometry, legal data) |
| 1 | No meaningful AI role, or AI adds risk (safety-critical navigation) |

## Design potential (5 = design is a strong differentiator)
This rates the room for distinctive, shareable visual design and UX. It does not rate how much design work the idea needs.

| Score | Anchor |
|---|---|
| 5 | The map *is* the product's look: custom styles, data art, shareable visuals (think r/MapPorn-worthy), standout UX |
| 4 | Strong custom styling and interaction opportunities that set it apart from Google Maps |
| 3 | A standard map UI with good but conventional polish |
| 2 | Mostly forms, lists or dashboards, with the map as a secondary widget |
| 1 | A back-office tool or API, with little visible UI |

## Overall
Add a simple **total out of 20**. Don't weight it unless the user stated a priority (e.g. "solo dev first"). If they did, say which weighting you used.
