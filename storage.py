"""GRIPCO data store: one JSON file, written atomically, with export and import for backups.

Hosting note: on Streamlit Cloud, local files can be lost on a restart. Export a backup from the
Backup section regularly until a hosted database is connected.
"""
import json
import os
import tempfile
import uuid

SCHEMA = 1
DATA_DIR = os.environ.get("GRIPCO_DATA", os.path.join(os.path.dirname(os.path.abspath(__file__)), "gripco_data"))
KEYS = ("leads", "competitors", "content", "sales", "analytics")


def empty():
    data = {"schema": SCHEMA}
    data.update({k: [] for k in KEYS})
    return data


def _path():
    return os.path.join(DATA_DIR, "store.json")


def load():
    if not os.path.exists(_path()):
        return empty()
    with open(_path(), encoding="utf-8") as f:
        return import_text(f.read())


def save(data):
    os.makedirs(DATA_DIR, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=DATA_DIR, suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, _path())


def new_id():
    return uuid.uuid4().hex[:12]


def export_text(data):
    return json.dumps(data, ensure_ascii=False, indent=2)


def import_text(text):
    data = json.loads(text)
    if not isinstance(data, dict) or data.get("schema") != SCHEMA:
        raise ValueError("Not a GRIPCO backup file.")
    for key in KEYS:
        data.setdefault(key, [])
        if not isinstance(data[key], list):
            raise ValueError(f"'{key}' must be a list.")
    return data
