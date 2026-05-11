# Phase 2 — From Corpus to Offer

> Begins when `data/processed/corpus-summary.md` exists and passes spot-check.
> This document seeds the Phase 2 plan; the actual Phase 2 plan should be written in `/root/.claude/plans/` referencing this stub.

## Inputs available from Phase 1

- `data/processed/skool/normalized.ndjson` — community posts + comments, classroom modules (single canonical schema)
- `data/processed/instagram/normalized.ndjson` — posts + latestComments per post
- `data/processed/corpus-summary.md` — top posts by engagement, unigrams, bigrams, voice samples
- `scrape/recon/skool-api-notes.md` — Skool API surface, for fallback/expansion scrapes if synthesis surfaces a gap

## Constraints carried forward (locked from earlier conversation)

| | |
|---|---|
| Price | **$27 USD, one-time** (perceived value must feel multiples higher) |
| Forbidden phrase in any public-facing copy | "low ticket offer" |
| Hosting | Astro + Cloudflare Pages at `prada-jones.upfrontops.cloud` |
| Payments | Stripe Checkout (single Product/Price) |
| Asset delivery | Stripe webhook → Resend → email (link or attachment) |
| Voice | Match Prada's fingerprint from corpus |
| Meta ads | Ready from day 1 — surface ad-creative-worthy IG post OR produce one |
| Brand | K1 Red `#C41E1E` on `#0A0A0A`, Inter font |
| Reusable scaffold | `/opt/k1-bookcamp/builder-bootcamp/` — Astro 5.x + Tailwind 4.x with Stripe + Resend patterns already wired |

## Findings already surfaced in Phase 1 (use these as seed material for synthesis)

### Existing offer ladder
| Tier | Offer | Where |
|---|---|---|
| Free TOFU | Instagram (mostly reels; ~4,500 avg likes/post; 500-post sample) | @pradajones |
| Free onboarding | "Skool Walkthrough", "Start Here", "Next Steps" classroom modules | Skool |
| $49/mo MOFU | K1 Investors Group community subscription | skool.com/pradajones — 341 members |
| **GAP** | nothing between $49/mo and high-ticket — this is the $27 zone | — |
| High-ticket BOFU | Mentorship (DWY/DFY) — 12-month engagement, Voxer + Phone + Email + Philadelphia VIP day + private vetted community | mentorship.k1investors.com |
| Adjacent | "Investor Academy" / "How to Legally Rob the Bank" course (formerly Kajabi, now Skool) | — |
| Adjacent | Done-For-You Credit Repair service | — |
| Recurring | "Investors Challenge" 5-day event (August) — "Find, fund & fetch $75K off your first real estate deal" | — |
| Recurring | "Night Skool" — live Zoom sessions for mentees | Rocketlane platform |

### The framework (locked)
**The CEO Method™** = a 3-step ladder. Audience reinforces it back: top-2 IG reel by likes explicitly recites it ("Learn: 1. leverage your Credit. 2. Get Business [Funding]..."). His own event copy reframes the same 3 steps as **Find → Fund → Fetch**.

### Audience pain anchor
Top IG reel (341K likes, 15.9K comments) opens with a 9-to-5 / low-wage trap framing — that's the emotional anchor. The rational follow-up is "use credit to leverage out of the trap". Full verbatim caption text is in `data/processed/instagram/normalized.ndjson` filtered to top-engagement posts.

### Structural gap to fill
Classroom modules are **explainer content** — concepts, walkthroughs, frameworks. There are almost no executable templates / fillable assets a member can fill in and walk away with a personalized output. The $27 offer should be a templated DO-IT-YOURSELF artifact — that's the differentiation vs. what's already in the $49/mo Skool.

### Three candidate offer concepts (Phase 2 should pressure-test these against the full corpus)

**Concept A — The $75K Find-Fund-Fetch Playbook** *(recommended; carries proven hook forward)*
- Templated workbook + spreadsheet that walks the buyer through Prada's own 5-day-event promise: find a deal, fund it, fetch the $75K
- Sections: deal-finding criteria, credit readiness scorecard, business entity decision tree, capital stack calculator, deal evaluation
- Ad hook writes itself — leverage his existing 5-day-event copy
- Risk: the 5-day event already exists as a higher-ticket version; need to clearly differentiate this as the "self-paced DIY starter" version

**Concept B — The Funding Readiness Audit™**
- 60-second diagnostic PDF — buyer self-scores credit profile, business structure, banking footprint, deal-ability; output is a personalized score + 3 specific next steps
- Strongest as a lead-segmentation tool (low scores → upgrade to credit repair service; high scores → upgrade to mentorship)
- Risk: feels like a free lead magnet unless visual design + naming carry premium weight

**Concept C — The Credit-to-Capital Blueprint**
- Step-by-step PDF + business credit application template
- Directly parallels his viral #2 IG reel copy
- Risk: overlaps with what Done-For-You Credit Repair sells — could cannibalize

## Phase 2 milestones

### M1. Synthesis
Read `data/processed/*` and emit `docs/synthesis.md`:
- **Top 10 audience pain points** — verbatim quotes from Skool comments + IG comments + Skool post bodies that describe a problem. Tagged with engagement (likes + replies).
- **Top 5 transformations / promises** — phrases where Prada describes the outcome a member achieves. Source the exact wording.
- **Voice fingerprint** — 5–7 distinctive linguistic patterns (sentence rhythm, signature phrases, signoffs, capitalization, emoji use) with 10 representative full-text excerpts.
- **3 content-gap hypotheses** — topics Prada *teaches around* but never delivers as a standalone artifact. Each gap is a candidate for the $27 offer.
- **3 candidate offer concepts**, each scored on:
  - Pain match (which of the 10 pains does it solve)
  - Gap fill (does it sit in white space)
  - Deliverability under $27 (production cost + perceived value)
  - Ad-creative legibility (can we explain it in a 6-second IG reel hook)

### M2. Offer selection
Pick the winning concept. Define:
- **Asset format** — most likely candidates: a 1-page "blueprint" PDF + companion fillable spreadsheet (high perceived value, low production cost), a 30-min video training, a Notion template pack, or a templated email sequence. **Choose after synthesis.**
- **Delivery mechanism** — Stripe webhook fires Resend email with a unique signed download URL pointing to an asset stored in Cloudflare R2 (or a Pages route protected by a session cookie).
- **Deliverable name + tagline** — voice-matched, never contains the phrase "low ticket offer".

### M3. Asset production
Build the actual deliverable. Store in `assets/` (gitignored if large/binary; checked-in if it's source-controlled like a Markdown blueprint).

### M4. Landing page (`prada-jones.upfrontops.cloud`)
- Clone `/opt/k1-bookcamp/builder-bootcamp/` as scaffold
- **Reuse** as-is or with copy swap: `Nav`, `Hero`, `Pricing` (collapsed to single $27 tier), `Testimonials`, `FAQ`, `Footer`, `VideoLightbox`, `UrgencyBar`, `FinalCTA`, all 5 JS islands
- **Skip / replace**: `ToolShowcase`, `FiveDays`, `MetaMoment`, `Instructors` (bootcamp-specific)
- **New component(s)**: asset preview / what-you-get block tailored to the asset format chosen in M2
- Copy generated from the voice fingerprint (M1); reviewed by Prada before publish
- Cloudflare Pages project: `prada-jones` (or similar), bound to `prada-jones.upfrontops.cloud`

### M5. Stripe
- Single Product + Price in Stripe ($27 one-time, USD)
- Test mode + Live mode env vars in Cloudflare Pages
- `/api/checkout.ts` Pages Function: creates Checkout Session, returns URL
- `/thank-you?session_id={CHECKOUT_SESSION_ID}` success page — verifies session, kicks email if not already sent

### M6. Email delivery
- Stripe webhook endpoint `/api/webhook.ts` — verifies signature with `STRIPE_WEBHOOK_SECRET`
- On `checkout.session.completed`: extracts email + name from session, calls Resend
- Resend template: voice-matched, signed download link (15-min expiry) or attachment
- **End-to-end test in Stripe test mode** before going live

### M7. Meta ads creative
- From `data/processed/instagram/normalized.ndjson`, surface top 5 posts by engagement that align with the chosen offer concept (M2).
- Decision tree:
  - If one of the existing posts fits cleanly → use it as the ad creative (saves production cost)
  - If none fit → produce a new IG post with the asset preview as a teaser
- Provide ad copy variants matched to the voice fingerprint.

### M8. Launch verification
- Real Stripe test-mode purchase end-to-end:
  - Click CTA → Checkout → success page → email arrives → asset accessible
- Verify no leakage of "low ticket offer" phrase anywhere on the page (grep the built `dist/`)
- Verify K1 brand tokens applied (`#C41E1E`, `#0A0A0A`, Inter font in `dist/_astro/*.css`)
- Verify Cloudflare DNS resolves `prada-jones.upfrontops.cloud` to the Pages project

## What success looks like

A single landing page at `prada-jones.upfrontops.cloud` selling a $27 product that Prada's voice would actually approve of, with Meta-ad creative ready to push traffic on day 1, where every dollar of purchase fires a webhook that delivers the asset within seconds — and where the asset over-delivers enough on $27 that buyers convert upstream into K1's $49/mo community or higher tiers.
