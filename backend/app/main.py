"""ReelMitra API: the mobile app talks to this; the worker (worker.py) does the heavy lifting."""
import uuid
from urllib.parse import urlencode

from fastapi import Depends, FastAPI, Form, HTTPException
from fastapi.responses import RedirectResponse
from pydantic import BaseModel

from . import db, instagram
from .auth import current_user, read_state, sign_state
from .settings import PUBLIC_URL

app = FastAPI(title="ReelMitra API")


@app.get("/healthz")
def healthz() -> dict:
    return {"ok": True}


# ---------- Instagram login ----------

class ConnectStart(BaseModel):
    return_to: str  # the app's deep link, e.g. reelmitra://connected


@app.post("/instagram/start")
def instagram_start(body: ConnectStart, user: str = Depends(current_user)) -> dict:
    return {"url": instagram.authorize_url(sign_state({"user": user, "return_to": body.return_to}))}


@app.get("/instagram/callback")
def instagram_callback(code: str = "", state: str = "", error: str = "") -> RedirectResponse:
    data = read_state(state)
    if error or not code:
        return RedirectResponse(f"{data['return_to']}?{urlencode({'error': error or 'cancelled'})}")
    username = instagram.connect(data["user"], code.split("#")[0])
    return RedirectResponse(f"{data['return_to']}?{urlencode({'username': username})}")


@app.post("/instagram/deauthorize")
def instagram_deauthorize(signed_request: str = Form(...)) -> dict:
    ig_user = str(instagram.parse_signed_request(signed_request).get("user_id", ""))
    for acc in db.select("instagram_accounts", ig_user_id=ig_user):
        db.delete("instagram_accounts", user_id=acc["user_id"])
    return {"ok": True}


@app.post("/instagram/data-deletion")
def instagram_data_deletion(signed_request: str = Form(...)) -> dict:
    """Meta's data deletion callback: delete everything we hold for this Instagram user."""
    ig_user = str(instagram.parse_signed_request(signed_request).get("user_id", ""))
    code = uuid.uuid4().hex[:12]
    for acc in db.select("instagram_accounts", ig_user_id=ig_user):
        db.delete("profiles", id=acc["user_id"])  # cascades to every table
    return {"url": f"{PUBLIC_URL}/deletion-status?code={code}", "confirmation_code": code}


@app.get("/deletion-status")
def deletion_status(code: str) -> dict:
    return {"code": code, "status": "deleted"}


# ---------- The creator's own data ----------

class ProfileIn(BaseModel):
    niche: str = "other"
    topic: str = ""
    language: str = "Hinglish"
    perWeek: int = 3
    formats: list[str] = ["own_clip", "photo_motion"]
    plan: str = "trial"


@app.post("/me/profile")
def save_profile(p: ProfileIn, user: str = Depends(current_user)) -> dict:
    db.insert("profiles", {"id": user, "niche": p.niche, "topic": p.topic, "language": p.language,
                           "per_week": p.perWeek, "formats": p.formats, "plan": p.plan}, upsert=True)
    if not db.select("credits", user_id=user):
        db.insert("credits", {"user_id": user})
    return {"ok": True}


class PushIn(BaseModel):
    token: str


@app.post("/me/push-token")
def push_token(body: PushIn, user: str = Depends(current_user)) -> dict:
    db.insert("push_tokens", {"user_id": user, "token": body.token}, upsert=True)
    return {"ok": True}


def reel_out(r: dict) -> dict:
    qc = r.get("qc") or {}
    return {"id": r["id"], "title": r["title"], "format": r["format"], "status": r["status"],
            "hook": r["hook"], "caption": r["caption"], "qcPassed": qc.get("passed", False),
            "qcNotes": qc.get("problems", []), "permalink": r.get("permalink"),
            "scheduledFor": r.get("scheduled_for"),
            "videoUrl": db.signed_url("reels", r["video_path"]) if r.get("video_path") else None}


@app.get("/me/dashboard")
def dashboard(user: str = Depends(current_user)) -> dict:
    s = instagram.stats(user)
    reels = db.select("reels", user_id=user, order="created_at.desc", limit="20")
    week = db.select("insights", user_id=user, order="day.desc", limit="7")
    return {"username": s.get("username", ""), "followers": s.get("followers_count", 0),
            "followersChange": sum(i["followers_change"] or 0 for i in week),
            "reach7d": sum((i["numbers"] or {}).get("reach", 0) for i in week),
            "repliesSent7d": 0,
            "insight": (f"{week[0]['summary']}\n\n{week[0]['actions']}" if week
                        else "Your first insights arrive tonight at 11 pm."),
            "reels": [reel_out(r) for r in reels]}


def own_reel(reel_id: str, user: str) -> dict:
    rows = db.select("reels", id=reel_id, user_id=user)
    if not rows:
        raise HTTPException(404, "No such reel.")
    return rows[0]


@app.get("/reels/{reel_id}")
def get_reel(reel_id: str, user: str = Depends(current_user)) -> dict:
    return reel_out(own_reel(reel_id, user))


@app.post("/reels/{reel_id}/approve")
def approve(reel_id: str, user: str = Depends(current_user)) -> dict:
    reel = own_reel(reel_id, user)
    if reel["status"] != "awaiting_approval":
        raise HTTPException(409, f"This reel is {reel['status']}.")
    db.update("reels", {"status": "posting"}, id=reel_id)
    db.insert("jobs", {"user_id": user, "kind": "publish", "payload": {"reel_id": reel_id}})
    return {"ok": True}


@app.post("/reels/{reel_id}/reject")
def reject(reel_id: str, user: str = Depends(current_user)) -> dict:
    own_reel(reel_id, user)
    db.update("reels", {"status": "rejected"}, id=reel_id)
    return {"ok": True}


@app.post("/reels")
def make_reel_now(user: str = Depends(current_user)) -> dict:
    db.insert("jobs", {"user_id": user, "kind": "make_reel", "payload": {"format": "photo_motion"}})
    return {"ok": True}


class ClipIn(BaseModel):
    note: str = ""


@app.post("/clips")
def new_clip(body: ClipIn, user: str = Depends(current_user)) -> dict:
    path = f"{user}/{uuid.uuid4().hex}.mp4"
    clip = db.insert("clips", {"user_id": user, "storage_path": path, "note": body.note})
    return {"clipId": clip["id"], "uploadUrl": db.signed_upload_url("clips", path)}


@app.post("/clips/{clip_id}/edit")
def edit_clip(clip_id: str, user: str = Depends(current_user)) -> dict:
    if not db.select("clips", id=clip_id, user_id=user):
        raise HTTPException(404, "No such clip.")
    db.insert("jobs", {"user_id": user, "kind": "edit_clip", "payload": {"clip_id": clip_id}})
    return {"ok": True}
