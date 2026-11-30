"""The worker: makes reels, edits clips and publishes approved reels, one job at a time.
Run with:  python -m app.worker   (from backend/, with the engine on the path)."""
import shutil
import sys
import tempfile
import time
import traceback
from datetime import datetime, timedelta, timezone
from pathlib import Path

from . import db, insights, instagram, push, replies

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # repo root, for engine/
from engine import pipeline  # noqa: E402

SLOTS = {1: [6], 3: [2, 4, 6], 5: [0, 1, 2, 4, 6]}  # weekdays (Mon=0) for 1/3/5 reels a week
POST_HOUR_UTC = 7  # 12:30-13:30 IST; the insights decide this per creator later


def history(user_id: str) -> list:
    return db.select("reels", user_id=user_id, status="posted", select="title", order="created_at.asc")


def profile(user_id: str) -> dict:
    p = db.select("profiles", id=user_id)[0]
    acc = db.select("instagram_accounts", user_id=user_id)
    return {**p, "username": acc[0]["username"] if acc else ""}


def save_reel(user_id: str, fmt: str, video: Path, plan, caption: str, qc) -> None:
    path = f"{user_id}/{video.name}"
    db.upload("reels", path, video.read_bytes())
    p = profile(user_id)
    reel = db.insert("reels", {
        "user_id": user_id, "format": fmt, "title": plan.dish, "hook": plan.hook_text,
        "caption": caption, "plan": plan.model_dump(), "video_path": path, "qc": qc.model_dump(),
        "status": "awaiting_approval" if p["ask_before_posting"] or not qc.passed else "posting"})
    if reel["status"] == "posting":
        db.insert("jobs", {"user_id": user_id, "kind": "publish", "payload": {"reel_id": reel["id"]}})
        return
    note = "✅ Quality check passed" if qc.passed else "⚠️ Have a look first"
    push.notify(user_id, f"New reel: {plan.dish}", f"“{plan.hook_text}” · {note}",
                reel_id=reel["id"], approval=True)


def use_credit(user_id: str, fmt: str) -> bool:
    col = "ai_video" if fmt == "ai_video" else "photo_motion"
    c = db.select("credits", user_id=user_id)
    if not c or c[0][col] <= 0:
        push.notify(user_id, "Out of reel credits", "Upgrade or wait for next month to make more reels.")
        return False
    db.update("credits", {col: c[0][col] - 1}, user_id=user_id)
    return True


def run(job: dict) -> None:
    user, kind, payload = job["user_id"], job["kind"], job["payload"] or {}
    work = Path(tempfile.mkdtemp(prefix="reel-"))
    try:
        if kind == "make_reel":
            fmt = payload.get("format", "photo_motion")
            if not use_credit(user, fmt):
                return
            video, plan, caption, qc = pipeline.make_reel(profile(user), history(user), fmt, work,
                                                          insights.for_planner(user))
            save_reel(user, fmt, video, plan, caption, qc)
        elif kind == "edit_clip":
            clip = db.select("clips", id=payload["clip_id"])[0]
            src = work / "clip.mp4"
            src.write_bytes(db.download("clips", clip["storage_path"]))
            video, plan, caption, qc = pipeline.edit_clip(profile(user), history(user), src, clip["note"], work)
            save_reel(user, "own_clip", video, plan, caption, qc)
        elif kind == "publish":
            reel = db.select("reels", id=payload["reel_id"])[0]
            url = db.signed_url("reels", reel["video_path"], 3600)
            first = (reel.get("plan") or {}).get("first_comment", "")
            media_id, link = instagram.publish_reel(user, url, reel["caption"], first)
            db.update("reels", {"status": "posted", "permalink": link, "media_id": media_id}, id=reel["id"])
            push.notify(user, "Posted! 🎉", f"{reel['title']} is live.", reel_id=reel["id"])
        elif kind == "insights":
            insights.daily(user)
            tomorrow = (datetime.now(timezone.utc) + timedelta(days=1)).replace(hour=17, minute=30, second=0)
            db.insert("jobs", {"user_id": user, "kind": "insights", "run_at": tomorrow.isoformat()})
        elif kind == "reply":
            replies.reply_comments(user)
            replies.reply_dms(user)
            db.insert("jobs", {"user_id": user, "kind": "reply",  # next run in 30 minutes
                               "run_at": (datetime.now(timezone.utc) + timedelta(minutes=30)).isoformat()})
    finally:
        shutil.rmtree(work, ignore_errors=True)


def schedule_week() -> None:
    """Queue this week's reels for every creator who has none queued."""
    now = datetime.now(timezone.utc)
    for p in db.select("profiles"):
        connected = bool(db.select("instagram_accounts", user_id=p["id"]))
        if connected and p["auto_replies"] and not db.select("jobs", user_id=p["id"], kind="reply", status="queued"):
            db.insert("jobs", {"user_id": p["id"], "kind": "reply"})
        if connected and not db.select("jobs", user_id=p["id"], kind="insights", status="queued"):
            db.insert("jobs", {"user_id": p["id"], "kind": "insights",  # 23:00 IST every night
                               "run_at": now.replace(hour=17, minute=30, second=0, microsecond=0).isoformat()})
        if not connected or db.select("jobs", user_id=p["id"], kind="make_reel", status="queued"):
            continue
        fmts = [f for f in p["formats"] if f != "own_clip"] or ["photo_motion"]
        for i, day in enumerate(SLOTS.get(p["per_week"], SLOTS[3])):
            when = (now + timedelta(days=(day - now.weekday()) % 7)).replace(
                hour=POST_HOUR_UTC, minute=0, second=0, microsecond=0) - timedelta(hours=1)
            if when > now:
                db.insert("jobs", {"user_id": p["id"], "kind": "make_reel", "run_at": when.isoformat(),
                                   "payload": {"format": fmts[i % len(fmts)]}})


def main() -> None:
    last_schedule = 0.0
    while True:
        if time.time() - last_schedule > 3600:
            schedule_week()
            last_schedule = time.time()
        job = db.rpc_claim_job()
        if not job:
            time.sleep(15)
            continue
        try:
            run(job)
            db.update("jobs", {"status": "done"}, id=job["id"])
        except Exception as e:
            traceback.print_exc()
            retry = job["attempts"] < 3
            db.update("jobs", {"status": "queued" if retry else "failed", "error": str(e)[:500],
                               "run_at": (datetime.now(timezone.utc) + timedelta(minutes=10)).isoformat()},
                      id=job["id"])
            if not retry and job["kind"] != "publish":
                push.notify(job["user_id"], "A reel couldn't be made", "We'll try again on the next slot.")


if __name__ == "__main__":
    main()
