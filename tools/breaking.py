#!/usr/bin/env python3
"""Build breaking.json: the latest breaking-news items, in two lists:
  items  = Israel (Times of Israel, Jerusalem Post)
  world  = World (BBC, NBC, Sky News, DW, CBC, NPR, CBS, ABC, plus AP, CNN, CTV and Politico via Google News);
           free-to-read outlets only, at most 2 per outlet. Fox News is not used (set by Richard, Dec 17, 2026).
  trump  = stories that name Trump (NBC, NPR, CBS, ABC, Politico, BBC, Sky News, CBC, plus AP, CNN via Google News)
Stories with a picture are preferred: on the same story, a full article with a photo replaces a Google News link or a
Times of Israel live-blog entry, and a pictured story moves ahead of an unpictured one about as new.
  iran, saudi (Saudi / Gulf), turkey (Turkey / Syria), cuba, g7, temple, ruchina, ai = topic lists drawn from all the feeds above plus a Google News search per topic
Keeps the newest KEEP items in each (no more than SAME_STORY on one story); older ones drop off.
usage: python3 tools/breaking.py > breaking.json   (run from the repository folder)"""
import json, hashlib, sys, urllib.request, datetime, email.utils, re, html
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

def quality(it):
    """How well an item can be shown: a photo counts most; Google News links and Times of Israel
    live-blog entries (which carry no photo) count least."""
    u = str(it.get("url") or "")
    return (2 if it.get("image") else 0) + (0 if "news.google.com" in u else 1) + (0 if "/liveblog_entry/" in u else 1)

def limit_stories(items):
    """Keep the newest KEEP items, with no more than SAME_STORY on one story
    (two headlines sharing two or more key words count as the same story).
    When a story is already full, a better item on it (one with a photo, or a full article rather than
    a Google News link or a live-blog entry) takes the place of the weakest one kept."""
    kept = []
    for it in items:
        w = story_words(it["title"])
        # The same story from another outlet (three or more key words shared) becomes one card:
        # the better item is shown, and the other outlets are listed in "also".
        twin = next((i for i, (k, kw) in enumerate(kept) if len(w & kw) >= 3 and k["source"] != it["source"]), None)
        if twin is not None:
            old = kept[twin][0]
            names = [n for n in (old.get("also") or [])]
            if quality(it) > quality(old):
                names = [old["source"]] + names
                it = dict(it); kept[twin] = (it, w)
            else:
                names.append(it["source"]); it = old
            names = [n for i, n in enumerate(names) if n and n != it["source"] and n not in names[:i]][:4]
            if names:
                it["also"] = names
            continue
        same = [i for i, (_, kw) in enumerate(kept) if len(w & kw) >= 2]
        if len(same) >= SAME_STORY:
            worst = min(same, key=lambda i: quality(kept[i][0]))
            if quality(it) > quality(kept[worst][0]):
                kept[worst] = (it, w)
            continue
        if len(kept) >= KEEP:
            continue
        kept.append((it, w))
    out = [it for it, _ in kept]
    # a live-blog entry or Google News link goes when a full article on the same story is in the list
    words = [story_words(it["title"]) for it in out]
    drop = set()
    for i, a in enumerate(out):
        if quality(a) >= 2 and "news.google.com" not in a["url"] and "/liveblog_entry/" not in a["url"]:
            continue
        for j, b in enumerate(out):
            if j != i and j not in drop and len(words[i] & words[j]) >= 2 and quality(b) > quality(a):
                drop.add(i)
                break
    return [it for i, it in enumerate(out) if i not in drop]

def pictures_first(items, window_min=45):
    """Move a story with a photo ahead of an unpictured one published no more than window_min minutes later."""
    items = list(items)
    def t(it):
        try:
            return datetime.datetime.fromisoformat(it["published"].replace("Z", "+00:00"))
        except Exception:
            return None
    for _ in range(len(items)):
        moved = False
        for i in range(len(items) - 1):
            a, b = items[i], items[i + 1]
            ta, tb = t(a), t(b)
            if not a.get("image") and b.get("image") and ta and tb and (ta - tb).total_seconds() <= window_min * 60:
                items[i], items[i + 1] = b, a
                moved = True
        if not moved:
            break
    return items
FEEDS = [
    ("Times of Israel", "https://www.timesofisrael.com/liveblog/feed/"),
    ("Times of Israel", "https://www.timesofisrael.com/feed/"),
    # Times of Israel blocks GitHub's servers, so also read its stories through Google News
    ("Times of Israel", "https://news.google.com/rss/search?q=site:timesofisrael.com+-site:blogs.timesofisrael.com+-inurl:blogs+-site:fr.timesofisrael.com+when:1d&hl=en-US&gl=US&ceid=US:en"),
    ("Jerusalem Post", "https://www.jpost.com/rss/rssfeedsisraelnews.aspx"),   # JPost breaking news
    ("Jerusalem Post", "https://www.jpost.com/rss/rssfeedsfrontpage.aspx"),
    ("Jerusalem Post", "https://www.jpost.com/rss/rssfeedsmiddleeastnews.aspx"),
    # More free Israeli outlets with photos (added Dec 17, 2026); a feed that fails is listed in "feedsFailed".
    ("Ynet", "https://www.ynetnews.com/Integration/StoryRss3089.xml"),
]
# Free-to-read outlets only (no paywall or sign-up wall). Google News searches fill in AP, CNN, Politico and NBC.
FREE_SITES = ("apnews.com", "cnn.com", "cbc.ca", "politico.com", "cbsnews.com", "nbcnews.com", "abcnews.go.com",
              "news.sky.com", "ctvnews.ca", "npr.org", "bbc.com", "bbc.co.uk", "axios.com", "timesofisrael.com", "jpost.com",
              "ynetnews.com", "i24news.tv", "france24.com", "dw.com", "arabnews.com", "english.alarabiya.net", "israelhayom.com",
              "yahoo.com")   # Yahoo News added Dec 19, 2026 (its own feed refuses GitHub, so it comes through Google News)
def _sites(*ds):
    return "+(" + "+OR+".join("site:" + d for d in ds) + ")"
# AP, Yahoo and CTV's feeds refuse GitHub's servers (403/404), so AP and CTV come only through Google News.
WORLD_FEEDS = [
    ("BBC News", "https://feeds.bbci.co.uk/news/world/rss.xml"),
    ("NBC News", "https://feeds.nbcnews.com/nbcnews/public/world"),
    ("Sky News", "https://feeds.skynews.com/feeds/rss/world.xml"),
    ("DW", "https://rss.dw.com/xml/rss-en-world"),
    ("CBC News", "https://www.cbc.ca/webfeed/rss/rss-world"),
    ("NPR", "https://feeds.npr.org/1004/rss.xml"),
    ("CBS News", "https://www.cbsnews.com/latest/rss/world"),
    ("ABC News", "https://abcnews.go.com/abcnews/internationalheadlines"),
    ("Google News", "https://news.google.com/rss/search?q=world" + _sites("apnews.com", "cnn.com", "politico.com") + "+when:1d&hl=en-US&gl=US&ceid=US:en"),
]
TRUMP_FEEDS = [
    ("NBC News", "https://feeds.nbcnews.com/nbcnews/public/politics"),
    ("Sky News", "https://feeds.skynews.com/feeds/rss/us.xml"),
    ("NPR", "https://feeds.npr.org/1014/rss.xml"),
    ("CBS News", "https://www.cbsnews.com/latest/rss/politics"),
    ("ABC News", "https://abcnews.go.com/abcnews/politicsheadlines"),
    ("Politico", "https://rss.politico.com/politics-news.xml"),
    ("BBC News", "https://feeds.bbci.co.uk/news/world/us_and_canada/rss.xml"),
    ("CBC News", "https://www.cbc.ca/webfeed/rss/rss-world"),
    ("Google News", "https://news.google.com/rss/search?q=Trump" + _sites("apnews.com", "cnn.com", "politico.com") + "+when:1d&hl=en-US&gl=US&ceid=US:en"),
]
TRUMP = re.compile(r"\bTrump", re.I)

# Google News searches for the topic lists use the same free-to-read outlets
GN_SITES = _sites(*FREE_SITES)
def gnews(q, days=1):
    return ("Google News", "https://news.google.com/rss/search?q=" + q + GN_SITES + f"+when:{days}d&hl=en-US&gl=US&ceid=US:en")
# Gulf outlets, free with photos; they often report Saudi and Abraham Accords moves first (added Dec 17, 2026).
# Read for the topic lists only, not for the World or Trump lists. Al Arabiya, Israel Hayom and i24 refuse
# GitHub's servers or send a broken feed, so they come through the Google News searches instead (Dec 18, 2026).
GULF_FEEDS = [
    ("Arab News", "https://www.arabnews.com/rss.xml"),
    # One Google News search per outlet, so their stories are not crowded out of the big shared search (Dec 19, 2026).
    # Arab News and Al Arabiya refuse GitHub's servers; Yahoo News does too. Topic lists only.
    ("Google News", "https://news.google.com/rss/search?q=" + _sites("english.alarabiya.net") + "+when:2d&hl=en-US&gl=US&ceid=US:en"),
    ("Google News", "https://news.google.com/rss/search?q=" + _sites("arabnews.com") + "+when:2d&hl=en-US&gl=US&ceid=US:en"),
    ("Google News", "https://news.google.com/rss/search?q=" + _sites("yahoo.com") + "+when:1d&hl=en-US&gl=US&ceid=US:en"),    # Yahoo's news pages only, searched by subject, so more than the odd finance or lifestyle piece comes through (Dec 20, 2026).
    ("Google News", "https://news.google.com/rss/search?q=Trump+OR+Israel+OR+Iran+OR+Cuba+OR+Saudi+OR+Russia+OR+China+OR+Syria+OR+Turkey+site:yahoo.com/news+when:1d&hl=en-US&gl=US&ceid=US:en"),
    ("Google News", "https://news.google.com/rss/search?q=%22artificial+intelligence%22+OR+OpenAI+OR+%22Temple+Mount%22+OR+%22Abraham+Accords%22+site:yahoo.com/news+when:2d&hl=en-US&gl=US&ceid=US:en"),
]
ALL_FEEDS = FEEDS + WORLD_FEEDS + TRUMP_FEEDS + GULF_FEEDS
TOPICS = {
    "iran": (re.compile(r"\b(Iran\w*|Tehran|Hormuz|IRGC|Khamenei|Pezeshkian|Araghchi)\b", re.I),
             [gnews("Iran+war+OR+Hormuz+OR+Tehran")]),
    # Saudi / Gulf: Saudi Arabia and the Gulf states tied to the Abraham Accords and normalization.
    "saudi": (re.compile(r"\b(Saudi\w*|Riyadh|bin Salman|MBS|Abraham Accords|normali[sz]\w*|UAE|Emirat\w*|Abu Dhabi|Dubai|Qatar\w*|Doha|Bahrain\w*|Manama|Kuwait\w*|Oman\w*|Muscat|Gulf Cooperation Council|GCC|Gulf states?)\b", re.I),
              [gnews("Saudi+Arabia+Israel+OR+%22Abraham+Accords%22+OR+Riyadh+OR+UAE+OR+Qatar+OR+Bahrain", 2)]),
    # Cuba (added Dec 18, 2026): US pressure on Cuba, Guantanamo, the blockade and the exile ultimatum.
    "cuba": (re.compile(r"\b(Cuba\w*|Havana|Guant[aá]namo|D[ií]az-Canel|Ra[uú]l Castro)\b", re.I),
             [gnews("Cuba+Trump+OR+Havana+OR+Guantanamo+OR+%22Cuban+government%22", 2)]),
    # G7 (added Dec 23, 2026): the Group of Seven, its presidency, summits and any move to enlarge it. Rarer, so it reaches back 30 days.
    "g7": (re.compile(r"\b(G-?7|G-?8|G-?10|G-?20|Group of (Seven|Eight|Ten|Twenty|7|8|10|20))\b"),
           [gnews("G7+OR+%22Group+of+Seven%22+OR+%22G7+summit%22+OR+%22G7+presidency%22+OR+G20", 14)]),
    "turkey": (re.compile(r"\b(Turkey|T[uü]rkiye|Turkish|Ankara|Erdo[gğ]an|Fidan|Syria\w*|Damascus|al-Sharaa|Sharaa|Kurd\w*|SDF|PKK|Idlib|Aleppo|Golan)\b", re.I),
               [gnews("Turkey+Erdogan+OR+Syria+Damascus+OR+Sharaa", 2)]),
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


# ---- story pictures: the outlet's own picture, when its feed supplies one (shown from the outlet's server; never stored) ----
_MEDIA = "{http://search.yahoo.com/mrss/}"
_CONTENT = "{http://purl.org/rss/1.0/modules/content/}encoded"
_IMG_EXT = re.compile(r"\.(jpe?g|png|webp)(\?|$)", re.I)
_BAD_IMG = re.compile(r"(logo|favicon|sprite|pixel|1x1|spacer|blank|avatar|gravatar|feedburner|doubleclick|googleusercontent\.com/.*=s0-w\d{1,2}-)", re.I)

def _sharp(u):
    """The BBC's feed gives a 240-pixel picture; the same address with 976 is the full-width one."""
    return re.sub(r"^(https://ichef\.bbci\.co\.uk/(?:ace/(?:standard|ws)|news))/\d{2,3}/", r"\1/976/", u)

def _ok_image(u):
    u = html.unescape(str(u or "").strip())
    if u.startswith("//"):
        u = "https:" + u
    if u.startswith("http://"):
        u = "https://" + u[7:]
    if not u.startswith("https://") or len(u) > 600 or " " in u or _BAD_IMG.search(u):
        return ""
    return _sharp(u)

def feed_image(it):
    """The picture an RSS item carries: media:content / media:thumbnail (the widest), an image enclosure,
    or the first <img> in its description. Empty when it has none."""
    best, best_w = "", -1
    for el in list(it.iter(_MEDIA + "content")) + list(it.iter(_MEDIA + "thumbnail")):
        u = el.get("url") or ""
        typ = (el.get("type") or el.get("medium") or "").lower()
        if typ and "image" not in typ and not _IMG_EXT.search(u):
            continue
        u = _ok_image(u)
        if not u:
            continue
        try:
            w = int(float(el.get("width") or 0))
        except Exception:
            w = 0
        if w > best_w:
            best, best_w = u, w
    if best:
        return best
    for el in it.iter("enclosure"):
        u = el.get("url") or ""
        if "image" in (el.get("type") or "").lower() or _IMG_EXT.search(u):
            u = _ok_image(u)
            if u:
                return u
    for tag in ("description", _CONTENT):
        x = it.find(tag)
        m = re.search(r"<img[^>]+src=[\"']([^\"']+)[\"']", (x.text or "") if x is not None else "", re.I)
        if m:
            u = _ok_image(m.group(1))
            if u:
                return u
    return ""

_OG = re.compile(r"<meta[^>]+(?:property|name)=[\"'](?:og:image(?::secure_url)?|twitter:image)[\"'][^>]*content=[\"']([^\"']+)[\"']"
                 r"|<meta[^>]+content=[\"']([^\"']+)[\"'][^>]*(?:property|name)=[\"'](?:og:image(?::secure_url)?|twitter:image)[\"']", re.I)

def page_image(url):
    """The article's own share picture (og:image), read from the top of its page. Empty on any failure."""
    try:
        req = urllib.request.Request(url, headers={
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml;q=0.9,*/*;q=0.8", "Accept-Language": "en-US,en;q=0.9"})
        with urllib.request.urlopen(req, timeout=8) as r:
            head = r.read(300000).decode("utf-8", "replace")
        m = _OG.search(head)
        return _ok_image(m.group(1) or m.group(2)) if m else ""
    except Exception:
        return ""

def _ukey(u):
    return str(u or "").split("?")[0].rstrip("/").lower()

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


# Off-topic stories that reach a topic list on one keyword: sport, celebrities, travel features, and crime
# stories where a chatbot is only a detail (added Dec 20, 2026). Topic lists only.
TOPIC_NOISE = re.compile(r"\b(Baja|Rihanna|Kardashian|Taylor Swift|Chalamet|SNL|Saturday Night Live|box office|album|Netflix|Oscars?|Grammys?|"
                         r"red carpet|singing sands|mysterious sound|Chart of the Day|horoscope|quiz|"
                         r"suspect\w* (used|asked|consulted|searched)|home shooting)\b", re.I)
# Sport, on every list (set by Richard, Dec 22, 2026). A sports story that is really news is kept: an attack on fans,
# a boycott or ban, security, visas, a disaster, or anything about Trump.
SPORT = re.compile(r"\b(rally raid|Dakar Rally|Grand Prix|Formula (1|One)|F1|motor ?sport\w*|golf(er|ers|ing)?|tennis|cricket\w*|"
                   r"boxing(?! day)|boxer|wrestling|wrestler|WWE|UFC|FIFA|UEFA|World Cup|(Premier|Champions|Europa|Pro|Super) League|"
                   r"EuroLeague|EuroBasket|NBA|WNBA|NFL|NHL|MLB|MLS|tournament|championships?|play-?offs?|semi-?finals?|quarter-?finals?|"
                   r"Super Bowl|Stanley Cup|World Series|World Juniors|Olympics?|Paralympics?|Olympian\w*|hockey|basketball|baseball|"
                   r"football(er|ers)?|soccer|rugby|volleyball|handball|quarterback|touchdown|goalkeeper|midfielder|striker|"
                   r"coaching|head coach|exhibition game)\b", re.I)
SPORT_NEWS = re.compile(r"\b(Trump|attack\w*|kill\w*|dead|dies|died|deaths?|bomb\w*|terror\w*|shooting|shot|gunm[ae]n|missiles?|drones?|war|"
                        r"nuclear|hostages?|boycott\w*|ban|bans|banned|antisemit\w*|anti-semit\w*|protest\w*|riot\w*|sanction\w*|visas?|"
                        r"security|police|arrest\w*|crash\w*|collapse\w*|stampede|crush|earthquake|evacuat\w*|refugees?|asylum)\b", re.I)
SPORT_LINK = re.compile(r"/(sports?|olympics|football|soccer|hockey|nba|nfl|nhl|mlb)/", re.I)

def is_sport(title, link):
    return bool(SPORT.search(title) or SPORT_LINK.search(link)) and not SPORT_NEWS.search(title)

# Yahoo sections that are not news
YAHOO_SOFT = re.compile(r"^yahoo (lifestyle|life|sports?|entertainment|autos|style|movies|celebrity|creators|shopping|tech)\b", re.I)
NOT_TEMPLE = re.compile(r"Aqsa (Flood|Martyrs)|Al-Aqsa (Flood|Martyrs)|Tufan al-Aqsa", re.I)
NON_LATIN = re.compile(r"[\u0400-\u04FF\u0590-\u05FF\u0600-\u06FF\u4E00-\u9FFF]")

SOURCE_NAMES = {"the jerusalem post": "Jerusalem Post", "the times of israel": "Times of Israel",
                "associated press": "AP News", "ap": "AP News", "ap news": "AP News", "cnn": "CNN",
                "politico": "Politico", "nbc news": "NBC News", "cbs news": "CBS News", "abc news": "ABC News",
                "arab news": "Arab News", "al arabiya": "Al Arabiya", "al arabiya english": "Al Arabiya", "sky news": "Sky News", "dw": "DW", "dw news": "DW", "deutsche welle": "DW", "ctv news": "CTV News",
                "yahoo news": "Yahoo News", "cbc": "CBC News", "cbc news": "CBC News", "bbc": "BBC News", "bbc news": "BBC News"}
BLOCKED = re.compile(r"telegraph\.co\.uk|foxnews\.com|foxbusiness\.com|aljazeera\.com|theguardian\.com|reuters\.com|washingtonpost\.com|nytimes\.com|wsj\.com|bloomberg\.com|haaretz\.com", re.I)
BLOCKED_NAMES = {"the telegraph", "telegraph", "fox news", "fox business", "al jazeera", "the guardian", "guardian", "reuters", "the washington post", "washington post",
                 "the new york times", "new york times", "the wall street journal", "wall street journal", "bloomberg", "haaretz"}

FAILED = {}   # feed address -> why it could not be read (written to breaking.json as "feedsFailed")
def collect(feeds, must=None, skip=None, title_only=False, drop=None, per_source=None, max_days=None, max_gnews=None):
    items, seen = [], set()
    for source, url in feeds:
        try:
            root = ET.fromstring(fetch(url))
            if not any(True for _ in root.iter("item")):
                FAILED[url] = source + ": no items"
        except Exception as e:
            print(f"feed failed: {url}: {e}", file=sys.stderr)
            FAILED[url] = source + ": " + str(e)[:80]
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
            if is_sport(title, link):
                continue
            if skip and skip.search(title):
                continue
            seen.add(key)
            seen.add(tkey)
            src = "Jerusalem Post" if "jpost.com" in link else "Times of Israel" if "timesofisrael.com" in link else (gsrc or source)
            src = SOURCE_NAMES.get(src.strip().lower(), src.strip())
            if BLOCKED.search(link) or src.lower() in BLOCKED_NAMES:
                continue
            if YAHOO_SOFT.search(src):
                continue
            if src.lower().startswith("yahoo news"):
                src = "Yahoo News"   # Yahoo News UK, Canada, Australia and so on count as one outlet
            if title_only and must is not TOPICS["temple"][0] and TOPIC_NOISE.search(title):
                continue
            if len(summary) > 240:
                summary = summary[:237].rsplit(" ", 1)[0] + "…"
            entry = {"title": title, "url": link, "source": src,
                     "published": t.astimezone(datetime.timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"),
                     "summary": summary}
            img = "" if gnews else feed_image(it)
            if img:
                entry["image"] = img
            items.append(entry)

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
    if max_gnews is not None:  # Google News links carry no photo: keep only the newest few in this list
        out, n = [], 0
        for it in items:
            if "news.google.com" in it["url"]:
                if n >= max_gnews:
                    continue
                n += 1
            out.append(it)
        items = out
    return limit_stories(items)

now = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")
out = {"updated": now, "items": collect(FEEDS, ISRAEL, SOFT), "world": collect(WORLD_FEEDS, per_source=2, max_gnews=2), "trump": collect(TRUMP_FEEDS, TRUMP, per_source=2, max_gnews=2)}
for k, (rx, extra) in TOPICS.items():
    out[k] = collect(ALL_FEEDS + extra, rx, None if k == "temple" else SOFT, title_only=True,
                     drop=NOT_TEMPLE if k == "temple" else None, per_source=3 if k in ("temple", "g7") else 2,
                     max_days=30 if k in ("temple", "g7") else 7)
LISTS = ("items", "world", "trump") + tuple(TOPICS)

def _tkey(t):
    """A headline without case or punctuation, to tell that two links carry the same story."""
    return re.sub(r"\W+", " ", str(t or "").lower()).strip()

# ---- the Temple Mount list is the longer record (set by Richard, Dec 31, 2026) ----
# Temple stories are rare and the feeds drop them within a day or two, so stories already on the list stay for 30 days.
def keep_temple(new, old, days=30):
    cut = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=days)).isoformat(timespec="seconds").replace("+00:00", "Z")
    have = {str(i.get("url") or "").rstrip("/").lower() for i in new} | {_tkey(i.get("title")) for i in new}
    kept = list(new)
    for i in old or []:
        t = str(i.get("title") or "")
        u = str(i.get("url") or "").rstrip("/").lower()
        if not t or not u or str(i.get("published") or "") < cut or u in have or _tkey(t) in have:
            continue
        if not TOPICS["temple"][0].search(t) or NOT_TEMPLE.search(t):   # e.g. another story that a scan's comment led with
            continue
        have |= {u, _tkey(t)}
        kept.append(i)
    kept.sort(key=lambda x: str(x.get("published") or ""), reverse=True)
    return limit_stories(kept)

def temple_in_israel(items, temple, hours=24):
    """Temple Mount news is Israel news too: each Temple story of the last day holds a place on the Israel list."""
    cut = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(hours=hours)).isoformat(timespec="seconds").replace("+00:00", "Z")
    names = lambda i: {str(i.get("url") or "").rstrip("/").lower(), _tkey(i.get("title"))}
    fresh = [i for i in temple if str(i.get("published") or "") >= cut][:4]
    want = set().union(*[names(i) for i in fresh]) if fresh else set()
    out_ = list(items)
    for i in fresh:
        if any(names(i) & names(j) for j in out_):
            continue
        if len(out_) >= KEEP:   # the oldest ordinary story makes room; the lead story is never the one to go
            spare = [n for n in range(1, len(out_)) if not (names(out_[n]) & want)]
            if not spare:
                continue
            out_.pop(min(spare, key=lambda n: str(out_[n].get("published") or "")))
        at = next((n for n in range(1, len(out_)) if str(out_[n].get("published") or "") < str(i.get("published") or "")), len(out_))
        out_.insert(at, dict(i))
    return out_

try:
    out["temple"] = keep_temple(out["temple"], json.load(open("breaking.json")).get("temple"))
except Exception as e:
    print("temple record: %s" % e, file=sys.stderr)

# ---- top story: the weightiest recent story with a picture leads each list (set by Richard, Dec 19, 2026) ----
# The app and website show the first pictured story as the "Top story", so a feature piece that happens
# to be newest is not allowed to lead. The rest of the list stays newest-first.
HARD_NEWS = re.compile(r"\b(war|wars|attack\w*|strike[sd]?|airstrike\w*|missile\w*|drone\w*|bomb\w*|kill\w*|dead|deaths?|dies|"
                       r"shoot\w*|shot|massacre|hostage\w*|invad\w*|invasion|troops|military|army|navy|nuclear|ceasefire|truce|"
                       r"protest\w*|riot\w*|unrest|coup|crackdown|emergency|evacuat\w*|earthquake|quake|tsunami|hurricane|cyclone|"
                       r"flood\w*|wildfire\w*|eruption|crash\w*|explosion|blast|sanction\w*|tariff\w*|election\w*|vote[sd]?|"
                       r"president|prime minister|pm|parliament|government|congress|senate|supreme court|veto\w*|impeach\w*|"
                       r"resign\w*|arrest\w*|indict\w*|charged|treaty|accord|deal|summit|talks|peace|normali[sz]ation|"
                       r"un|nato)\b", re.I)
SOFT_NEWS = re.compile(r"\b(hik\w+|boom|trend\w*|lifestyle|travel\w*|touris\w+|holiday\w*|recipe\w*|fashion|celebrit\w+|star|stars|"
                       r"film|movie\w*|screening\w*|music|album|singer|actor|actress|tv|series|review|quiz|in pictures|photos?|"
                       r"watch|video|sport\w*|football|soccer|cricket|tennis|golf|chess|olympic\w*|match|league|cup|"
                       r"how|why|what it's like|meet the|inside the|family|families|love|wedding|pets?|dogs?|cats?|zoo|"
                       r"superpower|festival|christmas|museum|art|artist\w*|book|author|diet|fitness|health tips)\b", re.I)

def weight(it):
    t = str(it.get("title") or "")
    w = 2 * min(3, len(set(m.lower() for m in HARD_NEWS.findall(t)))) - 3 * len(SOFT_NEWS.findall(t))
    w += 3 * len(it.get("also") or [])          # carried by several outlets = a big story
    try:
        age = (datetime.datetime.now(datetime.timezone.utc)
               - datetime.datetime.fromisoformat(it["published"].replace("Z", "+00:00"))).total_seconds() / 3600
    except Exception:
        age = 12
    return w - 0.4 * max(age, 0), age

def lead_first(items):
    """Put the weightiest pictured story of the last 12 hours at the front of the list."""
    best, score = None, None
    for it in items:
        if not it.get("image"):
            continue
        sc, age = weight(it)
        if age <= 12 and (score is None or sc > score):
            best, score = it, sc
    if best is None or items[0] is best:
        return items
    return [best] + [i for i in items if i is not best]
if not (out["items"] or out["world"] or out["trump"]):
    print("no items fetched; keeping the old file", file=sys.stderr)
    sys.exit(1)

# ---- fill in pictures the feeds did not carry, a few per run, remembering what earlier runs found ----
try:
    _old = json.load(open("breaking.json"))
except Exception:
    _old = {}
_known = {}   # article address -> picture ("" = looked and found none)
for k in LISTS:
    for it in _old.get(k) or []:
        if it.get("image"):
            _known[_ukey(it.get("url"))] = _sharp(it["image"])
for u, v in (_old.get("images") or {}).items():
    _known[_ukey(u)] = _sharp(str(v))
for u in _old.get("noImage") or []:
    _known.setdefault(_ukey(u), "")
try:   # pictures the scans looked up for stories this job cannot reach (Times of Israel, AP, Google News links)
    for u, v in (json.load(open("pics.json")).get("pics") or {}).items():
        v = _ok_image(v)
        if v:
            _known[_ukey(u)] = v
except Exception:
    pass
_budget = [20]   # page look-ups per run, so a run stays quick
def _picture_for(url):
    key = _ukey(url)
    if key in _known:
        return _known[key]
    if _budget[0] <= 0 or "news.google.com" in url or "timesofisrael.com" in url:  # Google links are redirects; ToI blocks GitHub
        return None
    _budget[0] -= 1
    _known[key] = page_image(url)
    return _known[key]
_miss = set()
for n in (6, KEEP):   # the first few stories of each list matter most; then the rest, while look-ups remain
  for k in LISTS:
    for it in out[k][:n]:
        if not it.get("image"):
            img = _picture_for(it["url"])
            if img:
                it["image"] = img
            elif img == "":
                _miss.add(_ukey(it["url"]))
try:   # pictures for the scans' own stories (data.json), newest first, matched by article address
    heads = [h for h in json.load(open("data.json")).get("headlines", []) if str(h.get("url") or "").startswith("https://")]
    heads.sort(key=lambda h: str(h.get("at") or ""), reverse=True)
    feed_pics = {_ukey(it["url"]): it["image"] for k in LISTS for it in out[k] if it.get("image")}
    pics = {}
    for h in heads[:60]:
        key = _ukey(h["url"])
        img = feed_pics.get(key) or _picture_for(h["url"])
        if img:
            pics[key] = img
        elif img == "":
            _miss.add(key)
    if pics:
        out["images"] = pics
except Exception as e:
    print("scan pictures: %s" % e, file=sys.stderr)
if _miss:
    out["noImage"] = sorted(_miss)[:200]
for k in LISTS:   # a story with a picture goes ahead of an unpictured one about as new
    out[k] = pictures_first(out[k])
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
        tabs = ("israel", "world", "trump", "g7", "iran", "saudi", "turkey", "cuba", "temple", "ruchina", "ai")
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
                    h = known.get(key, {})
                    # the same story can also arrive by another link (Google News), so the headline is compared too (Dec 23, 2026)
                    names = {_tkey(l["title"]), _tkey(h.get("headline"))} - {""}
                    twin = [it for it in out.get(lk, []) if str(it.get("url") or "").rstrip("/").lower() == key or _tkey(it.get("title")) in names]
                    rest = [it for it in out.get(lk, []) if not any(it is t for t in twin)]
                    same = [it for it in twin if str(it.get("url") or "").rstrip("/").lower() == key]
                    top = same[0] if same else {"title": l["title"] or str(h.get("headline") or ""), "url": l["url"],
                                                "source": l["source"] or str(h.get("source") or ""),
                                                "published": h.get("published") or h.get("at") or c.get("at"),
                                                "summary": str(h.get("summary") or "")[:240]}
                    if not top.get("image") and (out.get("images") or {}).get(_ukey(top["url"])):
                        top["image"] = out["images"][_ukey(top["url"])]
                    out[lk] = ([top] + rest)[:KEEP]
except Exception:
    pass
out["items"] = temple_in_israel(out.get("items") or [], out.get("temple") or [])   # after the comments, so nothing pushes it off again
try:  # "this week so far" (week.json, rewritten by each morning scan); dropped when older than 8 days
    w = json.load(open("week.json"))
    at = datetime.datetime.fromisoformat(str(w.get("at", "")).replace("Z", "+00:00"))
    if str(w.get("text") or "").strip() and (datetime.datetime.now(datetime.timezone.utc) - at).total_seconds() < 8 * 86400:
        out["week"] = {"at": w.get("at"), "weekOf": str(w.get("weekOf") or "")[:80], "title": "This week so far", "text": str(w["text"])[:6000]}
except Exception:
    pass

# Plain download with our own Accept header (the news fetch above asks for RSS, which makes some APIs answer in XML).
def _get(url, accept="*/*"):
    req = urllib.request.Request(url, headers={"User-Agent": "ProphecyScanner/1.0 (github.com/richardjallinson/prophecy-scanner)", "Accept": accept})
    with urllib.request.urlopen(req, timeout=15) as r:
        return r.read()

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

def _centre(geo):
    """Rough centre of a GeoJSON Polygon/MultiPolygon as (lon, lat)."""
    pts = []
    def walk(c):
        if isinstance(c, list) and len(c) >= 2 and all(isinstance(v, (int, float)) for v in c[:2]):
            pts.append(c)
        elif isinstance(c, list):
            for x in c:
                walk(x)
    walk((geo or {}).get("coordinates"))
    if not pts:
        return None
    return (round(sum(p[0] for p in pts) / len(pts), 3), round(sum(p[1] for p in pts) / len(pts), 3))

def _track(url):
    """A cyclone's path as [[lon, lat], ...], oldest first, from its GDACS geometry file.
    GDACS marks each track position with a small polygon whose Class is "Point_Polygon_Point_<n>"; the path joins
    their centres in order of n. Any line features are used if they give a longer path."""
    try:
        g = json.loads(_get(url, "application/json"))
    except Exception:
        return []
    numbered, lines = [], []
    for f in g.get("features") or []:
        geo = f.get("geometry") or {}
        props = f.get("properties") or {}
        cls = str(props.get("Class") or props.get("class") or "")
        if "cone" in cls.lower():
            continue
        m = re.match(r"Point_Polygon_Point_(\d+)$", cls)
        if m:
            c = _centre(geo) if geo.get("type") != "Point" else tuple((geo.get("coordinates") or [None, None])[:2])
            if c and c[0] is not None:
                numbered.append((int(m.group(1)), [round(float(c[0]), 2), round(float(c[1]), 2)]))
            continue
        if geo.get("type") == "LineString":
            lines.append(geo.get("coordinates") or [])
        elif geo.get("type") == "MultiLineString":
            lines.extend(geo.get("coordinates") or [])
    best = [p for _, p in sorted(numbered)]
    for ln in lines:
        pts = [[round(float(c[0]), 2), round(float(c[1]), 2)] for c in (ln or []) if isinstance(c, list) and len(c) >= 2]
        if len(pts) > len(best):
            best = pts
    return _thin(best)

def hazards(days=30):
    today = datetime.datetime.now(datetime.timezone.utc).date()
    start = today - datetime.timedelta(days=days)
    url = ("https://www.gdacs.org/gdacsapi/api/events/geteventlist/SEARCH?eventlist=TC;FL;DR"
           "&fromdate=%s&todate=%s&alertlevel=red;orange;green" % (start.isoformat(), (today + datetime.timedelta(days=1)).isoformat()))
    feats = json.loads(_get(url, "application/json")).get("features") or []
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
    out.setdefault("feedErrors", []).append("gdacs: %s" % str(e)[:200])
    try:
        prev = json.load(open("breaking.json"))
        if prev.get("hazards"):
            out["hazards"] = prev["hazards"]
            out["hazardsAt"] = prev.get("hazardsAt")
    except Exception:
        pass

# ---- live unrest for the map (set by Richard, Dec 19, 2026): riots and big protests in the headlines ----
# A headline in any list that names a riot, uprising or large protest and a country is pinned on the map as
# "Unrest" at that country's centre, at once, without waiting for the next scan. One pin per country (the newest).
UNREST_WORDS = re.compile(r"\b(riot\w*|rioters?|protest(s|ers|ors)?|demonstrat(ion|ions|ors)|unrest|uprising|tear ?gas|"
                          r"water cannons?|curfew|clash(es|ed)? with police|general strike|looting|insurrection|"
                          r"defy (a )?ban\w* on protest\w*)\b", re.I)
UNREST_SKIP = re.compile(r"\b(diplomatic protest|lodged? a protest|protested (the|a) (call|decision|ruling|penalty)|"
                         r"in protest at the|football|soccer|match|fans)\b", re.I)
_DEMONYMS = {"France": ["French", "Paris"], "United Kingdom": ["British", "UK", "Britain", "England", "London"],
             "United States of America": ["US", "U.S.", "American", "Washington", "New England", "New Mexico", "Atlanta",
                                          "New York", "Los Angeles", "Chicago", "Minneapolis", "Portland"], "Germany": ["German", "Berlin"],
             "Israel": ["Israeli", "Tel Aviv", "Jerusalem"], "Iran": ["Iranian", "Tehran"], "Turkey": ["Turkish", "Türkiye", "Istanbul", "Ankara"],
             "Russia": ["Russian", "Moscow"], "China": ["Chinese", "Beijing", "Hong Kong"], "Serbia": ["Serbian", "Belgrade"],
             "Georgia": ["Georgian", "Tbilisi"], "Kenya": ["Kenyan", "Nairobi"], "Pakistan": ["Pakistani"], "India": ["Indian"],
             "Bangladesh": ["Bangladeshi", "Dhaka"], "Indonesia": ["Indonesian", "Jakarta"], "Spain": ["Spanish"], "Italy": ["Italian"],
             "Greece": ["Greek", "Athens"], "Netherlands": ["Dutch"], "Belgium": ["Belgian"], "Mexico": ["Mexican"],
             "Brazil": ["Brazilian"], "Argentina": ["Argentine", "Argentinian"], "Venezuela": ["Venezuelan", "Caracas"],
             "Cuba": ["Cuban", "Havana"], "Egypt": ["Egyptian", "Cairo"], "Jordan": ["Jordanian", "Amman"], "Lebanon": ["Lebanese", "Beirut"],
             "Syria": ["Syrian", "Damascus"], "Iraq": ["Iraqi", "Baghdad"], "Palestine": ["West Bank", "Palestinian"],
             "South Korea": ["South Korean", "Seoul"], "Japan": ["Japanese"], "Canada": ["Canadian"], "Australia": ["Australian"],
             "Nigeria": ["Nigerian"], "South Africa": ["South African"], "Ukraine": ["Ukrainian", "Kyiv"], "Poland": ["Polish"],
             "Hungary": ["Hungarian", "Budapest"], "Romania": ["Romanian"], "Bolivia": ["Bolivian"], "Peru": ["Peruvian"],
             "Colombia": ["Colombian"], "Chile": ["Chilean"], "Ecuador": ["Ecuadorian"], "Nepal": ["Nepali", "Nepalese", "Kathmandu"],
             "Sri Lanka": ["Sri Lankan"], "Philippines": ["Filipino", "Manila"], "Thailand": ["Thai", "Bangkok"],
             "Morocco": ["Moroccan"], "Tunisia": ["Tunisian"], "Algeria": ["Algerian"], "Libya": ["Libyan"]}

def _countries():
    try:
        w = json.load(open("world.json"))
    except Exception:
        return []
    out = []
    for f in w.get("features") or []:
        p = f.get("properties") or {}
        n = p.get("n")
        if not n or p.get("x") is None:
            continue
        names = [n] + [a for a in (p.get("a") or []) if len(a) > 4 and not a.endswith(".")] + _DEMONYMS.get(n, [])
        pats = [re.compile(r"(?<![\w.])" + re.escape(x) + r"(?![\w])", 0 if x.isupper() else re.I) for x in names]
        out.append((n, pats, float(p["y"]), float(p["x"])))
    out.sort(key=lambda c: -len(c[0]))
    return out

_US_GEORGIA = re.compile(r"\b(Atlanta|Savannah|Augusta|Athens, Georgia|Kemp|ICE|sheriff|governor|state troopers?)\b")
_NOT_PLACES = re.compile(r"\b(Michael|Jim|Vernon|Bella) Jordan\b", re.I)

def _unrest_country(title, countries):
    """The country a headline's unrest is in. A place that follows "in", "across", "near" and so on wins
    ("protesters rally in London over US strikes" is the UK); otherwise the first country named."""
    t = _NOT_PLACES.sub(lambda m: " " * len(m.group()), title)
    us_georgia = bool(_US_GEORGIA.search(t))
    found = []
    for c in countries:
        for p in c[1]:
            for m in p.finditer(t):
                if c[0] == "Georgia" and us_georgia:
                    continue
                located = re.search(r"\b(in|across|at|near|outside|through|throughout|around)\s+(the\s+|central\s+|downtown\s+)?$", t[:m.start()], re.I)
                found.append((m.start(), m.end(), bool(located), c))
    # "England" inside "New England", or "Mexico" inside "New Mexico", is not a separate place
    found = [f for f in found if not any(g[0] <= f[0] and f[1] <= g[1] and g[1] - g[0] > f[1] - f[0] for g in found)]
    if not found:
        return None
    return min(found, key=lambda f: (not f[2], f[0]))[3]

def unrest_pins(hours=48):
    cut = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(hours=hours)
    countries = _countries()
    seen, pins = set(), {}
    for k in LISTS:
        for it in out.get(k) or []:
            u = it.get("url") or ""
            t = it.get("title") or ""
            if u in seen or not UNREST_WORDS.search(t) or UNREST_SKIP.search(t):
                continue
            seen.add(u)
            try:
                when = datetime.datetime.fromisoformat(str(it.get("published")).replace("Z", "+00:00"))
            except Exception:
                continue
            if when < cut:
                continue
            hit = _unrest_country(t, countries)
            if not hit:
                continue
            name, _, lat, lon = hit
            prev = pins.get(name)
            if prev and prev["at"] >= it["published"]:
                continue
            pins[name] = {"id": "unrest-" + hashlib.sha1(u.encode()).hexdigest()[:12], "category": "Unrest",
                          "headline": t[:240], "summary": str(it.get("summary") or "")[:300],
                          "place": name if name != "United States of America" else "United States",
                          "lat": round(lat, 3), "lon": round(lon, 3), "at": it["published"], "from": it["published"],
                          "url": u[:400], "source": (it.get("source") or "News") + " (live)"}
    return sorted(pins.values(), key=lambda x: x["at"], reverse=True)[:20]

try:
    _up = unrest_pins()
    if _up:
        out["hazards"] = [h for h in (out.get("hazards") or []) if h.get("category") != "Unrest"] + _up
except Exception as e:
    print("unrest pins: %s" % e, file=sys.stderr)

# ---- live warnings for the map: severe weather (US National Weather Service, MeteoAlarm Europe), tsunamis (NOAA) ----

def _warn_kind(event):
    e = event.lower()
    if "flood" in e:
        return "Flooding"
    if "fire" in e or "red flag" in e:
        return "Fire"
    return "Weather"

def nws_warnings():
    j = json.loads(_get("https://api.weather.gov/alerts/active?status=actual&message_type=alert,update&severity=Extreme", "application/geo+json"))
    seen, out = set(), []
    for f in j.get("features") or []:
        p = f.get("properties") or {}
        c = _centre(f.get("geometry"))
        if not c:
            continue
        event = str(p.get("event") or "").strip()
        if not event or "test" in event.lower():
            continue
        key = (event, round(c[0]), round(c[1]))
        if key in seen:
            continue
        seen.add(key)
        area = str(p.get("areaDesc") or "").split(";")[0].strip()
        out.append({"id": "nws-" + str(p.get("id") or f.get("id") or len(out))[-40:], "category": _warn_kind(event), "warning": True,
                    "headline": (event + (" · " + area if area else ""))[:200], "summary": str(p.get("headline") or "")[:300],
                    "place": (area + ", United States") if area else "United States", "lon": c[0], "lat": c[1],
                    "at": str(p.get("sent") or p.get("effective") or ""), "until": str(p.get("expires") or p.get("ends") or ""),
                    "url": "https://alerts.weather.gov/", "source": "US National Weather Service (live)"})
    return out[:25]

# MeteoAlarm countries (Europe and Israel) with a rough centre for the pin. [lon, lat]
METEOALARM = {"israel": [34.9, 31.4], "greece": [22.6, 39.1], "cyprus": [33.2, 35.0], "italy": [12.6, 42.8], "spain": [-3.7, 40.2],
              "portugal": [-8.2, 39.6], "france": [2.4, 46.6], "germany": [10.4, 51.2], "united-kingdom": [-2.0, 53.5],
              "netherlands": [5.3, 52.2], "belgium": [4.5, 50.6], "austria": [14.5, 47.6], "switzerland": [8.2, 46.8],
              "poland": [19.4, 52.0], "czechia": [15.5, 49.8], "romania": [25.0, 45.9], "bulgaria": [25.5, 42.7],
              "serbia": [20.9, 44.0], "croatia": [16.4, 45.1], "hungary": [19.5, 47.2], "ukraine": [31.2, 49.0],
              "norway": [9.0, 61.0], "sweden": [16.0, 62.0], "finland": [26.0, 63.0], "denmark": [9.5, 56.0], "ireland": [-8.0, 53.3]}
_CAP = "{urn:oasis:names:tc:emergency:cap:1.2}"
_ATOM = "{http://www.w3.org/2005/Atom}"

def meteoalarm_warnings():
    out = []
    now = datetime.datetime.now(datetime.timezone.utc)
    for country, (lon, lat) in METEOALARM.items():
        try:
            root = ET.fromstring(_get("https://feeds.meteoalarm.org/feeds/meteoalarm-legacy-atom-" + country, "application/atom+xml"))
        except Exception:
            continue
        best = None
        for e in root.iter(_ATOM + "entry"):
            sev = (e.findtext(_CAP + "severity") or "").strip()
            if sev != "Extreme":
                continue
            exp = (e.findtext(_CAP + "expires") or "").strip()
            try:
                if exp and datetime.datetime.fromisoformat(exp.replace("Z", "+00:00")) < now:
                    continue
            except Exception:
                pass
            event = (e.findtext(_CAP + "event") or e.findtext(_ATOM + "title") or "").strip()
            area = (e.findtext(_CAP + "areaDesc") or "").strip()
            sent = (e.findtext(_CAP + "sent") or e.findtext(_ATOM + "updated") or "").strip()
            best = best or {"event": event, "area": area, "sent": sent, "exp": exp}
        if best:
            name = country.replace("-", " ").title()
            out.append({"id": "meteoalarm-" + country, "category": _warn_kind(best["event"]), "warning": True,
                        "headline": ("Red warning: " + (best["event"] or "severe weather") + " · " + (best["area"] or name))[:200],
                        "summary": "Highest level of warning from the national weather service.", "place": ((best["area"] + ", ") if best["area"] else "") + name,
                        "lon": lon, "lat": lat, "at": best["sent"], "until": best["exp"],
                        "url": "https://meteoalarm.org/", "source": "MeteoAlarm (live)"})
    return out

def _tsunami_level(title, text):
    """"warning", "advisory", "watch" or "threat" when a bulletin says one is in force; otherwise None.
    The name "Tsunami Warning Center" is not a warning, and a cancelled warning is over."""
    text = re.sub(r"\s+", " ", html.unescape(text).lower())
    text = re.sub(r"tsunami warning (cent(er|re)s?|system)", " ", text)
    if re.search(r"\btest\b", title.lower()):
        return None
    if re.search(r"\bcancel", text) and not re.search(r"\b(remains?|still|continues?) in effect\b", text):
        return None
    m = re.search(r"category: ?(warning|advisory|watch)\b", text)   # the bulletin's own label settles it
    if m:
        return m.group(1)
    if re.search(r"\bno (tsunami )?(threat|danger|warning|advisory|watch)\b|\bnot expected\b|information statement", text):
        return None
    return next((w for w in ("warning", "advisory", "watch", "threat") if ("tsunami " + w) in text), None)

def tsunami_warnings():
    out, seen = [], set()
    now = datetime.datetime.now(datetime.timezone.utc)
    for code in ("PAAQ", "PHEB"):
        try:
            root = ET.fromstring(_get("https://www.tsunami.gov/events/xml/%sAtom.xml" % code, "application/atom+xml"))
        except Exception:
            continue
        for e in root.iter(_ATOM + "entry"):
            title = (e.findtext(_ATOM + "title") or "").strip()
            summ = re.sub(r"<[^>]+>", " ", ET.tostring(e.find(_ATOM + "summary"), encoding="unicode") if e.find(_ATOM + "summary") is not None else "")
            text = (title + " " + summ).lower()
            level = _tsunami_level(title, text)
            if not level:
                continue
            upd = (e.findtext(_ATOM + "updated") or "").strip()
            try:
                if (now - datetime.datetime.fromisoformat(upd.replace("Z", "+00:00"))).total_seconds() > 3 * 86400:
                    continue
            except Exception:
                continue
            try:
                lat = float((e.findtext("{http://www.w3.org/2003/01/geo/wgs84_pos#}lat") or "").strip().rstrip("."))
                lon = float((e.findtext("{http://www.w3.org/2003/01/geo/wgs84_pos#}long") or "").strip().rstrip("."))
            except Exception:
                continue
            key = (round(lat), round(lon), level)
            if key in seen:  # both warning centres often carry the same event
                continue
            seen.add(key)
            link = ""
            for l in e.findall(_ATOM + "link"):
                h = l.get("href") or ""
                if h.endswith(".txt") or "events" in h:
                    link = h
                    break
            out.append({"id": "tsunami-" + code + "-" + upd, "category": "Tsunami", "warning": True,
                        "headline": ("Tsunami " + level + " · " + title)[:200], "summary": "", "place": title[:120],
                        "lon": round(lon, 3), "lat": round(lat, 3), "at": upd, "url": link or "https://www.tsunami.gov/",
                        "source": "US Tsunami Warning Center (live)"})
    return out

def space_weather():
    """The strongest solar storm level today (NOAA scales). Only strong ones (level 3+) are kept."""
    j = json.loads(_get("https://services.swpc.noaa.gov/products/noaa-scales.json", "application/json"))
    best = None
    for day in ("0", "-1"):
        d = j.get(day) if isinstance(j, dict) else None
        if not isinstance(d, dict):
            continue
        for k, name in (("G", "geomagnetic storm"), ("S", "solar radiation storm"), ("R", "radio blackout from a solar flare")):
            v = d.get(k) or {}
            try:
                n = int(str(v.get("Scale") if isinstance(v, dict) else v).strip())
            except Exception:
                continue
            if n >= 3 and (best is None or n > best[1]):
                best = (k, n, name, day)
    if not best:
        return None
    word = {3: "Strong", 4: "Severe", 5: "Extreme"}.get(best[1], "Strong")
    return {"scale": best[0] + str(best[1]), "level": best[1], "at": now,
            "text": "%s %s (%s%d) %s" % (word, best[2], best[0], best[1], "today" if best[3] == "0" else "in the last day"),
            "url": "https://www.swpc.noaa.gov/"}

warn = []
for fn in (nws_warnings, meteoalarm_warnings, tsunami_warnings):
    try:
        warn += fn()
    except Exception as e:
        print("warnings %s: %s" % (fn.__name__, e), file=sys.stderr)
        out.setdefault("feedErrors", []).append("%s: %s" % (fn.__name__, str(e)[:200]))
out["warnings"] = warn
try:
    sp = space_weather()
    if sp:
        out["space"] = sp
except Exception as e:
    print("space weather: %s" % e, file=sys.stderr)
    out.setdefault("feedErrors", []).append("space: %s" % str(e)[:200])
out["checked"] = now  # when this check ran, shown as "updated X min ago"
if FAILED:   # which feeds could not be read this run (for checking the feed list; the pages ignore it)
    out["feedsFailed"] = [k + " | " + v for k, v in sorted(FAILED.items())][:40]
for _k in ("world", "trump"):   # the topic lists stay newest-first: every story there is on topic
    if out.get(_k):
        out[_k] = lead_first(out[_k])
json.dump(out, sys.stdout, ensure_ascii=False, indent=1)
