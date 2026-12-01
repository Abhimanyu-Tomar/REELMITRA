"""Instagram API with Instagram Login: creators log in with Instagram (no Facebook Page needed)."""
import base64
import hashlib
import hmac
import json
import time
from datetime import datetime, timedelta, timezone
from urllib.parse import urlencode

import httpx
from cryptography.fernet import Fernet

from . import db
from .settings import GRAPH, IG_APP_ID, IG_APP_SECRET, IG_SCOPES, PUBLIC_URL, TOKEN_KEY

REDIRECT = f"{PUBLIC_URL}/instagram/callback"


def authorize_url(state: str) -> str:
    return "https://www.instagram.com/oauth/authorize?" + urlencode({
        "client_id": IG_APP_ID, "redirect_uri": REDIRECT, "response_type": "code",
        "scope": IG_SCOPES, "state": state})


def _fernet() -> Fernet:
    """TOKEN_KEY may be a Fernet key or any long random string (e.g. Railway's ${{secret(48)}})."""
    if not TOKEN_KEY:
        raise RuntimeError("TOKEN_KEY is not set")
    try:
        return Fernet(TOKEN_KEY.encode())
    except ValueError:
        return Fernet(base64.urlsafe_b64encode(hashlib.sha256(TOKEN_KEY.encode()).digest()))


def connect(user_id: str, code: str) -> str:
    """Exchange the login code for a 60-day token, store it encrypted, return the username."""
    short = httpx.post("https://api.instagram.com/oauth/access_token", timeout=30, data={
        "client_id": IG_APP_ID, "client_secret": IG_APP_SECRET, "grant_type": "authorization_code",
        "redirect_uri": REDIRECT, "code": code})
    short.raise_for_status()
    long = httpx.get("https://graph.instagram.com/access_token", timeout=30, params={
        "grant_type": "ig_exchange_token", "client_secret": IG_APP_SECRET,
        "access_token": short.json()["access_token"]})
    long.raise_for_status()
    token, expires_in = long.json()["access_token"], long.json().get("expires_in", 5184000)
    me = graph("GET", "me", token, fields="user_id,username")
    db.insert("instagram_accounts", {
        "user_id": user_id, "ig_user_id": me["user_id"], "username": me["username"],
        "token_encrypted": _fernet().encrypt(token.encode()).decode(),
        "token_expires_at": (datetime.now(timezone.utc) + timedelta(seconds=expires_in)).isoformat(),
    }, upsert=True)
    return me["username"]


def token_for(user_id: str) -> tuple[str, str]:
    """(ig_user_id, access token), refreshing the token when it has under 10 days left."""
    acc = db.select("instagram_accounts", user_id=user_id)[0]
    token = _fernet().decrypt(acc["token_encrypted"].encode()).decode()
    expires = datetime.fromisoformat(acc["token_expires_at"])
    if expires - datetime.now(timezone.utc) < timedelta(days=10):
        r = httpx.get("https://graph.instagram.com/refresh_access_token", timeout=30, params={
            "grant_type": "ig_refresh_token", "access_token": token})
        r.raise_for_status()
        token = r.json()["access_token"]
        db.update("instagram_accounts", {
            "token_encrypted": _fernet().encrypt(token.encode()).decode(),
            "token_expires_at": (datetime.now(timezone.utc) + timedelta(seconds=r.json()["expires_in"])).isoformat(),
        }, user_id=user_id)
    return acc["ig_user_id"], token


def graph(method: str, path: str, token: str, **params) -> dict:
    r = httpx.request(method, f"{GRAPH}/{path}", params={**params, "access_token": token}, timeout=60)
    data = r.json()
    if "error" in data:
        raise RuntimeError(f"Instagram: {data['error'].get('message')}")
    return data


def publish_reel(user_id: str, video_url: str, caption: str, first_comment: str = "") -> tuple[str, str]:
    """Post a reel from a URL Instagram can fetch; returns (media id, permalink)."""
    ig_user, token = token_for(user_id)
    container = graph("POST", f"{ig_user}/media", token, media_type="REELS", video_url=video_url,
                      caption=caption, share_to_feed="true")["id"]
    deadline = time.time() + 600
    while True:
        status = graph("GET", container, token, fields="status_code,status")
        if status.get("status_code") == "FINISHED":
            break
        if status.get("status_code") in ("ERROR", "EXPIRED") or time.time() > deadline:
            raise RuntimeError(f"Instagram couldn't process the video: {status.get('status')}")
        time.sleep(10)
    media = graph("POST", f"{ig_user}/media_publish", token, creation_id=container)["id"]
    if first_comment:
        try:
            graph("POST", f"{media}/comments", token, message=first_comment)
        except RuntimeError:
            pass
    return media, graph("GET", media, token, fields="permalink").get("permalink", "")


def stats(user_id: str) -> dict:
    ig_user, token = token_for(user_id)
    return graph("GET", "me", token, fields="username,followers_count,media_count")


def parse_signed_request(signed_request: str) -> dict:
    """Meta's deauthorize / data-deletion callbacks send a signed_request (HMAC-SHA256)."""
    sig, payload = signed_request.split(".", 1)
    pad = lambda s: s + "=" * (-len(s) % 4)  # noqa: E731
    expected = hmac.new(IG_APP_SECRET.encode(), payload.encode(), hashlib.sha256).digest()
    if not hmac.compare_digest(base64.urlsafe_b64decode(pad(sig)), expected):
        raise ValueError("bad signature")
    return json.loads(base64.urlsafe_b64decode(pad(payload)))
