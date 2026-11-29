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
})();
</script>
<!-- TESCA_ZEROCLICK_END -->
</body></html>""".replace("__STYLE__", STYLE).replace("__JS__", JS)










