#!/usr/bin/env python3
"""Build breaking.json: the latest breaking-news items, in two lists:
  items  = Israel (Times of Israel, Jerusalem Post)
  world  = World (BBC, CBC, Al Jazeera, The Guardian, NPR)
  trump  = stories that name Trump, from US and world outlets (NPR, CBS, ABC, Fox News, BBC, The Guardian, CBC)
  iran, saudi, temple, ruchina = topic lists drawn from all the feeds above plus a Google News search per topic
Keeps the newest KEEP items in each; older ones drop off.
usage: python3 tools/breaking.py > breaking.json   (run from the repository folder)"""
import json, sys, urllib.request, datetime, email.utils, re, html
import xml.etree.ElementTree as ET

KEEP = 8
FEEDS = [
    ("Times of Israel", "https://www.timesofisrael.com/liveblog/feed/"),
    ("Times of Israel", "https://www.timesofisrael.com/feed/"),
    # Times of Israel blocks GitHub's servers, so also read its stories through Google News
    ("Times of Israel", "https://news.google.com/rss/search?q=site:timesofisrael.com+-site:blogs.timesofisrael.com+-inurl:blogs+-site:fr.timesofisrael.com+when:1d&hl=en-US&gl=US&ceid=US:en"),
    ("Jerusalem Post", "https://www.jpost.com/rss/rssfeedsisraelnews.aspx"),   # JPost breaking news
    ("Jerusalem Post", "https://www.jpost.com/rss/rssfeedsfrontpage.aspx"),
    ("Jerusalem Post", "https://www.jpost.com/rss/rssfeedsmiddleeastnews.aspx"),
]
WORLD_FEEDS = [
    ("BBC News", "https://feeds.bbci.co.uk/news/world/rss.xml"),
    ("CBC News", "https://www.cbc.ca/webfeed/rss/rss-world"),
    ("Al Jazeera", "https://www.aljazeera.com/xml/rss/all.xml"),
    ("The Guardian", "https://www.theguardian.com/world/rss"),
    ("NPR", "https://feeds.npr.org/1004/rss.xml"),
]
TRUMP_FEEDS = [
    ("NPR", "https://feeds.npr.org/1014/rss.xml"),
    ("CBS News", "https://www.cbsnews.com/latest/rss/politics"),
    ("ABC News", "https://abcnews.go.com/abcnews/politicsheadlines"),
    ("Fox News", "https://moxie.foxnews.com/google-publisher/politics.xml"),
    ("BBC News", "https://feeds.bbci.co.uk/news/world/us_and_canada/rss.xml"),
    ("The Guardian", "https://www.theguardian.com/us-news/rss"),
    ("CBC News", "https://www.cbc.ca/webfeed/rss/rss-world"),
]
TRUMP = re.compile(r"\bTrump", re.I)

# Google News searches are limited to established English-language outlets
GN_SITES = "+(" + "+OR+".join("site:" + d for d in (
    "reuters.com", "apnews.com", "bbc.com", "bbc.co.uk", "aljazeera.com", "timesofisrael.com", "jpost.com",
    "theguardian.com", "npr.org", "cbsnews.com", "nbcnews.com", "abcnews.go.com", "cnn.com", "foxnews.com",
    "cbc.ca", "arabnews.com", "bloomberg.com", "axios.com", "politico.com", "france24.com", "dw.com",
    "washingtonpost.com", "nytimes.com", "wsj.com", "ynetnews.com", "haaretz.com", "i24news.tv")) + ")"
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
    "ruchina": (re.compile(r"\b(Russia\w*|Kremlin|Putin|Moscow|Lavrov|China|Chinese|Beijing|Xi Jinping|Taiwan)\b", re.I),
                [gnews("Russia+Putin+OR+China+Xi")]),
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

def collect(feeds, must=None, skip=None, title_only=False, drop=None):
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
            if len(summary) > 240:
                summary = summary[:237].rsplit(" ", 1)[0] + "…"
            items.append({"title": title, "url": link, "source": src,
                          "published": t.astimezone(datetime.timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"),
                          "summary": summary})

    items.sort(key=lambda x: x["published"], reverse=True)
    return items[:KEEP]

now = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")
out = {"updated": now, "items": collect(FEEDS, ISRAEL, SOFT), "world": collect(WORLD_FEEDS), "trump": collect(TRUMP_FEEDS, TRUMP)}
for k, (rx, extra) in TOPICS.items():
    out[k] = collect(ALL_FEEDS + extra, rx, None if k == "temple" else SOFT, title_only=True,
                     drop=NOT_TEMPLE if k == "temple" else None)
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
json.dump(out, sys.stdout, ensure_ascii=False, indent=1)
