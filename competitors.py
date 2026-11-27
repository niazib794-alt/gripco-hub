"""Competitor notes entered by hand, each with a public link and a date. Nothing is scraped."""
from datetime import date

from storage import new_id


def add(data, name, product, price, source_url, seen_on, notes=""):
    if not name.strip():
        raise ValueError("Competitor name is required.")
    if not source_url.startswith("https://"):
        raise ValueError("A public https link is required.")
    try:
        date.fromisoformat(seen_on)
    except ValueError:
        raise ValueError("The date must look like 2026-11-24.")
    item = {"id": new_id(), "name": name.strip(), "product": product.strip(), "price": price.strip(),
            "source_url": source_url.strip(), "seen_on": seen_on, "notes": notes.strip()}
    data["competitors"].append(item)
    return item
