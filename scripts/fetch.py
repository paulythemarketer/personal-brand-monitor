"""Collect this week's mentions from Apify and append them to data/raw/mentions.json.

Uses the latest successful run of each Apify task listed in config/people.json -> sources
(APIFY_TOKEN plus one task ID secret per source). Sources without a task ID are skipped.
With no APIFY_TOKEN at all, nothing is fetched and the build uses the demo data.
"""
import json
import os
import pathlib
import urllib.request
from datetime import date

ROOT = pathlib.Path(__file__).resolve().parent.parent
CFG = json.loads((ROOT / "config" / "people.json").read_text())
RAW = ROOT / "data" / "raw"
API = "https://api.apify.com/v2/actor-tasks/{task}/runs/last/dataset/items?status=SUCCEEDED&clean=true&format=json"


def g(d, *keys, default=""):
    """First non-empty value among dotted keys, e.g. g(item, 'author.name', 'authorName')."""
    for k in keys:
        cur = d
        for part in k.split("."):
            cur = cur.get(part) if isinstance(cur, dict) else None
        if cur not in (None, ""):
            return cur
    return default


def num(v):
    try:
        return int(float(v))
    except (TypeError, ValueError):
        return 0


def norm_google(item, run):
    return [{"run_date": run, "source": "Web", "title": r.get("title", ""), "text": r.get("description", ""),
             "url": r.get("url", ""), "posted": str(r.get("date", ""))[:10], "author": "",
             "reactions": 0, "query": g(item, "searchQuery.term")} for r in item.get("organicResults", [])]


def norm_social(source, item, run):
    return [{"run_date": run, "source": source,
             "title": "", "text": g(item, "content", "text", "body", "commentary"),
             "url": g(item, "linkedinUrl", "url", "postUrl"),
             "posted": str(g(item, "postedAt.date", "postedAt", "createdAt"))[:10],
             "author": g(item, "author.name", "author.username", "authorName"),
             "reactions": num(g(item, "engagement.likes", "engagement.reactions", "stats.total_reactions",
                                "numLikes", "likeCount", "likes", default=0)),
             "query": g(item, "query", "searchTerm")}]


def main():
    token = os.environ.get("APIFY_TOKEN")
    if not token:
        print("No APIFY_TOKEN: skipping fetch, build uses demo data.")
        return
    RAW.mkdir(parents=True, exist_ok=True)
    run, rows = date.today().isoformat(), []
    for name, src in CFG["sources"].items():
        task = os.environ.get(src["env_task_id"])
        if not task:
            continue
        req = urllib.request.Request(API.format(task=task), headers={"Authorization": f"Bearer {token}"})
        with urllib.request.urlopen(req, timeout=180) as r:
            items = json.load(r)
        for it in items:
            rows += norm_google(it, run) if name == "google" else norm_social({"linkedin": "LinkedIn", "x": "X"}[name], it, run)
        print(f"{name}: {len(items)} items")
    f = RAW / "mentions.json"
    old = json.loads(f.read_text()) if f.exists() else []
    old = [r for r in old if r["run_date"] != run] + rows  # a rerun on the same day replaces that day
    f.write_text(json.dumps(old, ensure_ascii=False))


if __name__ == "__main__":
    main()
