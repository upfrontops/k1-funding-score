# K1 Low-Ticket — Phase 1 COMPLETE

Discover what $27 one-time offer Prada Jones (K1) should build, by mining his existing content corpus.

## Phase 1 results

**Total Apify spend: $8.08 / $50 budget (16% used).** Backed by 84% margin for Phase 2 actor work if needed.

**11,443 normalized records on disk**, byte-for-byte raw preservation in `data/raw/`:

| Source | Type breakdown | Raw size | Records |
|---|---|---:|---:|
| Skool community | 1,300 posts + 5,818 comments | 13 MB | 7,118 |
| Skool classroom | 189 modules | 360 KB | 189 |
| Instagram | 144 images + 325 reels + 31 carousels + 3,636 latest comments | 34 MB | 4,136 |
| **TOTAL** | | **47 MB** | **11,443** |

Date range: Skool **2024-04-21 → 2026-05-11** (community + classroom), Instagram **2025-03-30 → 2026-05-11**.

## What we learned

See `docs/phase-2-stub.md` for the full synthesis-seed document. High-level:

- **Framework locked**: The CEO Method™ = Credit → Business Funding → Real Estate. Reinforced by audience (top IG reel literally recites it).
- **Existing offer ladder mapped** — clear gap between $49/mo Skool community and high-ticket mentorship.
- **Proven 5-day-event hook**: "Find, fund & fetch $75,000+ off your first real estate deal" — Prada's own copy.
- **Structural gap**: Classroom is explainer content, no executable templates/diagnostics. A $27 templated workbook fills it.
- **Existing brand assets**: "Investor Academy", "How to Legally Rob the Bank", "Night Skool", "Investors Challenge".
- **Top-engaged content patterns**: introductions, success celebrations, credit-repair check-ins, Voxer signups, event announcements.

Three candidate offer concepts in `docs/phase-2-stub.md`, ranked by current data. Recommendation: **Concept A — The $75K Find-Fund-Fetch Playbook**.

## Layout

```
.secrets/                    chmod 700, never committed
  skool-cookies.txt          raw Cookie header value
  instagram-handle.txt       "pradajones"
  apify-token.txt            Apify personal API token

scrape/
  notes.md                   actor selection rationale
  run-ids.json               in-flight + completed Apify run tracking
  recon/skool-api-notes.md   Skool internal API surface (api2.skool.com, full endpoint map)
  run-skool.sh               memo23 orchestrator
  run-instagram.sh           apify/instagram-scraper orchestrator
  lib/cookie_convert.py      raw Cookie header → JSON array
  normalize.py               raw NDJSON → canonical schema (handles classroom modules, comments, replies)
  corpus-stats.py            top posts, word freq, bigrams, voice samples

data/
  raw/                       gitignored — full byte-for-byte Apify dumps
    skool/community_*.ndjson
    skool/classroom_*.ndjson
    instagram/posts_*.ndjson
  processed/                 normalized + summary
    skool/normalized.ndjson
    instagram/normalized.ndjson
    corpus-summary.md        ← READ THIS FIRST in Phase 2

docs/
  phase-2-stub.md            seed for next plan (offer ideation onwards)
```

## How to re-run scrapes

```bash
# Skool community (single-pass, dedup via storeName)
./scrape/run-skool.sh full community

# Skool classroom
./scrape/run-skool.sh full classroom

# Instagram posts
./scrape/run-instagram.sh posts

# Normalize all raw → processed
python3 scrape/normalize.py

# Regenerate corpus summary
python3 scrape/corpus-stats.py
```

## Apify run IDs (Phase 1)

See `scrape/run-ids.json` for the full record.

| Run | Actor | Dataset ID | Items | Cost |
|---|---|---|---:|---:|
| `3i5BDH4OKm5Pq3csF` | memo23/skool-posts-with-comments-scraper (community) | `9es25n8c2jmDz7eCh` | 1,300 | $5.86 |
| `ANnNLpfCR74jQgOBc` | memo23/skool-posts-with-comments-scraper (classroom) | `IDDIYvZHH0OnJCnt8` | 189 | $0.87 |
| `i2PKl68ReXpLs8Qbh` | apify/instagram-scraper | `saoe25cLuM28t1Vcl` | 500 | $1.35 |

## Phase 2 entry point

`docs/phase-2-stub.md` is the seed for the next plan. Phase 2 begins with reading `data/processed/corpus-summary.md` and `data/processed/*/normalized.ndjson`, producing a synthesis doc, picking the winning offer concept, and building the asset + landing page + Stripe + email pipeline at `prada-jones.upfrontops.cloud`.
