import json, re, urllib.parse, urllib.request
from datetime import datetime, timezone, timedelta
from flask import request
from tefa_data import TEFA_PERSONA_QA, tighten_text
IST = timezone(timedelta(hours=5, minutes=30))
def handle_ai():
    payload = request.get_json(silent=True) or {}
    q = (payload.get("q") or request.args.get("q") or "").strip()
    prev_text = (payload.get("context") or request.args.get("context") or "").strip()
    ql = re.sub(r"[?!.,]+$", "", q.lower()).strip()
    if not ql:
        return {"answer": "Hi! I am **TEFA**. Ask me anything!", "sources": [], "followups": []}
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
        facts = [
            "A single day on Venus is longer than an entire year on Venus.",
            "Because there is no atmosphere in space, sound waves cannot travel and space is completely silent.",
            "Neutron stars can spin up to 600 times per second.",
            "One million Earths could fit inside the Sun.",
            "Footprints left on the Moon by Apollo astronauts could last for millions of years because there is no wind."
        ]
        import random
        return {"answer": "**Space Fact:** " + random.choice(facts), "sources": [], "followups": ["Tell me another space fact", "Explain black holes simply", "Who made you?"]}

    for keys, reply in TEFA_PERSONA_QA:
        if any(k in ql for k in keys):
            return {"answer": reply, "sources": [], "followups": ["What is your dream trip?", "What is a hidden talent you have?"]}
    is_shorten = any(p in ql for p in ("shorter", "shorten", "tighten", "tl;dr", "tldr", "too long", "condense", "brief", "in one sentence", "in 2 bullets"))
    topic_clean = re.sub(r"^(make (the |this |that |it )?(summary )?(shorter|tighter|brief)|shorten( this| it| the summary)?|tighten( this| it)?|tl;?dr|summarize|explain|what is|who is|tell me about|define|give me key facts about)\s*:?\s*", "", ql).strip()
    if is_shorten and not topic_clean:
        if prev_text:
            return {"answer": "**Short version:**\\n\\n" + tighten_text(prev_text, max_bullets=2), "sources": [], "followups": ["Give me more detail"]}
        return {"answer": "Tell me which topic you want shortened (for example: **Make black holes shorter**)!", "sources": [], "followups": ["Make quantum computing shorter", "Make ISRO shorter"]}
    if False:
        return {"answer": "**Short version:**\n\n" + tighten_text(prev_text, max_bullets=2), "sources": [], "followups": ["Give me more detail"]}
    topic = topic_clean or q
    srcs, snips = [], []
    try:
        api_url = "https://wikipedia.org" + urllib.parse.quote(topic)
        req = urllib.request.Request(api_url, headers={"User-Agent": "Mozilla/5.0 (TescaSearch/1.0)"})
        hits = json.loads(urllib.request.urlopen(req, timeout=5).read().decode("utf-8")).get("query", {}).get("search", [])
        limit = 1 if is_shorten else 3
        for h in hits[:limit]:
            t = h["title"]
            sum_url = "https://wikipedia.org" + urllib.parse.quote(t.replace(" ", "_"))
            sreq = urllib.request.Request(sum_url, headers={"User-Agent": "Mozilla/5.0 (TescaSearch/1.0)"})
            try:
                sdata = json.loads(urllib.request.urlopen(sreq, timeout=5).read().decode("utf-8"))
                ext = (sdata.get("extract") or "").strip()
                if ext:
                    wiki_link = "https://wikipedia.org" + urllib.parse.quote(t.replace(" ", "_"))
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
                    body = txt.split(" — ", 1)[1] if " — " in txt else txt
                    clean_body = re.sub(r"\s+", " ", body).strip()
                    if is_shorten:
                        return {"answer": f"**{title} (Short Summary):**\n\n" + tighten_text(clean_body, max_bullets=2), "sources": [{"title": title, "url": doc.get("url", ""), "domain": "wikipedia.org"}], "followups": [f"Full details on {title}"]}
                    snips.append(f"**{title}:** " + ". ".join(clean_body.split(". ")[:2]).rstrip(".") + ".")
                    srcs.append({"title": title, "url": doc.get("url", ""), "domain": "wikipedia.org"})
                    if len(snips) >= 2:
                        break
        except Exception:
            pass
    ans = (
        f"Here is what I found for **{q}**:\n\n" + "\n".join(f"- {x} [{i+1}]" for i, x in enumerate(snips))
        if snips else
        f"I could not find an exact summary for **{q}** - try checking the **All** or **News** tabs!"
    )
    return {
        "answer": ans,
        "sources": srcs,
        "followups": [f"Make {topic} shorter", f"Key facts about {topic}", f"Latest news on {topic}"]
    }
