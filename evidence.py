"""Evidence rules. A buyer lead is listed only when it has a public link, a recent date,
a short description of the problem, and it is about this niche. No proof, no lead."""
from dataclasses import dataclass
from datetime import date

ALLOWED_SOURCES = {"facebook_group", "facebook_page", "instagram", "pinterest", "google",
                   "reddit", "linkedin", "threads", "x", "youtube", "tiktok", "other"}
NICHE_TERMS = ["job cost", "profit", "margin", "change order", "extra work", "approval",
               "invoice", "payment", "unpaid", "aging", "follow up", "follow-up", "quote",
               "spreadsheet", "tracker", "template"]
INTENT_TERMS = ["looking for", "need", "any template", "recommend", "how do i", "how to track",
                "anyone know", "help me", "what do you use", "is there"]
SPAM_TERMS = ["dm me", "click here", "limited offer", "buy my", "free download"]
MARKET_CODES = {"US", "UK", "Canada", "Europe"}
MAX_AGE_DAYS = 30


@dataclass
class Lead:
    source: str
    url: str
    seen_on: str          # YYYY-MM-DD, the day the owner saw the post
    problem: str          # the owner's short description, not a copied post
    market: str = "US"


def check(lead, today=None):
    """Return (accepted, reason). Every rejection says why."""
    today = today or date.today()
    if lead.source not in ALLOWED_SOURCES:
        return False, "Unknown source type."
    if not lead.url.startswith("https://"):
        return False, "A public https link is required as proof."
    try:
        seen = date.fromisoformat(lead.seen_on)
    except ValueError:
        return False, "The date must look like 2026-11-24."
    age = (today - seen).days
    if age < 0:
        return False, "The date is in the future."
    if age > MAX_AGE_DAYS:
        return False, f"Older than {MAX_AGE_DAYS} days."
    text = lead.problem.strip().lower()
    if not 10 <= len(text) <= 400:
        return False, "Describe the problem in 10 to 400 characters."
    if any(t in text for t in SPAM_TERMS):
        return False, "Looks like promotion or spam, not a buyer."
    if not any(t in text for t in NICHE_TERMS):
        return False, "Not about job costing, change orders or invoices."
    return True, "Proof accepted."


def score(lead, today=None):
    """Priority score with the reasons, so the owner can see why a lead ranks high."""
    today = today or date.today()
    text = lead.problem.lower()
    points, why = 0, []
    if any(t in text for t in INTENT_TERMS):
        points += 2
        why.append("asks for a solution")
    if sum(1 for t in NICHE_TERMS if t in text) >= 2:
        points += 2
        why.append("several niche terms")
    if (today - date.fromisoformat(lead.seen_on)).days <= 7:
        points += 1
        why.append("seen this week")
    if lead.market in MARKET_CODES:
        points += 1
        why.append(f"target market {lead.market}")
    return points, "; ".join(why)
