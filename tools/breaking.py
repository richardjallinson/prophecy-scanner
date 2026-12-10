#!/usr/bin/env python3
"""Build breaking.json: the latest breaking-news items, in two lists:
  items  = Israel (Times of Israel, Jerusalem Post)
  world  = World (BBC, CBC, NPR, CBS, ABC, Fox, plus AP, CNN, Politico and NBC via Google News); free-to-read outlets only, at most 2 per outlet
  trump  = stories that name Trump (NPR, CBS, ABC, Fox, Politico, BBC, CBC, plus AP, CNN and NBC via Google News)
  iran, saudi, temple, ruchina, ai = topic lists drawn from all the feeds above plus a Google News search per topic
Keeps the newest KEEP items in each (no more than SAME_STORY on one story); older ones drop off.
usage: python3 tools/breaking.py > breaking.json   (run from the repository folder)"""
import json, sys, urllib.request, datetime, email.utils, re, html
import xml.etree.ElementTree as ET

KEEP = 12
SAME_STORY = 2  # at most this many articles on one story in a list
STORY_STOP = set("""the and for with from that this after over into amid about says said say will could would than more what
why how who its his her their they them has have had been was were are not but new news report reports analysis video live
watch iran iranian israel israeli saudi saudis trump gaza russia russian china chinese temple mount jerusalem aqsa mosque
compound site backed other first second last one two three week day days year years least""".split())

def story_words(title):
    out = set()
    for w in re.findall(r"[a-z0-9]+", title.lower().replace("\u2019", "'").replace("'s", "")):
        if len(w) < 3 or w in STORY_STOP:
            continue
        if w.endswith("s") and len(w) > 4:
            w = w[:-1]
        if w not in STORY_STOP:
            out.add(w)
    return out

def limit_stories(items):
    """Keep the newest KEEP items, with no more than SAME_STORY on one story
    (two headlines sharing two or more key words count as the same story)."""
    kept = []
    for it in items:
        w = story_words(it["title"])
        if sum(1 for _, kw in kept if len(w & kw) >= 2) >= SAME_STORY:
            continue
        kept.append((it, w))
        if len(kept) >= KEEP:
            break
    return [it for it, _ in kept]
FEEDS = [
    ("Times of Israel", "https://www.timesofisrael.com/liveblog/feed/"),
    ("Times of Israel", "https://www.timesofisrael.com/feed/"),
    # Times of Israel blocks GitHub's servers, so also read its stories through Google News
    ("Times of Israel", "https://news.google.com/rss/search?q=site:timesofisrael.com+-site:blogs.timesofisrael.com+-inurl:blogs+-site:fr.timesofisrael.com+when:1d&hl=en-US&gl=US&ceid=US:en"),
    ("Jerusalem Post", "https://www.jpost.com/rss/rssfeedsisraelnews.aspx"),   # JPost breaking news
    ("Jerusalem Post", "https://www.jpost.com/rss/rssfeedsfrontpage.aspx"),
    ("Jerusalem Post", "https://www.jpost.com/rss/rssfeedsmiddleeastnews.aspx"),
]
# Free-to-read outlets only (no paywall or sign-up wall). Google News searches fill in AP, CNN, Politico and NBC.
FREE_SITES = ("apnews.com", "cnn.com", "cbc.ca", "politico.com", "cbsnews.com", "nbcnews.com", "abcnews.go.com",
              "foxnews.com", "npr.org", "bbc.com", "bbc.co.uk", "axios.com", "timesofisrael.com", "jpost.com",
              "ynetnews.com", "i24news.tv", "france24.com", "dw.com")
def _sites(*ds):
    return "+(" + "+OR+".join("site:" + d for d in ds) + ")"
WORLD_FEEDS = [
    ("BBC News", "https://feeds.bbci.co.uk/news/world/rss.xml"),
    ("CBC News", "https://www.cbc.ca/webfeed/rss/rss-world"),
    ("NPR", "https://feeds.npr.org/1004/rss.xml"),
    ("CBS News", "https://www.cbsnews.com/latest/rss/world"),
    ("ABC News", "https://abcnews.go.com/abcnews/internationalheadlines"),
    ("Fox News", "https://moxie.foxnews.com/google-publisher/world.xml"),
    ("Google News", "https://news.google.com/rss/search?q=world" + _sites("apnews.com", "cnn.com", "politico.com", "nbcnews.com") + "+when:1d&hl=en-US&gl=US&ceid=US:en"),
]
TRUMP_FEEDS = [
    ("NPR", "https://feeds.npr.org/1014/rss.xml"),
    ("CBS News", "https://www.cbsnews.com/latest/rss/politics"),
    ("ABC News", "https://abcnews.go.com/abcnews/politicsheadlines"),
    ("Fox News", "https://moxie.foxnews.com/google-publisher/politics.xml"),
    ("Politico", "https://rss.politico.com/politics-news.xml"),
    ("BBC News", "https://feeds.bbci.co.uk/news/world/us_and_canada/rss.xml"),
    ("CBC News", "https://www.cbc.ca/webfeed/rss/rss-world"),
    ("Google News", "https://news.google.com/rss/search?q=Trump" + _sites("apnews.com", "cnn.com", "politico.com", "nbcnews.com") + "+when:1d&hl=en-US&gl=US&ceid=US:en"),
]
TRUMP = re.compile(r"\bTrump", re.I)

# Google News searches for the topic lists use the same free-to-read outlets
GN_SITES = _sites(*FREE_SITES)
def gnews(q, days=1):
    return ("Google News", "https://news.google.com/rss/search?q=" + q + GN_SITES + f"+when:{days}d&hl=en-US&gl=US&ceid=US:en")
ALL_FEEDS = FEEDS + WORLD_FEEDS + TRUMP_FEEDS
TOPICS = {
    "iran": (re.compile(r"\b(Iran\w*|Tehran|Hormuz|IRGC|Khamenei|Pezeshkian|Araghchi)\b", re.I),
             [gnews("Iran+war+OR+Hormuz+OR+Tehran")]),
    "saudi": (re.compile(r"\b(Saudi\w*|Riyadh|bin Salman|MBS|Abraham Accords|normali[sz]\w*)\b", re.I),
              [gnews("Saudi+Arabia+Israel+OR+%22Abraham+Accords%22+OR+Riyadh", 2)]),
    "temple": (re.compile(r"\b(Temple Mount|Temple Institute|Third Temple|Al-Aqsa|Aqsa|Haram al-Sharif|red heifers?|Western Wall)\b", re.I),
               [gnews("%22Temple+Mount%22+OR+%22Al-Aqsa%22+OR+%22Temple+Institute%22", 7)]),
    "ruchina": (re.compile(r"\b(Russia\w*|Kremlin|Putin|Moscow|Lavrov|China|Beijing|Xi Jinping|Taiwan)\b", re.I),
                [gnews("Russia+Putin+OR+China+Xi")]),
    # Case-sensitive on purpose: "AI" as a word, not "ai" inside names.
    "ai": (re.compile(r"\b(AI|A\.I\.|[Aa]rtificial [Ii]ntelligence|OpenAI|ChatGPT|Anthropic|Gemini|DeepMind|Nvidia|[Ss]uperintelligen\w*|AGI|[Cc]hatbots?|[Dd]eepfakes?|[Ll]arge language models?|xAI|Grok|Copilot)\b"),
           [gnews("%22artificial+intelligence%22+OR+%22AI+safety%22+OR+%22AI+regulation%22+OR+OpenAI+OR+%22AI+agents%22")]),
}
# Skip sections that are not news (lifestyle, food, travel, sport, opinion columns etc.)
SKIP = re.compile(r"/(food|recipes|travel|lifestyle|sport|sports|health-and-wellness|culture|fashion|blogs?|opinion|podcast|jewish-holidays|archaeology|jpost-tech|brandblend|special-content)/", re.I)

_CACHE = {}
def fetch(url):
    if url in _CACHE:
        return _CACHE[url]
    _CACHE[url] = _fetch(url)
    return _CACHE[url]

def _fetch(url):
    req = urllib.request.Request(url, headers={
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36",
        "Accept": "application/rss+xml, application/xml;q=0.9, */*;q=0.8",
        "Accept-Language": "en-US,en;q=0.9"})
    with urllib.request.urlopen(req, timeout=15) as r:
        return r.read()

def text(el, tag):
    x = el.find(tag)
    return (x.text or "").strip() if x is not None and x.text else ""

def clean(s):
    s = re.sub(r"<[^>]+>", " ", s or "")
    return re.sub(r"\s+", " ", html.unescape(s)).strip()

# Israel list: keep stories about security, government, diplomacy and the Temple Mount;
# drop local items (crime, weather, sport, lifestyle).
ISRAEL = re.compile(r"\b(IDF|army|military|soldiers?|troops|strikes?|air ?strikes?|missiles?|rockets?|drones?|attack(s|ed)?|terror\w*|hostages?|cease-?fire|truce|war|Gaza|Hamas|Hezbollah|Lebanon|Syria|Iran\w*|Houthis?|Yemen|West Bank|Judea|Samaria|settlers?|Palestinian\w*|Knesset|coalition|government|cabinet|minister|Netanyahu|Eisenkot|Bennett|Herzog|Likud|election\w*|High Court|Supreme Court|Trump|White House|Washington|Saudi\w*|normalization|Abraham Accords|Board of Peace|stabilization force|UN|United Nations|Security Council|sanctions?|nuclear|Mossad|Shin Bet|Temple Mount|Temple Institute|Al-Aqsa|Jerusalem status|embassy|Egypt|Jordan|Qatar|Turkey|Russia|China|EU|G7|peace (deal|plan|talks)|treaty|agreement|annex\w*|antisemit\w*)\b", re.I)


# Soft stories that slip through on a keyword (holiday events, sport, crime abroad, features).
SOFT = re.compile(r"\b(Hanukkah|Chanukah|menorah|candle[- ]lighting|festival|concert|film|movie|museum|exhibit\w*|recipe|cuisine|wine|fashion|celebrit\w*|singer|actor|actress|football|soccer|basketball|Maccabi|Hapoel|Olympic\w*|marathon|tourism|tourists?|toddler|obituar\w*|dies at|birthday|wedding|memoir|podcast|synagogue attack|Holocaust survivor|archaeolog\w*)\b", re.I)


NOT_TEMPLE = re.compile(r"Aqsa (Flood|Martyrs)|Al-Aqsa (Flood|Martyrs)|Tufan al-Aqsa", re.I)
NON_LATIN = re.compile(r"[\u0400-\u04FF\u0590-\u05FF\u0600-\u06FF\u4E00-\u9FFF]")

SOURCE_NAMES = {"the jerusalem post": "Jerusalem Post", "the times of israel": "Times of Israel",
                "associated press": "AP News", "ap": "AP News", "ap news": "AP News", "cnn": "CNN",
                "politico": "Politico", "nbc news": "NBC News", "cbs news": "CBS News", "abc news": "ABC News",
                "fox news": "Fox News", "cbc": "CBC News", "cbc news": "CBC News", "bbc": "BBC News", "bbc news": "BBC News"}
BLOCKED = re.compile(r"aljazeera\.com|theguardian\.com|reuters\.com|washingtonpost\.com|nytimes\.com|wsj\.com|bloomberg\.com|haaretz\.com", re.I)
BLOCKED_NAMES = {"al jazeera", "the guardian", "guardian", "reuters", "the washington post", "washington post",
                 "the new york times", "new york times", "the wall street journal", "wall street journal", "bloomberg", "haaretz"}

def collect(feeds, must=None, skip=None, title_only=False, drop=None, per_source=None, max_days=None):
    items, seen = [], set()
    for source, url in feeds:
        try:
            root = ET.fromstring(fetch(url))
        except Exception as e:
            print(f"feed failed: {url}: {e}", file=sys.stderr)
            continue
        for it in root.iter("item"):
            link = text(it, "link").split("?")[0]
            title = clean(text(it, "title"))
            gnews = "news.google.com" in link
            gsrc = ""
            if gnews:
                gsrc = text(it, "source")
                title = re.sub(r"\s*-\s+(The )?Times of Isra[eë]l( Blogs)?$", "", title)
                if gsrc:
                    title = re.sub(r"\s+-\s+" + re.escape(gsrc) + r"$", "", title)
                # skip opinion blogs and section pages (very short titles)
                if gsrc.lower().endswith("blogs") or len(title.split()) < 4:
                    continue
            if not link.startswith("http") or not title or SKIP.search(link):
                continue
            key = link.rstrip("/").lower()
            tkey = re.sub(r"\W+", " ", title.lower()).strip()
            if key in seen or tkey in seen:
                continue
            try:
                t = email.utils.parsedate_to_datetime(text(it, "pubDate"))
                if t.tzinfo is None:
                    t = t.replace(tzinfo=datetime.timezone.utc)
            except Exception:
                continue
            summary = "" if gnews else clean(text(it, "description"))
            if must and not must.search(title if title_only else title + " " + summary):
                continue
            if title_only and (NON_LATIN.search(title) or NON_LATIN.search(gsrc)):
                continue
            if drop and drop.search(title):
                continue
            if skip and skip.search(title):
                continue
            seen.add(key)
            seen.add(tkey)
            src = "Jerusalem Post" if "jpost.com" in link else "Times of Israel" if "timesofisrael.com" in link else (gsrc or source)
            src = SOURCE_NAMES.get(src.strip().lower(), src.strip())
            if BLOCKED.search(link) or src.lower() in BLOCKED_NAMES:
                continue
            if len(summary) > 240:
                summary = summary[:237].rsplit(" ", 1)[0] + "…"
            items.append({"title": title, "url": link, "source": src,
                          "published": t.astimezone(datetime.timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"),
                          "summary": summary})

    if max_days:  # search feeds can return stories that are months old; leave those out
        cut = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=max_days)).isoformat(timespec="seconds").replace("+00:00", "Z")
        items = [it for it in items if it["published"] >= cut]
    items.sort(key=lambda x: x["published"], reverse=True)
    if per_source:
        out, n = [], {}
        for it in items:
            if n.get(it["source"], 0) >= per_source:
                continue
            n[it["source"]] = n.get(it["source"], 0) + 1
            out.append(it)
        items = out
    return limit_stories(items)

now = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")
out = {"updated": now, "items": collect(FEEDS, ISRAEL, SOFT), "world": collect(WORLD_FEEDS, per_source=2), "trump": collect(TRUMP_FEEDS, TRUMP, per_source=2)}
for k, (rx, extra) in TOPICS.items():
    out[k] = collect(ALL_FEEDS + extra, rx, None if k == "temple" else SOFT, title_only=True,
                     drop=NOT_TEMPLE if k == "temple" else None, per_source=3 if k == "temple" else 2,
                     max_days=30 if k == "temple" else 7)
LISTS = ("items", "world", "trump") + tuple(TOPICS)
if not (out["items"] or out["world"] or out["trump"]):
    print("no items fetched; keeping the old file", file=sys.stderr)
    sys.exit(1)
try:  # keep the old "updated" time when nothing changed, so the file only changes with the news
    old = json.load(open("breaking.json"))
    for k in LISTS:  # a list whose feeds all failed keeps its old stories
        if not out[k] and old.get(k):
            out[k] = old[k]
    if all(old.get(k) == out[k] for k in LISTS):
        out["updated"] = old.get("updated", now)
except Exception:
    pass
try:  # comments the scans write for each tab (comments.json); dropped when older than 30 hours
    c = json.load(open("comments.json"))
    at = datetime.datetime.fromisoformat(str(c.get("at", "")).replace("Z", "+00:00"))
    if (datetime.datetime.now(datetime.timezone.utc) - at).total_seconds() < 30 * 3600:
        tabs = ("israel", "world", "trump", "iran", "saudi", "temple", "ruchina", "ai")
        notes = {k: str((c.get("tabs") or {}).get(k) or "").strip()[:700] for k in tabs}
        notes = {k: v for k, v in notes.items() if v}
        if notes:
            out["notes"] = notes
            out["notesAt"] = c.get("at")
            links = {}
            for k in notes:  # the article each comment is about, shown under it
                l = (c.get("links") or {}).get(k) or {}
                u = str(l.get("url") or "").strip()
                if u.startswith("https://"):
                    links[k] = {"title": str(l.get("title") or "").strip()[:200], "source": str(l.get("source") or "").strip()[:80], "url": u[:500]}
            if links:
                out["noteLinks"] = links
                try:  # the scan's own record of each article (time and summary), if it has one
                    known = {str(h.get("url") or "").rstrip("/").lower(): h for h in json.load(open("data.json")).get("headlines", [])}
                except Exception:
                    known = {}
                for k, l in links.items():  # the article a comment is about always leads its list
                    lk = "items" if k == "israel" else k
                    key = l["url"].rstrip("/").lower()
                    rest = [it for it in out.get(lk, []) if str(it.get("url") or "").rstrip("/").lower() != key]
                    same = [it for it in out.get(lk, []) if str(it.get("url") or "").rstrip("/").lower() == key]
                    h = known.get(key, {})
                    top = same[0] if same else {"title": l["title"] or str(h.get("headline") or ""), "url": l["url"],
                                                "source": l["source"] or str(h.get("source") or ""),
                                                "published": h.get("published") or h.get("at") or c.get("at"),
                                                "summary": str(h.get("summary") or "")[:240]}
                    out[lk] = ([top] + rest)[:KEEP]
except Exception:
    pass
try:  # "this week so far" (week.json, rewritten by each morning scan); dropped when older than 8 days
    w = json.load(open("week.json"))
    at = datetime.datetime.fromisoformat(str(w.get("at", "")).replace("Z", "+00:00"))
    if str(w.get("text") or "").strip() and (datetime.datetime.now(datetime.timezone.utc) - at).total_seconds() < 8 * 86400:
        out["week"] = {"at": w.get("at"), "weekOf": str(w.get("weekOf") or "")[:80], "title": "This week so far", "text": str(w["text"])[:6000]}
except Exception:
    pass

# ---- live hazards for the map (GDACS: tropical cyclones with their tracks, floods, droughts) ----
def _iso(v):
    v = str(v or "").strip()
    if not v:
        return ""
    return v if v.endswith("Z") or "+" in v[10:] else v + "Z"

def _thin(pts, cap=48):
    """At most `cap` points, always keeping the first and last."""
    if len(pts) <= cap:
        return pts
    step = (len(pts) - 1) / (cap - 1)
    return [pts[round(i * step)] for i in range(cap)]

def _track(url):
    """A cyclone's path as [[lon, lat], ...] from its GDACS geometry file: the longest line in it."""
    try:
        g = json.loads(fetch(url))
    except Exception:
        return []
    best = []
    for f in g.get("features") or []:
        geo = f.get("geometry") or {}
        cls = str((f.get("properties") or {}).get("Class") or (f.get("properties") or {}).get("class") or "")
        lines = [geo.get("coordinates")] if geo.get("type") == "LineString" else (geo.get("coordinates") or []) if geo.get("type") == "MultiLineString" else []
        if "cone" in cls.lower():
            continue
        for ln in lines:
            pts = [[round(float(c[0]), 2), round(float(c[1]), 2)] for c in (ln or []) if isinstance(c, list) and len(c) >= 2]
            if len(pts) > len(best):
                best = pts
    return _thin(best)

def hazards(days=30):
    today = datetime.datetime.now(datetime.timezone.utc).date()
    start = today - datetime.timedelta(days=days)
    url = ("https://www.gdacs.org/gdacsapi/api/events/geteventlist/SEARCH?eventlist=TC;FL;DR"
           "&fromdate=%s&todate=%s&alertlevel=red;orange;green&pageSize=100" % (start.isoformat(), (today + datetime.timedelta(days=1)).isoformat()))
    feats = json.loads(fetch(url)).get("features") or []
    kinds = {"TC": "Weather", "FL": "Flooding", "DR": "Drought"}
    seen, out = set(), []
    for f in feats:
        p = f.get("properties") or {}
        et, level = str(p.get("eventtype") or ""), str(p.get("alertlevel") or "").lower()
        geo = f.get("geometry") or {}
        c = geo.get("coordinates") or []
        if et not in kinds or geo.get("type") != "Point" or len(c) < 2:
            continue
        if et != "TC" and level not in ("orange", "red"):  # minor floods and droughts would crowd the map
            continue
        key = (et, p.get("eventid"))
        if key in seen:
            continue
        seen.add(key)
        u = p.get("url") or {}
        sev = p.get("severitydata") or {}
        name = str(p.get("eventname") or "").strip()
        title = str(p.get("name") or p.get("description") or "").strip() or (name or kinds[et])
        it = {"id": "gdacs-%s-%s" % (et, p.get("eventid")), "category": kinds[et], "headline": title[:200],
              "summary": str(sev.get("severitytext") or p.get("description") or "")[:300],
              "place": str(p.get("country") or "")[:120], "lon": round(float(c[0]), 3), "lat": round(float(c[1]), 3),
              "at": _iso(p.get("todate") or p.get("fromdate")), "from": _iso(p.get("fromdate")), "alert": level,
              "url": str(u.get("report") or "")[:300], "source": "GDACS (live)"}
        if et == "TC":
            it["storm"] = True
            it["name"] = name[:60]
            if u.get("geometry"):
                tr = _track(str(u["geometry"]))
                if len(tr) > 1:
                    it["track"] = tr
        if it["at"]:
            out.append(it)
    out.sort(key=lambda x: x["at"], reverse=True)
    return out[:60]

try:
    hz = hazards()
    out["hazards"] = hz
    out["hazardsAt"] = now
except Exception as e:  # GDACS unreachable: keep the last list rather than emptying the map
    print("hazards: %s" % e, file=sys.stderr)
    try:
        prev = json.load(open("breaking.json"))
        if prev.get("hazards"):
            out["hazards"] = prev["hazards"]
            out["hazardsAt"] = prev.get("hazardsAt")
    except Exception:
        pass
json.dump(out, sys.stdout, ensure_ascii=False, indent=1)
