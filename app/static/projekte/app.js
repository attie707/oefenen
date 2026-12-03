"use strict";
const $ = (s, el = document) => el.querySelector(s);
const app = $("#app");
const esc = Portal.esc;
const MODULE = "projekte";
let ME = null, cleanup = null;
let LANG = (() => { try { return localStorage.getItem("ontdek-lang") || "af"; } catch (e) { return "af"; } })();

const UI = {
  af: {
    title: "Projekte", sugg: "Voorstelle", all: "Alle projekte", back: "← Terug",
    hi: n => `Hallo ${n}! 🛠️`,
    intro: "Hier maak of bou jy iets regtigs, op jou eie tempo, saam met Pa, Ma of jou broer of suster. Nie huiswerk nie: jy kies self! Elke projek is 'n probleem om op te los, nie 'n resep nie. Skryf in jou joernaal wat jy probeer het en neem foto's.",
    start_q: "Beantwoord 5 vinnige vrae", start_q_d: "Dan wys ons projekte wat by jou pas.",
    see_sugg: "💡 Projekte vir jou", see_sugg_d: "Volgens jou antwoorde (en 'Ontdek jouself' as jy dit gedoen het).",
    change: "✏️ Verander my antwoorde", mine: "My projekte", none_yet: "Jy het nog geen projek gekies nie.",
    busy: "besig", done: "klaar 🎉", save: "Wys my projekte →", pick_some: "Kies ten minste een antwoord by die eerste vraag.",
    sugg_d: "Bo-aan pas die beste by jou. Kies een wat jy lekker vind: jy kan altyd 'n ander een probeer.",
    only_ard: "🔌 Net Arduino", time: "⏱️", cost: "💶", level: ["", "maklik", "uitdaging", "moeilik"],
    jr: "ook vir jonger kinders", sr: "vir 12+",
    why: { tipe: "pas by", met: "jy wil werk met", vir: "vir", ontdek: "uit Ontdek jouself:" },
    challenge: "🎯 Die uitdaging", learn: "🧠 Wat jy leer", mats: "🧰 Wat jy nodig het", steps: "🪜 Stappe", hint: "💡 Wenk",
    family: "👨‍👩‍👧‍👦 Wie help?", wiring: "🔌 Bedrading", code: "💻 Begin-kode", copy: "📋 Kopieer kode", copied: "Gekopieer!",
    code_note: "Dit is net die begin. Die uitdagings in die stappe vra jou om dit te verander en te verbeter!",
    ard_basics: "❓ Nuut met Arduino?", extra: "🚀 Ekstra uitdaging", safety: "⚠️ Veiligheid",
    choose: "✅ Ek kies hierdie projek!", finish: "🎉 Ek is klaar!", drop: "Los dit", reopen: "Werk weer daaraan",
    journal: "📓 My joernaal", jr_ph: "Wat het jy vandag gedoen? Wat het gewerk, wat nie? Wat gaan jy volgende probeer?",
    photo: "📷 Foto", add: "Voeg by", del: "verwyder", empty: "Nog niks in die joernaal nie.",
    congrats: "Baie geluk! Wys jou projek vir die gesin by die tafel. 🎉", started: "Begin", finished: "Klaar",
    entries: n => `${n} joernaal-inskrywings`, projects_of: n => `Projekte van ${n}`,
  },
  en: {
    title: "Projects", sugg: "Suggestions", all: "All projects", back: "← Back",
    hi: n => `Hello ${n}! 🛠️`,
    intro: "Here you make or build something real, at your own pace, together with Dad, Mom or your brother or sister. Not homework: you choose! Every project is a problem to solve, not a recipe. Write in your journal what you tried and take photos.",
    start_q: "Answer 5 quick questions", start_q_d: "Then we show projects that suit you.",
    see_sugg: "💡 Projects for you", see_sugg_d: "Based on your answers (and 'Discover yourself' if you did it).",
    change: "✏️ Change my answers", mine: "My projects", none_yet: "You haven't chosen a project yet.",
    busy: "in progress", done: "done 🎉", save: "Show my projects →", pick_some: "Choose at least one answer for the first question.",
    sugg_d: "The best matches are at the top. Pick one you like: you can always try another.",
    only_ard: "🔌 Arduino only", time: "⏱️", cost: "💶", level: ["", "easy", "challenge", "hard"],
    jr: "also for younger kids", sr: "for 12+",
    why: { tipe: "fits", met: "you want to work with", vir: "for", ontdek: "from Discover yourself:" },
    challenge: "🎯 The challenge", learn: "🧠 What you learn", mats: "🧰 What you need", steps: "🪜 Steps", hint: "💡 Hint",
    family: "👨‍👩‍👧‍👦 Who helps?", wiring: "🔌 Wiring", code: "💻 Starter code", copy: "📋 Copy code", copied: "Copied!",
    code_note: "This is only the start. The challenges in the steps ask you to change and improve it!",
    ard_basics: "❓ New to Arduino?", extra: "🚀 Extra challenge", safety: "⚠️ Safety",
    choose: "✅ I choose this project!", finish: "🎉 I'm done!", drop: "Drop it", reopen: "Work on it again",
    journal: "📓 My journal", jr_ph: "What did you do today? What worked, what didn't? What will you try next?",
    photo: "📷 Photo", add: "Add", del: "delete", empty: "Nothing in the journal yet.",
    congrats: "Congratulations! Show your project to the family at the table. 🎉", started: "Started", finished: "Finished",
    entries: n => `${n} journal entries`, projects_of: n => `Projects of ${n}`,
  },
};
const U = k => UI[LANG][k];
const T = x => (x == null ? "" : typeof x === "string" ? x : x[LANG]);
function setLang(l) {
  LANG = l; try { localStorage.setItem("ontdek-lang", l); } catch (e) { /* */ }
  $("#lang").textContent = l === "af" ? "EN" : "AF";
  $("#brand-t").textContent = U("title"); $("#nav-res").textContent = U("sugg"); $("#nav-ber").textContent = U("all");
  document.documentElement.lang = l;
}
$("#lang").onclick = () => { setLang(LANG === "af" ? "en" : "af"); render(); };

async function api(path, body) {
  const opt = body === undefined ? {} : { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) };
  const r = await fetch(`/api/m/${MODULE}/` + path, opt);
  const data = await r.json().catch(() => ({}));
  if (r.status === 401 || (r.status === 403 && data.error === "must_change")) { location.href = "/"; throw new Error(data.error); }
  if (!r.ok) throw new Error(data.error || "Error");
  return data;
}
function toast(msg, ms = 2600) { const t = $("#toast"); t.textContent = msg; t.hidden = false; clearTimeout(toast._t); toast._t = setTimeout(() => (t.hidden = true), ms); }
const fmtDate = ts => new Date(ts * 1000).toLocaleDateString();

window.addEventListener("hashchange", render);
async function render() {
  if (cleanup) { cleanup(); cleanup = null; }
  const b = await Portal.boot(MODULE);
  if (!b) return;
  ME = b.me;
  setLang(LANG);
  const [route, a, c] = location.hash.replace(/^#\/?/, "").split("/");
  const views = { "": viewHome, vrae: viewQuestions, voorstelle: viewSuggestions, alle: viewAll, projek: viewProject, scores: viewUser };
  window.scrollTo(0, 0);
  try { await (views[route] || viewHome)(a ? decodeURIComponent(a) : a, c); } catch (e) { app.innerHTML = `<p class="muted">${esc(e.message)}</p>`; }
}

function meta(p, d) {
  return `${U("time")} ${esc(T(d.tyd[p.tyd]))} · ${U("cost")} ${esc(T(d.koste[p.koste]))} · ${"⭐".repeat(p.moeilik)} ${esc(U("level")[p.moeilik])}` +
    ` · ${esc(p.ouderdom === "senior" ? U("sr") : U("jr"))}`;
}
function card(p, d, extra = "", cls = "") {
  return `<a class="pcard ${cls}" href="#/projek/${p.id}"><div class="hd"><span class="em">${p.emoji}</span><div class="tt"><b>${esc(T(p.titel))}</b>
    ${p.status ? ` <span class="status ${p.status}">${esc(p.status === "klaar" ? U("done") : U("busy"))}</span>` : ""}
    <div class="small">${esc(T(p.kort))}</div></div></div><div class="meta">${meta(p, d)}</div>${extra}</a>`;
}

// ---------- home ----------
async function viewHome() {
  const h = await api("home");
  const d = await api("alle");
  app.innerHTML = `<h1>${esc(U("hi")(h.name))}</h1><div class="card"><p style="font-size:16.5px">${esc(U("intro"))}</p></div>
    <div class="grid" style="margin-top:12px">
      ${h.answered ? `<a class="card tile sel" href="#/voorstelle"><h3>${esc(U("see_sugg"))}</h3><div class="muted small">${esc(U("see_sugg_d"))}</div></a>
        <a class="card tile" href="#/vrae"><h3>${esc(U("change"))}</h3></a>`
      : `<a class="card tile sel" href="#/vrae"><h3>${esc(U("start_q"))}</h3><div class="muted small">${esc(U("start_q_d"))}</div></a>`}
      <a class="card tile" href="#/alle"><h3>📚 ${esc(U("all"))} (${h.total})</h3></a></div>
    <h2>${esc(U("mine"))}</h2>
    ${h.mine.length ? h.mine.map(p => card(p, d, `<div class="meta">${esc(U("started"))} ${fmtDate(p.started)}${p.finished ? ` · ${esc(U("finished"))} ${fmtDate(p.finished)}` : ""} · ${esc(U("entries")(p.logs))}</div>`)).join("")
      : `<p class="muted">${esc(U("none_yet"))}</p>`}`;
}

// ---------- questions ----------
async function viewQuestions() {
  const d = await api("vrae");
  const ans = {};
  d.vrae.forEach(v => { ans[v.id] = new Set(d.antwoorde[v.id] || []); });
  const draw = () => {
    app.innerHTML = `<a href="#/">${esc(U("back"))}</a><h1>${esc(U("start_q"))}</h1>
      ${d.vrae.map(v => `<div class="card qblock"><h3>${esc(T(v.q))}</h3>${v.multi ? `<div class="small muted">${LANG === "af" ? "Jy mag meer as een kies." : "You may choose more than one."}</div>` : ""}
        <div class="chips-sel" style="margin-top:8px">${v.opts.map(([k, e, txt]) => `<button data-q="${v.id}" data-k="${k}" class="${ans[v.id].has(k) ? "on" : ""}">${e} ${esc(T(txt))}</button>`).join("")}</div></div>`).join("")}
      <p class="center"><button id="go">${esc(U("save"))}</button></p>`;
    app.querySelectorAll("[data-q]").forEach(b => b.onclick = () => {
      const v = d.vrae.find(x => x.id === b.dataset.q), s = ans[v.id];
      if (v.multi) { s.has(b.dataset.k) ? s.delete(b.dataset.k) : s.add(b.dataset.k); } else { s.clear(); s.add(b.dataset.k); }
      const y = window.scrollY; draw(); window.scrollTo(0, y);
    });
    $("#go").onclick = async () => {
      if (!ans.doen.size) return toast(U("pick_some"));
      await api("antwoorde", Object.fromEntries(Object.entries(ans).map(([k, s]) => [k, [...s]])));
      location.hash = "#/voorstelle";
    };
  };
  draw();
}

// ---------- suggestions ----------
async function viewSuggestions() {
  const d = await api("voorstelle");
  let onlyArd = false;
  const opt = {};
  d.vrae.forEach(v => v.opts.forEach(([k, e, txt]) => { opt[k] = `${e} ${T(txt)}`; }));
  const TIPE = { R: "🔧", I: "🔬", A: "🎨", S: "🤝", E: "🚀", C: "📋" };
  const whyHTML = w => w.slice(0, 4).map(([kind, v]) => `<span class="why-tag">${esc(U("why")[kind])} ${kind === "tipe" || kind === "ontdek" ? TIPE[v] : esc(opt[v] || v)}</span>`).join("");
  const draw = () => {
    const list = d.list.filter(p => !onlyArd || p.tags.includes("arduino"));
    app.innerHTML = `<a href="#/">${esc(U("back"))}</a><h1>${esc(U("see_sugg"))}</h1><p class="muted">${esc(U("sugg_d"))}</p>
      <div class="chips-sel"><button id="ard" class="${onlyArd ? "on" : ""}">${esc(U("only_ard"))}</button><a class="btn secondary" href="#/vrae">${esc(U("change"))}</a></div>
      ${list.map((p, i) => card(p, d, p.why.length ? `<div style="margin-top:6px">${whyHTML(p.why)}</div>` : "", i < 3 && !onlyArd ? "top" : "")).join("")}`;
    $("#ard").onclick = () => { onlyArd = !onlyArd; draw(); };
  };
  draw();
}

async function viewAll() {
  const d = await api("alle");
  app.innerHTML = `<a href="#/">${esc(U("back"))}</a><h1>📚 ${esc(U("all"))}</h1>
    <h2>🔌 Arduino</h2>${d.list.filter(p => p.tags.includes("arduino")).map(p => card(p, d)).join("")}
    <h2>🛠️ ${LANG === "af" ? "Ander projekte" : "Other projects"}</h2>${d.list.filter(p => !p.tags.includes("arduino")).map(p => card(p, d)).join("")}`;
}

// ---------- project ----------
function resizePhoto(file) {
  return new Promise((ok, fail) => {
    const img = new Image();
    img.onload = () => {
      const max = 900, s = Math.min(1, max / Math.max(img.width, img.height));
      const c = document.createElement("canvas"); c.width = Math.round(img.width * s); c.height = Math.round(img.height * s);
      c.getContext("2d").drawImage(img, 0, 0, c.width, c.height);
      let q = 0.75, url = c.toDataURL("image/jpeg", q);
      while (url.length > 420000 && q > 0.3) { q -= 0.1; url = c.toDataURL("image/jpeg", q); }
      URL.revokeObjectURL(img.src); ok(url);
    };
    img.onerror = fail;
    img.src = URL.createObjectURL(file);
  });
}

async function viewProject(pid, uidParam) {
  const d = await api("projek?id=" + encodeURIComponent(pid) + (uidParam ? `&user=${uidParam}` : ""));
  const p = d.p, st = d.status;
  let photo = null;
  const logsHTML = () => d.logs.length ? d.logs.map(l => `<div class="log"><div class="when">${new Date(l.ts * 1000).toLocaleString()}
      ${d.own ? `<button class="hintbtn" data-del="${l.id}">${esc(U("del"))}</button>` : ""}</div>${l.text ? `<div style="white-space:pre-wrap">${esc(l.text)}</div>` : ""}
      ${l.photo ? `<img src="${l.photo}" alt="">` : ""}</div>`).join("") : `<p class="muted">${esc(U("empty"))}</p>`;
  app.innerHTML = `<a href="${d.own ? "#/" : "#/scores/" + d.user.id}">${esc(U("back"))}</a>
    <h1>${p.emoji} ${esc(T(p.titel))}</h1><p class="muted">${esc(T(p.kort))}</p>
    <div class="meta small">${meta(p, d)}</div>
    ${st && st.status === "klaar" ? `<div class="note"><span class="badge-done">🏅</span> ${esc(U("congrats"))}</div>` : ""}
    <div class="card"><h3>${esc(U("challenge"))}</h3><p style="font-size:16.5px">${esc(T(p.uitdaging))}</p>
      <h3>${esc(U("learn"))}</h3><p>${esc(T(p.leer))}</p>
      <h3>${esc(U("family"))}</h3><p>${esc(T(p.hulp))}</p>
      ${p.veilig ? `<div class="note">${esc(U("safety"))}: ${esc(T(p.veilig))}</div>` : ""}</div>
    ${d.own ? `<div class="row" style="margin:12px 0">${!st ? `<button id="kies">${esc(U("choose"))}</button>`
      : st.status === "besig" ? `<button id="klaar">${esc(U("finish"))}</button><button class="secondary" id="los">${esc(U("drop"))}</button>`
      : `<button class="secondary" id="kies">${esc(U("reopen"))}</button>`}</div>` : ""}
    <h2>${esc(U("mats"))}</h2><div class="card mat">${p.materiaal.map(m => `<label><input type="checkbox"> ${esc(T(m))}</label>`).join("")}</div>
    <h2>${esc(U("steps"))}</h2><div class="card">${p.stappe.map((s, i) => `<div class="step"><span class="n">${i + 1}.</span> ${esc(T(s.q))}
      <div><button class="hintbtn" data-h="${i}">${esc(U("hint"))}</button><div class="hinttext" id="h${i}" hidden>${esc(T(s.hint))}</div></div></div>`).join("")}</div>
    ${p.bedrading ? `<h2>${esc(U("wiring"))}</h2><pre class="wire">${esc(T(p.bedrading))}</pre>` : ""}
    ${p.kode ? `<h2>${esc(U("code"))}</h2><p class="small muted">${esc(U("code_note"))}</p><pre class="code" id="code">${esc(p.kode)}</pre>
      <button class="secondary" id="copy">${esc(U("copy"))}</button>` : ""}
    ${d.arduino ? `<details class="card" style="margin-top:12px"><summary><b>${esc(U("ard_basics"))}</b></summary><p>${esc(T(d.arduino))}</p></details>` : ""}
    <h2>${esc(U("extra"))}</h2><div class="card">${esc(T(p.ekstra))}</div>
    <h2>${esc(U("journal"))}</h2>
    <div class="card">${d.own ? `<textarea class="jr" id="jt" placeholder="${esc(U("jr_ph"))}"></textarea>
      <div class="row" style="margin-top:8px;align-items:center"><label class="btn secondary" style="margin:0">${esc(U("photo"))}<input type="file" accept="image/*" id="jp" hidden></label>
      <span id="pn" class="small muted"></span><button id="ja">${esc(U("add"))}</button></div>` : ""}
      <div id="logs">${logsHTML()}</div></div>`;
  app.querySelectorAll("[data-h]").forEach(b => b.onclick = () => { $("#h" + b.dataset.h).hidden = !$("#h" + b.dataset.h).hidden; });
  const act = async a => { await api(a, { id: p.id }); render(); };
  if ($("#kies")) $("#kies").onclick = () => act("kies");
  if ($("#klaar")) $("#klaar").onclick = () => act("klaar");
  if ($("#los")) $("#los").onclick = () => act("los");
  if ($("#copy")) $("#copy").onclick = async () => {
    try { await navigator.clipboard.writeText(p.kode); toast(U("copied")); }
    catch (e) { const r = document.createRange(); r.selectNodeContents($("#code")); getSelection().removeAllRanges(); getSelection().addRange(r); }
  };
  if (d.own) {
    $("#jp").onchange = async e => {
      const f = e.target.files[0]; if (!f) return;
      try { photo = await resizePhoto(f); $("#pn").textContent = "📷 ✓"; } catch (err) { toast("Foto?"); }
    };
    $("#ja").onclick = async () => {
      const text = $("#jt").value.trim();
      if (!text && !photo) return;
      $("#ja").disabled = true;
      try { await api("log", { id: p.id, text, photo }); render(); } catch (e) { toast(e.message); $("#ja").disabled = false; }
    };
    app.querySelectorAll("[data-del]").forEach(b => b.onclick = async ev => {
      ev.preventDefault(); if (!confirm(U("del") + "?")) return;
      await api("log/delete", { log: +b.dataset.del }); render();
    });
  }
}

// ---------- parent/teacher view ----------
async function viewUser(uid) {
  const [m, d] = await Promise.all([api("mine" + (uid ? `?user=${encodeURIComponent(uid)}` : "")), api("alle")]);
  app.innerHTML = `<a href="/#/students">${esc(U("back"))}</a><h1>${esc(U("projects_of")(m.user.name))}</h1>
    ${m.list.length ? m.list.map(p => `<div class="pcard"><div class="hd"><span class="em">${p.emoji}</span><div class="tt"><b>${esc(T(p.titel))}</b>
      <span class="status ${p.status}">${esc(p.status === "klaar" ? U("done") : U("busy"))}</span><div class="meta">${esc(U("started"))} ${fmtDate(p.started)} · ${esc(U("entries")(p.n))}</div></div></div>
      ${p.logs.map(l => `<div class="log"><div class="when">${new Date(l.ts * 1000).toLocaleString()}</div>${l.text ? `<div style="white-space:pre-wrap">${esc(l.text)}</div>` : ""}${l.photo ? `<img src="${l.photo}" alt="">` : ""}</div>`).join("")}
      <a href="#/projek/${p.id}/${m.user.id}">→</a></div>`).join("") : `<p class="muted">${esc(U("none_yet"))}</p>`}`;
}

render();
