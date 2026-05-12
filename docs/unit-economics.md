# Funding Score — Unit Economics Model

> Authored 2026-05-12. Assumptions in this doc determine sales-page math, ad budget targeting, and the moment we trigger the Skool upsell wall in the tool.

## Per-buyer COGS

| Line | Per buyer |
|---|---:|
| Stripe fee (2.9% + $0.30 on $27) | $1.08 |
| Claude API (3 audits × ~$0.50 / deep PDF parse) | $1.50 |
| Resend, Cloudflare R2, Caddy, Clerk (free-tier) | $0 |
| **Total COGS** | **$2.58** |
| **Pre-ad contribution (front-end)** | **$24.42** |

## CPA scenarios (Meta cost-per-conversion, not cost-per-click)

### Front-end only

| CPA | Net per buyer | Margin | ROAS |
|---|---:|---:|---:|
| $3 | $21.42 | 79% | 9.0× |
| $5 | $19.42 | 72% | 5.4× |
| $10 | $14.42 | 53% | 2.7× |
| Break-even | $24.42 | 0% | 1.1× |

### Realistic (front + 10% Skool upgrade × 6-month avg retention)

Skool LTV per upgraded buyer: 10% × ($49 × 6 mo) = **$29.40 per $27 buyer**.

| CPA | Net per buyer | ROAS |
|---|---:|---:|
| $3 | $50.82 | 17.9× |
| $5 | $48.82 | 10.8× |
| $10 | $43.82 | 5.4× |

### Full stack (front + Skool + 1.5% mentorship upgrade @ $5K avg LTV)

Mentorship LTV per $27 buyer: 1.5% × $5,000 = **+$75 per buyer**.

| CPA | Net per buyer | ROAS |
|---|---:|---:|
| $3 | $125.82 | 43× |
| $5 | $123.82 | 26× |
| $10 | $118.82 | 13× |

## Monthly P&L at 500 buyers / month

| CPA | Ad spend | Front revenue | Backend LTV revenue (est.) | Net monthly |
|---|---:|---:|---:|---:|
| $3 | $1,500 | $13,500 | $52,200 | **$62,910** |
| $5 | $2,500 | $13,500 | $52,200 | **$61,910** |
| $10 | $5,000 | $13,500 | $52,200 | **$59,410** |

At 1,000 buyers/mo with $5 CPA + 15% Skool conversion + 1.5% mentorship: **~$120K/mo net**, or ~$1.4M/year, sourced entirely from the existing IG audience (341K-like top reel, hundreds of thousands of followers).

## Sensitivity — what matters most

The **Skool upgrade rate** is the single biggest lever. From 5% (pessimistic) to 15% (optimistic), net per buyer swings from $39.12 to $68.52 — a 75% delta. **Instrument this metric from day 1.**

Things that DON'T matter much:
- Stripe fees (fixed)
- Claude API cost (small fraction)
- Hosting (free tier holds for ~10K buyers/mo)
- Refunds (7-day guarantee, assume 3% refund rate = $0.81 per buyer)

## Implications for the funnel

1. **Don't over-optimize front-end CPA below $5.** Below $5 CPA you're competing for the same warm audience repeatedly; better to scale traffic with broader Meta interest stacks and accept $7-12 CPA, as long as backend conversion holds.
2. **The "3 audits" quota is the engine.** Buyers run audit #1 (baseline), #2 (after fixing 1-2 things), #3 (pre-funding-application). At audit #3 + 90 days, prompt the upgrade wall: *"Need a 4th audit? Join K1 for unlimited + the live calls."*
3. **The K1 Skool community already exists at $49/mo.** No new product to build — just route the upsell traffic to the existing offer.
4. **Mentorship upgrades happen organically inside Skool.** We don't need to upsell mentorship from the $27 funnel directly; Skool's own retention does that work.

## What to track from day 1 (post-launch instrumentation)

- Stripe `payment_intent.succeeded` event with metadata `{audit_run_at: null, audits_remaining: 3, expires_at: +365d}` — written by webhook
- Tool side: every audit run increments a counter, persists to KV
- When `audits_remaining === 0` OR `now > expires_at` → render the Skool upsell wall
- Skool signup attribution: query string `?ref=funding_score` on the $49/mo CTA, tracked back through Skool's referral data
- Weekly Google Sheet pull: `(skool_signups_from_score / total_funding_score_buyers) × 100` = the conversion rate that determines if the model is on track

## What changes if we're off the model

- **If front-end CPA stays above $20**: audit the IG creative + the page hook. Don't shut off ads; the backend covers the front.
- **If Skool upgrade rate < 5%**: the 3rd-audit upsell wall isn't well designed. Refresh copy + ensure it fires at the right moment.
- **If Skool retention < 4 months**: a Skool problem, not a Funding Score problem. Front-end keeps printing money.
