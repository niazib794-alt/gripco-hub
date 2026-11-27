from datetime import date
"""Daily list: only verified leads, ranked, each with its proof and its draft."""
from evidence import score


def daily_report(leads, day_text, drafts):
    lines = [f"# GRIPCO buyer opportunities • {day_text}", ""]
    if not leads:
        lines.append("No verified leads yet. Add public links you found, or check again later. Nothing is invented.")
        return "\n".join(lines)
    lines += [f"Verified leads: {len(leads)}", ""]
    ranked = sorted(leads, key=lambda l: score(l)[0], reverse=True)
    for i, lead in enumerate(ranked, 1):
        points, why = score(lead)
        lines += [f"{i}. [{lead.source}] {lead.url}",
                  f"   Problem: {lead.problem}",
                  f"   Priority: {points} ({why})",
                  f"   Draft: {drafts.get(lead.url, '(not written yet)')}", ""]
    return "\n".join(lines)


def weekly_report(data, today):
    """Built only from stored rows. Missing data is said to be missing, never filled in."""
    from datetime import timedelta
    start = today - timedelta(days=7)
    in_week = lambda day: start <= date.fromisoformat(day) <= today
    lines = [f"# GRIPCO weekly report • {today.isoformat()}", ""]
    sales = [s for s in data["sales"] if in_week(s["date"])]
    if sales:
        by_source = {}
        for s in sales:
            by_source[s["source"]] = by_source.get(s["source"], 0) + s["amount"]
        lines.append(f"Orders this week: {len(sales)} • Revenue: {sum(s['amount'] for s in sales):.2f}")
        lines.append("By source: " + ", ".join(f"{k} {v:.2f}" for k, v in by_source.items()))
    else:
        lines.append("Orders this week: NOT AVAILABLE (no sales file imported for this week)")
    clicks = [a for a in data["analytics"] if in_week(a["date"])]
    if clicks:
        lines.append(f"Clicks: {sum(a['clicks'] for a in clicks)} • Visits: {sum(a['visits'] for a in clicks)}")
    else:
        lines.append("Clicks and visits: NOT AVAILABLE (no analytics file imported for this week)")
    statuses = {}
    for c in data["content"]:
        statuses[c["status"]] = statuses.get(c["status"], 0) + 1
    lines.append("Content by status: " + (", ".join(f"{k} {v}" for k, v in statuses.items()) or "none yet"))
    lines.append(f"Leads with proof on file: {len(data['leads'])}")
    return "\n".join(lines)
