"""Shared paths and helpers (standard library only)."""
import http.client
import json
import re
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
CACHE = ROOT / ".cache"
UA = {"User-Agent": "tiiny-models-catalog"}


def store():
    """Rows of data/store.txt as (name, type, id); '#' lines are comments."""
    rows = []
    for line in (DATA / "store.txt").read_text().splitlines():
        if line.strip() and not line.startswith("#"):
            rows.append(tuple(line.split("|")))
    return rows


def store_date():
    m = re.search(r"Updated: (\S+)", (DATA / "store.txt").read_text())
    return m.group(1) if m else ""


def load(name):
    return json.loads((DATA / name).read_text())


def save(name, value):
    (DATA / name).write_text(json.dumps(value, indent=1, ensure_ascii=False) + "\n")


def slug(name):
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def get(url, tries=4):
    """(status, text) for a URL; "not there" answers (401, 403, 404) come back as a status.

    Stalled connections and server errors are retried, then raised; a rate limit (429) is raised at once,
    so a failed lookup is never mistaken for a missing page."""
    req = urllib.request.Request(url, headers=UA)
    for left in reversed(range(tries)):
        try:
            with urllib.request.urlopen(req, timeout=10) as r:
                return r.status, r.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            if e.code == 429 or (e.code >= 500 and not left):
                raise
            if e.code < 500:
                return e.code, ""
        except (OSError, http.client.IncompleteRead):
            if not left:
                raise
        time.sleep(2)
