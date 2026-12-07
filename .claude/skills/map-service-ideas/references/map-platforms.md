# Map platform notes

This is baseline knowledge for judging feasibility and cost. **The numbers change often.** Treat the figures here as rough orientation (as of 2026). Before a cost figure goes into a report, check it against the vendor's current pricing page and cite it.

## Platforms

| Platform | Strengths | Cost model (approx.) | Watch out for |
|---|---|---|---|
| **Google Maps Platform** | Best POI/Places data, reviews, Street View, Routes, photorealistic 3D tiles, Gemini/AI integrations | Pay per call by SKU. Since Mar 2025 the old $200 monthly credit was replaced by a free monthly call allowance per SKU, larger for "Essentials" SKUs and smaller for "Pro"/"Enterprise" ones | Places data has strict caching and display rules (generally no long-term storage and no showing Google content on non-Google maps). Costs scale with users, and Places Details/Photos get expensive |
| **Mapbox** | Highly customisable vector styles (Studio), strong mobile SDKs, Navigation SDK, good design tooling | Free tier, then billed by map loads (web) or monthly active users (mobile), plus per-request search/geocoding/directions | The GL JS v2+ licence is proprietary, so an account and token are required. Navigation SDK pricing can surprise you |
| **MapLibre GL + OSM data** | Open-source fork of Mapbox GL. Self-host or use cheap tile providers (Protomaps PMTiles, MapTiler, Stadia, OpenFreeMap) | The renderer is free. Tile hosting can be near zero with PMTiles on object storage/CDN | You must provide your own geocoding, routing (OSRM/Valhalla/GraphHopper) and POI data. OSM POI coverage varies by region |
| **Leaflet** | Very simple raster/marker maps | Free. Pay only for tiles | Not suited to heavy vector or 3D work |
| **Apple MapKit / MapKit JS** | Native iOS feel, generous free quota for Apple developers | Included in the developer programme, with daily limits | Apple ecosystem focus |
| **HERE / TomTom** | Fleet, logistics, truck routing, traffic | Freemium, then usage-based | Enterprise-oriented docs and sales |
| **ArcGIS (Esri)** | Enterprise GIS, analysis, government data | Free developer tier, then credits | Heavy platform with enterprise pricing |
| **deck.gl / kepler.gl / Cesium** | Large-data and 3D visualisation layers | Open source (Cesium ion is paid at scale) | A rendering layer only, so you still need a basemap |
| **Overture Maps** | Open, regularly released global places/buildings/transport data | Free (open licences) | Data engineering work (GeoParquet) is needed to use it |

## Cost thinking for ideas

- **Cheapest path:** MapLibre + PMTiles (self-hosted on R2/S3) + open data (OSM/Overture). The marginal cost is close to zero, but you pay in engineering time.
- **Fastest path:** Google Maps for POI-heavy consumer apps, or Mapbox for design-heavy apps. Fast to build, but cost grows with traffic, so model the cost at 1k, 10k and 100k MAU.
- **Danger zones:** per-user Places lookups, autocomplete on every keystroke without session tokens, Street View/photo calls, routing matrices, and real-time navigation.
- **Mitigations:** cache where the ToS allows, use session tokens, set field masks (Places API New), do client-side clustering, use static maps for thumbnails, and offer a hybrid stack (open basemap plus paid search only when needed).

## AI angles (for the AI-fit rating)

- LLM to structured map queries ("quiet cafés near the station open after 9pm with outlets")
- Summarising reviews or local reports into attributes that Places data lacks
- Vision models on Street View, satellite or user photos (accessibility, signage, condition checks)
- Itinerary and route generation with constraint solving
- Geospatial data cleaning and enrichment for GIS users (natural language to SQL/QGIS)
- Platform-native AI features, such as Google's Gemini and Maps grounding features. Verify current availability before relying on them.
