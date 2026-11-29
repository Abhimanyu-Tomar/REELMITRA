"""Verify the Supabase session the app sends (Authorization: Bearer <access token>)."""
import base64
import hashlib
import hmac
import json
import time
from functools import lru_cache

import jwt
from fastapi import Header, HTTPException

from .settings import STATE_SECRET, SUPABASE_URL


@lru_cache
def _jwks() -> jwt.PyJWKClient:
    return jwt.PyJWKClient(f"{SUPABASE_URL}/auth/v1/.well-known/jwks.json")


def current_user(authorization: str = Header(default="")) -> str:
    token = authorization.removeprefix("Bearer ").strip()
    if not token:
        raise HTTPException(401, "Sign in first.")
    try:
        key = _jwks().get_signing_key_from_jwt(token).key
        claims = jwt.decode(token, key, algorithms=["ES256", "RS256"], audience="authenticated")
    except Exception as e:
        raise HTTPException(401, f"Session expired: {e}")
    return claims["sub"]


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
