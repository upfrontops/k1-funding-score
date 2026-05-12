"""K1 Funding Score — backend API.

Routes:
  POST /api/checkout  → create Stripe Checkout session, return {url}
  POST /api/webhook   → handle Stripe checkout.session.completed → send Resend email
  GET  /api/health    → liveness probe

Runs as a uvicorn service behind Caddy on 127.0.0.1:8091.
Environment is loaded from .env (see .env.example).
"""
from __future__ import annotations

import logging
import os
from pathlib import Path

import resend
import stripe
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.middleware.cors import CORSMiddleware

load_dotenv(Path(__file__).parent / ".env")

LOG = logging.getLogger("k1-api")
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

STRIPE_SECRET_KEY = os.environ.get("STRIPE_SECRET_KEY", "")
STRIPE_PRICE_ID = os.environ.get("STRIPE_PRICE_ID", "")
STRIPE_WEBHOOK_SECRET = os.environ.get("STRIPE_WEBHOOK_SECRET", "")
RESEND_API_KEY = os.environ.get("RESEND_API_KEY", "")
RESEND_FROM = os.environ.get("RESEND_FROM", "score@upfrontops.cloud")
SITE_URL = os.environ.get("SITE_URL", "https://k1tool.upfrontops.cloud")
SUCCESS_PATH = os.environ.get("SUCCESS_PATH", "/thank-you")
CANCEL_PATH = os.environ.get("CANCEL_PATH", "/#pricing")
ALLOWED_ORIGINS = [
    "https://k1tool.upfrontops.cloud",
    "https://prada1.upfrontops.cloud",
    "https://prada2.upfrontops.cloud",
    "https://prada3.upfrontops.cloud",
]

stripe.api_key = STRIPE_SECRET_KEY
resend.api_key = RESEND_API_KEY

app = FastAPI(title="K1 Funding Score API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_methods=["POST", "GET"],
    allow_headers=["content-type"],
)


@app.get("/api/health")
def health() -> dict:
    """Liveness + configuration probe. Returns which env vars are set without leaking values."""
    return {
        "status": "ok",
        "config": {
            "stripe_key": bool(STRIPE_SECRET_KEY),
            "stripe_price_id": bool(STRIPE_PRICE_ID),
            "stripe_webhook_secret": bool(STRIPE_WEBHOOK_SECRET),
            "resend_key": bool(RESEND_API_KEY),
            "resend_from": RESEND_FROM,
            "site_url": SITE_URL,
        },
    }


@app.post("/api/checkout")
async def create_checkout(request: Request) -> dict:
    """Create a Stripe Checkout session and return its URL.

    Frontend JS POSTs here, then redirects window.location to the returned url.
    """
    if not STRIPE_SECRET_KEY or not STRIPE_PRICE_ID:
        raise HTTPException(status_code=503, detail="Stripe not configured")

    # Pick the cancel URL from the Referer so the buyer returns to the page they came from
    referer = request.headers.get("referer", SITE_URL)
    cancel_url = referer if referer.startswith(tuple(ALLOWED_ORIGINS)) else f"{SITE_URL}{CANCEL_PATH}"

    try:
        session = stripe.checkout.Session.create(
            mode="payment",
            line_items=[{"price": STRIPE_PRICE_ID, "quantity": 1}],
            success_url=f"{SITE_URL}{SUCCESS_PATH}?session_id={{CHECKOUT_SESSION_ID}}",
            cancel_url=cancel_url,
            customer_creation="always",
            allow_promotion_codes=True,
            metadata={
                "product": "funding_score",
                "audits_granted": "3",
                "access_months": "12",
            },
        )
    except stripe.StripeError as e:
        LOG.exception("stripe checkout creation failed")
        raise HTTPException(status_code=502, detail=str(e))

    return {"url": session.url}


@app.post("/api/webhook")
async def stripe_webhook(request: Request) -> Response:
    """Receive Stripe webhooks. On checkout.session.completed, email the buyer via Resend."""
    if not STRIPE_WEBHOOK_SECRET:
        raise HTTPException(status_code=503, detail="Webhook not configured")

    payload = await request.body()
    sig = request.headers.get("stripe-signature", "")
    try:
        event = stripe.Webhook.construct_event(payload, sig, STRIPE_WEBHOOK_SECRET)
    except (ValueError, stripe.SignatureVerificationError):
        LOG.warning("invalid webhook signature")
        return Response(status_code=400)

    if event["type"] == "checkout.session.completed":
        session = event["data"]["object"]
        await _post_purchase(session)

    return Response(status_code=200)


async def _post_purchase(session: dict) -> None:
    """On successful $27 purchase: send the buyer a magic-link email via Resend.

    Note: this is the placeholder pre-tool flow. Once the tool ships, this email
    will include the magic-link token to the live tool. For now it's a confirmation
    that captures their slot.
    """
    email = (session.get("customer_details") or {}).get("email")
    name = (session.get("customer_details") or {}).get("name") or "fam"
    if not email or not RESEND_API_KEY:
        LOG.warning("skipping email: email=%s resend=%s", bool(email), bool(RESEND_API_KEY))
        return

    first_name = name.split()[0] if name else "fam"
    html = _render_email(first_name=first_name)
    try:
        resend.Emails.send({
            "from": RESEND_FROM,
            "to": email,
            "subject": "Peace fam — you're in. Your Funding Score kit lands soon.",
            "html": html,
        })
        LOG.info("post-purchase email sent to %s (session=%s)", email, session.get("id"))
    except Exception:
        LOG.exception("resend email failed")


def _render_email(first_name: str) -> str:
    """Voice-matched confirmation email. Plain HTML, no images, low spam risk."""
    return f"""<!doctype html>
<html><body style="font-family:Inter,Arial,sans-serif;background:#0A0A0A;color:#fff;padding:32px;max-width:560px;margin:0 auto;">
<h1 style="color:#C42026;font-size:26px;margin:0 0 12px;">Peace fam — you're locked in.</h1>
<p style="font-size:16px;line-height:1.6;">{first_name}, your <strong>Funding Score</strong> kit is on the way. You'll get tool access (3 audits, 12 months) when the analysis engine flips live this week.</p>
<p style="font-size:16px;line-height:1.6;">In the meantime: pull your latest credit report and your last 3 months of business bank statements. That's what the tool will read.</p>
<p style="font-size:16px;line-height:1.6;margin-top:24px;">Watch this inbox for your access link.</p>
<p style="font-size:16px;color:#fff;margin-top:24px;">Let's Get Active!<br>— Prada &amp; the K1 Team</p>
<hr style="border:none;border-top:1px solid rgba(255,255,255,0.1);margin:32px 0;">
<p style="font-size:11px;color:#888;line-height:1.5;">If anything's off, reply to this email — a human reads every one.</p>
</body></html>"""
