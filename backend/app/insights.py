"""Daily insights per creator, ported from Chef: yesterday's numbers, how each reel of the
week did, and what to change. Stored for the dashboard, sent as a notification, and fed
into the next reel's plan."""
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from pydantic import BaseModel

from . import db, instagram, push

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from engine import chef_agent as chef  # noqa: E402
from engine.pipeline import NICHES  # noqa: E402

DAY_METRICS = ("reach", "views", "profile_views", "accounts_engaged", "total_interactions", "website_clicks")
REEL_METRICS = "views,reach,saved,shares,ig_reels_avg_watch_time"


class Insights(BaseModel):
    summary: str
    actions: str


def _metric(ig_user: str, token: str, metric: str, **extra) -> dict:
    return instagram.graph("GET", f"{ig_user}/insights", token, metric=metric, **extra)["data"][0]


def daily(user_id: str) -> dict:
    p = db.select("profiles", id=user_id)[0]
    pack = NICHES.get(p["niche"], NICHES["other"])
    ig_user, token = instagram.token_for(user_id)
    me = instagram.graph("GET", "me", token, fields="username,followers_count")
    before = db.select("insights", user_id=user_id, order="day.desc", limit="1")
    change = me["followers_count"] - before[0]["followers"] if before else None

    day = {}
    for m in DAY_METRICS:
        try:
            day[m] = _metric(ig_user, token, m, period="day", metric_type="total_value")["total_value"]["value"]
        except (RuntimeError, KeyError, IndexError):
            pass
    try:
        follows = _metric(ig_user, token, "follows_and_unfollows", period="day",
                          metric_type="total_value", breakdown="follow_type")["total_value"]
        for b in follows.get("breakdowns", [{}])[0].get("results", []):
            day[b["dimension_values"][0].lower() + "s"] = b["value"]
    except (RuntimeError, KeyError, IndexError):
        pass
    peak = ""
    try:  # followers online per hour (UTC); empty until the account has enough followers
        online = _metric(ig_user, token, "online_followers", period="lifetime")["values"][-1]["value"] or {}
        top = sorted(online.items(), key=lambda kv: -kv[1])[:3]
        ist = [(int(h) * 60 + 330) % 1440 for h, _ in top]  # UTC hour -> IST minutes
        peak = ", ".join(f"{m // 60:02d}:{m % 60:02d} IST" for m in ist)
    except (RuntimeError, KeyError, IndexError):
        pass

    week_ago = (datetime.now(timezone.utc) - timedelta(days=7)).isoformat()
    reels = []
    for r in db.select("reels", user_id=user_id, status="posted", order="created_at.desc", limit="20"):
        if r["created_at"] < week_ago or not r.get("media_id"):
            continue
        row = {"title": r["title"], "format": r["format"], "hook": r["hook"]}
        try:
            for m in instagram.graph("GET", f"{r['media_id']}/insights", token, metric=REEL_METRICS)["data"]:
                row[m["name"]] = m["values"][0]["value"]
            if "ig_reels_avg_watch_time" in row:
                row["avg_watch_s"] = round(row.pop("ig_reels_avg_watch_time") / 1000, 1)
        except RuntimeError:
            pass
        reels.append(row)
    reels.sort(key=lambda x: x.get("views", 0) + 20 * (x.get("shares", 0) + x.get("saved", 0)), reverse=True)

    numbers = ", ".join(f"{k.replace('_', ' ')} {v}" for k, v in day.items())
    table = "\n".join(f"- [{x['format']}] {x['title']}, hook \"{x['hook']}\": " +
                      ", ".join(f"{k} {v}" for k, v in x.items() if k not in ("title", "format", "hook"))
                      for x in reels) or "(no reels this week)"
    got = chef.ask_claude(f"""You coach the growth of @{me['username']}, a {pack['label']} creator on
Instagram ({pack['theme']}), language {p['language']}, {p['per_week']} reels a week, every reel
approved by the creator, no "follow" asks in reels (questions and share prompts instead).
Followers: {me['followers_count']} (change since yesterday: {change if change is not None else 'first check'}).
Last 24 hours: {numbers or 'no account numbers yet'}.
Busiest follower hours: {peak or 'not available yet'}.
This week's reels, best first:
{table}

- summary: 2-3 plain sentences on how the page did and what stands out, specific to the numbers.
- actions: 2-4 short markdown bullets of concrete changes for the next reels (topics, series,
  hooks, opening shot, voice-over tone, posting time). {pack['claims']}""", Insights)

    row = db.insert("insights", {
        "user_id": user_id, "day": date.today().isoformat(), "followers": me["followers_count"],
        "followers_change": change, "numbers": day, "reels": reels, "peak_hours": peak,
        "summary": got.summary, "actions": got.actions}, upsert=True)
    head = (f"{day.get('reach', 0)} reached" + (f", {change:+d} followers" if change is not None else ""))
    push.notify(user_id, f"Today: {head}", got.actions.splitlines()[0].lstrip("-* ").strip()[:150])
    return row


def for_planner(user_id: str) -> str:
    """The last week's insights, for the next reel's plan."""
    rows = db.select("insights", user_id=user_id, order="day.desc", limit="7")
    return "\n\n".join(f"{r['day']}: {r['summary']}\n{r['actions']}" for r in rows)
