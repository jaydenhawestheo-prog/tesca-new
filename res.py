from pag import JS, STYLE

RESULTS_HTML = r"""<!DOCTYPE html><html lang="en"><head>
<!-- TESCA_PWA_HEAD_START -->
<link rel="manifest" href="/manifest.json">
<link rel="icon" type="image/png" sizes="192x192" href="/icon-192.png">
<link rel="apple-touch-icon" sizes="192x192" href="/icon-192.png">
<meta name="theme-color" content="#14b8a6">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<meta name="apple-mobile-web-app-title" content="Tesca">
<script>
if ("serviceWorker" in navigator) {
  window.addEventListener("load", () => navigator.serviceWorker.register("/sw.js").catch(() => {}));
}
let _tescaDeferredPrompt = null;
window.addEventListener("beforeinstallprompt", e => {
  e.preventDefault();
  _tescaDeferredPrompt = e;
  if (document.getElementById("tescaInstallBtn")) return;
  const btn = document.createElement("button");
  btn.id = "tescaInstallBtn";
  btn.textContent = "Install Tesca App";
  btn.style.cssText = "position:fixed;right:18px;bottom:18px;z-index:9997;background:#0f172a;color:#14b8a6;border:1.5px solid #14b8a6;border-radius:999px;padding:10px 18px;font-weight:800;font-size:.86rem;cursor:pointer;box-shadow:0 8px 24px rgba(0,0,0,.3)";
  btn.onclick = async () => {
    if (!_tescaDeferredPrompt) return;
    _tescaDeferredPrompt.prompt();
    await _tescaDeferredPrompt.userChoice;
    _tescaDeferredPrompt = null;
    btn.remove();
  };
  document.body.appendChild(btn);
});
</script>
<!-- TESCA_PWA_HEAD_END --><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>{{q}} - Tesca Wiki</title><style>__STYLE__</style><style>@keyframes tefaSpin{to{transform:rotate(360deg)}}.tefa-spin{animation:tefaSpin 6s linear infinite;vertical-align:middle}</style></head><body>
<a href="/"><img src="/dod.png" alt="Tesca Logo" class="corner-logo"></a>
<header class="navbar"><a href="/" class="brand">Tesca</a><nav class="nav-links"><a href="/">Main Page</a>
<a href="/game" class="game-btn">Play Tesca Space</a><button type="button" class="theme-btn" onclick="toggleTheme()">Dark Mode</button></nav></header>
<div class="wrap"><main class="card"><form action="/search" class="hero-search" style="margin-top:0"><div class="search-wrap">
<input id="qInput" name="q" value="{{q}}" class="search-box" placeholder="Search Tesca..." autocomplete="off" required>
<button type="button" class="mic-btn" onclick="startVoice()">&#127908;</button></div>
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
    { id: "news", label: "News" },
    { id: "videos", label: "Videos" },{ id: "ai", label: "TEFA" }
  ];
  tabBar.innerHTML = tabs.map((t, i) => `<button type="button" data-tab="${t.id}" style="background:none;border:none;cursor:pointer;padding:4px 2px;font:inherit;color:${i===0?'var(--acc,#1a73e8)':'var(--sub,#5f6368)'};border-bottom:3px solid ${i===0?'var(--acc,#1a73e8)':'transparent'};transition:all .15s">${(t.id==="ai"?`<svg class="tefa-spin" width="22" height="22" viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg"><rect x="8" y="8" width="48" height="48" rx="6" stroke="#2563eb" stroke-width="5"/><rect x="21" y="21" width="22" height="22" rx="3" stroke="#38bdf8" stroke-width="4"/><path d="M8 8L21 21M56 8L43 21M8 56L21 43M56 56L43 43" stroke="#14b8a6" stroke-width="4"/></svg> TEFA`:t.label)}</button>`).join("");
  mainEl.insertBefore(tabBar, box);

  const imgGrid = document.createElement("div");
  imgGrid.id = "tescaImgGrid";
  imgGrid.style.cssText = "display:none;grid-template-columns:repeat(auto-fill,minmax(180px,1fr));gap:14px;margin-bottom:24px";
  mainEl.insertBefore(imgGrid, target);


  // Google Images-style Lightbox Modal
  const imgModal = document.createElement("div");
  imgModal.id = "tescaImgModal";
  imgModal.style.cssText = "display:none;position:fixed;inset:0;background:rgba(15,23,42,.92);backdrop-filter:blur(8px);z-index:9999;align-items:center;justify-content:center;padding:20px";
  imgModal.innerHTML = `<div style="background:#1e293b;border:1px solid #334155;border-radius:18px;max-width:900px;width:100%;overflow:hidden;box-shadow:0 24px 60px rgba(0,0,0,.7);color:#fff"><div style="background:#000;display:flex;align-items:center;justify-content:center;max-height:70vh;overflow:hidden"><img id="tescaLbImg" src="" alt="" style="max-width:100%;max-height:70vh;object-fit:contain"></div><div style="padding:14px 20px;display:flex;justify-content:space-between;align-items:center;gap:12px"><div id="tescaLbTitle" style="font-weight:700;font-size:.98rem;overflow:hidden;text-overflow:ellipsis;white-space:nowrap"></div><div style="display:flex;gap:10px;flex-shrink:0"><a id="tescaLbLink" href="#" target="_blank" rel="noopener" style="background:#14b8a6;color:#0f172a;text-decoration:none;padding:7px 14px;border-radius:999px;font-size:.82rem;font-weight:800">Open Full Image</a><button type="button" id="tescaLbClose" style="background:#334155;color:#fff;border:none;padding:7px 16px;border-radius:999px;font-size:.82rem;font-weight:700;cursor:pointer">Close</button></div></div></div>`;
  document.body.appendChild(imgModal);
  const closeLb = () => { imgModal.style.display = "none"; };
  imgModal.addEventListener("click", e => { if (e.target === imgModal) closeLb(); });
  document.getElementById("tescaLbClose").addEventListener("click", closeLb);
  imgGrid.addEventListener("click", e => {
    const a = e.target.closest("a");
    if (!a) return;
    e.preventDefault();
    const img = a.querySelector("img");
    document.getElementById("tescaLbImg").src = (img && img.src) || a.href;
    document.getElementById("tescaLbTitle").textContent = a.textContent.trim() || "Tesca Image";
    document.getElementById("tescaLbLink").href = a.href;
    imgModal.style.display = "flex";
  });

  const newsBox = document.createElement("div");
  newsBox.id = "tescaNewsBox";
  newsBox.style.cssText = "display:none;margin-bottom:24px";
  mainEl.insertBefore(newsBox, target);

  const videoBox = document.createElement("div");
  videoBox.id = "tescaVideoBox";
  videoBox.style.cssText = "display:none;margin-bottom:24px";
  mainEl.insertBefore(videoBox, target);const tefaBox=document.createElement("div");tefaBox.style.display="none";mainEl.insertBefore(tefaBox,target);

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
  fetch("https://en.wikipedia.org/w/api.php?action=query&list=search&srlimit=5&format=json&origin=*&srsearch=" + encodeURIComponent(q))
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
      videoBox.style.display=mode==="videos"?"block":"none";tefaBox.style.display=mode==="ai"?"block":"none";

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
              lb.innerHTML = `<div style="background:var(--card,#fff);color:#14b8a6 !important;border-radius:18px;max-width:760px;width:100%;overflow:hidden;box-shadow:0 24px 60px rgba(0,0,0,0.65);text-align:center"><div style="background:#000;display:flex;align-items:center;justify-content:center;max-height:70vh"><img id="tescaLbImg" src="" alt="" style="max-width:100%;max-height:70vh;object-fit:contain;display:block"></div><div style="padding:16px 20px;display:flex;flex-wrap:wrap;gap:12px;align-items:center;justify-content:space-between"><div id="tescaLbTitle" style="font-size:1.05rem;font-weight:800;text-align:left;color:#14b8a6"></div><div style="display:flex;gap:10px"><a id="tescaLbLink" href="#" style="background:#0f172a;border:1.5px solid #14b8a6;color:#14b8a6;text-decoration:none;padding:9px 18px;border-radius:999px;font-size:.88rem;font-weight:700">Search Topic &rarr;</a><button type="button" id="tescaLbClose" style="background:var(--bdr,#e2e8f0);color:#14b8a6;border:none;padding:9px 18px;border-radius:999px;font-size:.88rem;font-weight:700;cursor:pointer">Close</button></div></div></div>`;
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

if(mode==="ai"&&!tefaBox.dataset.ok){tefaBox.dataset.ok=1;tefaBox.innerHTML=`<div style="border:1.5px solid #14b8a6;border-radius:16px;padding:18px;background:rgba(20,184,166,.07)"><div style="font-weight:800;color:#0044cc;margin-bottom:12px"><svg class="tefa-spin" width="22" height="22" viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg"><rect x="8" y="8" width="48" height="48" rx="6" stroke="#2563eb" stroke-width="5"/><rect x="21" y="21" width="22" height="22" rx="3" stroke="#38bdf8" stroke-width="4"/><path d="M8 8L21 21M56 8L43 21M8 56L21 43M56 56L43 43" stroke="#14b8a6" stroke-width="4"/></svg> TEFA AI</div><div id="tLog" style="display:flex;flex-direction:column;gap:10px"></div><form id="tFrm" style="display:flex;gap:8px;margin-top:12px"><input id="tInp" placeholder="Ask TEFA..." style="flex:1;padding:10px 14px;border-radius:999px;border:1px solid #cbd5e1"><button style="background:#0044cc;color:#fff;border:0;border-radius:999px;padding:10px 18px;font-weight:700">Ask</button></form></div>`;const log=document.getElementById("tLog"),ask=async p=>{const _pl=p.toLowerCase();if(_pl.includes("play tesca space")||_pl.includes("launch tesca space")||_pl.includes("open tesca space")||_pl.includes("play space")||_pl.includes("play game")){window.location.href="/game";return;}if(/\b(?:play|launch|open)\s+(?:tesca\s+)?(?:space|game)\b/i.test(p)){window.location.href="/game";return;}log.innerHTML+=`<div style="align-self:flex-end;background:#0044cc;color:#fff;padding:8px 14px;border-radius:14px">${p}</div>`;const d=await fetch("/api/ai",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({q:p,context:window._tefaLast||""})}).then(x=>x.json());if(d.redirect){window.location.href=d.redirect;return;}window._tefaLast=d.answer||"";const s=(d.sources||[]).map((x,i)=>`<a href="${x.url}" target="_blank" style="font-size:.75rem;margin-right:6px">[${i+1}] ${x.domain}</a>`).join("");const c=(d.followups||[]).map(f=>`<button type="button" onclick="document.getElementById('tInp').value='${f}';document.getElementById('tFrm').requestSubmit()" style="margin:4px 4px 0 0;border:1px solid #0044cc;background:none;color:#0044cc;border-radius:999px;padding:3px 10px;font-size:.75rem;cursor:pointer">${f}</button>`).join("");log.innerHTML+=`<div style="background:var(--card,#fff);border:1px solid #dadce0;padding:12px;border-radius:14px">${(d.answer||"").replace(/\*\*(.+?)\*\*/g,"<b>$1</b>").replace(/\n/g,"<br>")}<div style="margin-top:8px">${s}</div><div>${c}</div></div>`;};document.getElementById("tFrm").onsubmit=e=>{e.preventDefault();const v=tInp.value.trim();if(v){tInp.value="";ask(v);}};ask(q);}
      if (mode === "videos" && !videoBox.dataset.loaded) {
        videoBox.dataset.loaded = "1";
        const ytSearch = "https://www.youtube.com/results?search_query=" + encodeURIComponent(q);
        videoBox.innerHTML = `<div style="display:flex;flex-direction:column;gap:14px">${[1,2,3,4].map(() => `<div style="display:flex;gap:16px;padding:12px;border-radius:14px;background:var(--card,#fff);border:1px solid var(--bdr,#dadce0)"><div style="width:210px;height:118px;border-radius:10px;background:var(--bdr,#e2e8f0);flex-shrink:0"></div><div style="flex:1"><div style="height:18px;width:70%;background:var(--bdr,#e2e8f0);border-radius:6px;margin-bottom:10px"></div><div style="height:13px;width:40%;background:var(--bdr,#e2e8f0);border-radius:6px"></div></div></div>`).join("")}</div>`;

        let vModal = document.getElementById("tescaVideoModal");
        if (!vModal) {
          vModal = document.createElement("div");
          vModal.id = "tescaVideoModal";
          vModal.style.cssText = "display:none;position:fixed;inset:0;background:rgba(0,0,0,.85);backdrop-filter:blur(6px);z-index:9999;align-items:center;justify-content:center;padding:20px";
          vModal.innerHTML = `<div style="background:#0f172a;border:1px solid #334155;border-radius:18px;max-width:860px;width:100%;overflow:hidden;box-shadow:0 24px 60px rgba(0,0,0,.7)"><div style="position:relative;padding-top:56.25%;background:#000"><iframe id="tescaYtFrame" src="" allow="autoplay; encrypted-media; picture-in-picture" allowfullscreen style="position:absolute;inset:0;width:100%;height:100%;border:0"></iframe></div><div style="padding:14px 20px;display:flex;justify-content:space-between;align-items:center;gap:12px;color:#fff"><div id="tescaVmTitle" style="font-weight:700;font-size:1rem;overflow:hidden;text-overflow:ellipsis;white-space:nowrap"></div><div style="display:flex;gap:10px;flex-shrink:0"><a id="tescaVmExt" href="#" target="_blank" rel="noopener" style="background:#ff0000;color:#fff;text-decoration:none;padding:7px 14px;border-radius:999px;font-size:.82rem;font-weight:700">Open on YouTube</a><button type="button" id="tescaVmClose" style="background:#334155;color:#fff;border:none;padding:7px 16px;border-radius:999px;font-size:.82rem;font-weight:700;cursor:pointer">Close</button></div></div></div>`;
          document.body.appendChild(vModal);
          const closeModal = () => { vModal.style.display = "none"; document.getElementById("tescaYtFrame").src = ""; };
          vModal.addEventListener("click", e => { if (e.target === vModal) closeModal(); });
          document.getElementById("tescaVmClose").addEventListener("click", closeModal);
          document.addEventListener("keydown", e => { if (e.key === "Escape") closeModal(); });
        }

        fetch("/api/videos?q=" + encodeURIComponent(q))
          .then(r => r.json())
          .then(data => {
            const vids = (data && data.videos) || [];
            if (!vids.length) {
              fetch("https://commons.wikimedia.org/w/api.php?action=query&generator=search&gsrsearch=filetype:video+" + encodeURIComponent(q) + "&gsrnamespace=6&gsrlimit=8&prop=videoinfo|imageinfo&viprop=url|thumburl|duration&viurlwidth=480&iiprop=url|thumburl&iiurlwidth=480&format=json&origin=*")
                .then(wr => wr.json())
                .then(wd => {
                  const pages = Object.values((wd && wd.query && wd.query.pages) || {});
                  if (!pages.length) {
                    videoBox.innerHTML = `<div style="background:var(--card,#fff);border:1px solid var(--bdr,#dadce0);border-radius:14px;padding:18px 20px"><p style="margin-bottom:12px">No inline video previews available for "${q}".</p><a href="${ytSearch}" target="_blank" rel="noopener" style="display:inline-block;background:#ff0000;color:#fff;text-decoration:none;padding:8px 16px;border-radius:999px;font-size:.85rem;font-weight:700">Watch on YouTube &rarr;</a></div>`;
                    return;
                  }
                  videoBox.innerHTML = pages.map(p => {
                    const info = (p.videoinfo && p.videoinfo[0]) || (p.imageinfo && p.imageinfo[0]) || {};
                    const title = p.title.replace(/^File:/i, "").replace(/\.[^.]+$/, "");
                    const thumb = info.thumburl || "";
                    const vidUrl = info.url || "";
                    const dur = info.duration ? Math.floor(info.duration / 60) + ":" + String(Math.round(info.duration % 60)).padStart(2, "0") : "Video";
                    return `<a href="${vidUrl}" target="_blank" rel="noopener" style="display:flex;flex-wrap:wrap;gap:16px;align-items:flex-start;padding:12px;margin-bottom:12px;border-radius:14px;background:var(--card,#fff);border:1px solid var(--bdr,#dadce0);text-decoration:none;color:inherit"><div style="position:relative;width:220px;max-width:100%;aspect-ratio:16/9;border-radius:10px;overflow:hidden;background:#000;flex-shrink:0">${thumb ? `<img src="${thumb}" alt="" style="width:100%;height:100%;object-fit:cover;display:block">` : ""}<span style="position:absolute;bottom:6px;right:6px;background:rgba(0,0,0,.85);color:#fff;padding:2px 6px;border-radius:5px;font-size:.74rem;font-weight:700">${dur}</span></div><div style="flex:1;min-width:200px"><div style="font-size:.76rem;color:var(--sub,#5f6368);margin-bottom:4px">Wikimedia Commons &bull; Archive Video</div><div style="font-size:1.12rem;font-weight:700;color:var(--acc,#1a0dab);line-height:1.35">${title}</div></div></a>`;
                  }).join("");
                });
              return;
            }
            videoBox.innerHTML = vids.map(v => `
              <div class="tesca-vid-row" data-vid="${v.id}" data-title="${v.title.replace(/"/g, "&quot;")}" data-url="${v.url}" style="display:flex;flex-wrap:wrap;gap:16px;align-items:flex-start;padding:12px;margin-bottom:12px;border-radius:14px;background:var(--card,#fff);border:1px solid var(--bdr,#dadce0);cursor:pointer;transition:box-shadow .15s,transform .15s" onmouseover="this.style.boxShadow='0 4px 16px rgba(0,0,0,.1)';this.style.transform='translateY(-1px)'" onmouseout="this.style.boxShadow='none';this.style.transform='none'">
                <div style="position:relative;width:220px;max-width:100%;aspect-ratio:16/9;border-radius:10px;overflow:hidden;background:#000;flex-shrink:0">
                  <img src="${v.thumb}" alt="" loading="lazy" style="width:100%;height:100%;object-fit:cover;display:block">
                  <div style="position:absolute;inset:0;display:flex;align-items:center;justify-content:center;background:rgba(0,0,0,.18)">
                    <div style="width:38px;height:38px;border-radius:50%;background:rgba(0,0,0,.72);color:#fff;display:flex;align-items:center;justify-content:center;font-size:.95rem;padding-left:2px">&#9654;</div>
                  </div>
                  <span style="position:absolute;bottom:6px;right:6px;background:rgba(0,0,0,.85);color:#fff;padding:2px 6px;border-radius:5px;font-size:.74rem;font-weight:700">${v.duration}</span>
                </div>
                <div style="flex:1;min-width:200px">
                  <div style="font-size:.76rem;color:var(--sub,#5f6368);margin-bottom:4px;display:flex;align-items:center;gap:6px">
                    <span style="color:#ff0000;font-weight:800">&#9654; YouTube</span> &bull; <span>${v.channel}</span>${v.published ? ` &bull; <span>${v.published}</span>` : ""}
                  </div>
                  <div style="font-size:1.12rem;font-weight:700;color:var(--acc,#1a0dab);line-height:1.35;margin-bottom:6px">${v.title}</div>
                  ${v.snippet ? `<div style="font-size:.86rem;color:var(--sub,#4d5156);line-height:1.45;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden">${v.snippet}</div>` : ""}
                </div>
              </div>
            `).join("");

            videoBox.querySelectorAll(".tesca-vid-row").forEach(row => {
              row.addEventListener("click", () => {
                document.getElementById("tescaYtFrame").src = "https://www.youtube-nocookie.com/embed/" + row.dataset.vid + "?autoplay=1";
                document.getElementById("tescaVmTitle").textContent = row.dataset.title;
                document.getElementById("tescaVmExt").href = row.dataset.url;
                vModal.style.display = "flex";
              });
            });
          }).catch(() => { videoBox.innerHTML = "<p>Could not load videos.</p>"; });
      }
    });
  });
})();
</script>
<!-- TESCA_ZEROCLICK_END -->
<!-- TESCA_AUTOCOMPLETE_START -->
<style>
  #tescaSuggestBox {
    opacity: 0;
    transform: translateY(-6px) scale(0.99);
    pointer-events: none;
    transition: opacity 0.16s cubic-bezier(0.2, 0, 0, 1), transform 0.16s cubic-bezier(0.2, 0, 0, 1);
    will-change: opacity, transform;
  }
  #tescaSuggestBox.open {
    opacity: 1;
    transform: translateY(0) scale(1);
    pointer-events: auto;
  }
  .tesca-sug-row {
    color: #14b8a6 !important;
    padding: 11px 18px;
    cursor: pointer;
    font-size: .96rem;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
    transition: background-color 0.12s ease, color 0.12s ease, padding-left 0.12s ease;
  }
  .tesca-sug-row.active {
    background: rgba(20, 184, 166, 0.16);
    color: #14b8a6;
    padding-left: 22px;
  }
</style>
<script>
(function(){
  const input = document.querySelector('input[name="q"]');
  if (!input) return;
  input.setAttribute("autocomplete", "off");
  input.setAttribute("autocorrect", "off");
  input.setAttribute("spellcheck", "false");

  const form = input.closest("form") || input.parentElement;
  if (getComputedStyle(form).position === "static") {
    form.style.position = "relative";
  }

  const box = document.createElement("div");
  box.id = "tescaSuggestBox";
  box.style.cssText = "position:absolute;left:0;right:0;top:calc(100% + 6px);background:var(--pill,#fff);color:#14b8a6 !important;border:1.5px solid #14b8a6;color:#14b8a6;border-radius:16px;box-shadow:0 12px 32px rgba(0,0,0,0.2);z-index:9998;overflow:hidden;text-align:left;backdrop-filter:blur(14px)";
  form.appendChild(box);

  const TRENDING = [
    "ISRO", "Chandrayaan-3", "Bengaluru weather", "Space exploration",
    "Python programming", "Artificial intelligence", "James Webb Space Telescope"
  ];
  const HISTORY_KEY = "tesca_recent_searches";
  const cache = new Map();
  let timer = null;
  let controller = null;
  let items = [];
  let activeIdx = -1;

  function getHistory() {
    try { return JSON.parse(localStorage.getItem(HISTORY_KEY) || "[]"); } catch (e) { return []; }
  }

  function saveHistory(term) {
    if (!term) return;
    try {
      const list = [term, ...getHistory().filter(x => x.toLowerCase() !== term.toLowerCase())].slice(0, 5);
      localStorage.setItem(HISTORY_KEY, JSON.stringify(list));
    } catch (e) {}
  }

  form.addEventListener("submit", () => saveHistory(input.value.trim()));

  function openBox() {
    requestAnimationFrame(() => box.classList.add("open"));
  }

  function hide() {
    box.classList.remove("open");
    activeIdx = -1;
  }

  function highlight(idx) {
    const rows = box.querySelectorAll(".tesca-sug-row");
    rows.forEach((r, i) => r.classList.toggle("active", i === idx));
  }

  function submitChoice(val) {
    input.value = val;
    saveHistory(val);
    hide();
    if (form.tagName === "FORM") form.submit();
    else window.location.href = "/search?q=" + encodeURIComponent(val);
  }

  function render(list, q, isRecent = false) {
    items = list;
    activeIdx = -1;
    if (!list.length) { hide(); return; }
    const ql = q.toLowerCase();
    box.innerHTML = list.map((text, i) => {
      const low = text.toLowerCase();
      const label = (ql && low.startsWith(ql))
        ? `${text.slice(0, q.length)}<strong>${text.slice(q.length)}</strong>`
        : text;
      const badge = isRecent
        ? `<span style="font-size:.72rem;opacity:.55;font-weight:600">Recent</span>`
        : "";
      return `<div class="tesca-sug-row" data-idx="${i}"><span style="display:flex;align-items:center;gap:10px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap"><span style="opacity:.55;font-size:.85rem">${isRecent ? "&#128337;" : "&#128269;"}</span><span>${label}</span></span>${badge}</div>`;
    }).join("");
    openBox();

    box.querySelectorAll(".tesca-sug-row").forEach(row => {
      row.addEventListener("pointerenter", () => {
        activeIdx = parseInt(row.dataset.idx, 10);
        highlight(activeIdx);
      });
      row.addEventListener("pointerdown", e => {
        e.preventDefault();
        submitChoice(items.at(parseInt(row.dataset.idx, 10)));
      });
    });
  }

  function getInstantLocal(q) {
    const ql = q.toLowerCase();
    const pool = [...new Set([...getHistory(), ...TRENDING])];
    return pool.filter(item => item.toLowerCase().includes(ql)).slice(0, 4);
  }

  async function fetchSuggestions(q) {
    if (cache.has(q)) {
      render(cache.get(q), q);
      return;
    }
    if (controller) controller.abort();
    controller = new AbortController();
    try {
      const url = "https://en.wikipedia.org/w/api.php?action=opensearch&limit=7&namespace=0&format=json&origin=*&search=" + encodeURIComponent(q);
      const res = await fetch(url, { signal: controller.signal });
      const data = await res.json();
      const remote = Array.isArray(data) && Array.isArray(data.at(1)) ? data.at(1) : [];
      const merged = [...new Set([...getInstantLocal(q), ...remote])].slice(0, 7);
      cache.set(q, merged);
      if (input.value.trim() === q) render(merged, q);
    } catch (e) {}
  }

  input.addEventListener("input", () => {
    const q = input.value.trim();
    clearTimeout(timer);
    if (!q) {
      const hist = getHistory();
      render(hist.length ? hist : TRENDING.slice(0, 5), "", hist.length > 0);
      return;
    }
    if (cache.has(q)) {
      render(cache.get(q), q);
      return;
    }
    // Show instant 0ms local matches immediately while remote results load
    const instant = getInstantLocal(q);
    if (instant.length) render(instant, q);
    timer = setTimeout(() => fetchSuggestions(q), 65);
  });

  input.addEventListener("focus", () => {
    const q = input.value.trim();
    if (!q) {
      const hist = getHistory();
      render(hist.length ? hist : TRENDING.slice(0, 5), "", hist.length > 0);
    } else if (cache.has(q)) {
      render(cache.get(q), q);
    } else {
      const instant = getInstantLocal(q);
      if (instant.length) render(instant, q);
    }
  });

  input.addEventListener("keydown", e => {
    if (!box.classList.contains("open") || !items.length) return;
    if (e.key === "ArrowDown") {
      e.preventDefault();
      activeIdx = (activeIdx + 1) % items.length;
      highlight(activeIdx);
      input.value = items.at(activeIdx);
    } else if (e.key === "ArrowUp") {
      e.preventDefault();
      activeIdx = (activeIdx - 1 + items.length) % items.length;
      highlight(activeIdx);
      input.value = items.at(activeIdx);
    } else if (e.key === "Escape") {
      hide();
    }
  });

  document.addEventListener("pointerdown", e => {
    if (!form.contains(e.target)) hide();
  });
})();
</script>
<!-- TESCA_AUTOCOMPLETE_END -->
</body></html>""".replace("__STYLE__", STYLE).replace("__JS__", JS)










