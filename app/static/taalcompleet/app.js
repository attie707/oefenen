"use strict";
const $ = (s, el = document) => el.querySelector(s);
const app = $("#app");
const esc = Portal.esc;
const MODULE = "taalcompleet";
let ME = null, HOME = null, cleanup = null, TTS_SERVER = false;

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
const PRAISE = ["Goed zo!", "Super!", "Heel goed!", "Knap!", "Top!", "Prima!"];
const OOPS = ["Helaas.", "Niet goed.", "Jammer.", "Kijk goed:"];

// speech
let nlVoice = null;
function loadVoices() { const v = speechSynthesis.getVoices(); nlVoice = v.find(x => x.lang === "nl-NL") || v.find(x => x.lang.startsWith("nl")) || null; }
if ("speechSynthesis" in window) { loadVoices(); speechSynthesis.onvoiceschanged = loadVoices; }
const player = new Audio();
async function say(text, slow = false) {
  if (!text) return;
  if (TTS_SERVER) {
    try {
      player.pause();
      player.src = `/api/m/${MODULE}/tts?v=3&t=` + encodeURIComponent(text);
      player.defaultPlaybackRate = player.playbackRate = slow ? 0.75 : 1;
      await player.play();
      return;
    } catch (e) { /* browser voice */ }
  }
  if (!("speechSynthesis" in window)) return;
  speechSynthesis.cancel();
  const u = new SpeechSynthesisUtterance(text); u.lang = "nl-NL"; if (nlVoice) u.voice = nlVoice; u.rate = slow ? 0.65 : 0.95;
  speechSynthesis.speak(u);
}
const sayBtn = text => text ? `<button class="say" title="Luister" data-say="${esc(text)}">🔊</button>` : "";
document.addEventListener("click", e => { const b = e.target.closest("[data-say]"); if (b) { e.preventDefault(); say(b.dataset.say, b.dataset.slow === "1"); } });

function clockSVG(h, m) {
  const ah = ((h % 12) + m / 60) * 30 * Math.PI / 180, am = m * 6 * Math.PI / 180;
  let ticks = "";
  for (let i = 1; i <= 12; i++) {
    const a = i * 30 * Math.PI / 180;
    ticks += `<text x="${100 + 72 * Math.sin(a)}" y="${100 - 72 * Math.cos(a)}" font-size="17" font-weight="700" text-anchor="middle" dominant-baseline="central" fill="#333">${i}</text>`;
  }
  return `<svg class="clock" viewBox="0 0 200 200"><circle cx="100" cy="100" r="94" fill="#fff" stroke="#333" stroke-width="5"/>${ticks}
    <line x1="100" y1="100" x2="${100 + 45 * Math.sin(ah)}" y2="${100 - 45 * Math.cos(ah)}" stroke="#222" stroke-width="8" stroke-linecap="round"/>
    <line x1="100" y1="100" x2="${100 + 68 * Math.sin(am)}" y2="${100 - 68 * Math.cos(am)}" stroke="#e0559a" stroke-width="5" stroke-linecap="round"/>
    <circle cx="100" cy="100" r="6" fill="#222"/></svg>`;
}

// ---------- router ----------
window.addEventListener("hashchange", render);
async function render() {
  if (cleanup) { cleanup(); cleanup = null; }
  const b = await Portal.boot(MODULE);
  if (!b) return;
  ME = b.me; TTS_SERVER = b.tts;
  HOME = await api("home");
  const [route, a, c] = location.hash.replace(/^#\/?/, "").split("/");
  const views = { "": viewHome, uitleg: viewUitleg, lijst: viewList, oefen: viewPlay, toets: viewToets, scores: viewScores };
  window.scrollTo(0, 0);
  (views[route] || viewHome)(a, c);
}

// ---------- home ----------
function viewHome() {
  const h = HOME;
  const ex = h.exercises.filter(e => e.key !== "toets");
  const toets = h.exercises.find(e => e.key === "toets");
  const unread = h.uitleg.find(u => !u.read);
  const rec = unread ? null : (ex.find(e => !(e.n >= 20 && e.pct >= 80)) || toets).key;
  app.innerHTML = `<h1>Hallo ${esc(h.name)}! 👗</h1>
    <p class="muted">${esc(h.thema)}</p>
    <div class="chips"><span class="chip">🔥 ${h.streak} ${h.streak === 1 ? "dag" : "dagen"}</span><span class="chip">⭐ ${h.xp} punten</span>
      <span class="chip">🎯 Oefentoets: ${h.best ? h.best + "%" : "–"}</span><span class="chip">📅 ${h.today} / ${h.goal} vandaag ${h.today >= h.goal ? "✅" : ""}</span></div>
    <h2>1. Eerst de uitleg</h2>
    <div class="grid uitleg-list">${h.uitleg.map(u => `<a class="card tile ${u.read ? "read" : ""} ${unread && unread.id === u.id ? "sel" : ""}" href="#/uitleg/${u.id}">
      <h3>${esc(u.titel)}</h3>${unread && unread.id === u.id ? `<div class="pct small">👉 <b>begin hier</b></div>` : ""}</a>`).join("")}
      <a class="card tile" href="#/lijst"><h3>📖 Woordenlijst</h3><div class="muted small">alle woorden met de/het, meervoud en 🔊</div></a></div>
    <h2>2. Oefenen</h2>
    <div class="grid steps">${ex.map(e => `<a class="card tile ${e.key === rec ? "sel" : ""}" href="#/oefen/${e.key}"><h3>${esc(e.name)}</h3>
      <div class="muted small">${esc(e.desc)}</div>
      <div class="pct">${e.n ? `${e.pct}% goed` : "nog niet geoefend"}${e.n >= 20 && e.pct >= 80 ? " ✅" : ""}${e.key === rec ? " · 👉 <b>nu</b>" : ""}</div></a>`).join("")}
      ${h.weak_count ? `<a class="card tile" href="#/oefen/toets/zwak"><h3>⚠️ Moeilijke vragen</h3><div class="muted small">${h.weak_count} vragen die je vaak fout had</div></a>` : ""}
    </div>
    <h2>3. Oefentoets</h2>
    <div class="grid"><a class="card tile ${rec === "toets" ? "sel" : ""}" href="#/toets"><h3>${esc(toets.name)}</h3><div class="muted small">${esc(toets.desc)}</div>
      <div class="pct">${h.best ? `Beste score: ${h.best}%` : "nog niet gedaan"}</div></a></div>`;
}

// ---------- uitleg ----------
async function viewUitleg(id) {
  const list = await api("uitleg");
  const i = Math.max(0, list.findIndex(u => u.id === id));
  const u = list[i];
  app.innerHTML = `<a href="#/">← Terug</a><h1>${esc(u.titel)}</h1>
    <div class="card"><p style="font-size:17px;line-height:1.5">${esc(u.tekst)}</p>
      ${u.voorbeelden.map(v => `<div class="ex-row">${sayBtn(v)}<span>${esc(v)}</span></div>`).join("")}
      ${u.tip ? `<div class="tipbox">💡 ${esc(u.tip)}</div>` : ""}</div>
    <div class="row" style="justify-content:space-between;margin-top:14px">
      ${i > 0 ? `<a class="btn secondary" href="#/uitleg/${list[i - 1].id}">← Vorige</a>` : "<span></span>"}
      ${i < list.length - 1 ? `<a class="btn" href="#/uitleg/${list[i + 1].id}">Volgende →</a>` : `<a class="btn" href="#/">Klaar! Nu oefenen →</a>`}</div>`;
  api("uitleg/read", { id: u.id });
}

// ---------- word list ----------
async function viewList() {
  const d = await api("woordenlijst");
  let uk = false;
  const draw = () => {
    app.innerHTML = `<a href="#/">← Terug</a><h1>📖 Woordenlijst</h1>
      <label style="font-weight:500"><input type="checkbox" id="uk" ${uk ? "checked" : ""} style="width:auto"> 🇺🇦 vertaling tonen</label>
      <h2>Kleren, sieraden en meer</h2><div class="card">${d.woorden.map(w => `<div class="wl-row"><span class="e">${w.emoji || ""}</span>
        <span class="w"><b>${esc(w.lw)} ${esc(w.woord)}</b> ${sayBtn(w.lw + " " + w.woord)}<br><span class="small muted">meervoud: de ${esc(w.mv)}</span>
        ${uk ? `<div class="uk">${esc(w.uk)}</div>` : ""}</span></div>`).join("")}</div>
      <h2>Werkwoorden</h2><div class="card">${d.werkwoorden.map(([w, t]) => `<div class="wl-row"><span class="w"><b>${esc(w)}</b>${uk ? ` <span class="uk">– ${esc(t)}</span>` : ""}</span></div>`).join("")}</div>
      <h2>Andere woorden</h2><div class="card">${d.bijwoorden.map(([w, t]) => `<div class="wl-row"><span class="w"><b>${esc(w)}</b>${uk ? ` <span class="uk">– ${esc(t)}</span>` : ""}</span></div>`).join("")}</div>
      <h2>Kleuren</h2><div class="card">${d.kleuren.map(([w, e]) => `<span class="chip">${e} ${esc(w)}</span>`).join(" ")}</div>`;
    $("#uk").onchange = e => { uk = e.target.checked; draw(); };
  };
  draw();
}

// ---------- one question ----------
function promptHTML(q) {
  let s = `<div class="q-meta"><span class="lvl">${esc(q.deel_name)}</span></div>`;
  if (q.text) s += `<div class="q-text">${esc(q.text)}</div>`;
  if (q.passage) s += `<div class="passage"><b>${esc(q.passage.titel)}</b>${esc(q.passage.tekst)}</div>`;
  if (q.emoji) s += `<div class="q-emoji">${q.emoji}</div>`;
  if (q.clock) s += clockSVG(q.clock[0], q.clock[1]);
  if (q.listen) s += `<div class="q-listen"><button data-say="${esc(q.say)}">🔊</button><button class="secondary" data-say="${esc(q.say)}" data-slow="1">🐢</button></div>`;
  if (q.big) s += `<div class="q-big">${esc(q.big)} ${!q.listen && q.say ? sayBtn(q.say) : ""}</div>`;
  return s;
}
function feedbackHTML(res, q) {
  const ok = res.result === "correct";
  const title = ok ? pick(PRAISE) : res.result === "almost" ? (q.need_article ? "Bijna! Let op de of het." : "Bijna! Let op de spelling.") : pick(OOPS);
  const sol = (!ok || q.kind === "type") && q.kind !== "write" ? `<div class="sol">${esc(res.answer)} ${sayBtn(res.say)}</div>` : "";
  return `<div class="feedback ${res.result} pop"><div class="title">${ok ? "✅" : res.result === "almost" ? "🟡" : "❌"} ${esc(title)}
    ${res.xp_gained ? `<span class="small muted">+${res.xp_gained}</span>` : ""}</div>${sol}${res.why ? `<div class="why">💡 ${esc(res.why)}</div>` : ""}</div>`;
}

async function showQuestion(container, ex, focus, onDone, seen = []) {
  const q = await api("question", { ex, focus, seen });
  let answered = false, input = "";
  if (q.kind === "choice") input = `<div class="options ${q.emoji_opts ? "emoji" : ""} ${q.options.length === 2 ? "two" : ""}">${q.options.map((o, i) =>
    `<button class="opt" data-i="${i}">${q.emoji_opts ? "" : `<span class="n">${i + 1}</span>`}${esc(o)}</button>`).join("")}</div>`;
  if (q.kind === "type") input = `<form class="answer-row" id="f"><input id="inp" autocomplete="off" autocapitalize="off" autocorrect="off" spellcheck="false" placeholder="${q.need_article ? "de … / het …" : "typ het woord"}"><button>OK</button></form>
    ${q.hint ? `<div class="hint">Tip: ${esc(q.hint)}</div>` : ""}`;
  if (q.kind === "build") input = `<div class="build-line" id="line"></div><div class="tiles" id="tiles">${q.tiles.map((t, i) => `<button class="tilebtn" data-t="${i}">${esc(t)}</button>`).join("")}</div>
    <div class="row" style="justify-content:center;margin-top:12px"><button class="secondary" id="clear">Opnieuw</button><button id="check">Controleer</button></div>`;
  if (q.kind === "write") input = `<textarea class="write" id="wr" placeholder="Schrijf hier…"></textarea>
    <div class="row" style="justify-content:center;margin-top:10px"><button id="done">Klaar, laat het voorbeeld zien</button></div><div id="selfcheck"></div>`;
  container.innerHTML = `${promptHTML(q)}${input}<div id="fb"></div>`;
  if (q.listen) setTimeout(() => say(q.say), 250);
  const inp = $("#inp", container);
  if (inp) inp.focus();

  async function answer(given, idx, extra = {}) {
    if (answered) return; answered = true;
    const res = await api("answer", { qid: q.qid, answer: String(given), ...extra });
    if (q.kind === "choice") container.querySelectorAll(".opt").forEach((b, j) => {
      b.disabled = true;
      if (q.options[j] === res.answer) b.classList.add("right"); else if (j === idx) b.classList.add("wrong");
    });
    if (inp) { inp.readOnly = true; inp.style.borderColor = res.result === "correct" ? "var(--good)" : res.result === "almost" ? "var(--warn)" : "var(--bad)"; }
    if (q.kind === "build") { $("#check", container).disabled = true; $("#clear", container).disabled = true; }
    if (res.result === "wrong") container.classList.add("shake");
    if (res.say && q.kind !== "write") say(res.say);
    onDone(res, q);
  }
  if (q.kind === "choice") container.querySelectorAll(".opt").forEach(b => b.onclick = () => answer(q.options[+b.dataset.i], +b.dataset.i));
  if (inp) $("#f", container).onsubmit = e => { e.preventDefault(); if (!answered && inp.value.trim()) answer(inp.value.trim()); };
  if (q.kind === "build") {
    let built = [];
    const draw = () => {
      $("#line", container).innerHTML = built.length ? built.map((i, j) => `<button class="tilebtn" data-b="${j}">${esc(q.tiles[i])}</button>`).join("") + `<span class="end">${esc(q.end)}</span>`
        : `<span class="muted small">Tik op de woorden.</span>`;
      container.querySelectorAll("#tiles .tilebtn").forEach(b => b.classList.toggle("used", built.includes(+b.dataset.t)));
      container.querySelectorAll("[data-b]").forEach(b => b.onclick = () => { if (!answered) { built.splice(+b.dataset.b, 1); draw(); } });
    };
    container.querySelectorAll("#tiles .tilebtn").forEach(b => b.onclick = () => { const i = +b.dataset.t; if (!answered && !built.includes(i)) { built.push(i); draw(); } });
    $("#clear", container).onclick = () => { if (!answered) { built = []; draw(); } };
    $("#check", container).onclick = () => {
      if (built.length < q.tiles.length) return toast("Gebruik alle woorden.");
      answer(built.map(i => q.tiles[i]).join(" ") + q.end);
    };
    draw();
  }
  if (q.kind === "write") $("#done", container).onclick = () => {
    const text = $("#wr", container).value.trim();
    if (text.length < 5) return toast("Schrijf eerst iets.");
    $("#wr", container).readOnly = true; $("#done", container).remove();
    $("#selfcheck", container).innerHTML = `<p style="margin-top:12px"><b>Controleer je tekst:</b></p><ul class="checklist">${q.checklist.map(c => `<li>${esc(c)}</li>`).join("")}</ul>
      <p><b>Voorbeeld:</b></p><div class="example">${esc(q.example_hidden || "")}</div>
      <div class="row" style="justify-content:center;margin-top:12px"><button id="good">✅ Goed gelukt</button><button class="secondary" id="again">🔁 Nog oefenen</button></div>`;
    const go = g => answer(g, null, { text });
    $("#good", container).onclick = () => go("goed");
    $("#again", container).onclick = () => go("oefenen");
  };
  return { q, isAnswered: () => answered, answerChoice: i => q.kind === "choice" && i < q.options.length && answer(q.options[i], i) };
}

async function viewPlay(ex, focus) {
  const e = HOME.exercises.find(x => x.key === ex);
  if (!e) { location.hash = "#/"; return; }
  const s = { n: 0, ok: 0 };
  let cur = null;
  const bar = () => `<span class="chip">✅ ${s.ok} / ${s.n}</span>`;
  async function next() {
    app.innerHTML = `<div class="qhead"><a href="#/">← Stoppen</a><b>${esc(e.name)}</b>${bar()}</div><div class="card" id="qc"></div>`;
    window.scrollTo(0, 0);
    cur = await showQuestion($("#qc"), ex, focus || "alle", res => {
      s.n++; if (res.result === "correct") s.ok++;
      $(".qhead .chip").outerHTML = bar();
      $("#fb").innerHTML = feedbackHTML(res, cur.q) + `<button class="next" id="nx">Volgende ↵</button>`;
      $("#nx").onclick = next;
      if (!$("#inp") && !$("#wr")) $("#nx").focus();
    });
  }
  const key = ev => {
    if (!cur) return;
    const typing = ["INPUT", "TEXTAREA"].includes(document.activeElement.tagName);
    if (!cur.isAnswered() && /^[1-4]$/.test(ev.key) && !typing) cur.answerChoice(+ev.key - 1);
    else if (cur.isAnswered() && ev.key === "Enter" && $("#nx") && document.activeElement.tagName !== "TEXTAREA") { ev.preventDefault(); next(); }
  };
  document.addEventListener("keydown", key);
  cleanup = () => { document.removeEventListener("keydown", key); player.pause(); };
  next();
}

// ---------- practice test ----------
async function viewToets() {
  const N = 25, results = [], seen = [];
  async function next() {
    if (results.length >= N) return finish();
    app.innerHTML = `<div class="qhead"><a href="#/">← Stoppen</a><span class="small muted">Vraag ${results.length + 1} van ${N}</span></div>
      <div class="toets-bar"><i style="width:${100 * results.length / N}%"></i></div><div class="card" id="qc"></div>`;
    window.scrollTo(0, 0);
    await showQuestion($("#qc"), "toets", "alle", (res, q) => {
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
    app.innerHTML = `<h1>🎯 Klaar!</h1><div class="card center"><div class="grade">${grade.toFixed(1).replace(".", ",")}</div>
      <p>${String(points).replace(".", ",")} van de ${N} goed (${pct}%) ${pct >= r.best && pct > 0 ? "· 🏆 je beste score!" : `· beste: ${r.best}%`}</p></div>
      ${wrong.length ? `<h2>Dit was fout</h2><div class="card">${wrong.map(x => `<p><span class="lvl">${esc(x.q.deel_name)}</span><br>
        <b>${esc(x.q.big || x.q.text)}</b><br>✔ ${esc(x.res.answer)} ${sayBtn(x.res.say)}${x.res.why ? `<br><span class="small muted">💡 ${esc(x.res.why)}</span>` : ""}</p>`).join("")}</div>`
        : "<p class='center'>Alles goed! 🎉</p>"}
      <div class="row" style="justify-content:center;margin-top:12px"><a class="btn" href="#/toets" onclick="setTimeout(render)">Nog een keer</a><a class="btn secondary" href="#/">Klaar</a></div>`;
  }
  const key = e => { if (e.key === "Enter" && $("#nx")) { e.preventDefault(); $("#nx").click(); } };
  document.addEventListener("keydown", key);
  cleanup = () => { document.removeEventListener("keydown", key); player.pause(); };
  next();
}

// ---------- scores ----------
const rowHTML = r => `<div class="wl-row"><span class="w">${esc(r.name)}</span><div class="bar ${r.n ? (r.pct >= 80 ? "good" : r.pct >= 50 ? "" : "bad") : ""}" style="width:34%"><i style="width:${r.n ? r.pct : 0}%"></i></div>
  <span class="small muted" style="width:70px;text-align:right">${r.n ? `${r.pct}% · ${r.n}×` : "–"}</span></div>`;
async function viewScores(uid) {
  const s = await api("stats" + (uid ? `?user=${encodeURIComponent(uid)}` : ""));
  const self = !uid || +uid === ME.id;
  const maxN = Math.max(1, ...s.days.map(d => d.n));
  const fmtDay = d => { const [, m, dd] = d.split("-"); return `${+dd}/${+m}`; };
  app.innerHTML = `${self ? "" : `<a href="/#/students">← Alle leerlingen</a>`}
    <div class="spread"><h1>📊 ${self ? "Mijn scores" : "Scores van " + esc(s.user.name)}</h1>
      <a class="btn secondary" href="/api/export.csv?module=${MODULE}${uid ? `&user=${encodeURIComponent(uid)}` : ""}">⬇ CSV</a></div>
    <div class="chips"><span class="chip">📝 ${s.total} antwoorden</span><span class="chip">🎯 ${s.pct ?? "–"}% goed</span>
      <span class="chip">🔥 ${s.streak} dagen</span><span class="chip">🏆 Oefentoets: ${s.best ? s.best + "%" : "–"}</span></div>
    <div class="card"><h3>Laatste 14 dagen</h3>
      <div class="days">${s.days.map(d => `<div class="d" title="${fmtDay(d.day)}: ${d.n} vragen"><i style="height:${Math.round(100 * d.n / maxN)}%"></i></div>`).join("")}</div>
      <div class="days-x">${s.days.map((d, i) => `<span>${i % 2 === 1 ? fmtDay(d.day) : ""}</span>`).join("")}</div></div>
    <h2>Per onderwerp</h2><div class="card">${s.delen.map(rowHTML).join("")}</div>
    <h2>Per oefening</h2><div class="card">${s.exercises.map(rowHTML).join("")}</div>
    <h2>Laatste fouten</h2><div class="card">${s.mistakes.length ? `<div class="tablewrap"><table class="list"><tr><th>Vraag</th><th>Antwoord</th><th>Goed is</th></tr>
      ${s.mistakes.map(m => `<tr><td>${esc(m.prompt)}</td><td><s>${esc(m.given) || "(leeg)"}</s></td><td><b>${esc(m.expected)}</b></td></tr>`).join("")}</table></div>`
      : `<p class="muted">Geen fouten.</p>`}</div>`;
}

render();
