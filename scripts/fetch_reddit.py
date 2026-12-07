#!/usr/bin/env python3
"""
fetch_reddit.py - Collect highly-rated Reddit discussions about map services
(Google Maps, Mapbox, OpenStreetMap, GIS, location apps) for service ideation.

Used by the `map-service-ideas` skill in this project
(.claude/skills/map-service-ideas). It gathers two kinds of voices:

  * builder voices  - developers/GIS people talking about map APIs, pricing, SDKs
  * user voices     - end users complaining about / wishing for map & location features

and classifies each post as pain_point / unmet_need / showcase / positive / general.

Time window
-----------
  (default)          rolling past 12 months ending now; labelled with the current year
  --year YYYY        that calendar year (clipped to today if it is the current year)
  --since / --until  explicit dates (YYYY-MM-DD), override the above

Authentication
--------------
Reddit often blocks anonymous JSON requests (HTTP 403). If REDDIT_CLIENT_ID and
REDDIT_CLIENT_SECRET are set (a free "script" app from https://www.reddit.com/prefs/apps),
the script uses the official OAuth API (oauth.reddit.com) with an app-only token.
Otherwise it tries the public JSON endpoints. If nothing could be fetched it exits
with code 2 so the caller can fall back to web search.

Usage
-----
    python3 scripts/fetch_reddit.py
    python3 scripts/fetch_reddit.py --year 2025
    python3 scripts/fetch_reddit.py --groups builder --limit 50
    python3 scripts/fetch_reddit.py --subreddits gis,openstreetmap --comments 5
    python3 scripts/fetch_reddit.py --output reports/20261207/120000_reddit.json

Default output: reports/YYYYMMDD/HHMMSS_reddit.json under the project root.
"""

from __future__ import annotations

import argparse
import base64
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

# ---------------------------------------------------------------------------
# Sources
# ---------------------------------------------------------------------------
# (subreddit, group, search_query)
#   search_query None -> the whole subreddit is on-topic, use the "top" listing
#   search_query str  -> general subreddit, only map/location-related posts via search
MAP_QUERY = '"google maps" OR mapbox OR "map app" OR "maps app" OR openstreetmap OR "location app"'

SOURCES: list[tuple[str, str, str | None]] = [
    # Builders: map platforms, GIS, geospatial dev
    ("gis", "builder", None),
    ("openstreetmap", "builder", None),
    ("mapbox", "builder", None),
    ("geospatial", "builder", None),
    ("QGIS", "builder", None),
    ("webdev", "builder", MAP_QUERY),
    ("reactnative", "builder", MAP_QUERY),
    ("SideProject", "builder", 'map OR maps OR location OR geo'),
    ("indiehackers", "builder", 'map OR maps OR location OR geo'),
    ("SaaS", "builder", '"google maps" OR mapbox OR "map" location'),
    # Users: people who use maps and location features in daily life
    ("GoogleMaps", "user", None),
    ("travel", "user", '"google maps" OR "map app" OR "offline map"'),
    ("solotravel", "user", '"google maps" OR "map app" OR "offline map"'),
    ("roadtrip", "user", '"google maps" OR "route" OR "app"'),
    ("digitalnomad", "user", '"google maps" OR "map" OR "app"'),
    ("hiking", "user", 'map OR app OR gps OR trail'),
    ("bicycling", "user", 'map OR route OR app OR strava'),
    ("running", "user", 'route OR map OR app'),
    ("urbanplanning", "user", 'map OR data OR "google maps"'),
    ("transit", "user", '"google maps" OR app OR "real-time"'),
    ("RealEstate", "user", 'map OR neighborhood OR "google maps"'),
    ("smallbusiness", "user", '"google maps" OR "google business" OR "local seo"'),
    # Inspiration: highly-rated map visuals (design reference)
    ("MapPorn", "inspiration", None),
    ("dataisbeautiful", "inspiration", 'map'),
]

# ---------------------------------------------------------------------------
# Classification (multi-word phrases to limit substring false positives)
# ---------------------------------------------------------------------------
PAIN_KEYWORDS = [
    "frustrat", "annoying", "so annoying", "drives me crazy", "fed up",
    "worst", "broken", "doesn't work", "does not work", "stopped working",
    "wrong directions", "inaccurate", "outdated", "out of date", "wrong location",
    "too expensive", "price increase", "pricing change", "billing", "surprise bill",
    "rate limit", "quota", "vendor lock-in", "terms of service",
    "removed feature", "they removed", "got rid of", "downgrade", "enshittification",
    "ads in", "sponsored pins", "privacy", "tracking",
    "struggling with", "poor documentation", "hard to", "pain in the",
    "battery drain", "no signal", "offline",
]

NEED_KEYWORDS = [
    "is there an app", "is there a way", "is there any app", "looking for an app",
    "looking for a tool", "any app that", "any tool that", "app that can",
    "i wish", "wish there was", "wish google", "feature request", "why can't",
    "why doesn't", "why does google", "no way to", "can't find a", "alternative to",
    "alternatives to", "replacement for", "would pay", "need a tool", "need an app",
    "recommendations for", "best app for", "best way to",
]

SHOWCASE_KEYWORDS = [
    "i built", "i made", "i created", "we built", "just launched", "launched my",
    "show off", "showoff", "side project", "my project", "my app", "open source",
    "made a map", "made this map", "built a map", "feedback on my",
]

POSITIVE_KEYWORDS = [
    "love this", "love using", "game changer", "highly recommend", "works great",
    "works well", "best map", "underrated", "hidden gem", "so useful", "life saver",
    "lifesaver", "switched to", "migrated to", "solid choice",
]

PLATFORM_TERMS = {
    "google_maps": ["google maps", "gmaps", "maps platform", "places api"],
    "mapbox": ["mapbox"],
    "maplibre": ["maplibre"],
    "leaflet": ["leaflet"],
    "openstreetmap": ["openstreetmap", " osm "],
    "apple_maps": ["apple maps", "mapkit"],
    "here": ["here maps", "here api", "here wego"],
    "waze": ["waze"],
    "arcgis": ["arcgis", "esri"],
    "qgis": ["qgis"],
    "cesium_3d": ["cesium", "3d tiles", "photorealistic"],
    "deck_gl_kepler": ["deck.gl", "kepler.gl"],
    "protomaps_pmtiles": ["protomaps", "pmtiles"],
    "overture": ["overture"],
    "organic_maps_osmand": ["organic maps", "osmand"],
    "strava_komoot_alltrails": ["strava", "komoot", "alltrails", "gaia gps"],
    "ai_llm": [" ai ", "llm", "chatgpt", "gpt", "claude", "gemini", "agent"],
}


# ---------------------------------------------------------------------------
# HTTP
# ---------------------------------------------------------------------------
class RedditClient:
    def __init__(self, user_agent: str):
        self.user_agent = user_agent
        self.token: str | None = None
        self.base = "https://www.reddit.com"
        self.json_suffix = ".json"
        self.errors: list[str] = []

        cid = os.environ.get("REDDIT_CLIENT_ID")
        secret = os.environ.get("REDDIT_CLIENT_SECRET")
        if cid and secret:
            try:
                self.token = self._get_app_token(cid, secret)
                self.base = "https://oauth.reddit.com"
                self.json_suffix = ""
                print("Auth: using Reddit OAuth (app-only token).")
            except Exception as e:  # noqa: BLE001
                self.errors.append(f"OAuth token request failed: {e}")
                print(f"Warning: OAuth failed ({e}); falling back to public JSON.")
        else:
            print("Auth: REDDIT_CLIENT_ID/SECRET not set; using public JSON endpoints.")

    def _get_app_token(self, cid: str, secret: str) -> str:
        data = urllib.parse.urlencode({"grant_type": "client_credentials"}).encode()
        req = urllib.request.Request("https://www.reddit.com/api/v1/access_token", data=data)
        basic = base64.b64encode(f"{cid}:{secret}".encode()).decode()
        req.add_header("Authorization", f"Basic {basic}")
        req.add_header("User-Agent", self.user_agent)
        with urllib.request.urlopen(req, timeout=15) as r:
            return json.loads(r.read().decode())["access_token"]

    def get(self, path: str, params: dict) -> dict | list | None:
        url = f"{self.base}{path}{self.json_suffix}?{urllib.parse.urlencode(params)}"
        req = urllib.request.Request(url, headers={"User-Agent": self.user_agent})
        if self.token:
            req.add_header("Authorization", f"Bearer {self.token}")
        for attempt in range(2):
            try:
                with urllib.request.urlopen(req, timeout=15) as r:
                    return json.loads(r.read().decode("utf-8"))
            except urllib.error.HTTPError as e:
                if e.code == 429 and attempt == 0:
                    time.sleep(5)
                    continue
                self.errors.append(f"{path}: HTTP {e.code}")
                return None
            except Exception as e:  # noqa: BLE001
                self.errors.append(f"{path}: {e}")
                return None
        return None


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def resolve_window(year: int | None, since: str | None, until: str | None):
    now = datetime.now(timezone.utc)
    if since or until:
        start = datetime.strptime(since, "%Y-%m-%d").replace(tzinfo=timezone.utc) if since \
            else now - timedelta(days=365)
        end = datetime.strptime(until, "%Y-%m-%d").replace(tzinfo=timezone.utc) + timedelta(days=1) \
            if until else now
        label = f"{start.date()}..{min(end, now).date()}"
        return start, min(end, now), label, (year or now.year)
    if year is not None:
        start = datetime(year, 1, 1, tzinfo=timezone.utc)
        end = min(datetime(year + 1, 1, 1, tzinfo=timezone.utc), now)
        return start, end, f"calendar year {year}", year
    return now - timedelta(days=365), now, "rolling past 12 months", now.year


def reddit_time_filter(start: datetime) -> str:
    """'year' covers the past 12 months; anything older needs 'all' + client filtering."""
    age = datetime.now(timezone.utc) - start
    return "year" if age <= timedelta(days=366) else "all"


def classify(text: str) -> str:
    t = f" {text.lower()} "
    if any(k in t for k in NEED_KEYWORDS):
        return "unmet_need"
    if any(k in t for k in PAIN_KEYWORDS):
        return "pain_point"
    if any(k in t for k in SHOWCASE_KEYWORDS):
        return "showcase"
    if any(k in t for k in POSITIVE_KEYWORDS):
        return "positive"
    return "general"


def platforms_in(text: str) -> list[str]:
    t = f" {text.lower()} "
    return [name for name, terms in PLATFORM_TERMS.items() if any(term in t for term in terms)]


def engagement(post: dict) -> float:
    # Upvotes + discussion weight, nudged by how one-sided the voting was.
    ratio = post.get("upvote_ratio") or 0.5
    return round((post.get("score", 0) + post.get("num_comments", 0) * 3) * (0.5 + ratio / 2), 1)


def fetch_listing(client: RedditClient, sub: str, query: str | None, limit: int,
                  tfilter: str) -> list[dict]:
    posts: list[dict] = []
    after = None
    while len(posts) < limit:
        page = min(100, limit - len(posts))
        if query:
            params = {"q": query, "restrict_sr": "1", "sort": "top", "t": tfilter,
                      "limit": page, "raw_json": 1}
            path = f"/r/{sub}/search"
        else:
            params = {"t": tfilter, "limit": page, "raw_json": 1}
            path = f"/r/{sub}/top"
        if after:
            params["after"] = after
        data = client.get(path, params)
        if not isinstance(data, dict):
            break
        children = data.get("data", {}).get("children", [])
        posts.extend(c["data"] for c in children if c.get("kind") == "t3")
        after = data.get("data", {}).get("after")
        if not after or not children:
            break
        time.sleep(1)
    return posts


def fetch_top_comments(client: RedditClient, post_id: str, n: int = 5) -> list[dict]:
    data = client.get(f"/comments/{post_id}", {"sort": "top", "limit": n, "depth": 1,
                                               "raw_json": 1})
    if not isinstance(data, list) or len(data) < 2:
        return []
    out = []
    for c in data[1].get("data", {}).get("children", []):
        if c.get("kind") != "t1":
            continue
        d = c["data"]
        out.append({"score": d.get("score", 0), "body": (d.get("body") or "")[:500]})
    out.sort(key=lambda x: x["score"], reverse=True)
    return out[:n]


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main() -> int:
    p = argparse.ArgumentParser(description="Fetch map-service discussions from Reddit")
    p.add_argument("--year", type=int, default=None,
                   help="Calendar year to study. Omit for the rolling past 12 months "
                        "(labelled with the current year).")
    p.add_argument("--since", type=str, default=None, help="Start date YYYY-MM-DD")
    p.add_argument("--until", type=str, default=None, help="End date YYYY-MM-DD (inclusive)")
    p.add_argument("--limit", type=int, default=50, help="Max posts per subreddit (default 50)")
    p.add_argument("--min-score", type=int, default=10,
                   help="Drop posts below this upvote score (default 10)")
    p.add_argument("--comments", type=int, default=15,
                   help="Fetch top comments for the N most engaging pain/need posts (default 15)")
    p.add_argument("--groups", type=str, default="builder,user,inspiration",
                   help="Comma-separated groups: builder,user,inspiration")
    p.add_argument("--subreddits", type=str, default=None,
                   help="Comma-separated subreddits to use instead of the built-in list "
                        "(fetched via top listing)")
    p.add_argument("--output", type=str, default=None,
                   help="Output JSON path (default: reports/YYYYMMDD/HHMMSS_reddit.json)")
    args = p.parse_args()

    start, end, window_label, target_year = resolve_window(args.year, args.since, args.until)
    tfilter = reddit_time_filter(start)

    if args.subreddits:
        sources = [(s.strip(), "custom", None) for s in args.subreddits.split(",") if s.strip()]
    else:
        groups = {g.strip() for g in args.groups.split(",")}
        sources = [s for s in SOURCES if s[1] in groups]

    local_now = datetime.now()
    out_path = Path(args.output) if args.output else (
        PROJECT_ROOT / "reports" / local_now.strftime("%Y%m%d")
        / f"{local_now.strftime('%H%M%S')}_reddit.json")
    out_path.parent.mkdir(parents=True, exist_ok=True)

    ua = os.environ.get("REDDIT_USER_AGENT", "script:map-service-ideas-research:v1.1")
    client = RedditClient(ua)

    print(f"Window: {window_label} ({start.date()} .. {end.date()}), reddit t={tfilter}")
    print(f"Fetching from {len(sources)} subreddits...")

    entries: list[dict] = []
    seen: set[str] = set()
    per_sub: dict[str, int] = {}
    for sub, group, query in sources:
        raw = fetch_listing(client, sub, query, args.limit, tfilter)
        kept = 0
        for post in raw:
            pid = post.get("id")
            if not pid or pid in seen:
                continue
            created = datetime.fromtimestamp(post.get("created_utc", 0), tz=timezone.utc)
            if not (start <= created <= end) or post.get("score", 0) < args.min_score:
                continue
            seen.add(pid)
            text = f"{post.get('title', '')} {post.get('link_flair_text') or ''} " \
                   f"{(post.get('selftext') or '')[:1500]}"
            entries.append({
                "id": pid,
                "subreddit": sub,
                "group": group,
                "title": post.get("title", ""),
                "selftext": (post.get("selftext") or "")[:800],
                "flair": post.get("link_flair_text") or "",
                "score": post.get("score", 0),
                "upvote_ratio": post.get("upvote_ratio"),
                "num_comments": post.get("num_comments", 0),
                "created": created.date().isoformat(),
                "url": f"https://www.reddit.com{post.get('permalink', '')}",
                "engagement": engagement(post),
                "category": classify(text),
                "platforms": platforms_in(text),
            })
            kept += 1
        per_sub[sub] = kept
        print(f"  r/{sub:<16} fetched {len(raw):>3}, kept {kept:>3}")
        time.sleep(1)

    entries.sort(key=lambda e: e["engagement"], reverse=True)

    # Top comments for the strongest pain / need signals (the actual "user voice").
    voice_targets = [e for e in entries if e["category"] in ("pain_point", "unmet_need")]
    for e in voice_targets[: args.comments]:
        e["top_comments"] = fetch_top_comments(client, e["id"])
        time.sleep(1)

    def top(cat: str, n: int = 30) -> list[dict]:
        return [e for e in entries if e["category"] == cat][:n]

    platform_counts: dict[str, int] = {}
    for e in entries:
        for name in e["platforms"]:
            platform_counts[name] = platform_counts.get(name, 0) + 1

    output = {
        "target_year": target_year,
        "window": {"label": window_label, "start": start.date().isoformat(),
                   "end": end.date().isoformat(), "reddit_time_filter": tfilter},
        "fetched_at": datetime.now(timezone.utc).isoformat(),
        "auth": "oauth" if client.token else "public_json",
        "total_posts": len(entries),
        "counts_by_category": {c: sum(1 for e in entries if e["category"] == c)
                               for c in ("pain_point", "unmet_need", "showcase",
                                         "positive", "general")},
        "posts_per_subreddit": per_sub,
        "platform_mentions": dict(sorted(platform_counts.items(), key=lambda x: -x[1])),
        "top_pain_points": top("pain_point"),
        "top_unmet_needs": top("unmet_need"),
        "top_showcases": top("showcase", 20),
        "top_positive": top("positive", 20),
        "top_overall": entries[:60],
        "errors": client.errors[:50],
    }

    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)

    c = output["counts_by_category"]
    print(f"\nKept {len(entries)} posts: {c['pain_point']} pain, {c['unmet_need']} needs, "
          f"{c['showcase']} showcases, {c['positive']} positive.")
    print(f"Saved: {out_path}")

    if not entries:
        print("\nNo posts fetched. Reddit likely blocked anonymous access (HTTP 403/429).\n"
              "Set REDDIT_CLIENT_ID / REDDIT_CLIENT_SECRET (free 'script' app at "
              "https://www.reddit.com/prefs/apps) or fall back to web search.",
              file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
