# Myron Golden — B.O.S.S. Moves book funnel teardown

> Sources: bossmovesbook.com sales page + WebSearch on the offer mechanics.
> Closest reference to our $27 target (Myron's book at $30 + $10 shipping ≈ same price band).

## The funnel shape

```
Free IG content / podcast      →   $30 book ($29.95 + $9.99 ship)
                                       │
                                       ├─ Bump: Audiobook +$40
                                       ├─ Bump: Roundtable audio +$37
                                       │
                                       ↓
                              "Make More Offers Challenge"  (~$97?)
                                       │
                                       ↓
                              Coaching / Mastermind (high-ticket)
```

This is essentially the K1 funnel goal:
```
Free IG content  →  $27 Funding Score  →  $49/mo Skool  →  Mentorship (high-ticket)
```

## Sales page (bossmovesbook.com)

| | |
|---|---|
| Book price | $29.95 |
| Shipping | $9.99 (US) / $24.99 (intl) |
| Effective floor | $39.94 |
| Audiobook bump | +$40 |
| Roundtable audio bump | +$37 |
| Hero quote | "INCREDIBLE! A BOOK PERFECT FOR ENTREPRENEURS." — Russell Brunson |
| Sub-headline | "Stop Making The Business Optimization Mistakes That Are Keeping You And Your Business From Exponential Growth." |
| Social proof | Russell Brunson endorsement + "Coaching normally costs $80,000 for 2 hours" authority anchor |
| Scarcity | "Get it now while it is still available at this price" + "B.O.S.S Moves is only available here!" |
| Money-back guarantee | Not visible on the sales page itself (search results mention one, but it's not surfaced as a trust anchor) |
| CTA wording | "Yes! Send Me A Copy Today Only $29.95 plus shipping and handling" |
| Upgrade CTA | "Yes, I will Take It!" (for audiobook / roundtable bumps) |
| Checkout platform | ClickFunnels |
| Page tone | Conversion-optimized, multiple CTAs, urgency stacking |

## Patterns to borrow for K1 Funding Score

1. **Single big-name endorsement at the top** — Russell Brunson's quote does enormous work on Myron's page. For K1, the analog: testimonial from one prominent K1 community member who closed a deal (William Aporih's Philly rehab, Terencia Lipford's investment property). Surface it AT the top of the page, not buried in the testimonials section.

2. **Authority anchor with concrete number** — "Coaching normally costs $80,000 for 2 hours" reframes the book as a steal. K1 equivalent: "Mentorship with me runs $X/year — this audit is the same first step my mentees take, for $27." (Need actual mentorship price for this to work.)

3. **Two-tier bump stack** — Myron offers TWO bumps ($40 audiobook + $37 roundtable). Stripe Checkout supports multiple `line_items` so we can do same: one bump primary (Live Audit Review with Prada — $47), one bump secondary (Voxer-style WhatsApp access for 30 days — $27).

4. **"Only available here" scarcity** — true scarcity is hard for a digital PDF. We can replicate the feel with "Only available to Meta-ad respondents" framing if we gate the page via UTM parameter (advanced — defer to Phase 2.1).

5. **Effective floor framing** — Myron's $29.95+$9.99 reframes a $40 product as $30. Stripe forces us to show the all-in price. We just LEAD with $27, no shipping. That's a cleaner story than Myron's.

## Patterns to AVOID

- **ClickFunnels look-and-feel** — that template aesthetic (yellow highlights, red urgency boxes, sales-letter long-form) screams "ClickFunnels offer". K1's audience may have offer-fatigue exposure. Our K1-branded dark theme is a strong differentiator — premium feel at $27 is rare and noticed.
- **Hidden shipping** — Myron's "$29.95" gets re-anchored to "$39.94" at checkout when shipping shows up. Friction at the worst moment. We sell digital — no shipping. Lead with $27, charge $27.

## Myron's stated philosophy (for K1 voice/positioning)

> "Always start by selling a high-ticket offer."

Counter-intuitive — most low-ticket funnel teachers say start at $7. Myron sells $80K coaching, then *back-fills* the funnel with the $30 book to capture buyers who couldn't afford the high-ticket. K1 already has the high-ticket (Mentorship). The $27 Funding Score is the BACK-FILL to capture cold-traffic buyers who aren't ready for $X,XXX mentorship. This positions the $27 correctly — it's not the "main" offer, it's the "first step" offer.

## Open questions surfaced for K1

- What IS K1's mentorship price? We need it to do the "coaching normally costs $X" authority anchor.
- Order bump candidates for Stripe Checkout: which 1-2 add-ons does Prada feel comfortable fulfilling at high attach rate?
- Guarantee policy: Maria says no refunds, Myron seems quiet on it. Prada's brand is community-first ("fam") — a 7-day guarantee aligns better with that voice than no-refunds-Maria-style.
