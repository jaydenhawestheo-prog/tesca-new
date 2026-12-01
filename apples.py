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
import struct, zlib
from flask import Response

def _make_tesca_png(size):
    raw = bytearray()
    bg = (15, 23, 42, 255)
    ring = (20, 184, 166, 90)
    teal = (20, 184, 166, 255)
    cx = cy = size / 2.0
    r_outer = size * 0.42
    r_inner = size * 0.37
    for y in range(size):
        raw.append(0)
        ny = y / size
        for x in range(size):
            nx = x / size
            in_top_bar = (0.28 <= nx <= 0.72) and (0.30 <= ny <= 0.40)
            in_stem = (0.44 <= nx <= 0.56) and (0.40 <= ny <= 0.73)
            if in_top_bar or in_stem:
                raw.extend(teal)
            else:
                d = ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5
                if r_inner <= d <= r_outer:
                    raw.extend(ring)
                else:
                    raw.extend(bg)
    def chunk(tag, data):
        return struct.pack("!I", len(data)) + tag + data + struct.pack("!I", zlib.crc32(tag + data) & 0xffffffff)
    ihdr = struct.pack("!IIBBBBB", size, size, 8, 6, 0, 0, 0)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(bytes(raw), 6)) + chunk(b"IEND", b"")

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
    sw_js = """const CACHE = "tesca-pwa-v3";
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
            html = html.replace("<head>", "<head>\n" + """<style id="tescaWelcomeHide"></style>
<script>
(function(){
  const K = "tesca_welcomed_v1";
  if (localStorage.getItem(K) === "1") {
    document.getElementById("tescaWelcomeHide").textContent = "#greetBox, .welcome-banner, [data-welcome] { display: none !important; }";
  } else {
    localStorage.setItem(K, "1");
  }
})();
</script>""", 1).replace("</html>", pwa_snippet + """
<script>
(function(){
  const WELCOME_KEY = "tesca_welcomed_v1";
  const alreadyWelcomed = localStorage.getItem(WELCOME_KEY) === "1";

  function handleWelcome() {
    document.querySelectorAll("div, p, h1, h2, h3, span, section").forEach(el => {
      if (el.children.length === 0 && /welcome to tesca/i.test(el.textContent.trim())) {
        const card = el.closest("[class*='card'], [style*='border'], [style*='background']") || el.parentElement;
        if (alreadyWelcomed) {
          if (card && card !== document.body && card.id !== "resOut") card.style.display = "none";
          else el.style.display = "none";
        }
      }
    });
    if (!alreadyWelcomed) {
      localStorage.setItem(WELCOME_KEY, "1");
    }
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", handleWelcome);
  } else {
    handleWelcome();
  }
  const obs = new MutationObserver(handleWelcome);
  obs.observe(document.documentElement, { childList: true, subtree: true });
})();
</script>
""" + "\n</html>", 1) if "</html>" in html else (html + pwa_snippet)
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
            req = urllib.request.Request("https://meme-api.com", headers={"User-Agent": "TescaSearch/1.0"})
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
    words = re.findall(r"\w+", ql)
    scores = {}
    total_docs = len(LOCAL_DOCS)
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

if __name__ == '__main__':
    app.run(host="127.0.0.1", port=int(os.environ.get("PORT", 5001)))






