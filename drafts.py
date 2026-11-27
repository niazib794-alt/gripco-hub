"""Drafts for the owner to post by hand. Helpful first, product last, and no unverified claims."""
import re
from urllib.parse import urlencode

FORBIDDEN = re.compile(r"\b(free|guarantee[sd]?|best|passive income|risk[- ]free|get rich)\b"
                       r"|\b\d+\s?%\s?(off|faster|more|saved)", re.I)
HELP = ("One simple approach: log each job's labour and materials in one sheet, "
        "then compare the total with the quote before you invoice.")


def utm_link(base, channel, campaign):
    if not base:
        raise ValueError("Add the product link in config.py first.")
    query = urlencode({"utm_source": channel, "utm_medium": "social", "utm_campaign": campaign})
    return f"{base}{'&' if '?' in base else '?'}{query}"


def make_reply(product, channel):
    campaign = re.sub(r"[^a-z0-9]+", "-", product["name"].lower()).strip("-")[:40]
    link = utm_link(product["link"], channel, campaign)
    text = f"{HELP} I put a spreadsheet for this together: {product['name']}. {link} Happy to answer questions."
    if FORBIDDEN.search(text):
        raise ValueError("Draft contains a claim that needs proof.")
    return text
