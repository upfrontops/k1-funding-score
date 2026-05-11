# Skool internal API — recon notes

_Generated from `https://www.skool.com/pradajones` HTML + 16 Next.js chunks._

This document answers the original "will scraping the Next.js chunks work?" question.
**Yes** — it gives us the full endpoint surface. We use this as the fallback / sanity check
for the memo23 Apify actor, and as a reference if we need a custom scraper later.

## Build identity

| | |
|---|---|
| Next.js buildId | `1778191003120` (changes per deploy) |
| Build manifest | `https://www.skool.com/_next/static/1778191003120/_buildManifest.js` |
| User's chunk in original question | `/_next/static/chunks/37a763b4-6a6ff70e7db4e52d.js` — confirmed present on current build |

The hash in the question's URL is the *current* deploy's vendor chunk. It will change
on every Skool deploy, so scrape it freshly from the page each time (don't hardcode).

## Service topology

| Service | URL | Purpose |
|---|---|---|
| **REST API** | `https://api2.skool.com` | All authenticated CRUD: groups, posts, comments, members, classroom, calendar, etc. |
| **PubSub WS** | `wss://groups-ps.skool.com/ws` | Real-time updates (new posts, presence) |
| Media (static) | `https://assets.skool.com` | Avatars, attachments |
| Video (Mux) | `https://stream.video.skool.com` / `https://image.video.skool.com` | Mux-hosted videos |
| Feature flags | `https://cdn.growthbook.io` + `https://rt.growthbook.io` | GrowthBook (server-driven A/B) |
| Payments | `https://js.stripe.com` + `https://connect-js.stripe.com` | Stripe (member subscriptions + Stripe Connect for community payouts) |
| Bot wall | `017ae153ccc5.edge.sdk.awswaf.com` | AWS WAF (likely the source of CF 403s without UA) |

## Auth pattern

- Auth cookie key: `auth_token` (httpOnly, set on `.skool.com` domain). Not readable via `document.cookie` in browser — must be captured via Network tab or Application tab.
- All `api2.skool.com/*` requests send the cookie automatically (credentials: include).
- No CSRF token observed in chunk skimming — cookie is the entire auth.

## Endpoint surface (extracted from chunks)

These are the resource paths that appeared as quoted route fragments in the JS bundles.
Real requests are `${API_URL}${path}`, e.g. `GET https://api2.skool.com/groups/pradajones`.

| Path | Count refs | Likely use |
|---|---:|---|
| `/groups/{name}` | 137 | Community metadata, including the K1 Investors group object |
| `/groups/{name}/webhooks/{id}` | — | Webhook CRUD (admin only) |
| `/posts/{id}` | 21 | Single post fetch + CRUD |
| `/comments/` | 2 | Comments under a post |
| `/comments/links/` | 1 | Link unfurling on comments |
| `/users/{id}` | 14 | User profile |
| `/members/` & `/members` | 12+7 | Group member list |
| `/courses/{id}` | 14 | Classroom courses |
| `/classroom/` | 6 | Classroom tab data |
| `/calendar-events/` | 6 | Events |
| `/leaderboards` | 7 | Leaderboard |
| `/memberships/` & `/membership-products/` | 2+2 | Tiered membership (we need this — Prada has a $49/mo upgrade tier) |
| `/membership-payment-methods` | 1 | Stripe payment method enumeration |
| `/labels/` | 3 | Post labels / categories |
| `/polls/` | 6 | Polls on posts |
| `/videos/` | 6 | Video player meta |
| `/channels/` | 4 | Chat channels |
| `/chats/` & `/messages` | 5+3 | DMs |
| `/notifs` | 5 | Notifications |

## Implications for our scraping strategy

1. **memo23 Apify actor** (chosen — `scrape/notes.md`) calls the relevant subset of these endpoints under the hood. We don't need to call them directly for Phase 1.

2. **Fallback / Phase 1.5** — if memo23 misses something we need (e.g., the full member list, calendar events, membership tier details), we can hit `api2.skool.com` directly with our cookies. Shape of a minimal direct call:

   ```bash
   curl -sf "https://api2.skool.com/groups/pradajones" \
     -H "Cookie: $(cat .secrets/skool-cookies.txt)" \
     -H "User-Agent: Mozilla/5.0 ..." \
     --compressed | jq .
   ```

3. **Original question answered:** Yes, the chunk URL the user posted (`37a763b4-6a6ff70e7db4e52d.js`) IS the page's vendor chunk *right now*, but the hash is build-versioned. If we ever need to re-recon, scrape it dynamically from the page HTML, don't hardcode.

## Hostnames blocked or rate-limited without proper headers

- Raw `curl https://www.skool.com/pradajones` → CloudFront 403.
- `curl -H "User-Agent: Mozilla/5.0 ... Chrome/120..." --compressed` → 200 OK.
- Required headers for bot-wall bypass: realistic `User-Agent`, `Accept: text/html`, gzip support.

## Files left in `scrape/recon/` (gitignored)

- `page.html` — current SSR HTML of the community page (anonymous fetch; no auth required for the shell)
- `chunks/*.js` — 16 Next.js chunks, 5.8 MB total
- `chunk-urls.txt` — list of all chunk URLs on current build
- `api-endpoints-skool-com.txt`, `api-endpoints-relative.txt` — grep results (empty for api.skool.com because endpoints are constructed at runtime from `API_URL` env var)
- `all-urls.txt` — distinct hostnames referenced anywhere in the JS
- `tanstack-query-hints.txt` — TanStack Query operation names (empty — Skool uses Redux Toolkit, not TanStack Query)
- `graphql-hints.txt` — GraphQL references (none — Skool is REST)
