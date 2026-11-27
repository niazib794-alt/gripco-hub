"""Ready-to-post text for the owner. Only approved items are included. The system posts nothing."""


def ready_pack(items):
    ready = [i for i in items if i["status"] in ("approved", "scheduled")]
    if not ready:
        return "No approved items yet. Nothing to post."
    parts = []
    for i in ready:
        parts.append(f"## {i['platform']} • {i['format']}\nTitle: {i['title']}\n\n{i['body']}\n\nLink: {i['tracking_link']}\n")
    return "\n".join(parts)
