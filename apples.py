import json
import os
import random
import urllib.request

from flask import Flask, redirect, render_template_string, request, send_from_directory, url_for

from g import GAME_HTML
from pag import HOME_HTML
from res import RESULTS_HTML

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
RANDOM_SUMMARY_URL = "https://en.wikipedia.org/api/rest_v1/page/random/summary"

BACKUP_FACTS = [
    {"title": "Venus", "extract": "A single day on Venus is longer than an entire year on Venus."},
    {"title": "Octopus", "extract": "Octopuses have three hearts, nine brains, and blue copper-based blood."},
    {"title": "Honey", "extract": "Natural honey never spoils; edible 3,000-year-old honey has been found in ancient Egyptian tombs."},
    {"title": "Space", "extract": "Because there is no atmosphere in space, sound waves cannot travel and space is completely silent."},
    {"title": "Bengaluru", "extract": "Bengaluru sits at an elevation of over 900 meters (3,000 ft) above sea level, giving it a mild climate year-round."},
]



app = Flask(__name__)


@app.route("/dod.png")
def logo():
    return send_from_directory(BASE_DIR, "dod.png")


# === TESCA_PWA_START ===
import io
from flask import Response
try:
    from PIL import Image
except ImportError:
    Image = None

def _make_tesca_png(size):
    logo_path = os.path.join(BASE_DIR, "dod.png")
    if Image and os.path.exists(logo_path):
        img = Image.open(logo_path).convert("RGBA")
        # Add subtle padding (12%) so maskable Android/iOS home screen icons don't clip edges
        canvas = Image.new("RGBA", (size, size), (255, 255, 255, 255))
        inner = int(size * 0.76)
        img = img.resize((inner, inner), Image.Resampling.LANCZOS)
        offset = (size - inner) // 2
        canvas.paste(img, (offset, offset), img)
        buf = io.BytesIO()
        canvas.save(buf, format="PNG")
        return buf.getvalue()
    with open(logo_path, "rb") as f:
        return f.read()

@app.route("/icon-192.png")
def pwa_icon_192():
    return Response(_make_tesca_png(192), mimetype="image/png")

@app.route("/icon-512.png")
def pwa_icon_512():
    return Response(_make_tesca_png(512), mimetype="image/png")

@app.route("/manifest.json")
def pwa_manifest():
    return {
        "id": "/",
        "name": "Tesca Search",
        "short_name": "Tesca",
        "description": "Fast, ad-free hybrid search engine & Tesca Space arcade.",
        "start_url": "/",
        "scope": "/",
        "display": "standalone",
        "background_color": "#0f172a",
        "theme_color": "#14b8a6",
        "icons": [
            {"src": "/icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any"},
            {"src": "/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any maskable"}
        ]
    }

@app.route("/sw.js")
def pwa_sw():
    sw_js = """const CACHE = "tesca-pwa-v4";
self.addEventListener("install", e => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(["/", "/manifest.json", "/icon-192.png", "/icon-512.png"])));
  self.skipWaiting();
});
self.addEventListener("activate", e => e.waitUntil(self.clients.claim()));
self.addEventListener("fetch", e => {
  if (e.request.method !== "GET") return;
  e.respondWith(fetch(e.request).catch(() => caches.match(e.request)));
});"""
    return Response(sw_js, mimetype="application/javascript")

@app.after_request
def inject_pwa_tags(response):
    if response.content_type and "text/html" in response.content_type:
        html = response.get_data(as_text=True)
        if "/manifest.json" not in html:
            pwa_snippet = """<link rel="manifest" href="/manifest.json">
<link rel="icon" type="image/png" sizes="192x192" href="/icon-192.png">
<link rel="apple-touch-icon" sizes="192x192" href="/icon-192.png">
<meta name="theme-color" content="#14b8a6">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="Tesca">
<script>
if ("serviceWorker" in navigator) {
  window.addEventListener("load", () => navigator.serviceWorker.register("/sw.js").catch(() => {}));
}
let _tescaPrompt = null;
window.addEventListener("beforeinstallprompt", e => {
  e.preventDefault();
  _tescaPrompt = e;
  if (document.getElementById("tescaInstallBtn")) return;
  const btn = document.createElement("button");
  btn.id = "tescaInstallBtn";
  btn.textContent = "Install Tesca App";
  btn.style.cssText = "position:fixed;right:18px;bottom:18px;z-index:9997;background:#0f172a;color:#14b8a6;border:1.5px solid #14b8a6;border-radius:999px;padding:10px 18px;font-weight:800;font-size:.86rem;cursor:pointer;box-shadow:0 8px 24px rgba(0,0,0,.35)";
  btn.onclick = async () => {
    if (!_tescaPrompt) return;
    _tescaPrompt.prompt();
    await _tescaPrompt.userChoice;
    _tescaPrompt = null;
    btn.remove();
  };
  document.body.appendChild(btn);
});
</script>"""
            html = html.replace("</head>", pwa_snippet + """
\n</head>""", 1) if "</head>" in html else (html + pwa_snippet)
            response.set_data(html)
    return response

# === TESCA_PWA_END ===

@app.route("/")
def home():
    return render_template_string(HOME_HTML)


@app.route("/search")
def search():
    q = request.args.get("q", "").strip()
    if not q:
        return redirect(url_for("home"))
    lucky = bool(request.args.get("lucky"))
    return render_template_string(RESULTS_HTML, q=q, lucky=lucky)


@app.route("/game")
def play_game():
    return render_template_string(GAME_HTML)


@app.route("/fact")
def random_fact():
    try:
        req = urllib.request.Request(RANDOM_SUMMARY_URL, headers={"User-Agent": "TescaSearch/1.0"})
        with urllib.request.urlopen(req, timeout=6) as resp:
            data = json.load(resp)
        return {"title": data.get("title", "Fact"), "extract": data.get("extract", "No fact found.")}
    except Exception as e:
        app.logger.warning("Fact API failed, using backup fact: %s", e)
        return random.choice(BACKUP_FACTS)



FAMOUS_MEMES = {
    "67": ("6-7 Meme (LaMelo Ball / Skrilla)", "Viral trend inspired by Skrilla's song Doot Doot (6 7) and NBA star LaMelo Ball's 6ft 7in height - paired with the classic two-handed palm-up weighing gesture."),
    "6 7": ("6-7 Meme (LaMelo Ball / Skrilla)", "Viral trend inspired by Skrilla's song Doot Doot (6 7) and NBA star LaMelo Ball's 6ft 7in height - paired with the classic two-handed palm-up weighing gesture."),
    "scuba": ("Scuba Meme", "Viral reaction meme featuring a scuba diver underwater?used when someone dives way too deep into overthinking, drama, or a bizarre rabbit hole."),
    "fahhh": ("FAHHH Sound Effect Meme", "Dramatic echoing 'FAHHH!' vocal sound effect used in edits right when someone fails, gets caught, or faces instant regret."),
    "fahh": ("FAHHH Sound Effect Meme", "Dramatic echoing 'FAHHH!' vocal sound effect used in edits right when someone fails, gets caught, or faces instant regret."),
    "rickroll": ("Rickroll (Never Gonna Give You Up)", "Tricking someone into clicking a disguised link that plays Rick Astley's 1987 hit song."),
    "never gonna give you up": ("Rickroll", "You just got Rickrolled! Classic bait-and-switch internet prank since 2007."),
    "doge": ("Doge (Much Wow)", "A 2010 photo of Kabosu the Shiba Inu paired with colorful Comic Sans internal monologue like 'such code, very wow'."),
    "stonks": ("Stonks", "Meme Man standing in front of a rising stock chart?used ironically when making terrible financial or life decisions."),
    "this is fine": ("This Is Fine", "KC Green's cartoon dog sitting calmly in a burning room sipping coffee while everything falls apart."),
    "distracted boyfriend": ("Distracted Boyfriend", "Stock photo of a man checking out another woman while his girlfriend looks on in disbelief?used for shifting priorities."),
    "drake": ("Drakeposting", "Two-panel reaction from Drake's 'Hotline Bling' video: rejecting one option on top, approving the better one below."),
    "gigachad": ("GigaChad", "Ultra-muscular monochrome model Ernest Khalimov?used to praise bold, unbothered, or absurdly confident behavior."),
    "surprised pikachu": ("Surprised Pikachu", "Low-res Pikachu with an open-mouthed shocked expression when a completely predictable consequence happens."),
    "nyan cat": ("Nyan Cat", "A Pop-Tart cat flying through space leaving a rainbow trail to an endlessly looping J-pop melody."),
    "woman yelling at a cat": ("Woman Yelling at a Cat", "Taylor Armstrong pointing angrily on the left paired with Smudge the confused white cat sitting at a dinner table."),
    "shrek": ("Shrek", "DreamWorks' ogre turned into one of the internet's most enduring mashup and reaction icons."),
    "among us": ("Among Us (Sus)", "The 2020 social deduction hit that turned 'sus', 'impostor', and venting into everyday internet slang."),
    "gigachad": ("GigaChad", "Bold, unbothered energy?classic GigaChad approval.")
}

MEMES = [
    {"title": "Programming 101", "caption": "It works on my machine! ? Every developer right before deploying to production."},
    {"title": "Debugging Reality", "caption": "6 hours of debugging can save you 5 minutes of reading the documentation."},
    {"title": "CSS Struggles", "caption": "Trying to center a div: moves 2 pixels left, entire layout collapses."},
    {"title": "AI vs Human", "caption": "Me: 'Fix this tiny bug.' Code: *breaks 14 unrelated files*."},
    {"title": "Search Engine Life", "caption": "Users typing 'google.com' into Google?or typing 'tesca' into Tesca!"}
]

@app.route("/chat")
def casual_chat():
    q = request.args.get("q", "").strip().lower()
    if re.fullmatch(r"[0-9+\-*/().\s^%]+", q):
        return {}
    for key, (title, desc) in FAMOUS_MEMES.items():
        if key in q:
            return {"type": "meme", "title": title, "text": desc}
    if any(w in q for w in ("meme", "memes", "funny")):
        try:
            req = urllib.request.Request("https://meme-api.com/gimme", headers={"User-Agent": "TescaSearch/1.0"})
            with urllib.request.urlopen(req, timeout=4) as resp:
                data = json.load(resp)
            if not data.get("nsfw") and data.get("url"):
                return {"type": "meme", "title": data.get("title", "Random Meme"), "text": f"From r/{data.get('subreddit', 'memes')}", "img": data["url"]}
        except Exception:
            pass
        m = random.choice(MEMES)
        return {"type": "meme", "title": m["title"], "text": m["caption"]}
    if any(w in q for w in ("joke", "laugh")):
        jokes = [
            "Why do programmers prefer dark mode? Because light attracts bugs!",
            "Why did the web developer walk out of a restaurant? Because of the table layout.",
            "How many programmers does it take to change a light bulb? None, that's a hardware problem."
        ]
        return {"type": "chat", "title": "Tesca Humor", "text": random.choice(jokes)}
    if any(w in q for w in ("how are you", "how r u", "whats up", "what's up")):
        return {"type": "chat", "title": "Doing great!", "text": "Running at full speed and ready to search anything or blast some meteors in Tesca Space!"}
    if any(w in q for w in ("who made you", "who created you", "your creator", "jayden")):
        return {"type": "chat", "title": "Built by Jayden", "text": "I was created by Jayden to make searching fast, fun, and interactive."}
    if any(w in q for w in ("bye", "goodbye", "see ya")):
        return {"type": "chat", "title": "Catch you later!", "text": "Come back anytime you need quick answers, memes, or a round of Tesca Space."}
    return {}

import math
import re

LOCAL_DOCS = {}
LOCAL_INDEX = {}
try:
    with open(os.path.join(BASE_DIR, "index.json"), "r", encoding="utf-8") as f:
        _idx_data = json.load(f)
        LOCAL_DOCS = _idx_data.get("documents", {})
        LOCAL_INDEX = _idx_data.get("inverted_index", {})
except Exception as e:
    app.logger.warning("Could not load index.json: %s", e)

@app.route("/api/local-search")
def api_local_search():
    q = request.args.get("q", "").strip()
    if not q or not LOCAL_DOCS:
        return {"results": []}
    ql = q.lower()
    stop = {"i", "a", "an", "the", "to", "of", "in", "on", "for", "and", "or", "is", "it", "at", "by"}
    raw_words = re.findall(r"\w+", ql)
    words = [w for w in raw_words if w not in stop] or raw_words
    scores = {}
    total_docs = len(LOCAL_DOCS)
    if len(ql) >= 4:
        for idx_str, doc in LOCAL_DOCS.items():
            txt = (doc.get("title", "") + " " + doc.get("text", "")).lower()
            if ql in txt:
                scores[idx_str] = scores.get(idx_str, 0) + 15.0
    for w in words:
        doc_ids = LOCAL_INDEX.get(w, [])
        if not doc_ids:
            continue
        idf = math.log((total_docs + 1) / (len(doc_ids) + 1)) + 0.1
        for did in doc_ids:
            doc_text = LOCAL_DOCS.get(str(did), {}).get("text", "").lower()
            tf = min(doc_text.count(w), 15)
            scores[did] = scores.get(did, 0) + idf * (1 + math.log1p(tf))
    for did in list(scores.keys()):
        doc = LOCAL_DOCS.get(str(did), {})
        if ql in doc.get("text", "").lower():
            scores[did] *= 2.5
        if ql.replace(" ", "-") in doc.get("url", "").lower():
            scores[did] *= 1.5
    ranked = sorted(scores.items(), key=lambda item: item[1], reverse=True)[:3]
    out = []
    for did, sc in ranked:
        doc = LOCAL_DOCS.get(str(did))
        if doc:
            txt = doc["text"]
            idx = txt.lower().find(ql)
            if idx == -1 and words:
                idx = txt.lower().find(words[0])
            start = max(0, idx - 60) if idx != -1 else 0
            snippet = ("..." if start > 0 else "") + txt[start:start + 220].strip()
            out.append({"url": doc["url"], "snippet": snippet})
    return {"results": out}

@app.route('/ping')
def ping():
    return 'OK', 200

from datetime import datetime, timezone, timedelta

SCORES_FILE = os.path.join(BASE_DIR, "scores.json")
IST = timezone(timedelta(hours=5, minutes=30))

def _load_scores():
    try:
        if os.path.exists(SCORES_FILE):
            with open(SCORES_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
    except Exception:
        pass
    return []

def _save_scores(scores):
    try:
        with open(SCORES_FILE, "w", encoding="utf-8") as f:
            json.dump(scores, f, ensure_ascii=False, indent=2)
    except Exception as e:
        app.logger.warning("Could not save scores: %s", e)

@app.route("/api/scores", methods=["GET", "POST"])
def api_scores():
    scores = _load_scores()
    today_str = datetime.now(IST).strftime("%Y-%m-%d")
    if request.method == "POST":
        data = request.get_json(silent=True) or {}
        raw_name = re.sub(r"[^A-Za-z0-9 _-]", "", str(data.get("name", "PILOT"))).strip()[:12]
        name = raw_name if raw_name else "PILOT"
        try:
            pts = int(data.get("score", 0))
        except (ValueError, TypeError):
            pts = 0
        if 0 < pts <= 1000000:
            scores.append({"name": name.upper(), "score": pts, "date": today_str})
            scores.sort(key=lambda x: x["score"], reverse=True)
            scores = scores[:100]
            _save_scores(scores)
    all_time = sorted(scores, key=lambda x: x["score"], reverse=True)[:10]
    daily = sorted([s for s in scores if s.get("date") == today_str], key=lambda x: x["score"], reverse=True)[:10]
    return {"daily": daily, "all_time": all_time}

if __name__ == '__main__':
    app.run(host="127.0.0.1", port=int(os.environ.get("PORT", 5001)))


import re, urllib.parse


import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
from datetime import datetime, timezone


@app.route("/api/ai", methods=["GET", "POST"])
def api_ai():
    data = request.get_json(silent=True) or {}
    q = (data.get("q") or request.args.get("q") or "").strip()
    if not q:
        return {"answer": "Hi! I am **TEFA**. Ask me anything!", "sources": [], "followups": []}

    sources = []
    snippets = []

    try:
        ddg_data = urllib.parse.urlencode({"q": q}).encode("utf-8")
        req = urllib.request.Request(
            f"https://https://duckduckgo.com",
            data=ddg_data,
            headers={"User-Agent": "Mozilla/5.0", "Content-Type": "application/x-www-form-urlencoded"}
        )
        with urllib.request.urlopen(req, timeout=5) as resp:
            html = resp.read().decode("utf-8", errors="ignore")
        blocks = re.findall(r'<a[^>]+href="([^"]+)"[^>]+class=.result-link.[^>]*>(.*?)</a>.*?<td[^>]+class=.result-snippet.[^>]*>(.*?)</td>', html, re.S)
        for href, raw_t, raw_s in blocks[:4]:
            if "uddg=" in href:
                m = re.search(r"uddg=([^&]+)", href)
                if m:
                    href = urllib.parse.unquote(m.group(1))
            if href.startswith("http") and "duckduckgo.com" not in href:
                domain = urllib.parse.urlparse(href).netloc.replace("www.", "")
                snip = re.sub(r"<[^>]+>", "", raw_s).strip()
                if snip:
                    sources.append({"title": re.sub(r"<[^>]+>", "", raw_t).strip(), "url": href, "domain": domain})
                    snippets.append(snip)
    except Exception:
        pass

    try:
        w_url = f"https://en.wikipedia.org/w/api.php?action=query&list=search&srlimit=2&format=json&srsearch={urllib.parse.quote(q)}"
        req = urllib.request.Request(w_url, headers={"User-Agent": "TescaSearch/1.0"})
        with urllib.request.urlopen(req, timeout=4) as resp:
            wd = json.load(resp)
        for hit in wd.get("query", {}).get("search", [])[:2]:
            clean_snip = re.sub(r"<[^>]+>", "", hit.get("snippet", "")).strip()
            if clean_snip:
                title = hit["title"]
                sources.append({
                    "title": title,
                    "url": f"https://en.wikipedia.org/wiki/{urllib.parse.quote(title.replace(' ', '_'))}",
                    "domain": "wikipedia.org"
                })
                snippets.append(clean_snip + ".")
    except Exception:
        pass

    groq_key = os.environ.get("GROQ_API_KEY", "").strip()
    if groq_key and snippets:
        try:
            ctx = "\n".join(f"[{i+1}] {x}" for i, x in enumerate(snippets[:5]))
            payload = json.dumps({
                "model": "llama-3.1-8b-instant",
                "messages": [
                    {"role": "system", "content": "You are TEFA, a helpful AI assistant in Tesca Search. Cite sources as, [2], etc."},
                    {"role": "user", "content": f"Question: {q}\n\nSources:\n{ctx}"}
                ],
                "temperature": 0.4
            }).encode("utf-8")
            req = urllib.request.Request(
                f"https://https://groq.com",
                data=payload,
                headers={"Authorization": f"Bearer {groq_key}", "Content-Type": "application/json"}
            )
            with urllib.request.urlopen(req, timeout=8) as resp:
                gdata = json.load(resp)
            ans = gdata["choices"][0]["message"]["content"].strip()
            return {"answer": ans, "sources": sources[:5], "followups": [f"Explain {q} simply", f"Latest news on {q}", f"Key facts about {q}"]}
        except Exception:
            pass

    if not snippets:
        ans = f"I searched live sources for **{q}**, but couldn't pull excerpts right now. Try rephrasing or checking the **All** tab!"
    else:
        bullets = [f"- {snip} [{i+1}]" for i, snip in enumerate(snippets[:4])]
        ans = f"Here is what I found for **{q}**:\n\n" + "\n".join(bullets)

    return {
        "answer": ans,
        "sources": sources[:4],
        "followups": [f"Give me key facts about {q}", f"Latest update on {q}?", f"Summarize {q} in 3 points"]
    }

@app.route("/api/news")
def api_news():
    q = request.args.get("q", "").strip()
    if not q:
        return {"news": []}
    articles = []
    try:
        rss_url = f"https://news.google.com/rss/search?q={urllib.parse.quote(q)}&hl=en-IN&gl=IN&ceid=IN:en"
        req = urllib.request.Request(rss_url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=5) as resp:
            xml_bytes = resp.read()
        root = ET.fromstring(xml_bytes)
        now = datetime.now(timezone.utc)
        for item in root.findall(".//item")[:12]:
            raw_title = (item.findtext("title") or "").strip()
            link = (item.findtext("link") or "").strip()
            pub_date = (item.findtext("pubDate") or "").strip()
            source_el = item.find("source")
            publisher = source_el.text.strip() if (source_el is not None and source_el.text) else "News"
            if " - " in raw_title and publisher == "News":
                parts = raw_title.rsplit(" - ", 1)
                raw_title, publisher = parts[0], parts[1]
            elif raw_title.endswith(" - " + publisher):
                raw_title = raw_title[:-(len(publisher) + 3)]
            ago = ""
            if pub_date:
                try:
                    dt = parsedate_to_datetime(pub_date)
                    mins = max(1, int((now - dt).total_seconds() // 60))
                    if mins < 60:
                        ago = f"{mins}m ago"
                    elif mins < 1440:
                        ago = f"{mins // 60}h ago"
                    else:
                        ago = f"{mins // 1440}d ago"
                except Exception:
                    ago = pub_date[:16]
            domain = urllib.parse.urlparse(link).netloc.replace("www.", "")
            articles.append({
                "title": raw_title,
                "url": link,
                "publisher": publisher,
                "ago": ago,
                "favicon": f"https://www.google.com/s2/favicons?domain={domain}&sz=64"
            })
    except Exception:
        pass
    return {"news": articles}

@app.route("/api/web")
def api_web():
    q = request.args.get("q", "").strip()
    if not q:
        return {"results": []}
    results = []
    try:
        data = urllib.parse.urlencode({"q": q}).encode("utf-8")
        req = urllib.request.Request(
            "https://lite.duckduckgo.com/lite/",
            data=data,
            headers={
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
                "Content-Type": "application/x-www-form-urlencoded"
            }
        )
        with urllib.request.urlopen(req, timeout=6) as resp:
            html = resp.read().decode("utf-8", errors="ignore")
        blocks = re.findall(r'<a[^>]+href="([^"]+)"[^>]+class=["\']result-link["\'][^>]*>(.*?)</a>.*?<td[^>]+class=["\']result-snippet["\'][^>]*>(.*?)</td>', html, re.S)
        if not blocks:
            blocks = re.findall(r'<a[^>]+class=["\']result-link["\'][^>]+href="([^"]+)"[^>]*>(.*?)</a>.*?<td[^>]+class=["\']result-snippet["\'][^>]*>(.*?)</td>', html, re.S)
        for href, raw_t, raw_s in blocks:
            if "uddg=" in href:
                m = re.search(r"uddg=([^&]+)", href)
                if m:
                    href = urllib.parse.unquote(m.group(1))
            if not href.startswith("http") or "duckduckgo.com" in href:
                continue
            title = re.sub(r"<[^>]+>", "", raw_t).strip()
            snippet = re.sub(r"<[^>]+>", "", raw_s).strip()
            domain = urllib.parse.urlparse(href).netloc.replace("www.", "")
            results.append({
                "title": title,
                "url": href,
                "domain": domain,
                "favicon": f"https://www.google.com/s2/favicons?domain={domain}&sz=64",
                "snippet": snippet
            })
            if len(results) >= 8:
                break
    except Exception:
        pass
    return {"results": results}

@app.route("/api/videos")
def api_videos():
    q = request.args.get("q", "").strip()
    if not q:
        return {"videos": []}
    stop = {"i", "a", "an", "the", "to", "of", "in", "on", "for", "and", "or", "is", "it", "at", "by", "video", "videos"}
    q_words = [w for w in re.findall(r"\w+", q.lower()) if w not in stop] or re.findall(r"\w+", q.lower())
    videos = []
    seen = set()

    def is_relevant(title, snip=""):
        blob = (title + " " + snip).lower()
        return any(w in blob for w in q_words)

    # 1. Try YouTube search results with strict relevance filtering
    try:
        url = "https://www.youtube.com/results?search_query=" + urllib.parse.quote(q)
        req = urllib.request.Request(url, headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
            "Accept-Language": "en-US,en;q=0.9"
        })
        with urllib.request.urlopen(req, timeout=5) as resp:
            html = resp.read().decode("utf-8", errors="ignore")
        m = re.search(r"var ytInitialData = ({.*?});</script>", html)
        if m:
            data = json.loads(m.group(1))
            sections = data.get("contents", {}).get("twoColumnSearchResultsRenderer", {}).get("primaryContents", {}).get("sectionListRenderer", {}).get("contents", [])
            for sec in sections:
                for item in sec.get("itemSectionRenderer", {}).get("contents", []):
                    vr = item.get("videoRenderer")
                    if not vr or not vr.get("videoId"):
                        continue
                    vid = vr["videoId"]
                    dur = vr.get("lengthText", {}).get("simpleText", "")
                    if vid in seen or not dur:
                        continue
                    title = "".join(r.get("text", "") for r in vr.get("title", {}).get("runs", []))
                    channel = "".join(r.get("text", "") for r in vr.get("ownerText", {}).get("runs", []))
                    pub = vr.get("publishedTimeText", {}).get("simpleText", "")
                    snip = "".join(r.get("text", "") for r in vr.get("detailedMetadataSnippets", [{}])[0].get("snippetText", {}).get("runs", [])) if vr.get("detailedMetadataSnippets") else ""
                    if not is_relevant(title, snip):
                        continue
                    seen.add(vid)
                    videos.append({
                        "id": vid,
                        "source": "youtube",
                        "title": title,
                        "channel": channel or "YouTube",
                        "duration": dur,
                        "published": pub,
                        "snippet": snip,
                        "thumb": f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg",
                        "url": f"https://www.youtube.com/watch?v={vid}"
                    })
                    if len(videos) >= 10:
                        break
                if len(videos) >= 10:
                    break
    except Exception:
        pass

    # 2. Fallback / supplement via DuckDuckGo Lite site:youtube.com
    if len(videos) < 4:
        try:
            ddg_data = urllib.parse.urlencode({"q": f"site:youtube.com {q}"}).encode("utf-8")
            req = urllib.request.Request(
                f"https://lite.duckduckgo.com/lite/",
                data=ddg_data,
                headers={"User-Agent": "Mozilla/5.0", "Content-Type": "application/x-www-form-urlencoded"}
            )
            with urllib.request.urlopen(req, timeout=5) as resp:
                dhtml = resp.read().decode("utf-8", errors="ignore")
            blocks = re.findall(r'<a[^>]+href="([^"]+)"[^>]+class=.result-link.[^>]*>(.*?)</a>.*?<td[^>]+class=.result-snippet.[^>]*>(.*?)</td>', dhtml, re.S)
            for href, raw_t, raw_s in blocks:
                if "uddg=" in href:
                    um = re.search(r"uddg=([^&]+)", href)
                    if um:
                        href = urllib.parse.unquote(um.group(1))
                vm = re.search(r"(?:v=|youtu\.be/)([A-Za-z0-9_-]{11})", href)
                if not vm:
                    continue
                vid = vm.group(1)
                if vid in seen:
                    continue
                title = re.sub(r"<[^>]+>", "", raw_t).replace(" - YouTube", "").strip()
                snip = re.sub(r"<[^>]+>", "", raw_s).strip()
                if not is_relevant(title, snip):
                    continue
                seen.add(vid)
                videos.append({
                    "id": vid,
                    "source": "youtube",
                    "title": title,
                    "channel": "YouTube",
                    "duration": "YouTube",
                    "published": "",
                    "snippet": snip,
                    "thumb": f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg",
                    "url": f"https://www.youtube.com/watch?v={vid}"
                })
                if len(videos) >= 10:
                    break
        except Exception:
            pass


    # 3. Fallback to Wikimedia Commons videos (never blocked on cloud IPs)
    if len(videos) < 3:
        try:
            w_url = f"https://commons.wikimedia.org/w/api.php?action=query&generator=search&gsrsearch=filetype:video+{urllib.parse.quote(q)}&gsrnamespace=6&gsrlimit=8&prop=videoinfo|imageinfo&viprop=url|thumburl|duration&viurlwidth=480&iiprop=url|thumburl&iiurlwidth=480&format=json"
            req = urllib.request.Request(w_url, headers={"User-Agent": "TescaSearch/1.0"})
            with urllib.request.urlopen(req, timeout=5) as resp:
                wdata = json.load(resp)
            for p in wdata.get("query", {}).get("pages", {}).values():
                info = (p.get("videoinfo") or p.get("imageinfo") or [{}])[0]
                thumb = info.get("thumburl", "")
                vurl = info.get("url", "")
                if not thumb or not vurl:
                    continue
                dsec = info.get("duration")
                dur = f"{int(dsec // 60)}:{int(dsec % 60):02d}" if dsec else "Video"
                videos.append({
                    "id": "",
                    "source": "wikimedia",
                    "title": re.sub(r"^File:|\.[^.]+$", "", p.get("title", ""), flags=re.I),
                    "channel": "Wikimedia Commons",
                    "duration": dur,
                    "published": "Archive Video",
                    "snippet": "Historical / educational video from Wikimedia Commons.",
                    "thumb": thumb,
                    "url": vurl
                })
        except Exception:
            pass

    ql_v = q.lower()
    videos.sort(key=lambda v: (
        ql_v in v.get("title", "").lower(),
        sum(1 for w in q_words if w in v.get("title", "").lower()),
        "official" in v.get("title", "").lower()
    ), reverse=True)
    return {"videos": videos}
