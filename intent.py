"""Buyer-stage hints from the owner's own words. Rules only; no guessing about people."""
STAGES = {
    "purchase_ready": ["worth paying", "where can i buy", "where can i get", "looking to buy", "price of", "how much is"],
    "tool_seeking": ["spreadsheet", "template", "tracker", "software for", "excel", "google sheets"],
    "solution_seeking": ["how do i", "how to", "how can i track", "how do you track", "help me"],
    "research_only": ["what is", "what does", "explain", "definition of"],
}
ORDER = ["purchase_ready", "tool_seeking", "solution_seeking", "research_only"]


def classify(text):
    """Return (stage, matched words). 'unclear' when nothing matches."""
    t = text.lower()
    for stage in ORDER:
        hits = [w for w in STAGES[stage] if w in t]
        if hits:
            return stage, hits
    return "unclear", []
