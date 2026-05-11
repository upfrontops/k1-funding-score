# K1 Low-Ticket — Phase 1: Content Scraping

Discover what $27 one-time offer Prada Jones (K1) should build, by mining his existing content corpus (Instagram + Skool community + others as surfaced).

**This phase produces:** structured datasets in `data/processed/` and a Phase 2 stub document.
**This phase does NOT produce:** the offer concept, the landing page, the asset itself.

## Plan

Authoritative plan: `/root/.claude/plans/will-this-work-https-www-skool-com-next-compiled-hare.md`

## Layout

```
.secrets/            never committed: cookies, handles, tokens
scrape/
  recon/             reverse-engineering notes on Skool's API
  run-skool.sh       orchestrates Apify Skool actor run
  run-instagram.sh   orchestrates Apify Instagram actor run
  normalize.py       raw NDJSON → canonical schema
  corpus-stats.py    summary stats + top samples
data/
  raw/               gitignored; raw Apify dataset dumps
  processed/         committed; normalized + summaries
docs/
  phase-2-stub.md    seed for next plan
```

## How to re-run scrapes

(Filled in by Tasks 5, 6, 8 as scripts are written.)

```bash
# Skool dry run (first 10 posts)
./scrape/run-skool.sh dry

# Skool full
./scrape/run-skool.sh full

# Instagram
./scrape/run-instagram.sh

# Normalize everything raw → processed
python3 scrape/normalize.py

# Regenerate corpus summary
python3 scrape/corpus-stats.py
```

## Status

Phase 1 in progress.
