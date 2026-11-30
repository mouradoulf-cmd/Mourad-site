/* Admin LINE Agent — JavaScript simple, sans dépendance. Toutes les données affichées passent par esc(). */
(() => {
"use strict";
const $ = (s, r = document) => r.querySelector(s);
const esc = (v) => String(v ?? "").replace(/[&<>"']/g, (c) => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const LS = { get(k){ try { return localStorage.getItem(k) || ""; } catch { return ""; } },
             set(k,v){ try { localStorage.setItem(k,v); } catch {} }, del(k){ try { localStorage.removeItem(k); } catch {} } };

const TXT = {
  en: { dash:"Today", shop:"My shop", menu:"Menu", faq:"Answers", book:"Bookings", cust:"Customers", test:"Try the bot", line:"Connect LINE",
    save:"Save", saved:"Saved ✓", err:"Something went wrong", add:"Add", del:"Delete", edit:"Edit", msgs:"Messages today", newc:"New customers",
    resv:"Reservations", optin:"Promo opt-ins", top:"Most asked today", unans:"Unanswered — add these to Answers", week:"Last 7 days",
    report:"Daily report (as sent on LINE)", name:"Shop name", addr:"Address", phone:"Phone", maps:"Google Maps link", about:"About (used by the AI)",
    gth:"Greeting (Thai)", gen:"Greeting (English)", lang:"Main language", part:"Politeness (Thai)", fem:"ค่ะ (female)", mal:"ครับ (male)",
    hours:"Opening hours", closed:"Closed", opens:"Opens", closes:"Closes", rsv:"Take bookings", llm:"Use free AI for unusual questions",
    notify:"Notify owner on LINE (bookings, human requests)", cat:"Category", nth:"Name (Thai)", nen:"Name (English)", price:"Price ฿",
    dth:"Description (Thai)", den:"Description (English)", avail:"Available", q:"Question", a:"Answer", kw:"Keywords (comma separated)",
    days:["Mon","Tue","Wed","Thu","Fri","Sat","Sun"], status:"Status", who:"Name", when:"When", pax:"People", csv:"Download CSV",
    firstseen:"First seen", lastseen:"Last seen", promo:"Promo", send:"Send", typehere:"Type a customer message…", reset:"Restart chat",
    secret:"Channel secret", token:"Channel access token", webhook:"Webhook URL (paste in LINE Developers)", owner:"Owner link",
    ownerhelp:"To get reports and alerts: add your LINE Official Account as a friend, then send it the message", linked:"Owner linked ✓", notlinked:"Owner not linked yet",
    leave:"leave empty to keep the current value", soldout:"Sold out", pending:"pending", confirmed:"confirmed", cancelled:"cancelled" },
  th: { dash:"วันนี้", shop:"ร้านของฉัน", menu:"เมนู", faq:"คำตอบ", book:"การจอง", cust:"ลูกค้า", test:"ลองคุยกับบอท", line:"เชื่อมต่อ LINE",
    save:"บันทึก", saved:"บันทึกแล้ว ✓", err:"เกิดข้อผิดพลาด", add:"เพิ่ม", del:"ลบ", edit:"แก้ไข", msgs:"ข้อความวันนี้", newc:"ลูกค้าใหม่",
    resv:"การจอง", optin:"รับโปรโมชั่น", top:"คำถามที่พบบ่อยวันนี้", unans:"ที่บอทตอบไม่ได้ — เพิ่มในหน้าคำตอบ", week:"7 วันล่าสุด",
    report:"รายงานประจำวัน (ที่ส่งทาง LINE)", name:"ชื่อร้าน", addr:"ที่อยู่", phone:"เบอร์โทร", maps:"ลิงก์ Google Maps", about:"เกี่ยวกับร้าน (ให้ AI ใช้)",
    gth:"ข้อความต้อนรับ (ไทย)", gen:"ข้อความต้อนรับ (อังกฤษ)", lang:"ภาษาหลัก", part:"คำลงท้าย", fem:"ค่ะ (หญิง)", mal:"ครับ (ชาย)",
    hours:"เวลาเปิด-ปิด", closed:"ปิด", opens:"เปิด", closes:"ปิด", rsv:"รับจองโต๊ะ", llm:"ใช้ AI ฟรีตอบคำถามแปลก ๆ",
    notify:"แจ้งเจ้าของร้านทาง LINE (การจอง, ขอคุยกับพนักงาน)", cat:"หมวด", nth:"ชื่อ (ไทย)", nen:"ชื่อ (อังกฤษ)", price:"ราคา ฿",
    dth:"รายละเอียด (ไทย)", den:"รายละเอียด (อังกฤษ)", avail:"มีขาย", q:"คำถาม", a:"คำตอบ", kw:"คำสำคัญ (คั่นด้วยเครื่องหมายจุลภาค)",
    days:["จ.","อ.","พ.","พฤ.","ศ.","ส.","อา."], status:"สถานะ", who:"ชื่อ", when:"วัน-เวลา", pax:"จำนวน", csv:"ดาวน์โหลด CSV",
    firstseen:"เห็นครั้งแรก", lastseen:"ล่าสุด", promo:"โปร", send:"ส่ง", typehere:"พิมพ์ข้อความลูกค้า…", reset:"เริ่มคุยใหม่",
    secret:"Channel secret", token:"Channel access token", webhook:"Webhook URL (นำไปวางใน LINE Developers)", owner:"เชื่อมเจ้าของร้าน",
    ownerhelp:"เพื่อรับรายงานและการแจ้งเตือน: เพิ่มบัญชี LINE ของร้านเป็นเพื่อน แล้วส่งข้อความ", linked:"เชื่อมเจ้าของแล้ว ✓", notlinked:"ยังไม่ได้เชื่อมเจ้าของ",
    leave:"เว้นว่างไว้เพื่อใช้ค่าเดิม", soldout:"หมด", pending:"รอยืนยัน", confirmed:"ยืนยันแล้ว", cancelled:"ยกเลิก" },
};
let ui = LS.get("ui") || ((navigator.language || "").startsWith("th") ? "th" : "en");
const T = (k) => (TXT[ui] && TXT[ui][k]) ?? TXT.en[k] ?? k;

let slug = LS.get("slug"), key = LS.get("key"), tab = "dash", profile = null;
const TABS = ["dash","shop","menu","faq","book","cust","test","line"];

async function api(path, opts = {}) {
  const res = await fetch(`/api/c/${encodeURIComponent(slug)}${path}`, {
    ...opts, headers: { "X-Admin-Key": key, ...(opts.body ? {"Content-Type":"application/json"} : {}) },
    body: opts.body ? JSON.stringify(opts.body) : undefined });
  if (res.status === 401) { logout(); throw new Error("auth"); }
  if (!res.ok) { let d = ""; try { d = (await res.json()).detail; } catch {} throw new Error(typeof d === "string" ? d : T("err")); }
  return res.headers.get("content-type")?.includes("json") ? res.json() : res.text();
}
function toast(msg, bad) { const t = $("#toast"); t.textContent = msg; t.style.background = bad ? "var(--warn)" : ""; t.classList.add("show"); setTimeout(() => t.classList.remove("show"), 2200); }
const guard = (fn) => async (...a) => { try { await fn(...a); } catch (e) { if (e.message !== "auth") toast(e.message || T("err"), true); } };

function logout() { LS.del("key"); key = ""; $("#app").hidden = true; $("#login").hidden = false; }
async function login() {
  slug = $("#slug").value.trim().toLowerCase(); key = $("#key").value.trim();
  try { profile = await api("/profile"); LS.set("slug", slug); LS.set("key", key); start(); }
  catch (e) { $("#loginerr").textContent = e.message === "auth" ? "Invalid shop ID or key" : e.message; }
}
async function start() {
  $("#login").hidden = true; $("#app").hidden = false; profile = await api("/profile");
  $("#shopname").textContent = profile.name; renderTabs(); show(tab);
}
function renderTabs() {
  $("#tabs").innerHTML = TABS.map((t) => `<button data-t="${t}" class="${t === tab ? "on" : ""}">${esc(T(t))}</button>`).join("");
}
function show(t) {
  tab = t; renderTabs();
  TABS.forEach((x) => { $("#t-" + x).hidden = x !== t; });
  guard(RENDER[t])();
}

/* ---------- Aujourd'hui ---------- */
async function rDash() {
  const s = await api("/stats"), max = Math.max(1, ...s.week.map((d) => d.messages));
  $("#t-dash").innerHTML = `
  <div class="card"><div class="grid3">
    <div class="stat"><b>${s.messages_in}</b><span>${esc(T("msgs"))}</span></div>
    <div class="stat"><b>${s.new_customers}</b><span>${esc(T("newc"))}</span></div>
    <div class="stat"><b>${s.reservations.length}</b><span>${esc(T("resv"))}</span></div>
    <div class="stat"><b>${s.optin_total}</b><span>${esc(T("optin"))}</span></div></div></div>
  <div class="card"><h2>${esc(T("top"))}</h2>${s.top_questions.length ? `<table>${s.top_questions.map(([l,n]) => `<tr><td>${esc(l)}</td><td style="text-align:right"><b>${n}</b></td></tr>`).join("")}</table>` : `<p class="muted">—</p>`}</div>
  ${s.unanswered.length ? `<div class="card"><h2 class="err">${esc(T("unans"))}</h2><ul>${s.unanswered.map((u) => `<li>${esc(u)}</li>`).join("")}</ul></div>` : ""}
  <div class="card"><h2>${esc(T("week"))}</h2><div class="bars" style="margin-bottom:24px">${s.week.map((d) => `<div style="height:${Math.round(d.messages / max * 100)}%"><small>${esc(d.date.slice(8))}</small></div>`).join("")}</div></div>
  <div class="card"><h2>${esc(T("report"))}</h2><pre class="rep">${esc(s.text)}</pre></div>`;
}

/* ---------- Mon commerce ---------- */
async function rShop() {
  const p = profile = await api("/profile"), h = p.hours || {};
  const hrs = T("days").map((d, i) => { const v = h[String(i)] === undefined ? ["10:00","22:00"] : h[String(i)];
    return `<div class="hours"><b>${esc(d)}</b><input type="time" data-o="${i}" value="${v ? esc(v[0]) : ""}" ${v ? "" : "disabled"} aria-label="${esc(T("opens"))}">
    <input type="time" data-c="${i}" value="${v ? esc(v[1]) : ""}" ${v ? "" : "disabled"} aria-label="${esc(T("closes"))}">
    <label class="x" style="margin:0"><input type="checkbox" data-x="${i}" ${v ? "" : "checked"} style="width:auto"> ${esc(T("closed"))}</label></div>`; }).join("");
  $("#t-shop").innerHTML = `<div class="card"><h2>${esc(T("shop"))}</h2>
    <label>${esc(T("name"))}</label><input id="p-name" value="${esc(p.name)}">
    <div class="row"><div><label>${esc(T("phone"))}</label><input id="p-phone" value="${esc(p.phone)}"></div>
    <div><label>${esc(T("lang"))}</label><select id="p-lang"><option value="th" ${p.default_lang==="th"?"selected":""}>ไทย</option><option value="en" ${p.default_lang==="en"?"selected":""}>English</option></select></div>
    <div><label>${esc(T("part"))}</label><select id="p-part"><option value="ค่ะ" ${p.particle==="ค่ะ"?"selected":""}>${esc(T("fem"))}</option><option value="ครับ" ${p.particle==="ครับ"?"selected":""}>${esc(T("mal"))}</option></select></div></div>
    <label>${esc(T("addr"))}</label><textarea id="p-addr">${esc(p.address)}</textarea>
    <label>${esc(T("maps"))}</label><input id="p-maps" value="${esc(p.maps_url)}">
    <label>${esc(T("about"))}</label><textarea id="p-about">${esc(p.about)}</textarea>
    <label>${esc(T("gth"))}</label><textarea id="p-gth">${esc(p.greeting_th)}</textarea>
    <label>${esc(T("gen"))}</label><textarea id="p-gen">${esc(p.greeting_en)}</textarea></div>
  <div class="card"><h2>${esc(T("hours"))}</h2>${hrs}</div>
  <div class="card"><label style="display:flex;gap:8px;align-items:center;margin:0 0 8px"><input type="checkbox" id="p-rsv" style="width:auto" ${p.reservations_enabled?"checked":""}> ${esc(T("rsv"))}</label>
    <label style="display:flex;gap:8px;align-items:center;margin:0 0 8px"><input type="checkbox" id="p-llm" style="width:auto" ${p.llm_enabled?"checked":""}> ${esc(T("llm"))}</label>
    <label style="display:flex;gap:8px;align-items:center;margin:0 0 12px"><input type="checkbox" id="p-not" style="width:auto" ${p.notify_owner?"checked":""}> ${esc(T("notify"))}</label>
    <button class="primary" id="p-save">${esc(T("save"))}</button></div>`;
  $("#t-shop").onchange = (e) => { const i = e.target.dataset.x; if (i === undefined) return;
    const on = !e.target.checked; $(`[data-o="${i}"]`).disabled = !on; $(`[data-c="${i}"]`).disabled = !on;
    if (on) { if (!$(`[data-o="${i}"]`).value) { $(`[data-o="${i}"]`).value = "10:00"; $(`[data-c="${i}"]`).value = "22:00"; } } };
  $("#p-save").onclick = guard(async () => {
    const hours = {}; for (let i = 0; i < 7; i++) hours[i] = $(`[data-x="${i}"]`).checked ? null : [$(`[data-o="${i}"]`).value, $(`[data-c="${i}"]`).value];
    profile = await api("/profile", { method: "PUT", body: { name: $("#p-name").value, phone: $("#p-phone").value, default_lang: $("#p-lang").value,
      particle: $("#p-part").value, address: $("#p-addr").value, maps_url: $("#p-maps").value, about: $("#p-about").value,
      greeting_th: $("#p-gth").value, greeting_en: $("#p-gen").value, hours, reservations_enabled: $("#p-rsv").checked,
      llm_enabled: $("#p-llm").checked, notify_owner: $("#p-not").checked } });
    $("#shopname").textContent = profile.name; toast(T("saved")); });
}

/* ---------- Menu ---------- */
const menuForm = (it = {}) => `<div class="card" data-id="${it.id || ""}">
  <div class="row"><div><label>${esc(T("nth"))}</label><input data-f="name_th" value="${esc(it.name_th)}"></div><div><label>${esc(T("nen"))}</label><input data-f="name_en" value="${esc(it.name_en)}"></div></div>
  <div class="row"><div><label>${esc(T("cat"))}</label><input data-f="category" value="${esc(it.category)}"></div><div><label>${esc(T("price"))}</label><input data-f="price" type="number" min="0" step="1" value="${esc(it.price)}"></div></div>
  <div class="row"><div><label>${esc(T("dth"))}</label><input data-f="description_th" value="${esc(it.description_th)}"></div><div><label>${esc(T("den"))}</label><input data-f="description_en" value="${esc(it.description_en)}"></div></div>
  <label style="display:flex;gap:8px;align-items:center"><input type="checkbox" data-f="available" style="width:auto" ${it.available === 0 ? "" : "checked"}> ${esc(T("avail"))}</label>
  <div class="row" style="margin-top:10px"><button class="primary" data-act="save">${esc(it.id ? T("save") : T("add"))}</button>${it.id ? `<button class="danger" data-act="del">${esc(T("del"))}</button>` : ""}</div></div>`;
const readMenu = (card) => { const g = (f) => card.querySelector(`[data-f="${f}"]`); const pr = g("price").value;
  return { name_th: g("name_th").value, name_en: g("name_en").value, category: g("category").value, price: pr === "" ? null : Number(pr),
    description_th: g("description_th").value, description_en: g("description_en").value, available: g("available").checked }; };
async function rMenu() {
  const items = await api("/menu");
  $("#t-menu").innerHTML = `<h2>${esc(T("add"))}</h2>${menuForm()}<h2>${esc(T("menu"))} (${items.length})</h2>${items.map(menuForm).join("")}`;
  $("#t-menu").onclick = guard(async (e) => { const b = e.target.closest("button[data-act]"); if (!b) return; const card = b.closest(".card"), id = card.dataset.id;
    if (b.dataset.act === "del") await api(`/menu/${id}`, { method: "DELETE" });
    else await api(id ? `/menu/${id}` : "/menu", { method: id ? "PUT" : "POST", body: readMenu(card) });
    toast(T("saved")); rMenu(); });
}

/* ---------- FAQ ---------- */
const faqForm = (f = {}) => `<div class="card" data-id="${f.id || ""}"><label>${esc(T("q"))}</label><input data-f="question" value="${esc(f.question)}">
  <label>${esc(T("a"))}</label><textarea data-f="answer">${esc(f.answer)}</textarea><label>${esc(T("kw"))}</label><input data-f="keywords" value="${esc(f.keywords)}">
  <div class="row" style="margin-top:10px"><button class="primary" data-act="save">${esc(f.id ? T("save") : T("add"))}</button>${f.id ? `<button class="danger" data-act="del">${esc(T("del"))}</button>` : ""}</div></div>`;
async function rFaq() {
  const fs = await api("/faqs");
  $("#t-faq").innerHTML = `<h2>${esc(T("add"))}</h2>${faqForm()}${fs.map(faqForm).join("")}`;
  $("#t-faq").onclick = guard(async (e) => { const b = e.target.closest("button[data-act]"); if (!b) return; const card = b.closest(".card"), id = card.dataset.id;
    const g = (f) => card.querySelector(`[data-f="${f}"]`).value;
    if (b.dataset.act === "del") await api(`/faqs/${id}`, { method: "DELETE" });
    else await api(id ? `/faqs/${id}` : "/faqs", { method: id ? "PUT" : "POST", body: { question: g("question"), answer: g("answer"), keywords: g("keywords") } });
    toast(T("saved")); rFaq(); });
}

/* ---------- Réservations ---------- */
async function rBook() {
  const r = await api("/reservations");
  $("#t-book").innerHTML = `<div class="card scroll"><table><tr><th>${esc(T("when"))}</th><th>${esc(T("who"))}</th><th>${esc(T("pax"))}</th><th>${esc(T("phone"))}</th><th>${esc(T("status"))}</th></tr>
  ${r.map((x) => `<tr><td>${esc(x.rdate)} ${esc(x.rtime)}</td><td>${esc(x.name)}</td><td>${x.party_size}</td><td>${esc(x.phone)}</td>
  <td><select data-r="${x.id}">${["pending","confirmed","cancelled"].map((s) => `<option value="${s}" ${x.status === s ? "selected" : ""}>${esc(T(s))}</option>`).join("")}</select></td></tr>`).join("") || `<tr><td colspan="5" class="muted">—</td></tr>`}</table></div>`;
  $("#t-book").onchange = guard(async (e) => { if (e.target.dataset.r) { await api(`/reservations/${e.target.dataset.r}`, { method: "PUT", body: { status: e.target.value } }); toast(T("saved")); } });
}

/* ---------- Clients ---------- */
async function rCust() {
  const c = await api("/customers");
  $("#t-cust").innerHTML = `<div class="card scroll"><p><button id="csv">${esc(T("csv"))}</button></p><table><tr><th>${esc(T("who"))}</th><th>${esc(T("firstseen"))}</th><th>${esc(T("lastseen"))}</th><th>#</th><th>${esc(T("promo"))}</th></tr>
  ${c.map((x) => `<tr><td>${esc(x.display_name || x.line_user_id.slice(0, 10) + "…")}</td><td>${esc(x.first_seen.slice(0, 10))}</td><td>${esc(x.last_seen.slice(0, 10))}</td><td>${x.message_count}</td><td>${x.promo_consent === 1 ? "✅" : x.promo_consent === -1 ? "⛔" : "—"}</td></tr>`).join("") || `<tr><td colspan="5" class="muted">—</td></tr>`}</table></div>`;
  $("#csv").onclick = guard(async () => { const txt = await api("/customers.csv"); const a = document.createElement("a");
    a.href = URL.createObjectURL(new Blob([txt], { type: "text/csv" })); a.download = `${slug}-customers.csv`; a.click(); });
}

/* ---------- Simulateur ---------- */
let chatState = {};
function rTest() {
  $("#t-test").innerHTML = `<div class="card"><div class="chat" id="chat"></div><div class="row" style="margin-top:10px;flex-wrap:nowrap"><input id="msg" placeholder="${esc(T("typehere"))}" style="flex:1"><button class="primary" id="sendm" style="flex:none">${esc(T("send"))}</button><button id="rst" style="flex:none">${esc(T("reset"))}</button></div></div>`;
  const chat = $("#chat"), add = (cls, txt) => { const d = document.createElement("div"); d.className = "b " + cls; d.textContent = txt; chat.appendChild(d); chat.scrollTop = chat.scrollHeight; };
  const send = guard(async () => { const v = $("#msg").value.trim(); if (!v) return; $("#msg").value = ""; add("me", v);
    const r = await api("/test", { method: "POST", body: { text: v, state: chatState } }); chatState = r.state; add("bot", r.reply); });
  $("#sendm").onclick = send; $("#msg").onkeydown = (e) => { if (e.key === "Enter") send(); };
  $("#rst").onclick = () => { chatState = {}; chat.innerHTML = ""; };
}

/* ---------- Connexion LINE ---------- */
async function rLine() {
  const p = profile = await api("/profile"), base = location.origin;
  $("#t-line").innerHTML = `<div class="card"><h2>${esc(T("line"))}</h2>
    <p class="muted">${esc(T("webhook"))}</p><input readonly value="${esc(base)}/webhook/${esc(p.slug)}" onclick="this.select()">
    <label>${esc(T("secret"))} <span class="muted">(${esc(p.line_configured ? T("leave") : "")})</span></label><input id="l-sec" type="password" autocomplete="off">
    <label>${esc(T("token"))}</label><input id="l-tok" type="password" autocomplete="off">
    <p style="margin-top:12px"><button class="primary" id="l-save">${esc(T("save"))}</button></p></div>
  <div class="card"><h2>${esc(T("owner"))}</h2><p class="${p.owner_linked ? "ok" : "muted"}">${esc(p.owner_linked ? T("linked") : T("notlinked"))}</p>
    <p class="muted">${esc(T("ownerhelp"))}: <code>/owner &lt;admin key&gt;</code></p></div>`;
  $("#l-save").onclick = guard(async () => { const b = {}; if ($("#l-sec").value) b.line_channel_secret = $("#l-sec").value; if ($("#l-tok").value) b.line_access_token = $("#l-tok").value;
    await api("/profile", { method: "PUT", body: b }); $("#l-sec").value = $("#l-tok").value = ""; toast(T("saved")); rLine(); });
}
const RENDER = { dash: rDash, shop: rShop, menu: rMenu, faq: rFaq, book: rBook, cust: rCust, test: rTest, line: rLine };

/* ---------- démarrage ---------- */
$("#tabs").onclick = (e) => { const b = e.target.closest("button[data-t]"); if (b) show(b.dataset.t); };
$("#loginbtn").onclick = login; $("#key").onkeydown = (e) => { if (e.key === "Enter") login(); };
$("#logout").onclick = logout;
$("#ui").value = ui; $("#ui").onchange = (e) => { ui = e.target.value; LS.set("ui", ui); if (key) { renderTabs(); show(tab); } };
const q = new URLSearchParams(location.search).get("c"); if (q) $("#slug").value = q; else if (slug) $("#slug").value = slug;
if (slug && key) guard(start)().catch(() => {}); else $("#login").hidden = false;
})();
