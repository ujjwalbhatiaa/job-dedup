"""Core logic: normalise company/role text and group duplicate postings."""
import csv
import re
from collections import OrderedDict

_SUFFIXES = re.compile(r"\b(inc|incorporated|ltd|limited|llc|corp|corporation|co|company|plc)\b\.?", re.I)
_NOISE = re.compile(r"\b(summer|winter|fall|spring|20\d\d|co-?op|intern(ship)?|student|remote|hybrid)\b", re.I)
_REQ = re.compile(r"\b(?:R-?\d{4,}|JR\d{4,}|req\s*#?\s*\d{3,})\b", re.I)


def normalize(text, drop_noise=False):
    """Lower-case, strip legal suffixes and punctuation, collapse spaces."""
    if text is None:
        return ""
    t = str(text).lower()
    if drop_noise:
        t = _NOISE.sub(" ", t)
    t = _SUFFIXES.sub(" ", t)
    t = re.sub(r"[^a-z0-9 ]+", " ", t)
    return re.sub(r"\s+", " ", t).strip()


def req_id(text):
    """Return a normalised requisition id found in text, or ''."""
    m = _REQ.search(text or "")
    return re.sub(r"[^a-z0-9]", "", m.group(0).lower()) if m else ""


def key_for(row):
    """Dedup key: company + (req id if present, else role without term noise)."""
    company = normalize(row.get("company"))
    role = row.get("role", "")
    rid = req_id(role) or req_id(row.get("link", ""))
    return (company, rid) if rid else (company, normalize(role, drop_noise=True))


def dedupe(rows):
    """Group rows by key. Returns (unique_rows, duplicates) where duplicates
    maps a key to the list of extra rows that collided with the first one."""
    first = OrderedDict()
    dups = OrderedDict()
    for row in rows:
        k = key_for(row)
        if k in first:
            dups.setdefault(k, []).append(row)
        else:
            first[k] = row
    return list(first.values()), dups


def read_rows(path):
    with open(path, newline="", encoding="utf-8") as fh:
        return [{(k or "").strip().lower(): (v or "").strip() for k, v in r.items()} for r in csv.DictReader(fh)]
