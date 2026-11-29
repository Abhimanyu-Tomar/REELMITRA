"""Phone notifications through Expo's push service. A reel to approve carries the
'reelapproval' category, so the notification shows Approve / Reject buttons."""
import httpx

from . import db


def notify(user_id: str, title: str, body: str, reel_id: str | None = None, approval: bool = False) -> None:
    tokens = [row["token"] for row in db.select("push_tokens", user_id=user_id)]
    if not tokens:
        return
    messages = [{"to": t, "title": title, "body": body, "sound": "default",
                 "data": {"reelId": reel_id} if reel_id else {},
                 **({"categoryId": "reelapproval"} if approval else {})} for t in tokens]
    httpx.post("https://exp.host/--/api/v2/push/send", json=messages, timeout=30)
