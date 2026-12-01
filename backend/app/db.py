"""A small Supabase client (PostgREST + Storage) using the service role. Server-side only."""
from typing import Any, Optional

import httpx

from .settings import SUPABASE_SERVICE_KEY, SUPABASE_URL


def _headers(extra: Optional[dict] = None) -> dict:
    h = {"apikey": SUPABASE_SERVICE_KEY, "Content-Type": "application/json"}
    if SUPABASE_SERVICE_KEY.count(".") == 2:  # a legacy service_role JWT
        h["Authorization"] = f"Bearer {SUPABASE_SERVICE_KEY}"
    return {**h, **(extra or {})}


def select(table: str, **filters: Any) -> list:
    params = {k: f"eq.{v}" for k, v in filters.items() if k not in ("order", "limit", "select")}
    for k in ("order", "limit", "select"):
        if k in filters:
            params[k] = filters[k]
    r = httpx.get(f"{SUPABASE_URL}/rest/v1/{table}", headers=_headers(), params=params, timeout=30)
    r.raise_for_status()
    return r.json()


def insert(table: str, row: dict, upsert: bool = False) -> dict:
    prefer = "return=representation" + (",resolution=merge-duplicates" if upsert else "")
    r = httpx.post(f"{SUPABASE_URL}/rest/v1/{table}", headers=_headers({"Prefer": prefer}),
                   json=row, timeout=30)
    r.raise_for_status()
    return r.json()[0]


def update(table: str, values: dict, **filters: Any) -> list:
    r = httpx.patch(f"{SUPABASE_URL}/rest/v1/{table}", headers=_headers({"Prefer": "return=representation"}),
                    params={k: f"eq.{v}" for k, v in filters.items()}, json=values, timeout=30)
    r.raise_for_status()
    return r.json()


def delete(table: str, **filters: Any) -> None:
    r = httpx.delete(f"{SUPABASE_URL}/rest/v1/{table}", headers=_headers(),
                     params={k: f"eq.{v}" for k, v in filters.items()}, timeout=30)
    r.raise_for_status()


def rpc_claim_job() -> Optional[dict]:
    """Take the next due job (see supabase/migrations/0002_claim_job.sql)."""
    r = httpx.post(f"{SUPABASE_URL}/rest/v1/rpc/claim_job", headers=_headers(), json={}, timeout=30)
    r.raise_for_status()
    rows = r.json()
    return rows[0] if rows else None


def signed_url(bucket: str, path: str, seconds: int = 3600) -> str:
    r = httpx.post(f"{SUPABASE_URL}/storage/v1/object/sign/{bucket}/{path}", headers=_headers(),
                   json={"expiresIn": seconds}, timeout=30)
    r.raise_for_status()
    return f"{SUPABASE_URL}/storage/v1{r.json()['signedURL']}"


def signed_upload_url(bucket: str, path: str) -> str:
    r = httpx.post(f"{SUPABASE_URL}/storage/v1/object/upload/sign/{bucket}/{path}", headers=_headers(),
                   json={}, timeout=30)
    r.raise_for_status()
    return f"{SUPABASE_URL}/storage/v1{r.json()['url']}"


def upload(bucket: str, path: str, data: bytes, content_type: str = "video/mp4") -> None:
    r = httpx.post(f"{SUPABASE_URL}/storage/v1/object/{bucket}/{path}",
                   headers={**_headers(), "Content-Type": content_type, "x-upsert": "true"},
                   content=data, timeout=300)
    r.raise_for_status()


def download(bucket: str, path: str) -> bytes:
    r = httpx.get(f"{SUPABASE_URL}/storage/v1/object/{bucket}/{path}", headers=_headers(), timeout=300)
    r.raise_for_status()
    return r.content
