import json, re, urllib.request, urllib.parse
from bs4 import BeautifulSoup

W = "https://wikipedia.org"
SEEDS = [
    W + "Bengaluru", W + "ISRO", W + "Chandrayaan-3", W + "Gaganyaan",
    W + "NASA", W + "James_Webb_Space_Telescope", W + "Black_hole", W + "Solar_System",
    W + "Python_(programming_language)", W + "Flask_(web_framework)", W + "JavaScript",
    W + "Artificial_intelligence", W + "Quantum_computing", W + "Internet",
    "https://python.org",
    "https://mozilla.org"
]

docs = {}
inv = {}
visited = set()
queue = list(SEEDS)
MAX_PAGES = 80

idx = 0
while queue and idx < MAX_PAGES:
    url = queue.pop(0)
    if url in visited:
        continue
    visited.add(url)
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "TescaBot/2.1"})
        html = urllib.request.urlopen(req, timeout=8).read().decode("utf-8", errors="ignore")
        soup = BeautifulSoup(html, "html.parser")

        # Discover more Wikipedia articles from the first 16 seeds
        if idx < 16 and "en.wikipedia.org/wiki/" in url:
            for a in soup.select("#mw-content-text a[href^='/wiki/']"):
                href = a.get("href", "")
                if ":" not in href and "#" not in href:
                    full = "https://wikipedia.org" + href.split("#")[0]
                    if full not in visited and len(queue) < MAX_PAGES * 2:
                        queue.append(full)

        for tag in soup(["script", "style", "nav", "header", "footer", "aside", "noscript"]):
            tag.decompose()

        title = soup.title.string.strip() if (soup.title and soup.title.string) else url
        title = title.replace(" - Wikipedia", "")

        main_el = soup.find("main") or soup.find("article") or soup.find(id="mw-content-text") or soup.body or soup
        body = " ".join(main_el.get_text(" ", strip=True).split())
        body = re.sub(r"\[\d+\]", "", body)

        idx += 1
        clean_text = f"{title} — {body}"
        words = re.findall(r"\w+", clean_text.lower())
        docs[str(idx)] = {
            "title": title,
            "url": url,
            "text": clean_text[:6500],
            "len": max(1, len(words))
        }

        for w in set(words):
            if len(w) > 1:
                inv.setdefault(w, []).append(idx)

        print(f"[{idx}/{MAX_PAGES}] Indexed: {title[:55]}")
    except Exception as e:
        print(f"Skipped {url}: {e}")

with open("index.json", "w", encoding="utf-8") as f:
    json.dump({"documents": docs, "inverted_index": inv}, f, ensure_ascii=False)

print(f"\nSUCCESS: Indexed {len(docs)} pages into index.json!")
