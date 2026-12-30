from dotenv import load_dotenv
import os
from typing import Optional
load_dotenv()

import stripe

from database import Database


FREE_QUERIES_PER_DAY = 20
FREE_UPLOADS_PER_DAY = 5


def _stripe_api_key() -> str:
    key = os.getenv("STRIPE_SECRET_KEY", "").strip()
    if not key:
        raise RuntimeError("STRIPE_SECRET_KEY is not set.")
    return key


def create_checkout_session(user_id: int) -> str:
    """
    Creates a Stripe Checkout session for upgrading a user to "paid".
    Returns the hosted checkout URL.
    """
    stripe.api_key = _stripe_api_key()
    price_id = os.getenv("STRIPE_PRICE_ID_PAID", "").strip()
    if not price_id:
        raise RuntimeError("STRIPE_PRICE_ID_PAID is not set.")

    # Stripe Checkout expects success/cancel URLs. For this demo, we pass the session id back
    # so the app can upgrade the user without needing a webhook.
    success_url = os.getenv("STRIPE_SUCCESS_URL", "http://localhost:8501?payment=success&session_id={CHECKOUT_SESSION_ID}").strip()
    cancel_url = os.getenv("STRIPE_CANCEL_URL", "http://localhost:8501?payment=cancel&session_id={CHECKOUT_SESSION_ID}").strip()

    if "session_id=" not in success_url:
        joiner = "&" if "?" in success_url else "?"
        success_url = f"{success_url}{joiner}session_id={{CHECKOUT_SESSION_ID}}"
    if "session_id=" not in cancel_url:
        joiner = "&" if "?" in cancel_url else "?"
        cancel_url = f"{cancel_url}{joiner}session_id={{CHECKOUT_SESSION_ID}}"

    session = stripe.checkout.Session.create(
        mode="payment",
        line_items=[{"price": price_id, "quantity": 1}],
        success_url=success_url,
        cancel_url=cancel_url,
        metadata={"user_id": str(user_id)},
    )
    # Hosted checkout URL
    if not session.url:
        raise RuntimeError("Stripe did not return a checkout session URL.")
    return session.url


def handle_payment_success(db: Database, session_id: str) -> bool:
    """
    For demo purposes: verify the checkout session status by id and upgrade the user's plan.
    In production you would validate via webhook.
    """
    stripe.api_key = _stripe_api_key()
    session = stripe.checkout.Session.retrieve(session_id)
    if session.payment_status != "paid":
        return False

    user_id = int(session.metadata.get("user_id", "0"))
    if not user_id:
        return False

    db.set_user_plan(user_id=user_id, plan="paid")
    return True

