"use strict";
const $ = (s, el = document) => el.querySelector(s);
const app = $("#app");
const esc = Portal.esc;
const MODULE = "aardrijkskunde";
let ME = null, HOME = null, cleanup = null;
const MAPS = {};

// ---------- helpers ----------
async function api(path, body) {
  const opt = body === undefined ? {} : { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) };
  const r = await fetch(`/api/m/${MODULE}/` + path, opt);
  const data = await r.json().catch(() => ({}));
  if (r.status === 401 || (r.status === 403 && data.error === "must_change")) { location.href = "/"; throw new Error(data.error); }
  if (!r.ok) throw new Error(data.error || "Er ging iets mis");
  return data;
}
function toast(msg, ms = 2600) {
  const t = $("#toast"); t.textContent = msg; t.hidden = false;
  clearTimeout(toast._t); toast._t = setTimeout(() => (t.hidden = true), ms);
}
const pick = a => a[Math.floor(Math.random() * a.length)];
const PRAISE = ["Goed zo!", "Super!", "Helemaal goed!", "Knap!", "Top!", "Prima!"];
const OOPS = ["Helaas!", "Jammer!", "Niet goed, kijk:", "Fout, maar nu weet je het:"];
const LVL = { R: "R · weten", T1: "T1 · toepassen", T2: "T2 · nieuw toepassen", I: "I · inzicht" };
const PLACE_NAMES = {};

async function loadMap(name) {
  if (!MAPS[name]) MAPS[name] = await fetch(`/aardrijkskunde/${name}.json?v=1`).then(r => r.json());
  return MAPS[name];
}
// dots: list of place keys; marks: {key: "hl"|"right"|"wrong"}; labels: {key: text}
function mapSVG(M, { dots = [], marks = {}, labels = {}, clickable = false, numbers = true } = {}) {
  let s = `<svg class="map ${clickable ? "clickable" : ""}" viewBox="0 0 ${M.w} ${M.h}" xmlns="http://www.w3.org/2000/svg">
    <rect x="0" y="0" width="${M.w}" height="${M.h}" fill="#cfe8f5"/><path class="land" d="${M.land}"/>`;
  dots.forEach((k, i) => {
    const [x, y] = M.places[k];
    const cls = marks[k] || (Object.keys(marks).length && !labels[k] ? "dim" : "");
    s += `<circle class="dot ${cls}" data-k="${k}" cx="${x}" cy="${y}" r="21"/>`;
    if (numbers) s += `<text class="dn" x="${x}" y="${y}">${i + 1}</text>`;
    if (clickable) s += `<circle class="hit" data-k="${k}" cx="${x}" cy="${y}" r="38"/>`;
  });
  for (const [k, t] of Object.entries(labels)) {
    const [x, y] = M.places[k];
    const left = x > M.w * 0.72;
    s += `<text class="lbl" x="${left ? x - 27 : x + 27}" y="${y + 9}" text-anchor="${left ? "end" : "start"}">${esc(t)}</text>`;
  }
  return s + "</svg>";
}

// ---------- router ----------
window.addEventListener("hashchange", render);
async function render() {
  if (cleanup) { cleanup(); cleanup = null; }
  const b = await Portal.boot(MODULE);
  if (!b) return;
  ME = b.me;
  HOME = await api("home");
  const [route, a, c] = location.hash.replace(/^#\/?/, "").split("/");
  const views = { "": viewHome, kies: viewFocus, oefen: viewPlay, toets: viewToets, lijst: viewList, kaart: viewKaart, scores: viewScores };
  window.scrollTo(0, 0);
  (views[route] || viewHome)(a, c);
}

// ---------- home ----------
const pctTxt = e => e.n ? `${e.pct}% goed (laatste ${e.n})` : "nog niet geoefend";
const lvlCls = p => p >= 80 ? "good" : p >= 55 ? "" : "bad";
function viewHome() {
  const h = HOME;
  const ex = h.exercises.filter(e => e.key !== "toets");
  const toets = h.exercises.find(e => e.key === "toets");
  const rec = (ex.find(e => !(e.n >= 20 && e.pct >= 80)) || toets).key;
  const [yy, mm, dd] = h.toets_datum.split("-");
  const count = { begrippen: `${h.counts.begrippen} begrippen`, typen: `${h.counts.begrippen} begrippen`, vragen: `${h.counts.vragen} vragen`,
                  volgorde: `${h.counts.volgorde} processen`, kaart: `${h.counts.kaart} plekken` };
  app.innerHTML = `<h1>Hoi ${esc(h.name)}! 🌊</h1>
    <div class="chips"><span class="chip">🔥 ${h.streak} ${h.streak === 1 ? "dag" : "dagen"} op rij</span>
      <span class="chip">⭐ ${h.xp} punten</span><span class="chip">🏆 Beste oefentoets: ${h.best ? h.best + "%" : "–"}</span>
      <span class="chip">📅 ${h.today} / ${h.goal} vragen vandaag ${h.today >= h.goal ? "✅" : ""}</span></div>
    ${h.days_left !== null ? `<div class="card countdown" style="margin-bottom:12px">📆 Toets op ${+dd}-${+mm}-${yy}: nog <b>${h.days_left}</b> ${h.days_left === 1 ? "dag" : "dagen"}.
      <span class="muted small">Elke dag 20 vragen is genoeg om alles een paar keer te zien.</span></div>` : ""}
    <div class="card" style="margin-bottom:12px"><b>Hoe goed ken je elke week?</b>
      ${h.wqs.map(w => `<div class="wq-row"><span class="nm">${esc(w.name)}</span>
        <div class="bar ${w.n ? lvlCls(w.pct) : ""}"><i style="width:${w.n ? w.pct : 0}%"></i></div>
        <span class="pc">${w.n ? w.pct + "%" : "–"}</span></div>`).join("")}
      <div class="small muted" style="margin-top:6px">Gemeten over je laatste 30 antwoorden per week.</div></div>
    <div class="grid steps">
      <a class="card tile" href="#/lijst"><h3>📖 Woordenlijst lezen</h3><div class="muted small">Alle ${h.counts.begrippen} begrippen per week, om eerst door te lezen.</div></a>
      ${ex.map(e => `<a class="card tile ${e.key === rec ? "sel" : ""}" href="#/kies/${e.key}"><h3>${esc(e.name)}</h3>
        <div class="muted small">${esc(e.desc)} <i>(${count[e.key]})</i></div>
        <div class="pct">${pctTxt(e)}${e.n >= 20 && e.pct >= 80 ? " ✅" : ""}${e.key === rec ? " · 👉 <b>doe dit nu</b>" : ""}</div></a>`).join("")}
      <a class="card tile ${rec === "toets" ? "sel" : ""}" href="#/toets"><h3>📝 ${esc(toets.name)}</h3><div class="muted small">${esc(toets.desc)}</div>
        <div class="pct">${h.best ? `Beste: ${h.best}%` : "Nog niet gedaan"}</div></a>
    </div>`;
}

function viewFocus(ex) {
  const e = HOME.exercises.find(x => x.key === ex);
  if (!e) { location.hash = "#/"; return; }
  const choices = ex === "kaart"
    ? HOME.groups.map(g => `<a class="card tile" href="#/oefen/kaart/${g.key}"><h3>${esc(g.name)}</h3></a>`).join("")
    : HOME.wqs.map(w => `<a class="card tile" href="#/oefen/${ex}/${w.key}"><h3>${esc(w.name.split(" · ")[0])}</h3><div class="muted small">${esc(w.name.split(" · ")[1])}</div></a>`).join("");
  app.innerHTML = `<a href="#/">← Terug</a><h1>${esc(e.name)}</h1><p class="muted">${esc(e.desc)}</p>
    <h2>Wat wil je oefenen?</h2>
    <div class="grid">${choices}
      <a class="card tile" href="#/oefen/${ex}/alle"><h3>🌍 Alles door elkaar</h3></a>
      <a class="card tile" href="#/oefen/${ex}/zwak"><h3>⚠️ Mijn moeilijke vragen</h3><div class="muted small">wat je vaak fout had</div></a>
    </div>`;
}

// ---------- one question ----------
function promptHTML(q) {
  const meta = `<div class="q-meta"><span class="lvl">${esc(q.wq_name)}</span>${q.lvl ? `<span class="lvl ${q.lvl}">${LVL[q.lvl]}</span>` : ""}</div>`;
  const isTerm = q.kind === "choice" && q.long;
  return `${meta}${q.text ? `<div class="q-text">${esc(q.text)}</div>` : ""}${q.big ? `<div class="q-big ${isTerm ? "term" : ""}">${esc(q.big)}</div>` : ""}`;
}
function feedbackHTML(res, q) {
  const ok = res.result === "correct";
  const title = ok ? pick(PRAISE) : res.result === "almost" ? "Bijna! Let op de spelling." : pick(OOPS);
  let sol = "";
  if (!ok) {
    if (q.kind === "order") sol = `<div class="solution">Goede volgorde:<ol>${res.answer.map(s => `<li>${esc(s)}</li>`).join("")}</ol></div>`;
    else if (q.kind === "mapclick") sol = `<div class="sol">${esc(PLACE_NAMES[res.answer] || "")}</div>`;
    else sol = `<div class="sol">${esc(res.answer)}</div>`;
  } else if (res.result === "almost" || q.kind === "type") sol = `<div class="sol">${esc(res.answer)}</div>`;
  return `<div class="feedback ${res.result} pop"><div class="title">${ok ? "✅" : res.result === "almost" ? "🟡" : "❌"} ${esc(title)}
    ${res.xp_gained ? `<span class="small muted">+${res.xp_gained}</span>` : ""}</div>${sol}
    ${res.why ? `<div class="why">💡 ${esc(res.why)}</div>` : ""}</div>`;
}

async function showQuestion(container, ex, focus, onDone, seen = []) {
  const q = await api("question", { ex, focus, seen });
  const M = q.map ? await loadMap(q.map) : null;
  let answered = false, input = "";
  if (q.kind === "choice" || q.kind === "mapchoice")
    input = `<div class="options ${q.long ? "long" : ""} ${q.options.length === 2 ? "two" : ""}">${q.options.map((o, i) => `<button class="opt" data-i="${i}"><span class="n">${i + 1}</span>${esc(o)}</button>`).join("")}</div>`;
  if (q.kind === "type")
    input = `<form class="answer-row" id="f"><input id="inp" autocomplete="off" autocapitalize="off" autocorrect="off" spellcheck="false" placeholder="typ het begrip"><button>OK</button></form>
      <div class="hint">Tip: ${esc(q.hint)}</div>`;
  if (q.kind === "order")
    input = `<div class="order-line" id="line"></div><div class="order-pool" id="pool">${q.items.map((s, i) => `<button class="step" data-i="${i}"><span class="k">${i + 1}</span><span>${esc(s)}</span></button>`).join("")}</div>
      <div class="row" style="justify-content:center;margin-top:12px"><button class="secondary" id="clear">Opnieuw</button><button id="check">Controleer</button></div>`;
  const marks0 = q.kind === "mapchoice" ? { [q.highlight]: "hl" } : {};
  container.innerHTML = `${q.note ? `<p class="small muted">${esc(q.note)}</p>` : ""}${promptHTML(q)}
    ${M ? `<div class="map-wrap" id="mapbox">${mapSVG(M, { dots: q.dots, marks: marks0, clickable: q.kind === "mapclick", numbers: q.kind === "mapclick" })}</div>` : ""}
    ${input}<div id="fb"></div>`;
  const inp = $("#inp", container);
  if (inp) inp.focus();

  async function answer(given, idx) {
    if (answered) return; answered = true;
    const res = await api("answer", { qid: q.qid, answer: String(given) });
    if (M) {
      const key = q.kind === "mapclick" ? res.answer : q.highlight;
      const marks = { [key]: "right" };
      if (q.kind === "mapclick" && res.result !== "correct" && given) marks[given] = "wrong";
      const labels = {};
      for (const k of Object.keys(marks)) labels[k] = PLACE_NAMES[k] || "";
      $("#mapbox", container).innerHTML = mapSVG(M, { dots: q.dots, marks, labels, numbers: false });
    }
    if (q.kind === "choice" || q.kind === "mapchoice") container.querySelectorAll(".opt").forEach((b, j) => {
      b.disabled = true;
      if (q.options[j] === res.answer) b.classList.add("right"); else if (j === idx) b.classList.add("wrong");
    });
    if (inp) { inp.readOnly = true; inp.style.borderColor = res.result === "correct" ? "var(--good)" : res.result === "almost" ? "var(--warn)" : "var(--bad)"; }
    if (q.kind === "order") {
      container.querySelectorAll("#line .step").forEach((b, j) => b.classList.add(b.dataset.t === res.answer[j] ? "ok" : "bad"));
      $("#check", container).disabled = true; $("#clear", container).disabled = true;
    }
    if (res.result === "wrong") container.classList.add("shake");
    onDone(res, q);
  }
  if (q.kind === "mapclick") $("#mapbox", container).addEventListener("click", e => {
    const el = e.target.closest("[data-k]"); if (el) answer(el.dataset.k);
  });
  if (q.kind === "choice" || q.kind === "mapchoice") container.querySelectorAll(".opt").forEach(b => b.onclick = () => answer(q.options[+b.dataset.i], +b.dataset.i));
  if (inp) $("#f", container).onsubmit = e => { e.preventDefault(); if (!answered && inp.value.trim()) answer(inp.value.trim()); };
  if (q.kind === "order") {
    let built = [];
    const draw = () => {
      $("#line", container).innerHTML = built.length ? built.map((i, j) => `<button class="step" data-b="${j}" data-t="${esc(q.items[i])}"><span class="k">${j + 1}</span><span>${esc(q.items[i])}</span></button>`).join("")
        : `<span class="muted small" style="text-align:center;padding:8px">Tik hieronder op de stap die als eerste komt.</span>`;
      container.querySelectorAll("#pool .step").forEach(b => b.classList.toggle("used", built.includes(+b.dataset.i)));
      container.querySelectorAll("[data-b]").forEach(b => b.onclick = () => { if (!answered) { built.splice(+b.dataset.b, 1); draw(); } });
    };
    container.querySelectorAll("#pool .step").forEach(b => b.onclick = () => { const i = +b.dataset.i; if (!answered && !built.includes(i)) { built.push(i); draw(); } });
    $("#clear", container).onclick = () => { if (!answered) { built = []; draw(); } };
    $("#check", container).onclick = () => {
      if (built.length < q.items.length) return toast("Zet eerst alle stappen op een rij.");
      answer(built.map(i => q.items[i]).join("\n"));
    };
    draw();
  }
  return { q, isAnswered: () => answered, answerChoice: i => (q.kind === "choice" || q.kind === "mapchoice") && i < q.options.length && answer(q.options[i], i) };
}

async function viewPlay(ex, focus) {
  await loadNames();
  const s = { n: 0, ok: 0 };
  let cur = null;
  const bar = () => `<span class="chip">✅ ${s.ok} / ${s.n}</span>`;
  async function next() {
    app.innerHTML = `<div class="qhead"><a href="#/kies/${ex}">← Stoppen</a>${bar()}</div><div class="card" id="qc"></div>`;
    window.scrollTo(0, 0);
    cur = await showQuestion($("#qc"), ex, focus, res => {
      s.n++; if (res.result === "correct") s.ok++;
      $(".qhead .chip").outerHTML = bar();
      $("#fb").innerHTML = feedbackHTML(res, cur.q) + `<button class="next" id="nx">Volgende ↵</button>`;
      $("#nx").onclick = next;
      if (!$("#inp")) $("#nx").focus();
    });
  }
  const key = e => {
    if (!cur) return;
    if (!cur.isAnswered() && /^[1-4]$/.test(e.key) && document.activeElement.tagName !== "INPUT") cur.answerChoice(+e.key - 1);
    else if (cur.isAnswered() && e.key === "Enter" && $("#nx")) { e.preventDefault(); next(); }
  };
  document.addEventListener("keydown", key);
  cleanup = () => document.removeEventListener("keydown", key);
  next();
}

async function loadNames() {
  if (Object.keys(PLACE_NAMES).length) return;
  const k = await api("kaart");
  Object.assign(PLACE_NAMES, k.names);
}

// ---------- practice test ----------
async function viewToets(focus) {
  if (!focus) {
    app.innerHTML = `<a href="#/">← Terug</a><h1>📝 Oefentoets</h1>
      <p>20 vragen door elkaar: toetsvragen, begrippen, volgorde en kaart. Aan het eind krijg je een cijfer.</p>
      <div class="grid">
        <a class="card tile sel" href="#/toets/alle"><h3>🌊 WQ1 t/m WQ6</h3><div class="muted small">zoals de echte toets</div></a>
        ${HOME.wqs.map(w => `<a class="card tile" href="#/toets/${w.key}"><h3>${esc(w.name.split(" · ")[0])}</h3><div class="muted small">${esc(w.name.split(" · ")[1])}</div></a>`).join("")}
      </div>`;
    return;
  }
  await loadNames();
  const N = 20, results = [], seen = [];
  async function next() {
    if (results.length >= N) return finish();
    app.innerHTML = `<div class="qhead"><a href="#/toets">← Stoppen</a><span class="small muted">Vraag ${results.length + 1} van ${N}</span></div>
      <div class="toets-bar"><i style="width:${100 * results.length / N}%"></i></div><div class="card" id="qc"></div>`;
    window.scrollTo(0, 0);
    const cur = await showQuestion($("#qc"), "toets", focus, (res, q) => {
      seen.push(q.kind_ex + ":" + q.item);
      results.push({ res, q });
      $("#fb").innerHTML = feedbackHTML(res, q) + `<button class="next" id="nx">${results.length >= N ? "Bekijk je cijfer" : "Volgende ↵"}</button>`;
      $("#nx").onclick = next;
      if (!$("#inp")) $("#nx").focus();
    }, seen);
  }
  async function finish() {
    const points = results.reduce((a, r) => a + (r.res.result === "correct" ? 1 : r.res.result === "almost" ? 0.5 : 0), 0);
    const pct = Math.round(100 * points / N);
    const grade = Math.max(1, Math.round((1 + 9 * points / N) * 10) / 10);
    const r = await api("toets/finish", { score: pct });
    const wrong = results.filter(x => x.res.result !== "correct");
    const perWq = {};
    results.forEach(x => { const w = x.q.wq_name; perWq[w] = perWq[w] || [0, 0]; perWq[w][1]++; if (x.res.result === "correct") perWq[w][0]++; });
    app.innerHTML = `<h1>📝 Klaar!</h1><div class="card center">
      <div class="grade">${grade.toFixed(1).replace(".", ",")}</div>
      <p>${points} van de ${N} goed (${pct}%) ${pct >= r.best && pct > 0 ? "· 🏆 je beste score!" : `· beste: ${r.best}%`}</p>
      <p class="small muted">${Object.entries(perWq).sort().map(([w, [g, t]]) => `${w}: ${g}/${t}`).join(" · ")}</p></div>
      ${wrong.length ? `<h2>Dit had je fout</h2><div class="card">${wrong.map(x => `<p><b>${esc(x.q.big || x.q.text)}</b><br>
        ✔ ${esc(Array.isArray(x.res.answer) ? x.res.answer.join(" → ") : PLACE_NAMES[x.res.answer] || x.res.answer)}
        ${x.res.why ? `<br><span class="small muted">💡 ${esc(x.res.why)}</span>` : ""}</p>`).join("")}</div>` : "<p class='center'>Alles goed! 🎉</p>"}
      <div class="row" style="justify-content:center;margin-top:12px"><a class="btn" href="#/toets/${focus}" onclick="setTimeout(render)">Nog een keer</a><a class="btn secondary" href="#/">Klaar</a></div>`;
  }
  const key = e => { if (e.key === "Enter" && $("#nx")) { e.preventDefault(); $("#nx").click(); } };
  document.addEventListener("keydown", key);
  cleanup = () => document.removeEventListener("keydown", key);
  next();
}

// ---------- word list ----------
async function viewList() {
  const list = await api("begrippen");
  let hide = false;
  const draw = () => {
    app.innerHTML = `<a href="#/">← Terug</a><h1>📖 Woordenlijst</h1>
      <p class="muted small">Alle begrippen uit de naslag, per week. Zet 'uitleg verbergen' aan om jezelf te overhoren: tik op een uitleg om hem te zien.</p>
      <div class="row"><label style="margin:0;font-weight:500"><input type="checkbox" id="hd" ${hide ? "checked" : ""} style="width:auto"> uitleg verbergen</label></div>
      <div class="card wl ${hide ? "hide" : ""}">${HOME.wqs.map(w => `<h3>${esc(w.name)}</h3><dl>${list.filter(b => b.wq === w.key)
        .map(b => `<dt>${esc(b.term)}</dt><dd>${esc(b.uitleg)}</dd>`).join("")}</dl>`).join("")}</div>`;
    $("#hd").onchange = e => { hide = e.target.checked; draw(); };
    app.querySelectorAll(".wl dd").forEach(d => d.onclick = () => d.classList.toggle("show"));
  };
  draw();
}

// ---------- study map ----------
async function viewKaart(group) {
  const k = await api("kaart");
  Object.assign(PLACE_NAMES, k.names);
  group = group || "oceanen";
  const g = k.groups.find(x => x.key === group) || k.groups[0];
  const M = await loadMap(g.map);
  let names = true;
  const draw = () => {
    const labels = names ? Object.fromEntries(g.places.map(p => [p, k.names[p]])) : {};
    app.innerHTML = `<h1>🔍 Kaart</h1>
      <div class="groups">${k.groups.map(x => `<button class="${x.key === g.key ? "" : "secondary"}" data-g="${x.key}">${esc(x.name)}</button>`).join("")}</div>
      <div class="row"><label style="margin:0;font-weight:500"><input type="checkbox" id="cm" ${names ? "checked" : ""} style="width:auto"> namen tonen</label>
        <span class="muted small">Tik op een stip om de naam te zien.</span></div>
      <div class="map-wrap" id="mapbox">${mapSVG(M, { dots: g.places, labels, clickable: true, numbers: !names })}</div>`;
    app.querySelectorAll("[data-g]").forEach(b => b.onclick = () => { location.hash = "#/kaart/" + b.dataset.g; });
    $("#cm").onchange = e => { names = e.target.checked; draw(); };
    $("#mapbox").addEventListener("click", e => {
      const el = e.target.closest("[data-k]"); if (!el) return;
      $("#mapbox").innerHTML = mapSVG(M, { dots: g.places, marks: { [el.dataset.k]: "right" }, labels: { [el.dataset.k]: k.names[el.dataset.k] }, clickable: true, numbers: !names });
      toast(k.names[el.dataset.k]);
    });
  };
  draw();
}

// ---------- scores ----------
const lvl = p => p >= 80 ? "g" : p >= 50 ? "w" : "b";
const rowHTML = r => `<div class="wq-row"><span class="nm">${esc(r.name)}</span><div class="bar ${r.n ? { g: "good", w: "", b: "bad" }[lvl(r.pct)] : ""}"><i style="width:${r.n ? r.pct : 0}%"></i></div>
  <span class="pc">${r.n ? `${r.pct}% · ${r.n}×` : "–"}</span></div>`;
async function viewScores(uid) {
  const s = await api("stats" + (uid ? `?user=${encodeURIComponent(uid)}` : ""));
  const self = !uid || +uid === ME.id;
  const maxN = Math.max(1, ...s.days.map(d => d.n));
  const fmtDay = d => { const [, m, dd] = d.split("-"); return `${+dd}/${+m}`; };
  app.innerHTML = `${self ? "" : `<a href="/#/students">← Alle leerlingen</a>`}
    <div class="spread"><h1>📊 ${self ? "Mijn scores" : "Scores van " + esc(s.user.name)}</h1>
      <a class="btn secondary" href="/api/export.csv?module=${MODULE}${uid ? `&user=${encodeURIComponent(uid)}` : ""}">⬇ Download (CSV)</a></div>
    <div class="chips"><span class="chip">📝 ${s.total} antwoorden</span><span class="chip">🎯 ${s.pct ?? "–"}% goed</span>
      <span class="chip">🔥 ${s.streak} dagen op rij</span><span class="chip">🏆 Oefentoets: ${s.best ? s.best + "%" : "–"}</span></div>
    <div class="card"><h3>Laatste 14 dagen</h3>
      <div class="days">${s.days.map(d => `<div class="d" title="${fmtDay(d.day)}: ${d.n} vragen${d.n ? `, ${d.pct}% goed` : ""}"><i style="height:${Math.round(100 * d.n / maxN)}%"></i></div>`).join("")}</div>
      <div class="days-x">${s.days.map((d, i) => `<span>${i % 2 === 1 ? fmtDay(d.day) : ""}</span>`).join("")}</div></div>
    <h2>Per week</h2><div class="card">${s.wqs.map(rowHTML).join("")}</div>
    <h2>Per soort vraag (RTTI)</h2><div class="card">${s.levels.map(rowHTML).join("")}
      <p class="small muted">Alleen de toetsvragen hebben een RTTI-niveau.</p></div>
    <h2>Per oefening</h2><div class="card">${s.exercises.map(rowHTML).join("")}</div>
    <h2>Laatste fouten</h2>
    <div class="card">${s.mistakes.length ? `<div class="tablewrap"><table class="list"><tr><th>Vraag</th><th>Antwoord</th><th>Goed is</th></tr>
      ${s.mistakes.map(m => `<tr><td>${esc(m.prompt)}</td><td><s>${esc(m.given) || "(leeg)"}</s></td><td><b>${esc(m.expected)}</b></td></tr>`).join("")}</table></div>`
      : `<p class="muted">Geen fouten.</p>`}</div>`;
}

render();
