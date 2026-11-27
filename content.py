"""Platform drafts built only from the product card. Each one starts as a draft."""
import re

from drafts import FORBIDDEN, utm_link
from storage import new_id

FORMATS = {"pinterest": "Pin", "facebook": "Post", "instagram": "Caption", "linkedin": "Post",
           "youtube": "Script outline", "tiktok": "Script outline", "seo": "Product description"}


def _slug(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:40]


def make_item(product, platform, keyword):
    if platform not in FORMATS:
        raise ValueError("Unknown platform.")
    keyword = keyword.strip()
    if not keyword:
        raise ValueError("Add the keyword this content targets.")
    if not product["link"]:
        raise ValueError("Add the product link in config.py first.")
    link = utm_link(product["link"], platform, _slug(product["name"]) + "-" + _slug(keyword))
    features = "; ".join(product["features"][:3])
    title = f"{product['name']}: {keyword.title()}"[:100]
    if platform in ("youtube", "tiktok"):
        body = f"Hook: the problem in one line about {keyword}.\nShow: {features}.\nCall to action: {link}"
    elif platform == "seo":
        body = f"{product['name']}. Includes: {features}. Works in Google Sheets and Excel. Link: {link}"
    else:
        body = f"Keep your {keyword} in one place. This workbook includes: {features}. Details: {link}"
    if FORBIDDEN.search(title + " " + body):
        raise ValueError("Draft contains a claim that needs proof.")
    return {"id": new_id(), "product": product["name"], "platform": platform, "format": FORMATS[platform],
            "keyword": keyword, "title": title, "body": body, "tracking_link": link,
            "status": "draft", "history": []}
