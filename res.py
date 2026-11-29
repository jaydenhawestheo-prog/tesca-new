from pag import JS, STYLE

RESULTS_HTML = r"""<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>{{q}} - Tesca Wiki</title><style>__STYLE__</style></head><body>
<a href="/"><img src="/dod.png" alt="Tesca Logo" class="corner-logo"></a>
<header class="navbar"><a href="/" class="brand">Tesca</a><nav class="nav-links"><a href="/">Main Page</a>
<a href="/game" class="game-btn">Play Tesca Space</a><button type="button" class="theme-btn" onclick="toggleTheme()">Dark Mode</button></nav></header>
<div class="wrap"><main class="card"><form action="/search" class="hero-search" style="margin-top:0"><div class="search-wrap">
<input id="qInput" name="q" value="{{q}}" class="search-box" placeholder="Search Tesca..." autocomplete="off" required>
<button type="button" class="mic-btn" onclick="startVoice()">&#127908;</button><div id="sugBox" class="suggestions"></div></div>
<button type="submit" class="btn">Search</button></form><h1>Results for "{{q}}"</h1>
<div id="resOut"><p>Searching Tesca...</p></div></main></div>__JS__
<script>loadResults({{q|tojson}}, {{lucky|tojson}});</script><!-- TESCA_ZEROCLICK_START -->
<script>
(function(){
  const params = new URLSearchParams(window.location.search);
  const q = (params.get("q") || "").trim();
  if (!q) return;
  const target = document.getElementById("resOut");
  if (!target || !target.parentNode) return;

  let box = document.getElementById("zeroClickOut");
  if (!box) {
    box = document.createElement("div");
    box.id = "zeroClickOut";
    target.parentNode.insertBefore(box, target);
  }

  function showCard(label, bodyHtml) {
    box.innerHTML = `<div style="background:var(--pill,#fff);border:2px solid var(--cyan,#00b4ff);border-radius:16px;padding:18px 22px;margin-bottom:20px;box-shadow:0 4px 20px rgba(0,180,255,.15)"><div style="font-size:.75rem;font-weight:800;letter-spacing:1px;text-transform:uppercase;color:var(--acc,#0044cc);margin-bottom:4px">${label}</div>${bodyHtml}</div>`;
  }

  const ql = q.toLowerCase();

  // 1. Math Calculator (+, -, *, x, ?, /, ?, ^, %, parentheses)
  const expr = ql.replace(/[\u00d7x]/g, "*").replace(/\u00f7/g, "/").replace(/\^/g, "**");
  if (/^[0-9+\-*/().\s%]+$/.test(expr) && /[+\-*/%]/.test(expr)) {
    try {
      const ans = Function('"use strict"; return (' + expr + ')')();
      if (typeof ans === "number" && isFinite(ans)) {
        const cleanAns = Number.isInteger(ans) ? ans : parseFloat(ans.toFixed(8));
        showCard("Tesca Calculator", `<div style="font-size:.95rem;color:var(--sub,#64748b)">${q} =</div><div style="font-size:2rem;font-weight:900">${cleanAns}</div>`);
        return;
      }
    } catch (e) {}
  }

  // 2. Unit & Currency Converter (uses named regex groups, zero brackets)
  const conv = ql.match(/^(?<val>[\d.]+)\s*(?<from>km|miles|kg|lbs|c|f|usd|inr)\s+(?:to|in)\s+(?<to>km|miles|kg|lbs|c|f|usd|inr)$/);
  if (conv && conv.groups) {
    const val = parseFloat(conv.groups.val), from = conv.groups.from, to = conv.groups.to;
    const fns = {
      "km_miles": v => v * 0.621371, "miles_km": v => v / 0.621371,
      "kg_lbs": v => v * 2.20462, "lbs_kg": v => v / 2.20462,
      "c_f": v => (v * 9/5) + 32, "f_c": v => (v - 32) * 5/9,
      "usd_inr": v => v * 84.5, "inr_usd": v => v / 84.5
    };
    if (fns[`${from}_${to}`]) {
      const ans = fns[`${from}_${to}`](val).toFixed(2);
      showCard("Instant Converter", `<div style="font-size:1.75rem;font-weight:900">${val} ${from.toUpperCase()} = ${ans} ${to.toUpperCase()}</div>`);
      return;
    }
  }

  // 3. Live Weather
  if (ql === "weather" || ql.startsWith("weather ")) {
    const city = ql.replace(/^weather\s*/, "").trim() || "Bengaluru";
    showCard("Live Weather", `<strong>Checking weather for ${city}...</strong>`);
    fetch("https://://open-meteo.com/v1/search?count=1&name=" + encodeURIComponent(city))
      .then(r => r.json())
      .then(geo => {
        const loc = geo.results && geo.results.at(0);
        if (!loc) { box.innerHTML = ""; return; }
        return fetch(`https://://open-meteo.com/v1/forecast?latitude=${loc.latitude}&longitude=${loc.longitude}&current=temperature_2m,relative_humidity_2m,wind_speed_10m`)
          .then(r => r.json())
          .then(w => {
            const c = w.current;
            showCard(`Live Weather &bull; ${loc.name}, ${loc.country || ""}`, `<div style="font-size:2.1rem;font-weight:900">${c.temperature_2m}&deg;C</div><div style="font-size:.88rem;color:var(--sub,#64748b)">Humidity: ${c.relative_humidity_2m}% &bull; Wind: ${c.wind_speed_10m} km/h</div>`);
          });
      }).catch(() => { box.innerHTML = ""; });
    return;
  }

  // 4. Dictionary
  if (ql.startsWith("define ")) {
    const word = ql.replace(/^define\s+/, "").trim();
    if (!word) return;
    showCard("Tesca Dictionary", `<strong>Defining "${word}"...</strong>`);
    fetch("https://api.dictionaryapi.dev/api/v2/entries/en/" + encodeURIComponent(word))
      .then(r => r.json())
      .then(res => {
        const entry = Array.isArray(res) ? res.at(0) : null;
        const m = entry && entry.meanings && entry.meanings.at(0);
        const d = m && m.definitions && m.definitions.at(0);
        if (!d) { box.innerHTML = ""; return; }
        showCard("Tesca Dictionary", `<h3 style="font-size:1.35rem;margin:2px 0">${entry.word} <span style="font-size:.9rem;font-weight:400;color:var(--sub,#64748b)">${entry.phonetic || ""}</span></h3><div style="font-size:.82rem;font-style:italic;color:var(--acc,#0044cc);margin-bottom:4px">${m.partOfSpeech}</div><p>${d.definition}</p>`);
      }).catch(() => { box.innerHTML = ""; });
  }

  // 5. Tesca Web Index (Hybrid Local Search from index.json)
  const idxBox = document.createElement("div");
  idxBox.id = "tescaIndexOut";
  idxBox.style.cssText = "margin-top:36px;padding-top:12px;display:block";
  target.parentNode.appendChild(idxBox);
  fetch("/api/local-search?q=" + encodeURIComponent(q))
    .then(r => r.json())
    .then(ld => {
      if (ld && ld.results && ld.results.length) {
        idxBox.innerHTML = `<div style="height:44px;clear:both"></div><div style="background:var(--card,#fff);border:1.5px solid var(--acc,#0044cc);border-radius:16px;padding:16px 20px;margin-bottom:20px"><div style="font-size:.75rem;font-weight:800;letter-spacing:1px;text-transform:uppercase;color:var(--acc,#0044cc);margin-bottom:10px">&#128270; Tesca Web Index (${ld.results.length} matches)</div>` +
          ld.results.map(item => `<div style="margin-bottom:10px;padding-bottom:10px;border-bottom:1px solid var(--bdr,#e2e8f0)"><a href="${item.url}" target="_blank" rel="noopener" style="color:var(--acc,#0044cc);font-weight:700;text-decoration:none;word-break:break-all">${item.url}</a><p style="font-size:.88rem;color:var(--sub,#64748b);margin-top:4px;line-height:1.45">${item.snippet}...</p></div>`).join("") + `</div>`;
      }
    }).catch(() => {});

  // 6. Google-Style Search Vertical Tabs (All | Images | News) + Knowledge Panel + People Also Ask
  const mainEl = target.parentNode;
  const tabBar = document.createElement("div");
  tabBar.id = "tescaTabs";
  tabBar.style.cssText = "display:flex;gap:22px;border-bottom:1px solid var(--bdr,#e2e8f0);margin:14px 0 22px;padding-bottom:10px;font-size:.92rem;font-weight:700;overflow-x:auto";
  const tabs = [
    { id: "all", label: "All" },
    { id: "images", label: "Images" },
    { id: "news", label: "News" }
  ];
  tabBar.innerHTML = tabs.map((t, i) => `<button type="button" data-tab="${t.id}" style="background:none;border:none;cursor:pointer;padding:4px 2px;font:inherit;color:${i===0?'var(--acc,#1a73e8)':'var(--sub,#5f6368)'};border-bottom:3px solid ${i===0?'var(--acc,#1a73e8)':'transparent'};transition:all .15s">${t.label}</button>`).join("");
  mainEl.insertBefore(tabBar, box);

  const imgGrid = document.createElement("div");
  imgGrid.id = "tescaImgGrid";
  imgGrid.style.cssText = "display:none;grid-template-columns:repeat(auto-fill,minmax(180px,1fr));gap:14px;margin-bottom:24px";
  mainEl.insertBefore(imgGrid, target);

  const newsBox = document.createElement("div");
  newsBox.id = "tescaNewsBox";
  newsBox.style.cssText = "display:none;margin-bottom:24px";
  mainEl.insertBefore(newsBox, target);

  // Knowledge Panel (Right-side summary card on wide screens)
  const kpBox = document.createElement("div");
  kpBox.id = "tescaKnowledgePanel";
  kpBox.style.cssText = "background:var(--card,#fff);border:1px solid var(--bdr,#dadce0);border-radius:16px;padding:18px;margin-bottom:20px;box-shadow:0 1px 6px rgba(32,33,36,.12)";
  fetch("https://" + "en.wikipedia.org" + "/api/rest_v1/page/summary/" + encodeURIComponent(q))
    .then(r => r.ok ? r.json() : null)
    .then(data => {
      if (!data || data.type === "disambiguation" || !data.extract) return;
      const imgHtml = (data.thumbnail && data.thumbnail.source)
        ? `<img src="${data.thumbnail.source}" alt="${data.title}" style="width:100%;max-height:210px;object-fit:cover;border-radius:12px;margin-bottom:12px">`
        : "";
      kpBox.innerHTML = `<div style="font-size:.72rem;font-weight:800;letter-spacing:1px;text-transform:uppercase;color:var(--acc,#1a73e8)">Knowledge Panel</div><h2 style="font-size:1.35rem;margin:4px 0">${data.title}</h2><div style="font-size:.85rem;color:var(--sub,#5f6368);margin-bottom:10px">${data.description || ""}</div><p style="font-size:.92rem;line-height:1.55">${data.extract}</p>`;
      box.appendChild(kpBox);
    }).catch(() => {});

  // People Also Ask (Expandable Google-style accordion)
  const paaBox = document.createElement("div");
  paaBox.id = "tescaPAA";
  paaBox.style.cssText = "background:var(--card,#fff);border:1px solid var(--bdr,#dadce0);border-radius:16px;padding:16px 20px;margin:22px 0";
  fetch("https://" + "en.wikipedia.org" + "/api/rest_v1/page/summary/" + encodeURIComponent(q))
    .then(r => r.json())
    .then(d => {
      const hits = (d && d.query && d.query.search) || [];
      if (hits.length < 2) return;
      const items = hits.slice(1, 4).map(h => {
        const cleanSnip = h.snippet.replace(/<[^>]+>/g, "");
        return `<details style="border-top:1px solid var(--bdr,#e2e8f0);padding:11px 0"><summary style="cursor:pointer;font-weight:700;font-size:.95rem;list-style:none;display:flex;justify-content:space-between;align-items:center"><span>What is ${h.title}?</span><span style="color:var(--sub,#5f6368)">&#9662;</span></summary><p style="margin-top:8px;font-size:.9rem;line-height:1.5;color:var(--sub,#4d5156)">${cleanSnip}... <a href="/search?q=${encodeURIComponent(h.title)}" style="color:var(--acc,#1a73e8);font-weight:600">Search &rarr;</a></p></details>`;
      }).join("");
      paaBox.innerHTML = `<div style="font-size:1.05rem;font-weight:800;margin-bottom:6px">People also ask</div>${items}`;
      target.parentNode.insertBefore(paaBox, document.getElementById("tescaIndexOut") || null);
    }).catch(() => {});

  // Tab switching logic
  tabBar.querySelectorAll("button").forEach(btn => {
    btn.addEventListener("click", () => {
      const mode = btn.getAttribute("data-tab");
      tabBar.querySelectorAll("button").forEach(b => {
        const active = b === btn;
        b.style.color = active ? "var(--acc,#1a73e8)" : "var(--sub,#5f6368)";
        b.style.borderBottomColor = active ? "var(--acc,#1a73e8)" : "transparent";
      });
      target.style.display = mode === "all" ? "block" : "none";
      box.style.display = mode === "all" ? "block" : "none";
      paaBox.style.display = mode === "all" ? "block" : "none";
      imgGrid.style.display = mode === "images" ? "grid" : "none";
      newsBox.style.display = mode === "news" ? "block" : "none";

      if (mode === "images" && !imgGrid.dataset.loaded) {
        imgGrid.dataset.loaded = "1";
        imgGrid.innerHTML = "<p>Loading images...</p>";
        const apiBase = "https://en.wikipedia.org/w/api.php";
        const imgUrl = apiBase + "?action=query&generator=search&gsrsearch=" + encodeURIComponent(q) + "&gsrlimit=16&prop=pageimages&piprop=thumbnail&pithumbsize=400&pilimit=max&format=json&origin=*";
        fetch(imgUrl)
          .then(r => r.json())
          .then(d => {
            const pages = Object.values((d && d.query && d.query.pages) || {}).filter(p => p.thumbnail && p.thumbnail.source);
            if (!pages.length) { imgGrid.innerHTML = "<p>No images found for this search.</p>"; return; }
            // Create full-screen Lightbox Modal once
            let lb = document.getElementById("tescaImgLightbox");
            if (!lb) {
              lb = document.createElement("div");
              lb.id = "tescaImgLightbox";
              lb.style.cssText = "display:none;position:fixed;inset:0;background:rgba(0,0,0,0.88);backdrop-filter:blur(6px);z-index:9999;align-items:center;justify-content:center;padding:20px";
              lb.innerHTML = `<div style="background:var(--card,#fff);color:var(--txt,#111);border-radius:18px;max-width:760px;width:100%;overflow:hidden;box-shadow:0 24px 60px rgba(0,0,0,0.65);text-align:center"><div style="background:#000;display:flex;align-items:center;justify-content:center;max-height:70vh"><img id="tescaLbImg" src="" alt="" style="max-width:100%;max-height:70vh;object-fit:contain;display:block"></div><div style="padding:16px 20px;display:flex;flex-wrap:wrap;gap:12px;align-items:center;justify-content:space-between"><div id="tescaLbTitle" style="font-size:1.05rem;font-weight:800;text-align:left;color:#14b8a6"></div><div style="display:flex;gap:10px"><a id="tescaLbLink" href="#" style="background:#0f172a;border:1.5px solid #14b8a6;color:#14b8a6;text-decoration:none;padding:9px 18px;border-radius:999px;font-size:.88rem;font-weight:700">Search Topic &rarr;</a><button type="button" id="tescaLbClose" style="background:var(--bdr,#e2e8f0);color:#14b8a6;border:none;padding:9px 18px;border-radius:999px;font-size:.88rem;font-weight:700;cursor:pointer">Close</button></div></div></div>`;
              document.body.appendChild(lb);
              lb.addEventListener("click", e => { if (e.target === lb) lb.style.display = "none"; });
              document.getElementById("tescaLbClose").addEventListener("click", () => { lb.style.display = "none"; });
              document.addEventListener("keydown", e => { if (e.key === "Escape") lb.style.display = "none"; });
            }
            imgGrid.innerHTML = pages.map(p => {
              const hiRes = p.thumbnail.source.replace(/\/\d+px-/, "/900px-");
              return `<div class="tesca-img-card" data-src="${hiRes}" data-fallback="${p.thumbnail.source}" data-title="${p.title.replace(/"/g, '&quot;')}" style="cursor:pointer;background:var(--card,#fff);border:1px solid var(--bdr,#dadce0);border-radius:12px;overflow:hidden;transition:transform .15s" onmouseover="this.style.transform='translateY(-2px)'" onmouseout="this.style.transform='none'"><img src="${p.thumbnail.source}" alt="${p.title.replace(/"/g, '&quot;')}" loading="lazy" style="width:100%;height:150px;object-fit:cover;display:block;background:#f1f5f9"><div style="padding:8px 10px;font-size:.82rem;font-weight:700;white-space:nowrap;overflow:hidden;text-overflow:ellipsis">${p.title}</div></div>`;
            }).join("");
            imgGrid.querySelectorAll(".tesca-img-card").forEach(card => {
              card.addEventListener("click", () => {
                const imgEl = document.getElementById("tescaLbImg");
                imgEl.onerror = () => { imgEl.onerror = null; imgEl.src = card.dataset.fallback; };
                imgEl.src = card.dataset.src;
                document.getElementById("tescaLbTitle").textContent = card.dataset.title;
                document.getElementById("tescaLbLink").href = "/search?q=" + encodeURIComponent(card.dataset.title);
                lb.style.display = "flex";
              });
            });
          }).catch(() => { imgGrid.innerHTML = "<p>Could not load images.</p>"; });
      }

      if (mode === "news" && !newsBox.dataset.loaded) {
        newsBox.dataset.loaded = "1";
        newsBox.innerHTML = "<p>Loading latest articles...</p>";
        fetch("https://" + "en.wikipedia.org" + "/w/api.php?action=query&list=search&srlimit=6&format=json&origin=*&srsearch=" + encodeURIComponent(q + " 2026"))
          .then(r => r.json())
          .then(d => {
            const hits = (d && d.query && d.query.search) || [];
            if (!hits.length) { newsBox.innerHTML = "<p>No recent news found.</p>"; return; }
            newsBox.innerHTML = hits.map(h => `<div style="background:var(--card,#fff);border:1px solid var(--bdr,#dadce0);border-radius:14px;padding:16px 20px;margin-bottom:14px"><div style="font-size:.72rem;font-weight:800;color:var(--acc,#1a73e8);text-transform:uppercase">Tesca News</div><a href="/search?q=${encodeURIComponent(h.title)}" style="font-size:1.1rem;font-weight:700;color:var(--acc,#1a73e8);text-decoration:none;display:block;margin:4px 0">${h.title}</a><p style="font-size:.9rem;color:var(--sub,#4d5156)">${h.snippet.replace(/<[^>]+>/g, "")}...</p></div>`).join("");
          }).catch(() => { newsBox.innerHTML = "<p>Could not load news.</p>"; });
      }
    });
  });
})();
</script>
<!-- TESCA_ZEROCLICK_END -->
</body></html>""".replace("__STYLE__", STYLE).replace("__JS__", JS)










