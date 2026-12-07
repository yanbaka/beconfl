# Trend research and the Reddit fallback

Replace `<YEAR>` with the target year. In the default case that is the current year; also run the queries with the previous year when the rolling window crosses a year boundary.

## 1. Platform trends (always do this)

Search for what changed during the period. Good queries:

- `Google Maps Platform new features <YEAR>`
- `Google Maps Platform pricing change <YEAR>`
- `Mapbox new release <YEAR>` / `Mapbox pricing <YEAR>`
- `MapLibre <YEAR> release` / `Protomaps PMTiles <YEAR>`
- `Overture Maps data release <YEAR>`
- `AI maps LLM geospatial <YEAR>` (e.g. grounding with Google Maps, map agents, natural-language map search)
- `Apple Maps new features <YEAR>`
- `location based app trend <YEAR>` / `map app launch Product Hunt <YEAR>`

Primary sources to prefer: the Google Maps Platform blog and release notes, the Mapbox blog and changelog, MapLibre news, the Overture Maps Foundation, Product Hunt (category "Maps"), and Hacker News threads about map launches or pricing.

For each trend, record what changed, when, the source URL, and what it enables (a new capability) or threatens (a cost or ToS change).

## 2. Reddit fallback (only when `fetch_reddit.py` returned nothing)

**Known limitation:** the web search tool may refuse reddit.com entirely ("domains are not accessible to our user agent"). Try one `site:reddit.com` query first. If it is refused, don't retry: go straight to the secondary sources in 2b.

### 2a. Reddit via web search (if allowed)

Use web search restricted to Reddit, with the year in the query to stay inside the window:

- `site:reddit.com/r/GoogleMaps <YEAR>`
- `site:reddit.com "google maps" "I wish" <YEAR>`
- `site:reddit.com "is there an app" map <YEAR>`
- `site:reddit.com/r/gis <YEAR> frustrating`
- `site:reddit.com mapbox pricing <YEAR>`
- `site:reddit.com "alternative to google maps" <YEAR>`
- `site:reddit.com/r/travel "google maps" <YEAR>`
- `site:reddit.com/r/SideProject map <YEAR>`

### 2b. Secondary sources for user voices (when Reddit is unreachable)

These sources report on or contain real user reactions:
- Tech news covering user backlash: `Google Maps users complain <YEAR>`, `Google Maps feature removed <YEAR>`, `Apple Maps complaints <YEAR>` (Android Authority, 9to5Google, Tom's Guide, The Verge)
- Hacker News threads: `Hacker News Google Maps API pricing <YEAR>`, `Show HN map <YEAR>`
- Maker communities: `indiehackers map app <YEAR>`, `Product Hunt maps launch <YEAR>`
- Problem-specific: `<problem> map app gap <YEAR>` (accessibility, offline, saved places, fake listings)

In the report, call these "secondary sources" and never present them as Reddit posts.

Rules for the fallback:
- Only cite threads whose date you could confirm is inside the window.
- Search results rarely show vote counts. Say "score unknown" rather than guessing.
- Aim for at least 15 distinct threads before generating ideas. If you have fewer, say in the report that the evidence is thin.
- Label the report's data source "Web search fallback (Reddit API unavailable)".
