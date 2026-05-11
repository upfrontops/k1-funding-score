#!/usr/bin/env bash
# Instagram scraper.
# Calls apify/instagram-scraper via Apify HTTP API.
# Usage: ./scrape/run-instagram.sh [posts|reels]
set -euo pipefail

ROOT="/opt/k1-bookcamp/low-ticket"
KIND="${1:-posts}"   # posts | reels

ACTOR_ID="shu8hvrXbJbY3Eb9W"   # apify/instagram-scraper
TOKEN=$(cat "$ROOT/.secrets/apify-token.txt" | tr -d '\n')
HANDLE=$(cat "$ROOT/.secrets/instagram-handle.txt" | tr -d '@\n ')

if [ -z "$HANDLE" ]; then
  echo "[ig] ERROR: .secrets/instagram-handle.txt is empty"
  exit 1
fi

URL="https://www.instagram.com/${HANDLE}/"
echo "[ig] kind=$KIND handle=$HANDLE url=$URL"

INPUT=$(jq -n \
  --arg url "$URL" \
  --arg kind "$KIND" \
  '{
    resultsType: $kind,
    directUrls: [$url],
    resultsLimit: 500,
    addParentData: true
  }')

RUN=$(curl -sf -X POST "https://api.apify.com/v2/acts/$ACTOR_ID/runs?token=$TOKEN" \
  -H 'Content-Type: application/json' \
  -d "$INPUT")
RUN_ID=$(echo "$RUN" | jq -r '.data.id')
echo "[ig] run started: $RUN_ID"

while true; do
  STATUS=$(curl -sf "https://api.apify.com/v2/actor-runs/$RUN_ID?token=$TOKEN" | jq -r '.data.status')
  echo "[ig] status: $STATUS"
  case "$STATUS" in
    SUCCEEDED) break ;;
    FAILED|TIMED-OUT|TIMING-OUT|ABORTED|ABORTING)
      echo "[ig] run failed; fetch log:"
      curl -sf "https://api.apify.com/v2/actor-runs/$RUN_ID/log?token=$TOKEN" | tail -50
      exit 1
      ;;
  esac
  sleep 20
done

DATASET=$(curl -sf "https://api.apify.com/v2/actor-runs/$RUN_ID?token=$TOKEN" | jq -r '.data.defaultDatasetId')
OUT="$ROOT/data/raw/instagram/${KIND}_${RUN_ID}.ndjson"
curl -sf "https://api.apify.com/v2/datasets/$DATASET/items?format=jsonl&token=$TOKEN" > "$OUT"
echo "[ig] wrote $(wc -l < "$OUT") records → $OUT"
