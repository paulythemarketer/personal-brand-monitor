"""Clean and tag mentions per person, then write docs/data.json for the dashboard.

Reads data/raw/mentions.json (real Apify history) if it exists, otherwise data/demo/mentions.json.
For each row:
  - person: whose name appears (name_regex)
  - namesake filter: web results must also match the person's context_regex (usually the company);
    social posts are kept on the exact name alone, since search already matched it
  - own vs third-party: own if the author is the person or the URL is on one of their own domains
  - kind: first matching rule in config/people.json -> kinds, else the source type
"""
import json
import pathlib
import re
from collections import Counter
from datetime import date, datetime, timedelta, timezone
from urllib.parse import urlparse

ROOT = pathlib.Path(__file__).resolve().parent.parent
CFG = json.loads((ROOT / "config" / "people.json").read_text())
R = lambda p: re.compile(p, re.I)
KINDS = [(n, R(p)) for n, p in CFG["kinds"]]
DROP = R(CFG["noise"]["drop"])
PEOPLE = [{**p, "_name": R(p["name_regex"]), "_ctx": R(p["context_regex"]), "_own": R(p["own_authors"])} for p in CFG["people"]]


def domain(url):
    host = urlparse(url).netloc.lower()
    return host[4:] if host.startswith("www.") else host


def week_of(d):
    day = date.fromisoformat(d[:10])
    return (day - timedelta(days=day.weekday())).isoformat()


FILTERED = Counter()


def tag(row):
    """Return one tagged row per person the mention is about (usually one)."""
    text = f"{row.get('title', '')} {row.get('text', '')}"
    if DROP.search(text):
        FILTERED["noise"] += 1
        return []
    out = []
    for p in PEOPLE:
        if not p["_name"].search(text) and not p["_name"].search(row.get("author", "")):
            continue
        if row["source"] == "Web" and not p["_ctx"].search(text + " " + row.get("url", "")):
            FILTERED["namesakes"] += 1  # the name without the context: a namesake, most likely
            continue
        dom = domain(row.get("url", ""))
        own = bool(p["_own"].search(row.get("author", "").strip())) or any(dom == d or dom.endswith("." + d) for d in p["own_domains"])
        if row["source"] != "Web":
            kind = "Own post" if own else f"{row['source']} post"
        else:
            kind = next((n for n, rx in KINDS if rx.search(text + " " + row.get("url", ""))), "Web page")
            if own and kind == "Web page":
                kind = "Own site"
        out.append({**row, "person": p["name"], "own": own, "kind": kind, "domain": dom,
                    "week": week_of(row.get("posted") or row["run_date"])})
    return out


def summarize(rows, person):
    mine = [r for r in rows if r["person"] == person["name"]]
    third = [r for r in mine if not r["own"]]
    weeks = sorted({r["week"] for r in rows})
    last = weeks[-1] if weeks else None
    by_week = {w: {"own": 0, "third": 0} for w in weeks}
    for r in mine:
        by_week[r["week"]]["own" if r["own"] else "third"] += 1
    amplifiers = Counter((r["author"] or r["domain"]) for r in third).most_common(6)
    return {
        "name": person["name"], "role": person.get("role", ""),
        "total": len(mine), "third": len(third), "own": len(mine) - len(third),
        "third_share": round(100 * len(third) / len(mine)) if mine else 0,
        "reactions": sum(r.get("reactions", 0) for r in mine if r["source"] != "Web"),
        "new_this_week": sum(1 for r in mine if r["week"] == last),
        "kinds": Counter(r["kind"] for r in mine).most_common(),
        "weekly": [{"week": w, **by_week[w]} for w in weeks],
        "amplifiers": amplifiers,
    }


def main():
    raw = ROOT / "data" / "raw" / "mentions.json"
    src = raw if raw.exists() and json.loads(raw.read_text()) else ROOT / "data" / "demo" / "mentions.json"
    seen, rows = set(), []
    for r in json.loads(src.read_text()):
        key = r.get("url") or r.get("text", "")[:80]
        for t in tag(r):
            k = (t["person"], key)
            if k in seen:
                continue  # the same page found again in a later week
            seen.add(k)
            rows.append(t)
    rows.sort(key=lambda r: (r.get("posted") or r["run_date"]), reverse=True)
    out = {
        "company": CFG["company"], "mode": "live" if src == raw else "demo",
        "updated": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "people": [summarize(rows, p) for p in PEOPLE],
        "filtered": dict(FILTERED),
        "mentions": [{k: r.get(k, "") for k in ("person", "source", "kind", "own", "author", "domain", "title", "text", "url", "posted", "reactions")} for r in rows],
    }
    (ROOT / "docs" / "data.json").write_text(json.dumps(out, ensure_ascii=False))
    print(f"{out['mode']}: {len(rows)} mentions for {len(PEOPLE)} people")


if __name__ == "__main__":
    main()
