"use strict";
const $ = (s, el = document) => el.querySelector(s);
const app = $("#app");
const esc = Portal.esc;
const MODULE = "huis";
let ME = null;

async function api(path, body) {
  const opt = body === undefined ? {} : { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) };
  const r = await fetch(`/api/m/${MODULE}/` + path, opt);
  const data = await r.json().catch(() => ({}));
  if (r.status === 401 || (r.status === 403 && data.error === "must_change")) { location.href = "/"; throw new Error(data.error); }
  if (!r.ok) throw new Error(data.error || "Something went wrong");
  return data;
}
function toast(msg, ms = 3000) { const t = $("#toast"); t.textContent = msg; t.hidden = false; clearTimeout(toast._t); toast._t = setTimeout(() => (t.hidden = true), ms); }
const R = x => (x < -0.004 ? "-R " : "R ") + Math.abs(x).toFixed(2).replace(/\B(?=(\d{3})+(?!\d))/g, " ");
const dmy = iso => (iso ? iso.split("-").reverse().join(".") : "");
const todayIso = () => new Date().toISOString().slice(0, 10);
const fileB64 = f => new Promise((ok, fail) => { const r = new FileReader(); r.onload = () => ok(r.result); r.onerror = fail; r.readAsDataURL(f); });
function split(inv) {
  const pf = +inv.people_flat, ph = +inv.people_house, n = Math.max(1, pf + ph);
  const wh = (+inv.waste || 0) / 2, wpp = (+inv.water || 0) / n, spp = (+inv.sanitation || 0) / n;
  return { waste_half: wh, water_pp: wpp, san_pp: spp, flat: wh + wpp * pf + spp * pf, house: wh + wpp * ph + spp * ph };
}

window.addEventListener("hashchange", render);
async function render() {
  const b = await Portal.boot(MODULE);
  if (!b) return;
  ME = b.me;
  const [route, a] = location.hash.replace(/^#\/?/, "").split("/");
  const views = { "": viewHome, new: viewNew, bank: viewBank, settings: viewSettings, email: viewEmail, ledger: viewLedger, rent: viewRent };
  window.scrollTo(0, 0);
  try { await (views[route] || viewHome)(a); } catch (e) { app.innerHTML = `<p class="muted">${esc(e.message)}</p>`; }
}

// ---------- home ----------
async function viewHome() {
  const d = await api("data");
  if (!d.template || !d.settings.agent_email) {
    app.innerHTML = `<h1>🏠 House SA admin</h1><div class="card"><h3>First time: two short steps</h3>
      <ol><li>${d.settings.agent_email ? "✅" : ""} Fill in the <a href="#/settings">settings</a> (agent, e-mail, your name).</li>
      <li>${d.template ? "✅" : ""} Import the current spreadsheet (Google Sheets → File → Download → Microsoft Excel), also under <a href="#/settings">Settings</a>.</li></ol>
      <a class="btn" href="#/settings">Go to settings →</a></div>`;
    return;
  }
  const last = d.invoices[0];
  const out = p => d.ledger[p].total;
  app.innerHTML = `<h1>🏠 House SA admin</h1>
    ${d.pending ? `<div class="card warn" style="margin-bottom:12px"><h3>📬 Tshwane invoice of ${dmy(d.pending.date)} arrived by e-mail</h3>
      <p class="small">It was not saved automatically because something needs a check:</p><ul class="small">${(d.pending.reasons || []).map(r => `<li>${esc(r)}</li>`).join("")}</ul>
      <a class="btn" href="#/new/pending">Check and save →</a></div>` : ""}
    <div class="sum-grid">
      <div class="card"><div class="muted small">Outstanding · Flat</div><div class="big ${out("flat") > 0.5 ? "due" : "ok"}">${R(out("flat"))}</div><a href="#/ledger/flat" class="small">details →</a></div>
      <div class="card"><div class="muted small">Outstanding · House</div><div class="big ${out("house") > 0.5 ? "due" : "ok"}">${R(out("house"))}</div><a href="#/ledger/house" class="small">details →</a></div>
      ${last ? `<div class="card"><div class="muted small">Latest Tshwane invoice</div><div class="big">${dmy(last.date)}</div>
        <div class="small">Flat <b>${R(last.flat)}</b> · House <b>${R(last.house)}</b></div></div>` : ""}
    </div>
    <h2>What do you want to do?</h2>
    <div class="grid">
      <a class="card tile sel" href="#/new"><h3>📄 New Tshwane invoice</h3><div class="muted small">Upload the PDF: the split is calculated for you.</div></a>
      <a class="card tile" href="#/bank"><h3>🏦 Upload bank statement</h3><div class="muted small">The app finds the agent's payments (W&L and rent).</div></a>
      <a class="card tile" href="#/ledger/flat"><h3>💰 Record a payment</h3><div class="muted small">By hand: what the agent paid for the Flat or House.</div></a>
      <a class="card tile" href="/api/m/huis/xlsx"><h3>⬇️ Download spreadsheet</h3><div class="muted small">Same layout as Renting_House_2026, for Google Sheets.</div></a>
      <a class="card tile" href="#/email"><h3>📧 E-mail to the agent</h3><div class="muted small">Ready-made e-mail with the amounts.</div></a>
      <a class="card tile" href="#/rent"><h3>🏡 Rent received</h3><div class="muted small">Monthly rent for Flat and House.</div></a>
    </div>
    <h2>Invoices</h2>
    <div class="card tablewrap"><table class="t"><tr><th>Date</th><th>Waste</th><th>Water</th><th>kL</th><th>Sanitation</th><th>Rates</th><th>Flat</th><th>House</th><th></th></tr>
      ${d.invoices.map(i => i.opening ? `<tr><td>${dmy(i.date)}</td><td colspan="6" class="l muted">Start: meter ${i.meter_curr ?? ""}${i.flat ? ` · opening Flat ${R(i.flat)}` : ""}</td><td></td><td></td></tr>`
        : `<tr><td>${dmy(i.date)}</td><td>${R(i.waste)}</td><td>${R(i.water)}</td><td>${i.meter_curr - i.meter_prev}</td><td>${R(i.sanitation)}</td><td>${R(i.rates)}</td>
        <td><b>${R(i.flat)}</b></td><td><b>${R(i.house)}</b></td>
        <td>${i.has_pdf ? `<a href="/api/m/huis/pdf?id=${i.id}" target="_blank">PDF</a>` : ""} <a href="#/email/${i.id}">e-mail</a></td></tr>`).join("")}</table></div>`;
}

// ---------- new invoice ----------
async function viewNew(a) {
  app.innerHTML = `<a href="#/">← Back</a><h1>📄 New Tshwane invoice</h1>
    <div class="card"><p>Choose the PDF of the City of Tshwane invoice.</p><input type="file" accept="application/pdf" id="pdf"><p id="st" class="muted"></p></div><div id="check"></div>`;
  $("#pdf").onchange = async e => {
    const f = e.target.files[0]; if (!f) return;
    $("#st").textContent = "Reading the invoice…";
    try {
      const r = await api("invoice/read", { file: await fileB64(f) });
      $("#st").textContent = r.missing.length ? `⚠️ Could not read: ${r.missing.join(", ")}. Please fill these in.` : "✅ Read. Please check the values below.";
      showCheck(r);
    } catch (err) { $("#st").textContent = "❌ " + err.message; }
  };
  if (a === "pending") {
    $("#st").textContent = "Loading the invoice that arrived by e-mail…";
    try {
      const r = await api("invoice/pending");
      $("#st").textContent = "📬 This invoice arrived by e-mail. Please check the values below.";
      showCheck(r);
    } catch (err) { $("#st").textContent = "❌ " + err.message; }
  }
}
function showCheck(r) {
  const inv = r.invoice;
  const fields = [["date", "Invoice date", "date"], ["due", "Due date", "date"], ["invoice_no", "Invoice number", "text"],
    ["waste", "Waste management (R)", "num"], ["water", "Water (R)", "num"], ["sanitation", "Sanitation (R)", "num"], ["rates", "Property rates (R)", "num"],
    ["total", "Invoice total (R)", "num"], ["meter_prev", "Meter: previous", "num"], ["meter_curr", "Meter: current", "num"],
    ["people_flat", "People in the Flat", "int"], ["people_house", "People in the House", "int"]];
  $("#check").innerHTML = `${r.warnings.map(w => `<div class="warn">⚠️ ${esc(w)}</div>`).join("")}
    <form class="card" id="cf"><div class="check-grid">${fields.map(([k, l, t]) => `<div><label>${l}</label>
      <input name="${k}" type="${t === "date" ? "date" : t === "text" ? "text" : "number"}" ${t === "num" ? 'step="0.01"' : t === "int" ? 'step="1" min="0"' : ""} value="${esc(inv[k] ?? "")}"></div>`).join("")}</div>
      <h3 style="margin-top:16px">Split</h3><div id="pv"></div>
      <p><button>💾 Save</button></p></form>`;
  const form = $("#cf");
  const preview = () => {
    const v = Object.fromEntries(new FormData(form));
    const s = split(v);
    $("#pv").innerHTML = `<div class="tablewrap"><table class="t"><tr><th></th><th>Flat (${v.people_flat})</th><th>House (${v.people_house})</th></tr>
      <tr><td>Waste (50/50)</td><td>${R(s.waste_half)}</td><td>${R(s.waste_half)}</td></tr>
      <tr><td>Water (${R(s.water_pp)} p.p.)</td><td>${R(s.water_pp * v.people_flat)}</td><td>${R(s.water_pp * v.people_house)}</td></tr>
      <tr><td>Sanitation (${R(s.san_pp)} p.p.)</td><td>${R(s.san_pp * v.people_flat)}</td><td>${R(s.san_pp * v.people_house)}</td></tr>
      <tr class="total"><td>Total</td><td>${R(s.flat)}</td><td>${R(s.house)}</td></tr></table></div>
      <p class="small muted">Property rates (${R(+v.rates || 0)}) are for our account. Water used: ${(+v.meter_curr - +v.meter_prev) || 0} kL.</p>`;
  };
  form.oninput = preview; preview();
  form.onsubmit = async e => {
    e.preventDefault();
    try {
      const res = await api("invoice/save", { ...Object.fromEntries(new FormData(form)), upload: inv.upload });
      toast("Saved ✅");
      location.hash = "#/email/" + res.id;
    } catch (err) { toast(err.message); }
  };
}

// ---------- ledger (payments) ----------
async function viewLedger(part) {
  part = part === "house" ? "house" : "flat";
  const d = await api("data");
  const L = d.ledger[part];
  const name = part === "flat" ? "Flat" : "House";
  const open = L.rows.filter(r => r.outstanding > 0.005);
  app.innerHTML = `<a href="#/">← Back</a><h1>💰 ${name}: invoiced and received</h1>
    <div class="row"><a class="btn ${part === "flat" ? "" : "secondary"}" href="#/ledger/flat">Flat</a><a class="btn ${part === "house" ? "" : "secondary"}" href="#/ledger/house">House</a></div>
    <form class="card" id="pf" style="margin-top:12px"><h3>Record a payment from the agent</h3>
      <div class="check-grid"><div><label>Date received</label><input type="date" name="date" value="${todayIso()}"></div>
      <div><label>Amount (R)</label><input type="number" step="0.01" name="amount" required></div>
      <div><label>For invoice</label><select name="invoice_id"><option value="auto" selected>Spread over open invoices (oldest first)</option>${L.rows.map(r => `<option value="${r.invoice_id}" >${dmy(r.date)} (${R(r.outstanding)} open)</option>`).join("")}</select></div></div>
      <p><button>Add payment</button></p></form>
    <div class="card tablewrap" style="margin-top:12px"><table class="t"><tr><th>Date Tshwane</th><th>Invoiced</th><th>Date received</th><th>Received</th><th>Outstanding</th></tr>
      ${L.rows.map(r => `<tr><td>${dmy(r.date)}</td><td>${R(r.invoiced)}</td>
        <td>${r.payments.map(p => `${dmy(p.date)} <button class="linkbtn" data-del="${p.id}" title="delete">✕</button>`).join("<br>")}</td>
        <td>${r.payments.map(p => R(p.amount)).join("<br>")}</td><td class="${r.outstanding > 0.005 ? "pos" : r.outstanding < -0.005 ? "neg" : ""}">${R(r.outstanding)}</td></tr>`).join("")}
      <tr class="total"><td>Total outstanding</td><td></td><td></td><td></td><td>${R(L.total)}</td></tr></table></div>
    <p class="small muted">Tip: use <a href="#/bank">🏦 Upload bank statement</a> to add the agent's payments automatically.</p>`;
  $("#pf").onsubmit = async e => {
    e.preventDefault();
    try { await api("payment/add", { part, ...Object.fromEntries(new FormData(e.target)) }); toast("Saved ✅"); render(); } catch (err) { toast(err.message); }
  };
  app.querySelectorAll("[data-del]").forEach(b => b.onclick = async () => {
    if (!confirm("Delete this payment?")) return;
    await api("payment/delete", { id: +b.dataset.del }); render();
  });
}

// ---------- bank statement ----------
async function viewBank() {
  app.innerHTML = `<a href="#/">← Back</a><h1>🏦 Bank statement</h1>
    <div class="card"><p>Choose the bank statement (PDF). The app only looks at <b>incoming payments</b> and suggests which ones are from the agent.
      <br><span class="small muted">🔒 The statement itself is not saved: only the lines you tick below.</span></p>
      <input type="file" accept="application/pdf" id="bf"><p id="bs" class="muted"></p></div><div id="rows"></div>`;
  $("#bf").onchange = async e => {
    const f = e.target.files[0]; if (!f) return;
    $("#bs").textContent = "Reading…";
    try {
      const r = await api("bank/read", { file: await fileB64(f) });
      $("#bs").textContent = r.rows.length ? `Found ${r.rows.length} incoming payments. Tick the ones from the agent and check the type.` : "No incoming payments found in this statement.";
      showRows(r.rows);
    } catch (err) { $("#bs").textContent = "❌ " + err.message; }
  };
  function showRows(rows) {
    if (!rows.length) { $("#rows").innerHTML = ""; return; }
    $("#rows").innerHTML = `<div class="card tablewrap"><table class="t"><tr><th>Use</th><th>Date</th><th class="l">Description</th><th>Amount</th><th class="l">Type</th><th class="l">For</th></tr>
      ${rows.map((r, i) => `<tr><td><input type="checkbox" data-i="${i}" data-f="use" ${r.use ? "checked" : ""} style="width:auto"></td><td>${dmy(r.date)}</td>
        <td class="l" style="white-space:normal;min-width:180px">${esc(r.desc)}${r.duplicate ? `<br><span class="status" style="background:#eee;color:#555;border-radius:6px;padding:1px 6px;font-size:12px">already recorded</span>` : ""}</td>
        <td>${R(r.amount)}</td>
        <td class="l"><select data-i="${i}" data-f="kind"><option value="">–</option><option value="wl" ${r.kind === "wl" ? "selected" : ""}>W&L (municipal)</option><option value="rent" ${r.kind === "rent" ? "selected" : ""}>Rent</option></select></td>
        <td class="l"><select data-i="${i}" data-f="part"><option value="">–</option><option value="flat" ${r.part === "flat" ? "selected" : ""}>Flat</option><option value="house" ${r.part === "house" ? "selected" : ""}>House</option></select></td></tr>`).join("")}</table>
      <p class="small muted">W&L payments are spread over the open invoices, oldest first. Rent goes to "Rent received".</p>
      <p><button id="save">💾 Save the ticked lines</button></p></div>`;
    $("#rows").querySelectorAll("[data-i]").forEach(el => el.onchange = () => {
      const r = rows[+el.dataset.i];
      r[el.dataset.f] = el.type === "checkbox" ? el.checked : el.value;
    });
    $("#save").onclick = async () => {
      const bad = rows.find(r => r.use && (!r.kind || !r.part));
      if (bad) return toast("Choose the type and Flat/House for every ticked line.");
      const res = await api("bank/save", { rows });
      toast(`Saved: ${res.payments} W&L payment(s), ${res.rent} rent payment(s) ✅`);
      location.hash = "#/";
    };
  }
}

// ---------- rent ----------
async function viewRent() {
  const d = await api("data");
  app.innerHTML = `<a href="#/">← Back</a><h1>🏡 Rent received</h1>
    <form class="card" id="rf"><div class="check-grid"><div><label>Date</label><input type="date" name="date" value="${todayIso()}"></div>
      <div><label>Amount (R)</label><input type="number" step="0.01" name="amount" required></div>
      <div><label>For</label><select name="part"><option value="flat">Flat</option><option value="house">House</option></select></div></div>
      <p><button>Add</button></p></form>
    <div class="card tablewrap" style="margin-top:12px"><table class="t"><tr><th>Date</th><th>Amount</th><th class="l">For</th><th>Month #</th><th></th></tr>
      ${d.rent.map(x => `<tr><td><input type="date" value="${x.date}" data-date="${x.id}" style="width:auto"></td><td>${R(x.amount)}</td><td class="l">${x.part === "flat" ? "Flat" : "House"}</td><td>${x.month}</td>
        <td><button class="linkbtn" data-del="${x.id}">✕</button></td></tr>`).join("")}</table></div>`;
  $("#rf").onsubmit = async e => { e.preventDefault(); try { await api("rent/add", Object.fromEntries(new FormData(e.target))); render(); } catch (err) { toast(err.message); } };
  app.querySelectorAll("[data-del]").forEach(b => b.onclick = async () => { if (confirm("Delete?")) { await api("rent/delete", { id: +b.dataset.del }); render(); } });
  app.querySelectorAll("[data-date]").forEach(i => i.onchange = async () => { await api("rent/date", { id: +i.dataset.date, date: i.value }); toast("Date changed ✅"); });
}

// ---------- e-mail ----------
async function viewEmail(id) {
  const m = await api("email" + (id ? `?id=${id}` : ""));
  const d = await api("data");
  const inv = id ? d.invoices.find(i => String(i.id) === String(id)) : d.invoices[0];
  const gmail = `https://mail.google.com/mail/?view=cm&fs=1&to=${encodeURIComponent(m.to)}&cc=${encodeURIComponent(m.cc)}&su=${encodeURIComponent(m.subject)}&body=${encodeURIComponent(m.body)}`;
  app.innerHTML = `<a href="#/">← Back</a><h1>📧 E-mail to the agent</h1>
    <div class="mailbox"><div class="hdr"><b>To:</b> ${esc(m.to)}</div><div class="hdr"><b>Cc:</b> ${esc(m.cc)}</div>
      <div class="hdr"><b>Subject:</b> ${esc(m.subject)}</div><iframe id="mailview" style="width:100%;border:0;min-height:600px;background:#fff"></iframe></div>
    <h3>Attachments</h3>
    <p>${inv && inv.has_pdf ? `📎 <a href="/api/m/huis/pdf?id=${inv.id}" target="_blank">Tshwane invoice ${dmy(inv.date)} (PDF)</a><br>` : ""}📎 <a href="/api/m/huis/xlsx">Spreadsheet (.xlsx)</a></p>
    <div class="row">${d.mail && d.mail.draft && inv ? `<button id="dr">📥 Put ready draft in Gmail (with attachments)</button>` : ""}<a class="btn ${d.mail && d.mail.draft ? "secondary" : ""}" href="${gmail}" target="_blank">✉️ Open in Gmail</a><button class="secondary" id="cp">📋 Copy e-mail (with tables)</button></div>
    <p class="small muted">"Open in Gmail" fills in the address, subject and a plain-text version (without the tables): for the full statement use the draft button or "Copy e-mail" and paste. Download the two attachments above and add them with the 📎 in Gmail.
      ${d.mail && d.mail.draft ? `<br>"Put ready draft in Gmail" places this e-mail with both attachments in your Gmail <b>Drafts</b>: open it there, check it and press Send.` : ""}</p>`;
  if ($("#dr")) $("#dr").onclick = async () => {
    $("#dr").disabled = true;
    try { await api("email/draft", { id: inv.id }); toast("Draft is in Gmail → Drafts ✅"); }
    catch (err) { toast("❌ " + err.message); }
    $("#dr").disabled = false;
  };
  const fr = $("#mailview");
  fr.srcdoc = `<html><body style="margin:8px">${m.html}</body></html>`;
  fr.onload = () => { fr.style.height = (fr.contentDocument.body.scrollHeight + 30) + "px"; };
  $("#cp").onclick = async () => {
    try {
      await navigator.clipboard.write([new ClipboardItem({ "text/html": new Blob([m.html], { type: "text/html" }), "text/plain": new Blob([m.body], { type: "text/plain" }) })]);
      toast("Copied ✅ Paste it into a new Gmail message (Ctrl+V): the tables and colours come along.");
    } catch (e) { await navigator.clipboard.writeText(m.body); toast("Copied (text only) ✅"); }
  };
}

// ---------- settings ----------
async function viewSettings() {
  const s = await api("settings");
  const d = await api("data");
  const f = [["agent_name", "Agent's name"], ["agent_email", "Agent's e-mail"], ["cc", "Cc (e-mail addresses, comma separated)"],
    ["signature", "Your name (signature)"], ["property", "Property name in the subject (e.g. the street address)"],
    ["people_flat", "Default number of people in the Flat"], ["people_house", "Default number of people in the House"]];
  app.innerHTML = `<a href="#/">← Back</a><h1>⚙️ Settings</h1>
    <form class="card" id="sf"><div class="check-grid">${f.map(([k, l]) => `<div><label>${l}</label><input name="${k}" value="${esc(s[k] || "")}"></div>`).join("")}</div>
      <p><button>Save</button></p></form>
    <div class="card" style="margin-top:12px"><h3>Import the spreadsheet ${d.template ? "✅" : ""}</h3>
      <p class="small">In Google Sheets: <b>File → Download → Microsoft Excel (.xlsx)</b>. Then choose that file here.
      ${d.template ? "<br><b>Careful:</b> importing again replaces all invoices, payments and rent in the app with what is in the file." : ""}</p>
      <input type="file" accept=".xlsx" id="xf"><p id="xs" class="muted"></p></div>
    <div class="card" style="margin-top:12px"><h3>📬 Automatic (Tshwane e-mail)</h3><div id="ms" class="small muted">…</div></div>`;
  api("mail/status").then(m => {
    const yes = b => b ? "✅" : "—";
    $("#ms").innerHTML = `Watch the mailbox for Tshwane invoices: ${yes(m.watch)} · Gmail draft: ${yes(m.draft)} · Telegram message: ${yes(m.notify)}
      ${m.last_check ? `<br>Last check: ${esc(m.last_check)} (${esc(m.last_result || "")})` : ""}
      ${m.watch ? `<p><button class="secondary" id="mc">🔄 Check the mailbox now</button></p>` : `<br>Not set up yet (server settings).`}`;
    if ($("#mc")) $("#mc").onclick = async () => {
      $("#mc").disabled = true; $("#mc").textContent = "Checking…";
      try { const r = await api("mail/check", {}); toast(r.message); viewSettings(); } catch (err) { toast("❌ " + err.message); $("#mc").disabled = false; }
    };
  });
  $("#sf").onsubmit = async e => { e.preventDefault(); await api("settings/save", Object.fromEntries(new FormData(e.target))); toast("Saved ✅"); };
  $("#xf").onchange = async e => {
    const file = e.target.files[0]; if (!file) return;
    if (d.template && !confirm("Replace everything in the app with this spreadsheet?")) return;
    $("#xs").textContent = "Importing…";
    try { const r = await api("import", { file: await fileB64(file) }); $("#xs").textContent = `✅ Imported ${r.invoices} invoices, ${r.payments} payments and ${r.rent} rent payments.`; }
    catch (err) { $("#xs").textContent = "❌ " + err.message; }
  };
}

render();
