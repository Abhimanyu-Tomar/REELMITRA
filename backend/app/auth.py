"""Verify the Supabase session the app sends (Authorization: Bearer <access token>)."""
import base64
import hashlib
import hmac
import json
import time

import httpx
from fastapi import Header, HTTPException

from .settings import STATE_SECRET, SUPABASE_ANON_KEY, SUPABASE_SERVICE_KEY, SUPABASE_URL


def current_user(authorization: str = Header(default="")) -> str:
    """Ask Supabase Auth whose session this is. Works with legacy (HS256) and new asymmetric
    signing keys alike, and respects sign-outs."""
    token = authorization.removeprefix("Bearer ").strip()
    if not token:
        raise HTTPException(401, "Sign in first.")
    cached = _seen.get(token)
    if cached and cached[1] > time.time():
        return cached[0]
    r = httpx.get(f"{SUPABASE_URL}/auth/v1/user", timeout=15,
                  headers={"apikey": SUPABASE_ANON_KEY or SUPABASE_SERVICE_KEY, "Authorization": f"Bearer {token}"})
    if r.status_code != 200:
        raise HTTPException(401, "Session expired. Sign in again.")
    user = r.json()["id"]
    _seen[token] = (user, time.time() + 60)
    return user


_seen: dict = {}


def sign_state(data: dict, ttl: int = 600) -> str:
    """OAuth 'state': who started the Instagram login and where to send them back."""
    body = base64.urlsafe_b64encode(json.dumps({**data, "exp": int(time.time()) + ttl}).encode()).decode()
    sig = hmac.new(STATE_SECRET.encode(), body.encode(), hashlib.sha256).hexdigest()
    return f"{body}.{sig}"


def read_state(state: str) -> dict:
    body, _, sig = state.rpartition(".")
    good = hmac.new(STATE_SECRET.encode(), body.encode(), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(sig, good):
        raise HTTPException(400, "Bad login state.")
    data = json.loads(base64.urlsafe_b64decode(body))
    if data["exp"] < time.time():
        raise HTTPException(400, "Login took too long. Try again.")
    return data
