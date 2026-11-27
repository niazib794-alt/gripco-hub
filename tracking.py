from datetime import date
"""Sales summary from a CSV exported by the sales platform. Never invents numbers."""
import csv
import io


def summarise_sales(csv_text):
    reader = csv.DictReader(io.StringIO(csv_text))
    if reader.fieldnames is None or "amount" not in reader.fieldnames:
        raise ValueError("The CSV needs an amount column.")
    total, by_source, orders = 0.0, {}, 0
    for row in reader:
        amount = float(row.get("amount") or 0)
        if amount < 0:
            raise ValueError("A negative amount was found in the file.")
        source = (row.get("source") or "unknown").strip() or "unknown"
        total += amount
        by_source[source] = by_source.get(source, 0.0) + amount
        orders += 1
    return {"orders": orders, "total": round(total, 2),
            "by_source": {k: round(v, 2) for k, v in by_source.items()}}


def import_sales(data, csv_text):
    """Add sales from a platform CSV. order_id prevents the same order being counted twice."""
    rows = list(csv.DictReader(io.StringIO(csv_text)))
    if not rows or not {"order_id", "date", "amount", "source"}.issubset(rows[0].keys()):
        raise ValueError("CSV needs the columns: order_id, date, amount, source.")
    known = {s["order_id"] for s in data["sales"]}
    added = skipped = 0
    for r in rows:
        oid = (r["order_id"] or "").strip()
        if not oid:
            raise ValueError("Every row needs an order_id.")
        amount = float(r["amount"] or 0)
        if amount < 0:
            raise ValueError("A negative amount was found.")
        date.fromisoformat(r["date"])
        if oid in known:
            skipped += 1
            continue
        known.add(oid)
        data["sales"].append({"order_id": oid, "date": r["date"], "amount": amount,
                              "source": (r["source"] or "").strip() or "unknown"})
        added += 1
    return added, skipped


def import_analytics(data, csv_text):
    """Clicks and visits per platform and campaign. Repeated rows are skipped."""
    rows = list(csv.DictReader(io.StringIO(csv_text)))
    if not rows or not {"date", "platform", "campaign", "clicks", "visits"}.issubset(rows[0].keys()):
        raise ValueError("CSV needs the columns: date, platform, campaign, clicks, visits.")
    seen = {(a["date"], a["platform"], a["campaign"]) for a in data["analytics"]}
    added = skipped = 0
    for r in rows:
        date.fromisoformat(r["date"])
        key = (r["date"], r["platform"].strip(), r["campaign"].strip())
        if key in seen:
            skipped += 1
            continue
        seen.add(key)
        data["analytics"].append({"date": key[0], "platform": key[1], "campaign": key[2],
                                  "clicks": int(float(r["clicks"] or 0)), "visits": int(float(r["visits"] or 0))})
        added += 1
    return added, skipped
