---
name: map-service-ideas
description: Research the latest map-platform trends and real user voices on Reddit (pain points, unmet needs, highly-upvoted discussions in map/GIS/travel/location subreddits) and propose new service ideas built on Google Maps, Mapbox, MapLibre/OpenStreetMap or similar, each rated 1-5 for cost, solo-developer fit, AI fit and design potential, saved as reports/yyyymmdd/hhmmss.md. Use this skill whenever the user asks for map or location-based service ideas, wants to brainstorm apps using Google Maps / Mapbox / geospatial APIs, asks what map users are complaining about or what to build with maps, or says things like "地図サービスのアイデア", "マップを使ったサービスを提案して", "位置情報アプリのネタ", even if they don't mention Reddit or ratings explicitly.
---

# Map Service Ideas

Turn fresh evidence (what map users and map developers are actually saying, plus what the platforms just shipped) into concrete, buildable service proposals. The value of this skill is the *evidence trail*: every idea should point back to real, highly-rated complaints or requests, not to generic brainstorming.

## Inputs to settle first

- **Period.** If the user names a year, study that calendar year (`--year YYYY`). If they name dates, use `--since/--until`. Otherwise study the **rolling past 12 months ending today** and label it with the **current year**. Don't ask about this; just state the period you used in the report.
- **Focus (optional).** A theme ("tourism", "outdoor", "B2B logistics"), a platform ("Mapbox only"), or a target (solo dev, startup). Without one, cover the whole space.
- **Report language.** Write the report in the language the user wrote in (Japanese request → Japanese report). Keep product names, API names and quoted Reddit text in the original language.

## Workflow

Run everything from the project root (the directory containing `scripts/` and `.claude/`).

### 1. Fix the timestamp

Capture the timestamp once (`date +%Y%m%d` and `date +%H%M%S`, local time) and use it for every file in this run, so the raw data and the report sit together:

- raw Reddit data → `reports/<yyyymmdd>/<hhmmss>_reddit.json`
- final report → `reports/<yyyymmdd>/<hhmmss>.md`

### 2. Collect Reddit voices

```bash
python3 scripts/fetch_reddit.py --output reports/<yyyymmdd>/<hhmmss>_reddit.json
# add --year YYYY, or --since YYYY-MM-DD --until YYYY-MM-DD when the user asked for a period
# narrow with --groups builder|user|inspiration or --subreddits a,b,c for a focused theme
```

The script pulls top posts from map-focused subreddits and map-related searches in general ones (travel, hiking, real estate, small business, SideProject, ...), keeps those inside the window with score ≥ 10, classifies them (`pain_point`, `unmet_need`, `showcase`, `positive`, `general`), counts platform mentions, and attaches top comments to the strongest pain/need posts. See `references/subreddits.md` for why each source is there and how to read the categories.

**If it exits with code 2 (nothing fetched)**, Reddit has blocked anonymous access. Don't try to disguise the request or get around the block. Tell the user once that setting `REDDIT_CLIENT_ID` / `REDDIT_CLIENT_SECRET` (a free "script" app at reddit.com/prefs/apps) enables the official API, then continue with the web-search fallback in `references/research-sources.md`. Mark the report's data source as "web search fallback" so the reader knows the evidence is thinner.

### 3. Read the data like an analyst

Open the JSON and read the top items yourself. The keyword classifier is rough, so judge each post on its content. Look for:

- **Recurring pains**: the same complaint across several posts or subreddits (e.g. Google Maps removing a feature, API price shock, inaccurate business hours, poor offline support). Repetition plus high score means real demand.
- **Unmet needs**: "is there an app that…", "I wish…", "alternative to…". These are the most direct idea seeds.
- **Showcases with traction**: highly upvoted "I built…" posts show what resonates, and also which spaces are already crowded.
- **Builder-side friction**: pricing, quotas, ToS limits, SDK pain. These are the cost risks for your ideas and sometimes the ideas themselves (tools for builders).
- **Platform mentions**: shifts in which platforms people discuss (e.g. MapLibre/PMTiles rising as a cost escape).

Keep the post URLs and scores for the claims you'll cite. Don't quote anything you didn't actually see in the data.

### 4. Check the latest platform trends

Use web search for what changed in the period: new APIs/SDKs, pricing changes, AI features in map platforms, notable launches. Include the target year in queries. `references/research-sources.md` has the query list and sources. `references/map-platforms.md` has baseline capability and cost notes. Pricing changes often, so verify any number you put in the report and cite where it came from.

### 5. Generate and filter ideas

Produce **5–8 service ideas** (fewer if the user asked for fewer). Each idea should combine a real pain/need from step 3 with a capability or trend from step 4. Before keeping an idea, check:

- Is the pain backed by at least one highly-rated post (ideally several)?
- Can it be built on a map platform at a sane cost, or is there a cheaper stack (MapLibre + OSM/Protomaps)?
- Does Google Maps / an incumbent app already do it well? If so, what's the wedge?
- Does it respect platform terms (e.g. Google Places content caching limits, displaying Google data on non-Google maps)? See `references/map-platforms.md`.

Drop ideas that fail. Variety helps: mix consumer and B2B, and mix quick weekend builds with bigger bets.

### 6. Rate each idea

Rate every idea 1–5 on four axes using `references/scoring-rubric.md`: **Cost**, **Solo-dev fit**, **AI fit**, **Design potential**. **5 is always the favourable end** (5 Cost = cheapest to build and run). Give a one-line reason per score. Consistent anchors matter more than precision, so follow the rubric's examples instead of rating on gut feel.

### 7. Write the report

Write `reports/<yyyymmdd>/<hhmmss>.md` following `references/report-template.md` exactly (it includes the scorecard table the user expects). Then reply to the user with a short summary: the period studied, the data source, the top 2–3 ideas with their scores, and the report path.

## Reference files

| File | Read when |
|---|---|
| `references/subreddits.md` | Step 2–3: what each source/category means, how to tune the fetch |
| `references/research-sources.md` | Step 4, and the Reddit fallback search procedure |
| `references/map-platforms.md` | Steps 4–6: platform capabilities, cost models, ToS pitfalls |
| `references/scoring-rubric.md` | Step 6: anchored definitions for the four 1–5 ratings |
| `references/report-template.md` | Step 7: the exact report structure |
