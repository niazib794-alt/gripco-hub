"""Publishing states. Nothing is marked published unless the owner approved it first.
The system never posts by itself: 'published' means the owner confirmed they posted it."""
from datetime import datetime

STATES = ["draft", "under_review", "approved", "scheduled", "published", "failed", "needs_revision"]
TRANSITIONS = {
    "draft": {"under_review"},
    "under_review": {"approved", "needs_revision"},
    "needs_revision": {"under_review"},
    "approved": {"scheduled", "published", "needs_revision"},
    "scheduled": {"published", "failed", "needs_revision"},
    "failed": {"scheduled", "needs_revision"},
    "published": set(),
}


def move(item, to, by="", note=""):
    current = item["status"]
    if to not in TRANSITIONS.get(current, set()):
        raise ValueError(f"Cannot move from {current} to {to}.")
    if to == "approved" and not by.strip():
        raise ValueError("Approval needs the owner's name.")
    item["status"] = to
    item.setdefault("history", []).append({"at": datetime.now().isoformat(timespec="seconds"),
                                           "from": current, "to": to, "by": by.strip(), "note": note})
    if to == "approved":
        item["approved_by"] = by.strip()
    if to == "published":
        item["owner_confirmed_posted"] = True
    return item
