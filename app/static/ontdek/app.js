"use strict";
const $ = (s, el = document) => el.querySelector(s);
const app = $("#app");
const esc = Portal.esc;
const MODULE = "ontdek";
let ME = null, cleanup = null, GUIDE = null;
let LANG = (() => { try { return localStorage.getItem("ontdek-lang") || "af"; } catch (e) { return "af"; } })();

// ---------- language ----------
const UI = {
  af: {
    title: "Ontdek jouself", res: "My resultaat", ber: "Beroepe", back: "← Terug", next: "Volgende →", prev: "← Vorige", stop: "← Stop",
    hi: n => `Hallo ${n}! 🧭`,
    intro: "Hierdie toets help jou om jouself beter te leer ken: waarvan jy hou, waarin jy goed is, wat vir jou belangrik is en hoe jy graag werk. Aan die einde sien jy beroepe wat dalk by jou pas, en wat daardie werk regtig behels.",
    honest: "Dit is nie 'n eksamen nie en daar is geen regte of verkeerde antwoorde nie (behalwe by die raaisels). Die uitslag is 'n begin van 'n gesprek, nie 'n besluit nie. Jy verander nog baie, so doen dit gerus elke jaar weer!",
    age: "Hoe oud is jy?", junior: "8 tot 11 jaar", senior: "12 jaar of ouer",
    s_interests: "1. Waarvan hou ek?", s_interests_d: "Stellings oor dinge wat jy graag doen.",
    s_area: "2. Waarin is ek goed?", s_area_d: "Kort raaisels. Geen tydsdruk nie: neem jou tyd.",
    s_values: "3. Wat is vir my belangrik?", s_values_d: "Wat wil jy hê in jou latere werk?",
    s_style: "4. Hoe werk ek graag?", s_style_d: "Kies tussen twee kante.",
    s_res: "5. My resultaat", s_res_d: "Jou profiel en beroepe wat by jou pas.", s_res_lock: "Doen eers deel 1 klaar.",
    guide: "📚 Beroepe-gids", guide_d: "Ontdek 47 beroepe: wat doen jy, wat is moeilik, hoe kom jy daar?",
    again: "🔄 Begin oor (nuwe ronde)", again_q: "Wil jy 'n nuwe ronde begin? Jou ou resultaat bly bewaar.",
    of: (a, b) => `${a} van ${b}`, done: "Klaar!", go: "Begin", cont: "Gaan voort",
    self_intro: "Eers 'n vraag oor jouself:", correct: "✅ Reg!", wrong: "❌ Nie reg nie.", right_is: "Die regte antwoord:",
    area_done: "Klaar met hierdie deel! 🎉", section_done: "Klaar! Dankie. 🎉", home: "Na die tuisblad",
    en: "🇬🇧 English", en_hide: "🇬🇧 versteek",
    top3: "Jou top 3 belangstellings", all6: "Al ses belangstellings", abil: "Jou raaisel-uitslae", values: "Wat vir jou belangrik is",
    style: "Hoe jy graag werk", matches: "Beroepe wat dalk by jou pas", matches_d: "Gebaseer op jou belangstellings (die belangrikste), jou raaisels en jou waardes. Tik op 'n beroep vir meer.",
    abil_note: "Die raaisels is net 'n aanduiding, nie 'n amptelike toets nie. 'n Mens kan altyd beter word deur te oefen!",
    self_more: "Jy is beter as wat jy dink! 💪", self_less: "Hier kan jy nog groei.", self_ok: "Jou gevoel klop met die uitslag.",
    self_was: s => `Jy het jouself ${s}/5 gegee.`, not_yet: "nog nie gedoen nie",
    why_match: "Hoekom?", wat: "Wat doen jy?", nadeel: "Minder lekker", vakke: "Belangrike skoolvakke", roete: "Hoe kom jy daar (in NL)?",
    probeer: "Probeer dit nou al", nlname: "In Nederland:", all: "Alle", filter: "Wys beroepe vir:",
    route_note: "Daar is amper altyd 'n pad: vmbo → mbo 4 → hbo → selfs universiteit. Begin waar jy is!",
    prev_cmp: "Vorige ronde", none: "Nog nie gedoen nie.", talk: "Gesels oor jou uitslag met jou ouers, mentor of decaan. Wat verras jou? Wat klop?",
    junior_note: "Junior-weergawe", senior_note: "Senior-weergawe", started: "Begin op",
  },
  en: {
    title: "Discover yourself", res: "My results", ber: "Careers", back: "← Back", next: "Next →", prev: "← Previous", stop: "← Stop",
    hi: n => `Hello ${n}! 🧭`,
    intro: "This test helps you get to know yourself better: what you enjoy, what you're good at, what matters to you and how you like to work. At the end you'll see careers that might suit you, and what that work really involves.",
    honest: "It's not an exam and there are no right or wrong answers (except in the puzzles). The result is the start of a conversation, not a decision. You will still change a lot, so feel free to do it again every year!",
    age: "How old are you?", junior: "8 to 11 years", senior: "12 years or older",
    s_interests: "1. What do I enjoy?", s_interests_d: "Statements about things you like doing.",
    s_area: "2. What am I good at?", s_area_d: "Short puzzles. No time limit: take your time.",
    s_values: "3. What matters to me?", s_values_d: "What do you want in your future job?",
    s_style: "4. How do I like to work?", s_style_d: "Choose between two sides.",
    s_res: "5. My results", s_res_d: "Your profile and careers that suit you.", s_res_lock: "Finish part 1 first.",
    guide: "📚 Careers guide", guide_d: "Explore 47 careers: what you do, what's hard, how you get there?",
    again: "🔄 Start again (new round)", again_q: "Start a new round? Your old results stay saved.",
    of: (a, b) => `${a} of ${b}`, done: "Done!", go: "Start", cont: "Continue",
    self_intro: "First a question about yourself:", correct: "✅ Correct!", wrong: "❌ Not quite.", right_is: "The right answer:",
    area_done: "This part is done! 🎉", section_done: "Done! Thank you. 🎉", home: "To the home page",
    en: "🇿🇦 Afrikaans", en_hide: "🇿🇦 hide",
    top3: "Your top 3 interests", all6: "All six interests", abil: "Your puzzle results", values: "What matters to you",
    style: "How you like to work", matches: "Careers that might suit you", matches_d: "Based on your interests (most important), your puzzles and your values. Tap a career for more.",
    abil_note: "The puzzles are only an indication, not an official test. You can always get better by practising!",
    self_more: "You're better than you think! 💪", self_less: "Room to grow here.", self_ok: "Your feeling matches the result.",
    self_was: s => `You rated yourself ${s}/5.`, not_yet: "not done yet",
    why_match: "Why?", wat: "What do you do?", nadeel: "Less fun", vakke: "Important school subjects", roete: "How do you get there (in NL)?",
    probeer: "Try it already", nlname: "In the Netherlands:", all: "All", filter: "Show careers for:",
    route_note: "There's almost always a way: vmbo → mbo 4 → hbo → even university. Start where you are!",
    prev_cmp: "Previous round", none: "Not done yet.", talk: "Talk about your results with your parents, mentor or careers adviser (decaan). What surprises you? What fits?",
    junior_note: "Junior version", senior_note: "Senior version", started: "Started on",
  },
};
const U = k => UI[LANG][k];
const OTHER = () => (LANG === "af" ? "en" : "af");
const T = x => (x == null ? "" : typeof x === "string" ? x : x[LANG]);
// text with optional translation underneath
const TT = (x, show) => `${esc(T(x))}${show && typeof x === "object" && x[OTHER()] !== x[LANG] ? `<span class="en">${esc(x[OTHER()])}</span>` : ""}`;
function setLang(l) {
  LANG = l; try { localStorage.setItem("ontdek-lang", l); } catch (e) { /* */ }
  $("#lang").textContent = l === "af" ? "EN" : "AF";
  $("#brand-t").textContent = U("title"); $("#nav-res").textContent = U("res"); $("#nav-ber").textContent = U("ber");
  document.documentElement.lang = l;
}
$("#lang").onclick = () => { setLang(OTHER()); render(); };

async function api(path, body) {
  const opt = body === undefined ? {} : { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) };
  const r = await fetch(`/api/m/${MODULE}/` + path, opt);
  const data = await r.json().catch(() => ({}));
  if (r.status === 401 || (r.status === 403 && data.error === "must_change")) { location.href = "/"; throw new Error(data.error); }
  if (!r.ok) throw new Error(data.error || "Error");
  return data;
}
function toast(msg, ms = 2600) { const t = $("#toast"); t.textContent = msg; t.hidden = false; clearTimeout(toast._t); toast._t = setTimeout(() => (t.hidden = true), ms); }

// ---------- drawings ----------
function polySVG(cells, cls = "") {
  const s = 24, mx = Math.max(...cells.map(c => c[0])) + 1, my = Math.max(...cells.map(c => c[1])) + 1;
  return `<svg class="poly ${cls}" width="${mx * s + 4}" height="${my * s + 4}" viewBox="-2 -2 ${mx * s + 4} ${my * s + 4}">${cells.map(([x, y]) => `<rect x="${x * s}" y="${y * s}" width="${s}" height="${s}" rx="3"/>`).join("")}</svg>`;
}
function gearsSVG(n) {
  const gear = (cx, cy, label, arrow) => {
    let pts = "";
    for (let i = 0; i < 24; i++) { const a = i * Math.PI / 12, r = i % 2 ? 34 : 40; pts += `${cx + r * Math.cos(a)},${cy + r * Math.sin(a)} `; }
    return `<polygon points="${pts}" fill="#d9e3f5" stroke="#5b6f93" stroke-width="2"/><circle cx="${cx}" cy="${cy}" r="6" fill="#5b6f93"/>
      <text x="${cx}" y="${cy + 64}" text-anchor="middle" font-weight="800" font-size="18">${label}</text>${arrow ? `<path d="M ${cx - 22} ${cy - 50} A 52 52 0 0 1 ${cx + 30} ${cy - 46}" fill="none" stroke="#e0559a" stroke-width="4" marker-end="url(#ah)"/>` : ""}`;
  };
  const w = 40 + n * 74;
  let s = `<svg width="${Math.min(320, w + 30)}" viewBox="0 -70 ${w + 30} 160"><defs><marker id="ah" markerWidth="8" markerHeight="8" refX="4" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="#e0559a"/></marker></defs>`;
  ["A", "B", "C"].slice(0, n).forEach((l, i) => { s += gear(55 + i * 74, 20, l, i === 0); });
  return s + "</svg>";
}

// ---------- router ----------
window.addEventListener("hashchange", render);
async function render() {
  if (cleanup) { cleanup(); cleanup = null; }
  const b = await Portal.boot(MODULE);
  if (!b) return;
  ME = b.me;
  setLang(LANG);
  const [route, a] = location.hash.replace(/^#\/?/, "").split("/");
  const views = { "": viewHome, deel: viewSection, resultaat: viewResults, beroepe: viewGuide, scores: viewResults };
  window.scrollTo(0, 0);
  (views[route] || viewHome)(a ? decodeURIComponent(a) : a);
}

// ---------- home ----------
const SEC_NAMES = { interests: ["s_interests", "s_interests_d"], values: ["s_values", "s_values_d"], style: ["s_style", "s_style_d"] };
async function viewHome() {
  const h = await api("home");
  if (!h.run) {
    app.innerHTML = `<h1>${esc(U("hi")(h.name))}</h1><div class="card"><p style="font-size:17px">${esc(U("intro"))}</p><div class="note">💡 ${esc(U("honest"))}</div>
      <h2>${esc(U("age"))}</h2><div class="row"><button id="jr">🧒 ${esc(U("junior"))}</button><button id="sr">🧑 ${esc(U("senior"))}</button></div></div>
      <div class="grid" style="margin-top:12px"><a class="card tile" href="#/beroepe"><h3>${esc(U("guide"))}</h3><div class="muted small">${esc(U("guide_d"))}</div></a></div>`;
    const start = async g => { await api("start", { groep: g }); render(); };
    $("#jr").onclick = () => start("junior"); $("#sr").onclick = () => start("senior");
    return;
  }
  const secs = Object.fromEntries(h.sections.map(s => [s.key, s]));
  const areas = h.sections.filter(s => s.key.startsWith("area:"));
  const guide = GUIDE || (GUIDE = await api("beroepe"));
  const tile = (key, title, desc, s) => `<a class="card tile sec-tile ${s.done >= s.total ? "done" : ""}" href="#/deel/${key}"><h3>${title}</h3>
    <div class="muted small">${desc}</div><div class="pct">${s.done >= s.total ? U("done") : U("of")(s.done, s.total)}</div></a>`;
  const intDone = secs.interests.done >= secs.interests.total;
  app.innerHTML = `<h1>${esc(U("hi")(h.name))}</h1>
    <p class="muted small">${esc(U(h.run.groep === "junior" ? "junior_note" : "senior_note"))} · ${esc(U("started"))} ${new Date(h.run.started * 1000).toLocaleDateString()}</p>
    <div class="grid">
      ${tile("interests", esc(U("s_interests")), esc(U("s_interests_d")), secs.interests)}
    </div>
    <h2>${esc(U("s_area"))}</h2><p class="muted small">${esc(U("s_area_d"))}</p>
    <div class="grid">${areas.map(s => { const a = guide.areas[s.key.slice(5)]; return tile(s.key, `${a.emoji} ${esc(T(a.naam))}`, "", s); }).join("")}</div>
    <h2>&nbsp;</h2><div class="grid">
      ${tile("values", esc(U("s_values")), esc(U("s_values_d")), secs.values)}
      ${tile("style", esc(U("s_style")), esc(U("s_style_d")), secs.style)}
      <a class="card tile ${intDone ? "sel" : ""}" href="${intDone ? "#/resultaat" : "#/"}"><h3>${esc(U("s_res"))}</h3>
        <div class="muted small">${esc(intDone ? U("s_res_d") : U("s_res_lock"))}</div></a>
      <a class="card tile" href="#/beroepe"><h3>${esc(U("guide"))}</h3><div class="muted small">${esc(U("guide_d"))}</div></a>
    </div>
    <p style="margin-top:18px"><button class="secondary" id="again">${esc(U("again"))}</button></p>`;
  $("#again").onclick = async () => {
    if (!confirm(U("again_q"))) return;
    await api("start", { groep: h.run.groep });
    render();
  };
}

// ---------- sections ----------
async function viewSection(key) {
  const d = await api("items?section=" + encodeURIComponent(key));
  let showEn = false;
  if (d.kind === "likert" || d.kind === "style") return likert(key, d);
  return puzzles(key, d);

  function likert(key, d) {
    let i = d.items.findIndex(x => x.value == null);
    if (i < 0) i = 0;
    const draw = () => {
      const it = d.items[i];
      const done = d.items.filter(x => x.value != null).length;
      const head = `<div class="qhead"><a href="#/">${esc(U("stop"))}</a><span class="small muted">${i + 1} / ${d.items.length}</span>
        <button class="en-toggle" id="ent">${esc(showEn ? U("en_hide") : U("en"))}</button></div>
        <div class="prog"><i style="width:${100 * done / d.items.length}%"></i></div>`;
      let body;
      if (d.kind === "likert") {
        body = `<p class="muted center">${TT(d.intro, showEn)}</p><div class="stmt">${TT(it.text, showEn)}</div>
          <div class="scale">${d.scale.map((s, k) => `<button data-v="${k + 1}" class="${it.value === k + 1 ? "on" : ""}"><span class="e">${s.e}</span><span>${TT(s.t, showEn)}</span></button>`).join("")}</div>`;
      } else {
        body = `<p class="muted center">${TT(d.intro, showEn)}</p>
          <div class="style-row"><div class="l">${TT(it.left, showEn)}</div><div class="dots">${[1, 2, 3, 4, 5].map(v => `<button data-v="${v}" class="${it.value === v ? "on" : ""}" aria-label="${v}"></button>`).join("")}</div><div class="r">${TT(it.right, showEn)}</div></div>`;
      }
      app.innerHTML = `${head}<div class="card">${body}
        <div class="row" style="justify-content:space-between;margin-top:14px"><button class="secondary" id="pv" ${i === 0 ? "disabled" : ""}>${esc(U("prev"))}</button>
        <button class="secondary" id="nx" ${it.value == null ? "disabled" : ""}>${esc(U("next"))}</button></div></div>`;
      $("#ent").onclick = () => { showEn = !showEn; draw(); };
      $("#pv").onclick = () => { i--; draw(); };
      $("#nx").onclick = () => step();
      app.querySelectorAll("[data-v]").forEach(b => b.onclick = async () => {
        it.value = +b.dataset.v;
        app.querySelectorAll("[data-v]").forEach(x => x.classList.toggle("on", x === b));
        await api("answer", { qid: it.qid, value: it.value });
        setTimeout(step, 220);
      });
    };
    const step = () => {
      const nextOpen = d.items.findIndex((x, k) => k > i && x.value == null);
      if (i < d.items.length - 1) { i++; draw(); return; }
      if (d.items.some(x => x.value == null)) { i = d.items.findIndex(x => x.value == null); draw(); return; }
      finished();
    };
    draw();
  }

  function puzzles(key, d) {
    let i = d.items.findIndex(x => x.done == null);
    const draw = () => {
      if (d.self == null) {
        app.innerHTML = `<div class="qhead"><a href="#/">${esc(U("stop"))}</a><b>${d.emoji} ${esc(T(d.name))}</b>
          <button class="en-toggle" id="ent">${esc(showEn ? U("en_hide") : U("en"))}</button></div>
          <div class="card"><p class="muted center">${TT(d.about, showEn)}</p><p class="center">${esc(U("self_intro"))}</p>
          <div class="stmt">${TT(d.self_q, showEn)}</div>
          <div class="scale">${d.self_scale.map((s, k) => `<button data-v="${k + 1}"><span class="e">${s.e}</span><span>${TT(s.t, showEn)}</span></button>`).join("")}</div></div>`;
        $("#ent").onclick = () => { showEn = !showEn; draw(); };
        app.querySelectorAll("[data-v]").forEach(b => b.onclick = async () => {
          d.self = +b.dataset.v; await api("answer", { qid: "self:" + d.area, value: d.self }); draw();
        });
        return;
      }
      if (i < 0 || i >= d.items.length) return finished(true);
      const it = d.items[i];
      const t0 = Date.now();
      const isShape = it.kind === "rot" || it.kind === "net";
      let visual = "";
      if (it.kind === "rot") visual = `<div class="qsvg">${polySVG(it.shape, "target")}</div>`;
      if (it.svg === "gears2") visual = `<div class="qsvg">${gearsSVG(2)}</div>`;
      if (it.svg === "gears3") visual = `<div class="qsvg">${gearsSVG(3)}</div>`;
      const opts = isShape
        ? `<div class="shape-opts">${it.opts.map((o, k) => `<button class="opt" data-k="${k}">${polySVG(o.cells)}</button>`).join("")}</div>`
        : `<div class="options">${it.opts.map((o, k) => `<button class="opt" data-k="${k}"><span class="n">${k + 1}</span><span>${TT(o, showEn)}</span></button>`).join("")}</div>`;
      app.innerHTML = `<div class="qhead"><a href="#/">${esc(U("stop"))}</a><b>${d.emoji} ${esc(T(d.name))} · ${i + 1}/${d.items.length}</b>
        <button class="en-toggle" id="ent">${esc(showEn ? U("en_hide") : U("en"))}</button></div>
        <div class="prog"><i style="width:${100 * i / d.items.length}%"></i></div>
        <div class="card"><div class="stmt" style="font-size:19px">${TT(it.q, showEn)}</div>${visual}${opts}<div id="fb"></div></div>`;
      $("#ent").onclick = () => { showEn = !showEn; draw(); };
      let answered = false;
      app.querySelectorAll(".opt").forEach(b => b.onclick = async () => {
        if (answered) return; answered = true;
        const k = +b.dataset.k;
        const r = await api("answer", { qid: it.qid, choice: k, ms: Date.now() - t0 });
        it.done = r.correct ? 1 : 0;
        app.querySelectorAll(".opt").forEach((x, j) => { x.disabled = true; if (j === r.right) x.classList.add("right"); else if (j === k) x.classList.add("wrong"); });
        $("#fb").innerHTML = `<div class="feedback ${r.correct ? "correct" : "wrong"} pop"><div class="title">${esc(r.correct ? U("correct") : U("wrong"))}</div>
          ${r.why ? `<div class="why">💡 ${TT(r.why, showEn)}</div>` : ""}</div><button class="next" id="nxq">${esc(U("next"))}</button>`;
        $("#nxq").onclick = () => { i = d.items.findIndex(x => x.done == null); draw(); };
        $("#nxq").focus();
      });
    };
    draw();
  }

  function finished(area) {
    app.innerHTML = `<div class="card center" style="margin-top:20px"><div style="font-size:56px">🎉</div><h2>${esc(U(area ? "area_done" : "section_done"))}</h2>
      <a class="btn" href="#/">${esc(U("home"))}</a></div>`;
  }
}

// ---------- results ----------
async function viewResults(uid) {
  const [r, g] = await Promise.all([api("results" + (uid ? `?user=${encodeURIComponent(uid)}` : "")), GUIDE || api("beroepe")]);
  GUIDE = g;
  const self = !uid || +uid === ME.id;
  if (r.none || !r.ready) {
    app.innerHTML = `<h1>${esc(U("res"))}${self ? "" : " · " + esc(r.user.name)}</h1><p class="muted">${esc(r.none ? U("none") : U("s_res_lock"))}</p>`;
    return;
  }
  const typeName = k => `${g.tipes[k].emoji} ${esc(T(g.tipes[k].naam))}`;
  const bar = (name, pct, extra = "") => `<div class="typebar"><span class="nm">${name}</span><div class="bar ${pct >= 70 ? "good" : pct < 40 ? "bad" : ""}"><i style="width:${pct}%"></i></div><span class="pc">${pct}%</span>${extra}</div>`;
  const byId = Object.fromEntries(g.beroepe.map(b => [b.id, b]));
  const valsSorted = Object.entries(r.values).filter(([, v]) => v).sort((a, b) => b[1] - a[1]);
  const abilHTML = Object.entries(r.abilities).map(([a, v]) => {
    const A = g.areas[a];
    if (!v) return `<div class="typebar"><span class="nm">${A.emoji} ${esc(T(A.naam))}</span><span class="muted small">${esc(U("not_yet"))}</span></div>`;
    let cmp = "";
    if (v.self) {
      const exp = (v.self - 1) * 25;
      cmp = `<div class="compare" style="margin:-2px 0 6px 158px">${esc(U("self_was")(v.self))} ${esc(v.pct - exp >= 25 ? U("self_more") : exp - v.pct >= 25 ? U("self_less") : U("self_ok"))}</div>`;
    }
    return bar(`${A.emoji} ${esc(T(A.naam))}`, v.pct, `<span class="small muted" style="width:46px;text-align:right">${v.right}/${v.n}</span>`) + cmp;
  }).join("");
  app.innerHTML = `<h1>${esc(U("res"))}${self ? "" : " · " + esc(r.user.name)}</h1>
    <div class="note">💬 ${esc(U("talk"))}</div>
    <h2>${esc(U("top3"))}</h2>
    <div class="top3">${r.top.map(k => `<div class="card"><div class="big">${g.tipes[k].emoji}</div><h3>${esc(T(g.tipes[k].naam))}</h3><p class="small">${esc(T(g.tipes[k].oor))}</p></div>`).join("")}</div>
    <h2>${esc(U("all6"))}</h2><div class="card">${Object.keys(g.tipes).map(k => bar(typeName(k), r.interests[k] ?? 0,
      r.previous && r.previous[k] != null ? `<span class="compare" style="width:70px;text-align:right">${esc(U("prev_cmp"))}: ${r.previous[k]}%</span>` : "")).join("")}</div>
    <h2>${esc(U("abil"))}</h2><div class="card">${abilHTML}<p class="small muted">${esc(U("abil_note"))}</p></div>
    <h2>${esc(U("values"))}</h2><div class="card">${valsSorted.length ? valsSorted.map(([k, v]) => `<span class="tag">${"⭐".repeat(v)} ${esc(T(g.waardes[k]))}</span>`).join(" ") : esc(U("not_yet"))}</div>
    <h2>${esc(U("style"))}</h2><div class="card">${g.styl.map(([k, l, rr]) => r.style[k] ? `<div class="style-row" style="margin:8px 0"><div class="l small">${esc(T(l))}</div>
      <div class="dots">${[1, 2, 3, 4, 5].map(v => `<button disabled class="${r.style[k] === v ? "on" : ""}" style="width:22px;height:22px"></button>`).join("")}</div><div class="r small">${esc(T(rr))}</div></div>` : "").join("") || esc(U("not_yet"))}</div>
    <h2>${esc(U("matches"))}</h2><p class="muted small">${esc(U("matches_d"))}</p>
    <div class="note">🛤️ ${esc(U("route_note"))}</div>
    ${r.matches.map(m => careerHTML(byId[m.id], m)).join("")}`;
}

function careerHTML(c, m) {
  const g = GUIDE;
  const why = m ? [...m.why.tipes.map(l => `${g.tipes[l].emoji} ${esc(T(g.tipes[l].naam))}`), ...m.why.abil.map(a => `${g.areas[a].emoji} ${esc(T(g.areas[a].naam))}`),
                   ...m.why.vals.map(v => `⭐ ${esc(T(g.waardes[v]))}`)] : [];
  return `<details class="career"><summary><span class="em">${c.emoji}</span><span class="nm"><b>${esc(T(c.naam))}</b><br><span class="nl">🇳🇱 ${esc(c.nl)}</span></span>
      ${m ? `<span class="sc">${m.score}%</span>` : `<span class="small muted">${c.code.split("").map(l => g.tipes[l].emoji).join("")}</span>`}</summary>
    <dl>${why.length ? `<dt>${esc(U("why_match"))}</dt><dd>${why.map(w => `<span class="tag">${w}</span>`).join("")}</dd>` : ""}
      <dt>${esc(U("wat"))}</dt><dd>${esc(T(c.wat))}</dd>
      <dt>${esc(U("nadeel"))}</dt><dd>${esc(T(c.nadeel))}</dd>
      <dt>${esc(U("vakke"))}</dt><dd>${c.vakke.map(v => `<span class="tag">${esc(T(g.vakke[v]))}</span>`).join("")}</dd>
      <dt>${esc(U("roete"))}</dt><dd>${c.routes.map(rt => `<div>• ${esc(T(g.routes[rt]))}</div>`).join("")}</dd>
      <dt>${esc(U("probeer"))}</dt><dd>🧪 ${esc(T(c.probeer))}</dd></dl></details>`;
}

// ---------- careers guide ----------
async function viewGuide(filter) {
  const g = GUIDE || (GUIDE = await api("beroepe"));
  const f = filter && g.tipes[filter] ? filter : null;
  const list = g.beroepe.filter(c => !f || c.code.includes(f)).sort((a, b) => T(a.naam).localeCompare(T(b.naam)));
  app.innerHTML = `<h1>${esc(U("guide"))}</h1><p class="muted">${esc(U("guide_d"))}</p>
    <div class="note">🛤️ ${esc(U("route_note"))}</div>
    <div class="small muted">${esc(U("filter"))}</div>
    <div class="chipbtns"><button class="${f ? "secondary" : ""}" data-f="">${esc(U("all"))}</button>${Object.entries(g.tipes).map(([k, tp]) =>
      `<button class="${f === k ? "" : "secondary"}" data-f="${k}">${tp.emoji} ${esc(T(tp.naam))}</button>`).join("")}</div>
    ${f ? `<p class="small">${esc(T(g.tipes[f].oor))}</p>` : ""}
    ${list.map(c => careerHTML(c, null)).join("")}`;
  app.querySelectorAll("[data-f]").forEach(b => b.onclick = () => { location.hash = "#/beroepe/" + b.dataset.f; });
}

render();
