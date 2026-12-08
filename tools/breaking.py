#!/usr/bin/env python3
"""Build breaking.json: the latest Israel breaking-news items from the Times of Israel
and the Jerusalem Post RSS feeds. Keeps the newest KEEP items; older ones drop off.
usage: python3 tools/breaking.py > breaking.json   (run from the repository folder)"""
import json, sys, urllib.request, datetime, email.utils, re, html
import xml.etree.ElementTree as ET

KEEP = 8
FEEDS = [
    ("Times of Israel", "https://www.timesofisrael.com/liveblog/feed/"),
    ("Times of Israel", "https://www.timesofisrael.com/feed/"),
    ("Jerusalem Post", "https://www.jpost.com/rss/rssfeedsisraelnews.aspx"),   # JPost breaking news
    ("Jerusalem Post", "https://www.jpost.com/rss/rssfeedsfrontpage.aspx"),
    ("Jerusalem Post", "https://www.jpost.com/rss/rssfeedsmiddleeastnews.aspx"),
]
# Skip sections that are not news (lifestyle, food, travel, sport, opinion columns etc.)
SKIP = re.compile(r"/(food|recipes|travel|lifestyle|sport|sports|health-and-wellness|culture|fashion|blogs?|opinion|podcast|jewish-holidays|archaeology|jpost-tech|brandblend|special-content)/", re.I)

def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (ProphecyScanner; +https://richardjallinson.github.io/prophecy-scanner/)"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()

def text(el, tag):
    x = el.find(tag)
    return (x.text or "").strip() if x is not None and x.text else ""

def clean(s):
    s = re.sub(r"<[^>]+>", " ", s or "")
    return re.sub(r"\s+", " ", html.unescape(s)).strip()

items, seen = [], set()
for source, url in FEEDS:
    try:
        root = ET.fromstring(fetch(url))
    except Exception as e:
        print(f"feed failed: {url}: {e}", file=sys.stderr)
        continue
    for it in root.iter("item"):
        link = text(it, "link").split("?")[0]
        title = clean(text(it, "title"))
        if not link.startswith("http") or not title or SKIP.search(link):
            continue
        key = link.rstrip("/").lower()
        if key in seen:
            continue
        try:
            t = email.utils.parsedate_to_datetime(text(it, "pubDate"))
            if t.tzinfo is None:
                t = t.replace(tzinfo=datetime.timezone.utc)
        except Exception:
            continue
        seen.add(key)
        src = "Jerusalem Post" if "jpost.com" in link else "Times of Israel" if "timesofisrael.com" in link else source
        summary = clean(text(it, "description"))
        if len(summary) > 240:
            summary = summary[:237].rsplit(" ", 1)[0] + "…"
        items.append({"title": title, "url": link, "source": src,
                      "published": t.astimezone(datetime.timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"),
                      "summary": summary})

items.sort(key=lambda x: x["published"], reverse=True)
now = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")
out = {"updated": now, "items": items[:KEEP]}
if not out["items"]:
    print("no items fetched; keeping the old file", file=sys.stderr)
    sys.exit(1)
try:  # keep the old "updated" time when nothing changed, so the file only changes with the news
    old = json.load(open("breaking.json"))
    if old.get("items") == out["items"]:
        out["updated"] = old.get("updated", now)
except Exception:
    pass
json.dump(out, sys.stdout, ensure_ascii=False, indent=1)
