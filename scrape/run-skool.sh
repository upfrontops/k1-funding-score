#!/usr/bin/env bash
# Skool community + classroom scraper.
# Calls memo23/skool-posts-with-comments-scraper via Apify HTTP API.
# Usage: ./scrape/run-skool.sh [dry|full] [community|classroom]
set -euo pipefail

ROOT="/opt/k1-bookcamp/low-ticket"
MODE="${1:-dry}"   # dry | full
TAB="${2:-community}"  # community | classroom

ACTOR_ID="9cxt3wyGIo5FJFdoa"   # memo23/skool-posts-with-comments-scraper
TARGET_URL="https://www.skool.com/pradajones"

TOKEN=$(cat "$ROOT/.secrets/apify-token.txt" | tr -d '\n')
RAW_COOKIES=$(cat "$ROOT/.secrets/skool-cookies.txt")
COOKIE_ARRAY=$(python3 "$ROOT/scrape/lib/cookie_convert.py" "$RAW_COOKIES")

if [ "$MODE" = "dry" ]; then
  MAX_ITEMS=10
  COMMENTS_LIMIT=10
else
  MAX_ITEMS=10000
  COMMENTS_LIMIT=100
fi

echo "[skool] mode=$MODE tab=$TAB max_items=$MAX_ITEMS comments_limit=$COMMENTS_LIMIT"

INPUT=$(jq -n \
  --arg url "$TARGET_URL" \
  --arg tab "$TAB" \
  --argjson cookies "$COOKIE_ARRAY" \
  --argjson maxItems "$MAX_ITEMS" \
  --argjson commentsLimit "$COMMENTS_LIMIT" \
  '{
    startUrls: [{url: $url}],
    tab: $tab,
    includeComments: true,
    commentsLimit: $commentsLimit,
    includeMedia: false,
    maxItems: $maxItems,
    maxConcurrency: 5,
    minConcurrency: 1,
    cookies: $cookies,
    proxy: {useApifyProxy: true}
  }')

RUN=$(curl -sf -X POST "https://api.apify.com/v2/acts/$ACTOR_ID/runs?token=$TOKEN" \
  -H 'Content-Type: application/json' \
  -d "$INPUT")
RUN_ID=$(echo "$RUN" | jq -r '.data.id')
echo "[skool] run started: $RUN_ID"

while true; do
  STATUS=$(curl -sf "https://api.apify.com/v2/actor-runs/$RUN_ID?token=$TOKEN" | jq -r '.data.status')
  echo "[skool] status: $STATUS"
  case "$STATUS" in
    SUCCEEDED) break ;;
    FAILED|TIMED-OUT|TIMING-OUT|ABORTED|ABORTING)
      echo "[skool] run failed; fetch log:"
      curl -sf "https://api.apify.com/v2/actor-runs/$RUN_ID/log?token=$TOKEN" | tail -50
      exit 1
      ;;
  esac
  sleep 15
done

DATASET=$(curl -sf "https://api.apify.com/v2/actor-runs/$RUN_ID?token=$TOKEN" | jq -r '.data.defaultDatasetId')
OUT="$ROOT/data/raw/skool/${TAB}_${RUN_ID}.ndjson"
curl -sf "https://api.apify.com/v2/datasets/$DATASET/items?format=jsonl&token=$TOKEN" > "$OUT"
echo "[skool] wrote $(wc -l < "$OUT") records → $OUT"
