# Scrape decisions log

## Skool actor selection — Task 4

**Choice:** `memo23/skool-posts-with-comments-scraper`
**Apify ID:** `9cxt3wyGIo5FJFdoa`
**URL:** https://apify.com/memo23/skool-posts-with-comments-scraper

### Comparison

| Actor | Success | Users | Comments support | Auth | Classroom | Verdict |
|---|---|---|---|---|---|---|
| **memo23/skool-posts-with-comments-scraper** | 90.8% | 833 | ✅ nested, configurable depth | cookies (array) | ✅ | **WINNER** |
| dadhalfdev/skool-scraper | 92.6% | 8 | ❌ — community directory only | none | ❌ | Wrong scope |
| futurizerush/skool-post-scraper | 34.7% | 45 | ❌ unclear | raw email + password | ❌ | Rejected — credential smell + low success |

### Rationale

- Only actor that supports the THREE things we need: nested comments, classroom tab, cookie-based auth (no password handover).
- Output schema confirmed: posts include `metadata.upvotes`, `metadata.content`, `user.bio`, `user.link_instagram`, plus full nested `comments` array with child threads.
- Cost: $0.0045 per result + $0.005 actor start. For a community of 341 members and ~1000 posts × ~20 comments each, expected cost ~$50–90 total.

### Input shape (locked for run-skool.sh)

```json
{
  "startUrls": [{"url": "https://www.skool.com/pradajones"}],
  "tab": "community",
  "includeComments": true,
  "commentsLimit": 100,
  "includeMedia": false,
  "maxItems": 10000,
  "maxConcurrency": 5,
  "cookies": [
    {"name": "auth_token", "value": "...", "domain": ".skool.com", "path": "/"}
  ],
  "proxy": {"useApifyProxy": true}
}
```

Run twice: once with `tab: "community"` for posts, once with `tab: "classroom"` for course content.

### Known limitations

- `cookies` must be the EditThisCookie array format (not raw `Cookie:` header). We convert via `scrape/lib/cookie_convert.py`.
- `commentsLimit` default 20; we raise to 100 for deeper signal.
- `maxConcurrency` lowered to 5 (vs default 10) for stealth.
- Member-list scraping not supported by this actor — would need a separate run with a different actor if needed (Phase 1.5 if voice/pain mining needs it).

---

## Instagram actor selection — Task 7

**Choice:** `apify/instagram-scraper`
**Apify ID:** `shu8hvrXbJbY3Eb9W`
**URL:** https://apify.com/apify/instagram-scraper

### Comparison

Quick selection: this actor has 258k users, 99.8% success rate, 4.71★, and covers every content type we need (posts, reels, comments, profile metadata) in one actor. Alternates (`apify/instagram-profile-scraper`, `apify/instagram-post-scraper`) are subsets of this one's capabilities. No reason to fragment across actors when one does it all reliably.

### Rationale

- Covers posts AND reels AND comments AND profile metadata.
- 99.8% success rate (the gold standard among Apify scrapers).
- Pay-per-result $0.0023 on BRONZE tier.
- We will run it twice: once for `resultsType: "posts"` (deep capture of post content + comments), once for `resultsType: "reels"` (reels-specific data).

### Input shape (locked for run-instagram.sh — posts run)

```json
{
  "resultsType": "posts",
  "directUrls": ["https://www.instagram.com/<HANDLE>/"],
  "resultsLimit": 500,
  "addParentData": true
}
```

### Reels run (second invocation)

```json
{
  "resultsType": "reels",
  "directUrls": ["https://www.instagram.com/<HANDLE>/"],
  "resultsLimit": 500,
  "addParentData": true
}
```

### Known limitations

- Comments per post capped at 50 by Instagram; we accept that ceiling.
- Stories are ephemeral (24hr) — backfill not possible.
- Public posts only; if any of Prada's content is private, it won't be captured.
