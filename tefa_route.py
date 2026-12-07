import json, re, random, urllib.parse, urllib.request
from datetime import datetime, timezone, timedelta
from flask import request
from tefa_data import TEFA_PERSONA_QA, tighten_text
IST = timezone(timedelta(hours=5, minutes=30))
def _clean_wiki_blob(txt):
    if "From Wikipedia, the free encyclopedia" in txt:
        txt = txt.split("From Wikipedia, the free encyclopedia", 1)[1]
    m = re.search(r"([A-Z][^.]{2,60}\b(?:is|was|are|were)\b[^.]+\.)", txt)
    if m:
        txt = txt[m.start():]
    return re.sub(r"\[\s*[a-z0-9]+\s*\]", "", txt).strip()
def handle_ai():
    payload = request.get_json(silent=True) or {}
    q = (payload.get("q") or request.args.get("q") or "").strip()
    prev_text = (payload.get("context") or request.args.get("context") or "").strip()
    ql = re.sub(r"[?!.,]+$", "", q.lower()).strip()
    if not ql:
        return {"answer": "Hi! I am **TEFA**. Ask me anything!", "sources": [], "followups": []}
    m_name = re.search(r"^(?:hi[,!]?\s+|hello[,!]?\s+|hey[,!]?\s+)?(?:i\s+am|i'm|im|my\s+name\s+is|call\s+me|this\s+is)\s+([a-zA-Z][a-zA-Z0-9 _-]{1,24})$", q.strip(), re.I)
    if m_name and m_name.group(1).lower() not in ("a", "an", "the", "looking", "asking", "trying", "bored", "tired", "happy", "sad", "here", "back"):
        uname = m_name.group(1).strip().title()
        return {"answer": f"That's great to know! What's on your mind today, **{uname}**?", "sources": [], "followups": ["Tell me a space fact", "What is today's date?", "Explain quantum computing simply"]}

    if any(p in ql for p in ("play tesca space", "launch tesca space", "open tesca space", "play space", "play game", "open game")):
        return {"answer": "Launching **Tesca Space**!", "redirect": "/game", "sources": [], "followups": []}

    if ql in ("hi", "hello", "hey", "hiya", "yo", "sup", "good morning", "good evening"):
        return {"answer": "Hey there! I am **TEFA**, your AI inside **Tesca Search**. Ask me any everyday question, explain a topic, or tighten a summary!", "sources": [], "followups": ["Are you a morning person or a night owl?", "Who made you?", "Explain black holes simply"]}
    if any(p in ql for p in ("how are you", "how r u", "whats up", "what is up", "how is it going")):
        return {"answer": "Running at 100% speed and ready to help! What is on your mind today?", "sources": [], "followups": ["What is your go-to comfort food?", "What is today date?", "Tell me a space fact"]}
    if any(p in ql for p in ("your name", "who are you", "what are you", "what is tefa")):
        return {"answer": "I am **TEFA**, the AI assistant built into **Tesca** by **Jayden Hawes**!", "sources": [], "followups": ["If you had a superpower, what would you pick?", "What features does Tesca have?"]}
    if any(p in ql for p in ("who made you", "who created you", "who built you", "who made tesca")):
        return {"answer": "**TEFA** and **Tesca Search** were created by **Jayden Hawes**!", "sources": [], "followups": ["What is your favorite childhood memory?", "Play Tesca Space"]}
    if any(p in ql for p in ("date", "dte", "time", "what day is it", "today")):
        now_ist = datetime.now(IST)
        return {"answer": f"Today is **{now_ist.strftime('%A, %B %d, %Y')}** ({now_ist.strftime('%I:%M %p')} IST).", "sources": [], "followups": ["Weather in Bengaluru", "Latest tech news"]}
    if any(p in ql for p in ("space fact", "fun fact", "random fact", "tell me a fact", "quick fact")):
        facts = ["A single day on Venus is longer than an entire year on Venus.", "Space is completely silent because there is no atmosphere for sound waves to travel.", "Neutron stars can spin up to 600 times per second.", "One million Earths could fit inside the Sun."]
        return {"answer": "**Space Fact:** " + random.choice(facts), "sources": [], "followups": ["Tell me another space fact", "Explain black holes simply", "Who made you?"]}
    for keys, reply in TEFA_PERSONA_QA:
        if any(k in ql for k in keys):
            return {"answer": reply, "sources": [], "followups": ["What is your dream trip?", "What is a hidden talent you have?"]}
    is_shorten = any(p in ql for p in ("shorter", "shorten", "tighten", "tl;dr", "tldr", "too long", "condense", "brief", "in one sentence", "in 2 bullets"))
    topic_clean = ql
    for pat in (r"^make\s+(?:the\s+|this\s+|that\s+|it\s+)?(?:summary\s+)?", r"^shorten\s+(?:this\s+|it\s+|the\s+summary\s+)?", r"^tighten\s+(?:this\s+|it\s+)?", r"^tl;?dr\s*:?\s*", r"^summarize\s+", r"^explain\s+", r"^what\s+is\s+", r"^who\s+is\s+", r"^tell\s+me\s+about\s+", r"^define\s+", r"^give\s+me\s+key\s+facts\s+about\s+"):
        topic_clean = re.sub(pat, "", topic_clean).strip()
    topic_clean = re.sub(r"\s+(?:shorter|tighter|briefly|in\s+short|in\s+one\s+sentence|in\s+2\s+bullets)$", "", topic_clean).strip()
    if topic_clean in ("it", "this", "that", "summary", "the summary"):
        topic_clean = ""
    if is_shorten and not topic_clean:
        if prev_text:
            return {"answer": "**Short version:**\n\n" + tighten_text(prev_text, max_bullets=2), "sources": [], "followups": ["Give me more detail"]}
        return {"answer": "Tell me which topic to shorten (for example: **Make ISRO shorter** or **Make quantum computing shorter**)!", "sources": [], "followups": ["Make ISRO shorter", "Make quantum computing shorter"]}
    topic = topic_clean or q
    srcs, snips = [], []
    try:
        w_host = "https://en." + "wikipedia.org"
        api_url = w_host + "/w/api.php?action=query&list=search&srlimit=3&format=json&srsearch=" + urllib.parse.quote(topic)
        req = urllib.request.Request(api_url, headers={"User-Agent": "Mozilla/5.0 (TescaSearch/1.0)"})
        hits = json.loads(urllib.request.urlopen(req, timeout=5).read().decode("utf-8")).get("query", {}).get("search", [])
        limit = 1 if is_shorten else 3
        for h in hits[:limit]:
            t = h["title"]
            slug = urllib.parse.quote(t.replace(" ", "_"))
            sreq = urllib.request.Request(w_host + "/api/rest_v1/page/summary/" + slug, headers={"User-Agent": "Mozilla/5.0 (TescaSearch/1.0)"})
            try:
                sdata = json.loads(urllib.request.urlopen(sreq, timeout=5).read().decode("utf-8"))
                ext = (sdata.get("extract") or "").strip()
                if ext:
                    wiki_link = w_host + "/wiki/" + slug
                    if is_shorten:
                        tight = tighten_text(ext, max_bullets=2)
                        srcs.append({"title": t, "url": wiki_link, "domain": "wikipedia.org"})
                        return {"answer": f"**{t} (Short Summary):**\n\n{tight}", "sources": srcs, "followups": [f"Full details on {t}", f"Latest news on {t}"]}
                    first_two = ". ".join(ext.split(". ")[:2]).rstrip(".") + "."
                    srcs.append({"title": t, "url": wiki_link, "domain": "wikipedia.org"})
                    snips.append(f"**{t}:** {first_two}")
            except Exception:
                pass
    except Exception:
        pass
    if not snips:
        try:
            with open("index.json", "r", encoding="utf-8") as f:
                ldocs = json.load(f).get("documents", {})
            for doc in ldocs.values():
                txt = doc.get("text", "")
                if topic.lower() in txt.lower():
                    title = txt.split(" — ")[0] if " — " in txt else topic.title()
                    clean_body = _clean_wiki_blob(txt)
                    if is_shorten:
                        return {"answer": f"**{title} (Short Summary):**\n\n" + tighten_text(clean_body, max_bullets=2), "sources": [{"title": title, "url": doc.get("url", ""), "domain": "wikipedia.org"}], "followups": [f"Full details on {title}"]}
                    snips.append(f"**{title}:** " + ". ".join(clean_body.split(". ")[:2]).rstrip(".") + ".")
                    srcs.append({"title": title, "url": doc.get("url", ""), "domain": "wikipedia.org"})
                    if len(snips) >= 2:
                        break
        except Exception:
            pass
    ans = f"Here is what I found for **{q}**:\n\n" + "\n".join(f"- {x} [{i+1}]" for i, x in enumerate(snips)) if snips else f"I could not find an exact summary for **{q}** - try checking the **All** or **News** tabs!"
    return {"answer": ans, "sources": srcs, "followups": [f"Make {topic} shorter", f"Key facts about {topic}", f"Latest news on {topic}"]}
