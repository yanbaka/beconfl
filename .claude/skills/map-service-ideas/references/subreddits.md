# Reddit sources and how to read them

`scripts/fetch_reddit.py` carries the source list in its `SOURCES` constant. This file explains the reasoning behind each source so you can adjust it for a focused request.

## Groups

### builder: people who build on maps
| Subreddit | Mode | Why |
|---|---|---|
| r/gis | top | Professional GIS: data quality, tooling gaps, workflow pain |
| r/openstreetmap | top | OSM data and the open-source map stack, plus complaints about Google |
| r/mapbox | top | Mapbox SDK and pricing experiences (small sub, low volume) |
| r/geospatial | top | Geospatial industry and data trends |
| r/QGIS | top | Desktop GIS users, often non-developers who need simpler tools |
| r/webdev, r/reactnative | search | Developer pain with map SDKs, API keys and billing |
| r/SideProject, r/indiehackers, r/SaaS | search | What indie makers launch with maps, and what gets traction |

### user: people who use maps day to day
| Subreddit | Mode | Why |
|---|---|---|
| r/GoogleMaps | top | Direct complaints and feature requests about the market leader |
| r/travel, r/solotravel, r/roadtrip, r/digitalnomad | search | Trip planning, offline maps, saved lists, routing pain |
| r/hiking, r/bicycling, r/running | search | Outdoor routes, GPS and trail data needs |
| r/urbanplanning, r/transit | search | Public data, transit apps, accessibility |
| r/RealEstate | search | Neighbourhood research and location-scoring needs |
| r/smallbusiness | search | Google Business Profile, local SEO and "being found on the map" |

### inspiration: map visuals people love
| Subreddit | Mode | Why |
|---|---|---|
| r/MapPorn | top | Highly upvoted map visualisations; feeds design and "shareable map" ideas |
| r/dataisbeautiful | search | Data-on-map visual styles that perform well |

"top" means the subreddit's top listing for the period. "search" means a restricted search with map-related terms, because those subs are mostly off-topic.

## Categories (keyword-based, so verify by reading)

| Category | Signal | Use for |
|---|---|---|
| `unmet_need` | "is there an app", "I wish", "alternative to", "would pay" | Most direct idea seeds |
| `pain_point` | "frustrating", "inaccurate", "price increase", "they removed" | Problems worth solving, and cost risks |
| `showcase` | "I built", "just launched", "my app" | Proof of interest, and signs of a crowded space |
| `positive` | "game changer", "highly recommend", "switched to" | What already works and what people switch to |
| `general` | no clear signal | Skim the high-engagement ones anyway: news and debates live here |

A post is checked against these in the order above and gets the first category it matches. Read titles and `selftext` before trusting a label.

## Reading signals

- `engagement` = (score + 3 × comments) × upvote-ratio factor. Use it for ranking, but compare within a subreddit, since r/travel is far bigger than r/mapbox.
- `top_comments` are attached to the 15 strongest pain/need posts. Comments often hold the most useful detail ("I'd pay for X", "I use Y as a workaround").
- `platform_mentions` counts platform names across kept posts. It is a rough indicator of momentum, not market share.
- Treat a theme as strong when it shows up in **several posts or several subreddits**. Don't treat one viral post as a trend on its own.

## Tuning

- Focused theme, e.g. outdoor: `--subreddits hiking,bicycling,running,CampingandHiking,Ultralight`
- Builder-only view: `--groups builder`
- More depth: `--limit 100 --comments 30`, which is slower because the script waits 1 s per request
- Low-volume subs: `--min-score 3`
