# Report template

Save to `reports/<yyyymmdd>/<hhmmss>.md`. Write it in the user's language, and translate the headings below when the report is not in English. Keep this section order, because readers compare reports across runs.

```markdown
# Map Service Idea Report: <period label>

- **Generated:** <YYYY-MM-DD HH:MM:SS local>
- **Period studied:** <start> – <end> (<"rolling past 12 months" | "calendar year YYYY" | custom>)
- **Target year label:** <YYYY>
- **Data sources:** Reddit (<oauth | public JSON | web search fallback>), <N> posts from <M> subreddits; web search for platform trends
- **Raw data:** `reports/<yyyymmdd>/<hhmmss>_reddit.json`
- **Focus:** <theme or "none">

## 1. Summary
3–5 bullets: the strongest user pain themes, the key platform trend, and the 2–3 best ideas in one line each.

## 2. Research findings

### 2.1 User pain points and unmet needs (Reddit)
For each theme (3–6 themes):
- **<Theme>**: what people say, how widespread it is (number of posts/subreddits), and representative evidence:
  - "<short quote or paraphrase>" (r/<sub>, ▲<score>, 💬<comments>, <date>) <url>

### 2.2 Builder-side signals
API pricing and quota pain, SDK issues, platform switching (cite posts).

### 2.3 Platform and technology trends
A table: | Trend | What changed / when | Implication for new services | Source |

### 2.4 Platform mention counts
A short table from `platform_mentions`, with one line of interpretation.

## 3. Service ideas
For each idea (5–8):

### Idea <n>: <Name> — <one-line pitch>
- **Target user:**
- **Problem (evidence):** which theme from section 2, with 1–2 cited posts
- **Solution & core features:** 3–5 bullets
- **Recommended stack:** map platform + key APIs + why (include a cheaper alternative if one exists)
- **Monetisation:**
- **Competition / wedge:** who does this already and why this can still win
- **Risks:** ToS, cost growth, data quality, cold start
- **MVP scope:** what to build first (1–2 lines)

## 4. Scorecard (1–5, where 5 is favourable; Cost 5 = cheapest)

| # | Idea | Cost | Solo-dev fit | AI fit | Design | Total /20 |
|---|---|---|---|---|---|---|
| 1 | <name> | 4 ★★★★☆ | 5 ★★★★★ | 3 ★★★☆☆ | 4 ★★★★☆ | 16 |

### Score rationale
| # | Cost | Solo-dev fit | AI fit | Design |
|---|---|---|---|---|
| 1 | <one line> | <one line> | <one line> | <one line> |

## 5. Recommendation
Pick 1–2 ideas to try first and say why (tie back to the scores and the evidence), plus the first concrete next step.

## 6. Method notes and limitations
Period, filters (min score), categorisation caveats (keyword-based, manually reviewed), fallback use, and unverified figures.
```

## Quality checklist (check before saving)
- Every pain theme cites at least one real post URL from the raw data or a search result you actually saw.
- Every idea links back to a theme in section 2.
- Every idea has all four scores, a total and a rationale line.
- Any pricing number has a source, or is clearly marked as an estimate.
- The period and the data source are stated at the top.
