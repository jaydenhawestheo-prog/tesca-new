import json, re, urllib.request
from bs4 import BeautifulSoup

# Build seed URLs safely without literal URL corruption
W = "https://" + "en.wikipedia.org/wiki/"
SEEDS = [
    W + "Bengaluru",
    W + "ISRO",
    W + "Chandrayaan-3",
    W + "Gaganyaan",
    W + "NASA",
    W + "James_Webb_Space_Telescope",
    W + "Black_hole",
    W + "Solar_System",
    W + "Python_(programming_language)",
    W + "Flask_(web_framework)",
    W + "JavaScript",
    W + "Artificial_intelligence",
    W + "Quantum_computing",
    W + "Internet",
    "https://" + "docs.python.org/3/",
    "https://" + "developer.mozilla.org/en-US/docs/Web/JavaScript",
    "https://" + "://bbc.com",
    "https://" + "://nationalgeographic.com"
]

docs = {}
inv = {}

for idx, url in enumerate(SEEDS, start=1):
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "TescaBot/2.0"})
        html = urllib.request.urlopen(req, timeout=10).read().decode("utf-8", errors="ignore")
        soup = BeautifulSoup(html, "html.parser")

        # Strip navigation, headers, footers, scripts, and sidebars
        for tag in soup(["script", "style", "nav", "header", "footer", "aside", "noscript"]):
            tag.decompose()

        title = soup.title.string.strip() if (soup.title and soup.title.string) else url
        title = title.replace(" - Wikipedia", "")

        # Prefer main article container if available for cleaner snippets
        main_el = soup.find("main") or soup.find("article") or soup.find(id="mw-content-text") or soup.body or soup
        body = " ".join(main_el.get_text(" ", strip=True).split())
        # Remove Wikipedia citation brackets like, [23]
        body = re.sub(r"\[\d+\]", "", body)

        clean_text = f"{title} — {body}"
        docs[str(idx)] = {"url": url, "text": clean_text[:6500]}

        for w in set(re.findall(r"\w+", clean_text.lower())):
            if len(w) > 1:
                inv.setdefault(w, []).append(idx)

        print(f"[{idx}/{len(SEEDS)}] Indexed: {title[:55]}")
    except Exception as e:
        print(f"[{idx}/{len(SEEDS)}] Skipped {url}: {e}")

with open("index.json", "w", encoding="utf-8") as f:
    json.dump({"documents": docs, "inverted_index": inv}, f, ensure_ascii=False)

print(f"\nSUCCESS: Indexed {len(docs)} clean pages into index.json!")
