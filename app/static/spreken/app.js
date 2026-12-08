"use strict";
const $ = (s, el = document) => el.querySelector(s);
const app = $("#app");
const esc = Portal.esc;
const MODULE = "spreken";
let ME = null, TTS_SERVER = false, cleanup = null;
let showUk = (() => { try { return localStorage.getItem("spreken-uk") === "1"; } catch (e) { return false; } })();

async function api(path, body) {
  const opt = body === undefined ? {} : { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) };
  const r = await fetch(`/api/m/${MODULE}/` + path, opt);
  const data = await r.json().catch(() => ({}));
  if (r.status === 401 || (r.status === 403 && data.error === "must_change")) { location.href = "/"; throw new Error(data.error); }
  if (!r.ok) throw new Error(data.error || "Er ging iets mis");
  return data;
}
function toast(msg, ms = 3200) { const t = $("#toast"); t.textContent = msg; t.hidden = false; clearTimeout(toast._t); toast._t = setTimeout(() => (t.hidden = true), ms); }
const fmtDate = ts => new Date(ts * 1000).toLocaleString("nl-NL", { day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" });

// ---------- voice (resolves when finished) ----------
let nlVoice = null;
function loadVoices() { const v = speechSynthesis.getVoices(); nlVoice = v.find(x => x.lang === "nl-NL") || v.find(x => x.lang.startsWith("nl")) || null; }
if ("speechSynthesis" in window) { loadVoices(); speechSynthesis.onvoiceschanged = loadVoices; }
const player = new Audio();
function say(text, slow = false) {
  return new Promise(resolve => {
    if (!text) return resolve();
    const browser = () => {
      if (!("speechSynthesis" in window)) return resolve();
      speechSynthesis.cancel();
      const u = new SpeechSynthesisUtterance(text); u.lang = "nl-NL"; if (nlVoice) u.voice = nlVoice; u.rate = slow ? 0.65 : 0.92;
      u.onend = resolve; u.onerror = resolve; speechSynthesis.speak(u);
    };
    if (!TTS_SERVER) return browser();
    player.pause();
    player.onended = () => resolve(); player.onerror = () => browser();
    player.src = `/api/m/${MODULE}/tts?v=3&t=` + encodeURIComponent(text);
    player.defaultPlaybackRate = player.playbackRate = slow ? 0.75 : 1;
    player.play().catch(browser);
  });
}
const sayBtn = (text, label = "🔊") => text && !text.includes("[") ? `<button class="say" data-say="${esc(text)}" title="Luister">${label}</button>` : "";
document.addEventListener("click", e => { const b = e.target.closest("[data-say]"); if (b) { e.preventDefault(); say(b.dataset.say, b.dataset.slow === "1"); } });

// ---------- recorder ----------
let STREAM = null;
async function getMic() {
  if (STREAM && STREAM.active) return STREAM;
  STREAM = await navigator.mediaDevices.getUserMedia({ audio: { echoCancellation: true, noiseSuppression: true } });
  return STREAM;
}
function recorder(container, { max = 60, onDone, autoStart = false }) {
  container.innerHTML = `<div class="rec"><button class="recbtn" id="rb" title="Opnemen">🎙️</button>
    <div class="level"><i id="lv"></i></div><div class="timer" id="tm">Druk op 🎙️ en spreek. Druk nog een keer als je klaar bent.</div></div>`;
  let mr = null, chunks = [], t0 = 0, raf = 0, tick = 0, ctx = null;
  const btn = $("#rb", container), lv = $("#lv", container), tm = $("#tm", container);
  async function start() {
    try {
      const stream = await getMic();
      const mime = MediaRecorder.isTypeSupported("audio/webm;codecs=opus") ? "audio/webm;codecs=opus" : "";
      mr = new MediaRecorder(stream, mime ? { mimeType: mime, audioBitsPerSecond: 32000 } : { audioBitsPerSecond: 32000 });
      chunks = [];
      mr.ondataavailable = e => e.data.size && chunks.push(e.data);
      mr.onstop = () => {
        cancelAnimationFrame(raf); clearInterval(tick); if (ctx) ctx.close();
        btn.classList.remove("on"); btn.textContent = "🎙️"; lv.style.width = "0";
        const blob = new Blob(chunks, { type: mr.mimeType || "audio/webm" });
        const secs = (Date.now() - t0) / 1000;
        if (secs < 0.8) { tm.textContent = "Te kort. Probeer het nog een keer."; return; }
        tm.textContent = `Opgenomen: ${secs.toFixed(0)} sec.`;
        onDone(blob, secs);
      };
      ctx = new AudioContext(); const an = ctx.createAnalyser(); an.fftSize = 512;
      ctx.createMediaStreamSource(stream).connect(an);
      const buf = new Uint8Array(an.fftSize);
      const loop = () => { an.getByteTimeDomainData(buf); let m = 0; for (const x of buf) m = Math.max(m, Math.abs(x - 128)); lv.style.width = Math.min(100, m * 1.6) + "%"; raf = requestAnimationFrame(loop); };
      loop();
      mr.start(); t0 = Date.now();
      btn.classList.add("on"); btn.textContent = "⏹️";
      tick = setInterval(() => {
        const s = (Date.now() - t0) / 1000;
        tm.textContent = `🔴 ${s.toFixed(0)} / ${max} sec. Druk op ⏹️ als je klaar bent.`;
        if (s >= max) stop();
      }, 250);
    } catch (e) {
      tm.innerHTML = `<b>De microfoon werkt niet.</b> Klik op het slotje 🔒 links naast het adres en zet 'Microfoon' op 'Toestaan'.`;
    }
  }
  function stop() { if (mr && mr.state === "recording") mr.stop(); }
  btn.onclick = () => (mr && mr.state === "recording" ? stop() : start());
  if (autoStart) start();
  return { stop, isRecording: () => mr && mr.state === "recording" };
}
const toB64 = blob => new Promise(res => { const r = new FileReader(); r.onload = () => res(String(r.result).split(",")[1]); r.readAsDataURL(blob); });

// ---------- feedback card ----------
function fbHTML(fb, isShadow) {
  const sc = fb.score ?? "–";
  const cls = fb.score >= 8 ? "hi" : fb.score && fb.score <= 4 ? "lo" : "";
  const list = (title, arr) => arr && arr.length ? `<h4>${title}</h4><ul>${arr.map(x => `<li>${esc(x)}</li>`).join("")}</ul>` : "";
  const pron = fb.uitspraak && fb.uitspraak.length ? `<h4>🗣️ Uitspraak</h4><ul>${fb.uitspraak.map(u => `<li><b>${esc(u.woord)}</b> ${sayBtn(u.woord)} ${esc(u.tip)}</li>`).join("")}</ul>` : "";
  return `<div class="fb pop"><div class="row" style="align-items:center;gap:12px;flex-wrap:nowrap">
      <span class="scorebadge ${cls}">${sc}</span>
      <div><b>${isShadow ? "Uitspraak" : "Score"}: ${sc}/10</b>${!isShadow && fb.verstaanbaar ? `<div class="small muted">Verstaanbaar: ${"🟢".repeat(fb.verstaanbaar)}${"⚪".repeat(5 - fb.verstaanbaar)}</div>` : ""}
      ${!isShadow && fb.past_bij_vraag === false ? `<div class="small" style="color:var(--bad)">⚠️ Je antwoord past nog niet goed bij de vraag.</div>` : ""}</div></div>
    <h4>👂 Dit hoorde ik:</h4><div class="transcript">${esc(fb.transcriptie || "(niets gehoord)")}</div>
    ${list("✅ Goed", fb.goed)}${list("💡 Beter maken", fb.verbeter)}${pron}
    ${fb.tip ? `<h4>💡 Tip</h4><div>${esc(fb.tip)}</div>` : ""}
    ${fb.beter ? `<h4>✨ Zo kun je het zeggen ${sayBtn(fb.beter)} ${sayBtn(fb.beter, "🐢").replace('data-say', 'data-slow="1" data-say')}</h4><div class="example">${esc(fb.beter)}</div>` : ""}
    ${fb.uk ? `<div class="uk" ${showUk ? "" : "hidden"} data-uk>🇺🇦 ${esc(fb.uk)}</div><button class="toggle-uk" data-uktoggle>🇺🇦 ${showUk ? "verberg" : "toon"} vertaling</button>` : ""}</div>`;
}
document.addEventListener("click", e => {
  const b = e.target.closest("[data-uktoggle]"); if (!b) return;
  showUk = !showUk; try { localStorage.setItem("spreken-uk", showUk ? "1" : "0"); } catch (x) { /* */ }
  document.querySelectorAll("[data-uk]").forEach(x => (x.hidden = !showUk));
  document.querySelectorAll("[data-uktoggle]").forEach(x => (x.textContent = `🇺🇦 ${showUk ? "verberg" : "toon"} vertaling`));
});

// ---------- router ----------
window.addEventListener("hashchange", render);
async function render() {
  if (cleanup) { cleanup(); cleanup = null; }
  player.pause(); if ("speechSynthesis" in window) speechSynthesis.cancel();
  const b = await Portal.boot(MODULE);
  if (!b) return;
  ME = b.me; TTS_SERVER = b.tts;
  const [route, a] = location.hash.replace(/^#\/?/, "").split("/");
  const views = { "": viewHome, profiel: viewProfile, oefen: viewPractice, nazeggen: viewShadow, toets: viewExam, resultaten: viewHistory, scores: viewHistory };
  window.scrollTo(0, 0);
  try { await (views[route] || viewHome)(a ? decodeURIComponent(a) : a); } catch (e) { app.innerHTML = `<p class="muted">${esc(e.message)}</p>`; }
}

// ---------- home ----------
async function viewHome() {
  const h = await api("home");
  const [yy, mm, dd] = h.toets_datum.split("-");
  app.innerHTML = `<h1>Hallo ${esc(h.name)}! 🗣️</h1>
    ${h.days_left !== null ? `<div class="card" style="margin-bottom:12px">📆 Spreektoets op ${+dd}-${+mm}-${yy}: nog <b style="font-size:20px;color:#7c5cff">${h.days_left}</b> ${h.days_left === 1 ? "dag" : "dagen"}.
      <span class="muted small">Elke dag 15 minuten hardop oefenen helpt het meest.</span></div>` : ""}
    <div class="chips"><span class="chip">🎙️ ${h.today} vandaag</span><span class="chip">📝 ${h.total} keer geoefend</span></div>
    <h2>1. Mijn gegevens</h2>
    <div class="grid"><a class="card tile ${h.profiel_ok ? "" : "sel"}" href="#/profiel"><h3>📋 Over mij ${h.profiel_ok ? "✅" : ""}</h3>
      <div class="muted small">${h.profiel_ok ? "Je voorbeeldantwoorden gaan over jou." : "Vul dit eerst in: dan worden de voorbeeldantwoorden jouw antwoorden!"}</div></a></div>
    <h2>2. Vragen oefenen</h2><p class="muted small">Je hoort een vraag. Je antwoordt hardop. Je krijgt feedback.</p>
    <div class="grid">${h.topics.map(t => `<a class="card tile ${t.key === "kennis" ? "sel" : ""}" href="#/oefen/${t.key}"><h3>${t.emoji} ${esc(t.name)}</h3>
      <div class="muted small">${t.n} vragen${t.key === "kennis" ? " · 👉 <b>het belangrijkst!</b>" : ""}</div>
      <div class="small" style="margin-top:6px">${t.avg ? `Gemiddeld: <b>${t.avg}</b>/10` : "nog niet geoefend"}</div></a>`).join("")}</div>
    <h2>3. Uitspraak</h2>
    <div class="grid"><a class="card tile" href="#/nazeggen"><h3>🦜 Nazeggen</h3><div class="muted small">Luister naar een zin en zeg hem na. ${h.nazeg_avg ? `Gemiddeld: <b>${h.nazeg_avg}</b>/10` : ""}</div></a></div>
    <h2>4. De toets oefenen</h2>
    <div class="grid"><a class="card tile" href="#/toets"><h3>🎯 Oefentoets</h3><div class="muted small">8 vragen achter elkaar, net als de echte toets.</div></a>
      <a class="card tile" href="#/resultaten"><h3>📊 Mijn resultaten</h3><div class="muted small">Alles wat je hebt gezegd, met tips.</div></a></div>
    <p class="small muted" style="margin-top:16px">🔒 Je opname gaat naar Gemini (Google) voor de feedback en wordt niet bewaard. Alleen de tekst en de tips worden bewaard.</p>`;
}

// ---------- profile ----------
async function viewProfile() {
  const d = await api("profiel");
  app.innerHTML = `<a href="#/">← Terug</a><h1>📋 Over mij</h1>
    <p class="muted">Met deze gegevens maakt de app voorbeeldantwoorden die over jou gaan. Je kunt dit altijd veranderen.</p>
    <form class="card form-grid" id="pf">${d.velden.map(v => `<label>${esc(v.label)} <span class="ukh">🇺🇦 ${esc(v.uk)}</span></label>
      ${v.type === "janee" ? `<select name="${v.key}"><option value=""></option><option value="ja" ${d.data[v.key] === "ja" ? "selected" : ""}>ja</option><option value="nee" ${d.data[v.key] === "nee" ? "selected" : ""}>nee</option></select>`
      : v.type === "woning" ? `<select name="${v.key}"><option value="huis" ${d.data[v.key] !== "appartement" ? "selected" : ""}>een huis</option><option value="appartement" ${d.data[v.key] === "appartement" ? "selected" : ""}>een appartement</option></select>`
      : `<input name="${v.key}" ${v.type === "num" ? 'type="number" min="0" max="9"' : ""} value="${esc(d.data[v.key] || "")}" placeholder="bijv. ${esc(v.ph)}">`}`).join("")}
      <p style="margin-top:14px"><button>Opslaan</button></p></form>`;
  $("#pf").onsubmit = async e => {
    e.preventDefault();
    await api("profiel/save", Object.fromEntries(new FormData(e.target)));
    toast("Opgeslagen ✅"); location.hash = "#/oefen/kennis";
  };
}

// ---------- practice per topic ----------
async function viewPractice(topic) {
  const d = await api("vragen?topic=" + encodeURIComponent(topic || "kennis"));
  let i = 0, formal = false;
  const draw = () => {
    const q = d.vragen[i];
    const text = formal && q.q_u ? q.q_u : q.q;
    app.innerHTML = `<div class="qhead"><a href="#/">← Stoppen</a><b>${d.info ? d.info[0] + " " + esc(d.info[1]) : ""}</b><span class="small muted">${i + 1} / ${d.vragen.length}</span></div>
      <div class="card qcard"><div class="q-text">Luister naar de vraag en antwoord hardop:</div>
        <div class="q-big">${esc(text)} ${sayBtn(text)} ${sayBtn(text, "🐢").replace('data-say', 'data-slow="1" data-say')}</div>
        <div class="uk" ${showUk ? "" : "hidden"} data-uk>🇺🇦 ${esc(q.uk)}</div>
        <div class="row" style="justify-content:center;gap:10px">${q.q_u ? `<label class="formal"><input type="checkbox" id="fm" ${formal ? "checked" : ""}> met 'u' (beleefd)</label>` : ""}
          <button class="toggle-uk" data-uktoggle>🇺🇦 ${showUk ? "verberg" : "toon"} vertaling</button></div>
        <div id="rec"></div><div id="play"></div><div id="fb"></div>
        <details style="margin-top:12px"><summary class="small">👀 Voorbeeldantwoord bekijken</summary><div class="example">${esc(q.voorbeeld)} ${sayBtn(q.voorbeeld)} ${sayBtn(q.voorbeeld, "🐢").replace('data-say', 'data-slow="1" data-say')}</div>
          ${q.voorbeeld.includes("[") ? `<div class="small muted">Vul <a href="#/profiel">Over mij</a> in, dan staat hier jouw antwoord.</div>` : ""}</details>
        <div class="row" style="justify-content:space-between;margin-top:14px"><button class="secondary" id="pv" ${i === 0 ? "disabled" : ""}>← Vorige</button>
          <button class="secondary" id="nx">${i < d.vragen.length - 1 ? "Volgende →" : "Klaar ✓"}</button></div></div>`;
    if ($("#fm")) $("#fm").onchange = e => { formal = e.target.checked; draw(); };
    $("#pv").onclick = () => { i--; draw(); };
    $("#nx").onclick = () => { if (i < d.vragen.length - 1) { i++; draw(); } else location.hash = "#/"; };
    say(text);
    recorder($("#rec"), {
      max: q.id === "k9" || q.id === "f3" ? 60 : 40,
      onDone: async (blob) => {
        const url = URL.createObjectURL(blob);
        $("#play").innerHTML = `<div class="center"><audio controls src="${url}" style="width:100%;max-width:360px"></audio></div>`;
        $("#fb").innerHTML = `<p class="center muted">⏳ Gemini luistert naar je antwoord…</p>`;
        try {
          const fb = await api("feedback", { kind: "vraag", qid: q.id, formal, mime: blob.type, audio: await toB64(blob) });
          $("#fb").innerHTML = fbHTML(fb, false);
        } catch (e) { $("#fb").innerHTML = `<p class="center" style="color:var(--bad)">${esc(e.message)}</p>`; }
      },
    });
  };
  draw();
}

// ---------- shadowing ----------
async function viewShadow() {
  const d = await api("nazeggen");
  let order = d.zinnen.map((_, k) => k);
  for (let k = order.length - 1; k > 0; k--) { const j = Math.floor(Math.random() * (k + 1)); [order[k], order[j]] = [order[j], order[k]]; }
  let i = 0;
  const draw = () => {
    const s = d.zinnen[order[i]];
    app.innerHTML = `<div class="qhead"><a href="#/">← Stoppen</a><b>🦜 Nazeggen</b><span class="small muted">${i + 1} / ${order.length}</span></div>
      <div class="card qcard"><div class="q-text">Luister goed. Zeg de zin daarna precies zo na.</div>
        <div class="q-big">${esc(s)}</div>
        <div class="q-listen"><button data-say="${esc(s)}">🔊</button><button class="secondary" data-say="${esc(s)}" data-slow="1">🐢</button></div>
        <div id="rec"></div><div id="play"></div><div id="fb"></div>
        <p class="small muted">${esc(d.klanken)}</p>
        <div class="row" style="justify-content:flex-end;margin-top:10px"><button class="secondary" id="nx">Volgende zin →</button></div></div>`;
    $("#nx").onclick = () => { i = (i + 1) % order.length; draw(); };
    say(s);
    recorder($("#rec"), {
      max: 15,
      onDone: async blob => {
        $("#play").innerHTML = `<div class="center"><audio controls src="${URL.createObjectURL(blob)}" style="width:100%;max-width:360px"></audio></div>`;
        $("#fb").innerHTML = `<p class="center muted">⏳ Gemini luistert…</p>`;
        try {
          const fb = await api("feedback", { kind: "nazeg", sentence: s, mime: blob.type, audio: await toB64(blob) });
          $("#fb").innerHTML = fbHTML(fb, true);
        } catch (e) { $("#fb").innerHTML = `<p class="center" style="color:var(--bad)">${esc(e.message)}</p>`; }
      },
    });
  };
  draw();
}

// ---------- mock test ----------
async function viewExam() {
  app.innerHTML = `<a href="#/">← Terug</a><h1>🎯 Oefentoets spreken</h1>
    <div class="card"><p>Je krijgt <b>8 vragen</b>, net als bij de echte toets. De examinator zegt soms 'je' en soms 'u'.</p>
    <ul><li>Je hoort de vraag. Je mag hem <b>één keer</b> opnieuw horen.</li><li>Daarna heb je <b>5 seconden</b> om na te denken.</li>
    <li>Dan begint de opname vanzelf. Antwoord in hele zinnen. Druk op ⏹️ als je klaar bent.</li>
    <li>Aan het eind krijg je per vraag feedback en een cijfer.</li></ul>
    <p class="small muted">Tip: doe het op een rustige plek, met een koptelefoon of oortjes.</p>
    <p class="center"><button id="go">Start de oefentoets</button></p></div>`;
  $("#go").onclick = run;
  async function run() {
    try { await getMic(); } catch (e) { toast("De microfoon werkt niet. Klik op het slotje 🔒 naast het adres en sta de microfoon toe."); return; }
    const d = await api("examen");
    const results = [];
    let stopped = false;
    cleanup = () => { stopped = true; player.pause(); };
    for (let k = 0; k < d.vragen.length && !stopped; k++) {
      const q = d.vragen[k], text = q.formal && q.q_u ? q.q_u : q.q;
      app.innerHTML = `<div class="qhead"><a href="#/">← Stoppen</a><b>🎯 Oefentoets</b><span class="small muted">Vraag ${k + 1} van ${d.vragen.length}</span></div>
        <div class="toets-bar"><i style="width:${100 * k / d.vragen.length}%"></i></div>
        <div class="card qcard"><div class="q-text">Luister…</div><div class="q-big" id="qt" style="filter:blur(6px)">${esc(text)}</div>
          <div class="center"><button class="secondary" id="again">🔁 Nog een keer horen</button> <button class="toggle-uk" id="show">👀 Toon de vraag</button></div>
          <div id="think"></div><div id="rec"></div></div>`;
      $("#show").onclick = () => { $("#qt").style.filter = "none"; };
      let repeated = false;
      await say(text);
      const blob = await new Promise(resolve => {
        let started = false, timer = null, n = 5;
        const begin = () => {
          if (started || stopped) return; started = true; clearInterval(timer); $("#think").innerHTML = "";
          $("#again").disabled = true;
          recorder($("#rec"), { max: q.id === "k9" ? 60 : 40, autoStart: true, onDone: b => resolve(b) });
        };
        $("#again").onclick = async () => {
          if (repeated) return; repeated = true; $("#again").disabled = true; clearInterval(timer);
          await say(text); n = 5; countdown();
        };
        const countdown = () => {
          $("#think").innerHTML = `<div class="think">${n}</div><div class="center small muted">Denk na… <button class="secondary" id="now">Nu beginnen</button></div>`;
          $("#now").onclick = begin;
          timer = setInterval(() => { n--; if (n <= 0) return begin(); $("#think .think").textContent = n; }, 1000);
        };
        countdown();
      });
      if (stopped) return;
      const item = { q, text, blob, fb: null, err: null };
      results.push(item);
      item.p = toB64(blob).then(audio => api("feedback", { kind: "vraag", qid: q.id, formal: q.formal, exam: d.exam, mime: blob.type, audio }))
        .then(fb => { item.fb = fb; }).catch(e => { item.err = e.message; });
    }
    if (stopped) return;
    app.innerHTML = `<div class="card center" style="margin-top:20px"><div style="font-size:48px">⏳</div><h2>Klaar! Gemini kijkt je antwoorden na…</h2></div>`;
    await Promise.all(results.map(r => r.p));
    const scores = results.filter(r => r.fb && r.fb.score).map(r => r.fb.score);
    const avg = scores.length ? scores.reduce((a, b) => a + b, 0) / scores.length : null;
    app.innerHTML = `<h1>🎯 Resultaat</h1>
      <div class="card center"><div class="grade" style="color:#7c5cff">${avg ? avg.toFixed(1).replace(".", ",") : "–"}</div>
        <p>${avg >= 7 ? "Heel goed! Je bent klaar voor de toets. 🎉" : avg >= 5.5 ? "Voldoende! Oefen de tips hieronder nog een keer. 💪" : "Blijf oefenen, je wordt elke dag beter! 💪"}</p></div>
      ${results.map((r, k) => `<div class="card" style="margin-top:12px"><b>${k + 1}. ${esc(r.text)}</b> ${sayBtn(r.text)}
        <div class="center" style="margin-top:6px"><audio controls src="${URL.createObjectURL(r.blob)}" style="width:100%;max-width:360px"></audio></div>
        ${r.fb ? fbHTML(r.fb, false) : `<p style="color:var(--bad)">${esc(r.err || "")}</p>`}
        <details style="margin-top:8px"><summary class="small">👀 Voorbeeldantwoord</summary><div class="example">${esc(r.q.voorbeeld)} ${sayBtn(r.q.voorbeeld)}</div></details></div>`).join("")}
      <p class="center" style="margin-top:14px"><a class="btn" href="#/toets" onclick="setTimeout(render)">Nog een keer</a> <a class="btn secondary" href="#/">Klaar</a></p>`;
  }
}

// ---------- history (own or, for staff, a student's) ----------
async function viewHistory(uid) {
  const d = await api("geschiedenis" + (uid ? `?user=${encodeURIComponent(uid)}` : ""));
  const self = !uid || +uid === ME.id;
  app.innerHTML = `${self ? `<a href="#/">← Terug</a>` : `<a href="/#/students">← Alle leerlingen</a>`}
    <h1>📊 ${self ? "Mijn resultaten" : "Spreken: " + esc(d.user.name)}</h1>
    <div class="card">${d.pogingen.length ? d.pogingen.map(p => `<div class="hist"><div class="row" style="gap:10px;flex-wrap:nowrap;align-items:flex-start">
        <span class="scorebadge ${p.score >= 8 ? "hi" : p.score && p.score <= 4 ? "lo" : ""}" style="width:40px;height:40px;font-size:17px">${p.score ?? "–"}</span>
        <div><div class="small muted">${fmtDate(p.ts)} · ${{ vraag: "vraag", nazeg: "nazeggen", examen: "oefentoets" }[p.kind] || p.kind}</div>
        <b>${esc(p.prompt)}</b><div class="transcript">${esc(p.transcript || "(niets gehoord)")}</div>
        ${p.beter ? `<div class="example">✨ ${esc(p.beter)} ${sayBtn(p.beter)}</div>` : ""}
        ${p.verbeter.length ? `<ul class="small">${p.verbeter.map(v => `<li>${esc(v)}</li>`).join("")}</ul>` : ""}
        ${p.uitspraak.length ? `<div class="small">🗣️ ${p.uitspraak.map(u => `<b>${esc(u.woord)}</b>: ${esc(u.tip)}`).join(" · ")}</div>` : ""}
        ${p.tip ? `<div class="small">💡 ${esc(p.tip)}</div>` : ""}</div></div></div>`).join("") : `<p class="muted">Nog niets geoefend.</p>`}</div>`;
}

render();
