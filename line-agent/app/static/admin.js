/* Admin LINE Agent — JavaScript simple, sans dépendance, thaï par défaut. Tout texte venant du serveur passe par esc(). */
(() => {
"use strict";
const $ = (s, r = document) => r.querySelector(s);
const esc = (v) => String(v ?? "").replace(/[&<>"']/g, (c) => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const LS = { get(k){ try { return localStorage.getItem(k) || ""; } catch { return ""; } },
             set(k,v){ try { localStorage.setItem(k,v); } catch {} }, del(k){ try { localStorage.removeItem(k); } catch {} } };

/* ---------- textes (thaï d'abord, anglais ensuite) ---------- */
const TXT = {
th: {
  title:"เข้าสู่ระบบแอดมิน", loginsub:"จัดการแชทบอท LINE ของร้านคุณ", slug:"รหัสร้าน", key:"รหัสผ่านแอดมิน", login:"เข้าสู่ระบบ",
  loginhelp:"รหัสร้านและรหัสผ่านแอดมินจะได้รับตอนติดตั้งระบบ (รหัสผ่านขึ้นต้นด้วย lk_) หากลืม ติดต่อผู้ให้บริการ", badlogin:"รหัสร้านหรือรหัสผ่านไม่ถูกต้อง", locked:"ลองผิดหลายครั้ง กรุณารอ 10 นาที", logout:"ออก",
  dash:"วันนี้", shop:"ร้านของฉัน", menu:"เมนู", faq:"คำตอบ", book:"การจอง", cust:"ลูกค้า", test:"ลองคุยกับบอท", line:"เชื่อมต่อ LINE",
  on:"บอททำงานอยู่", off:"ยังไม่เชื่อมต่อ LINE",
  save:"บันทึก", saved:"บันทึกแล้ว ✓", err:"เกิดข้อผิดพลาด ลองใหม่อีกครั้ง", add:"เพิ่ม", del:"ลบ", cancel:"ยกเลิก", copy:"คัดลอก", copied:"คัดลอกแล้ว ✓",
  confirmdel:"ลบรายการนี้ใช่ไหม? (กดอีกครั้งเพื่อยืนยัน)",
  // dashboard
  hello:"สรุปวันนี้", msgs:"ข้อความที่ลูกค้าส่งมา", autor:"บอทตอบเองได้", afterh:"ตอบให้ตอนร้านปิด", resv:"การจองวันนี้", newc:"ลูกค้าใหม่", optin:"รับโปรโมชั่น",
  afterh_note:"ข้อความที่ลูกค้าส่งตอนร้านปิด — บอทตอบให้ทั้งหมด ไม่พลาดลูกค้า", top:"ลูกค้าถามอะไรบ่อย", none:"ยังไม่มีข้อมูล",
  unans:"คำถามที่บอทตอบไม่ได้", unans_hint:"กด “เพิ่มเป็นคำตอบ” แล้วพิมพ์คำตอบ คราวหน้าบอทจะตอบเอง", addans:"เพิ่มเป็นคำตอบ",
  week:"ข้อความ 7 วันล่าสุด", report:"รายงานประจำวัน (เหมือนที่ส่งเข้า LINE)", peak:"ช่วงที่ลูกค้าทักมากสุด",
  start:"เริ่มต้นใช้งาน", startsub:"ทำตามขั้นตอนเหล่านี้ให้ครบ บอทจะพร้อมตอบลูกค้าจริง",
  s_info:"ใส่ที่อยู่และเบอร์โทรร้าน", s_hours:"ตั้งเวลาเปิด-ปิด", s_menu:"ใส่เมนูอย่างน้อย 3 รายการ", s_faq:"เพิ่มคำตอบอย่างน้อย 3 ข้อ (ที่จอดรถ, wifi, ชำระเงิน…)",
  s_line:"เชื่อมต่อ LINE Official Account", s_owner:"เชื่อมไลน์เจ้าของร้านเพื่อรับรายงานและแจ้งเตือน",
  // shop
  shopinfo:"ข้อมูลร้าน", name:"ชื่อร้าน", phone:"เบอร์โทร", addr:"ที่อยู่", addr_ph:"เช่น 99/9 ซอยละไม เกาะสมุย สุราษฎร์ธานี", maps:"ลิงก์ Google Maps", maps_ph:"วางลิงก์จาก Google Maps",
  about:"เกี่ยวกับร้าน (ให้ AI ใช้ตอบ)", about_ph:"เช่น ร้านอาหารไทยทำเองแบบบ้าน เปิดมา 10 ปี มีมุมนั่งริมทะเล",
  gth:"ข้อความต้อนรับ (ภาษาไทย)", gth_ph:"สวัสดีค่ะ ยินดีต้อนรับสู่ร้านของเรา 🌴", gen:"ข้อความต้อนรับ (ภาษาอังกฤษ)", lang:"ภาษาหลักของร้าน", part:"คำลงท้ายของร้าน",
  fem:"ค่ะ / คะ (ผู้หญิง)", mal:"ครับ (ผู้ชาย)", hours:"เวลาเปิด-ปิด", closed:"ปิด", opens:"เปิด", closes:"ปิด",
  days:["จันทร์","อังคาร","พุธ","พฤหัส","ศุกร์","เสาร์","อาทิตย์"], hours_hint:"ถ้าร้านปิดหลังเที่ยงคืน ใส่เวลาปิดเช่น 02:00 ได้เลย",
  closures:"วันหยุดพิเศษ", closures_hint:"วันที่ร้านปิดเป็นพิเศษ (สงกรานต์, ปิดปรับปรุง) บอทจะบอกลูกค้าว่าปิดและไม่รับจองวันนั้น", closure_add:"เพิ่มวันหยุด",
  notice:"ประกาศพิเศษ", notice_ph:"เช่น ปิดปรับปรุง 1–5 ม.ค. เปิดอีกครั้ง 6 ม.ค.", notice_hint:"แสดงต่อท้ายเมื่อลูกค้าถามเวลาเปิด-ปิด",
  settings:"การตั้งค่าบอท", rsv:"รับจองโต๊ะผ่านแชท", autoc:"ยืนยันการจองอัตโนมัติ", autoc_h:"ปิดไว้ถ้าอยากตรวจสอบเองก่อน (ลูกค้าจะได้ข้อความ “รอยืนยัน”)",
  cap:"จำนวนที่นั่งสูงสุดต่อช่วง 1.5 ชั่วโมง", cap_h:"ใส่ 0 = ไม่จำกัด เมื่อเต็มบอทจะแนะนำเวลาอื่นที่ว่าง", remind:"เตือนลูกค้าล่วงหน้า 1 วัน",
  llm:"ให้ AI ฟรีช่วยตอบคำถามแปลก ๆ", notify:"แจ้งเตือนเจ้าของร้านทาง LINE (การจอง, ลูกค้าขอคุยกับพนักงาน)",
  // menu
  menu_t:"เมนูและราคา", menu_sub:"บอทใช้ข้อมูลนี้ตอบเรื่องเมนูและราคา กดสวิตช์เพื่อเปลี่ยนสถานะได้ทันที", add_dish:"เพิ่มเมนูใหม่", nth:"ชื่อเมนู (ไทย)", nth_ph:"เช่น ผัดกะเพราหมูสับ",
  nen:"ชื่อเมนู (อังกฤษ)", nen_ph:"เช่น Pad Kra Pao", cat:"หมวด", cat_ph:"เช่น อาหารจานเดียว", price:"ราคา (บาท)", dth:"รายละเอียด (ไทย)", dth_ph:"เช่น เผ็ดน้อย/กลาง/มาก ใส่ไข่ดาว +10",
  den:"รายละเอียด (อังกฤษ)", avail:"มีขาย", soldout:"หมด", rec:"แนะนำ ⭐", edit:"แก้ไข", noitems:"ยังไม่มีเมนู เพิ่มรายการแรกด้านบนได้เลย",
  // faq
  faq_t:"คำตอบสำเร็จรูป", faq_sub:"คำถามที่ลูกค้าถามบ่อย ใส่คำตอบไว้ บอทจะตอบให้ทันที ตรงตามที่คุณเขียน", q:"คำถาม", q_ph:"เช่น มีที่จอดรถไหม", a:"คำตอบ", a_ph:"เช่น มีที่จอดหน้าร้านประมาณ 10 คันค่ะ",
  kw:"คำที่ลูกค้าอาจพิมพ์ (คั่นด้วยจุลภาค)", kw_ph:"จอดรถ, ที่จอด, parking", examples:"ตัวอย่างคำถามที่ควรมี (กดเพื่อเติมให้)",
  ex:[["มีที่จอดรถไหม","จอดรถ, ที่จอด, parking"],["รับบัตรเครดิต/พร้อมเพย์ไหม","บัตร, เครดิต, พร้อมเพย์, promptpay, จ่าย"],["มี Wi-Fi ไหม","wifi, ไวไฟ, wi-fi"],
      ["มีบริการส่ง (เดลิเวอรี่) ไหม","เดลิเวอรี่, ส่ง, delivery, grab, lineman"],["พาสัตว์เลี้ยงเข้าได้ไหม","สัตว์เลี้ยง, หมา, แมว, pet"],["มีห้องแอร์/ที่นั่งนอกร้านไหม","แอร์, ห้องแอร์, นอกร้าน, outdoor"]],
  // bookings
  book_t:"การจอง", today_b:"วันนี้และที่จะมาถึง", past_b:"ที่ผ่านมา", who:"ชื่อ", when:"วัน-เวลา", pax:"จำนวน", status:"สถานะ", pending:"รอยืนยัน", confirmed:"ยืนยันแล้ว", cancelled:"ยกเลิก",
  addbook:"เพิ่มการจอง (โทรมา/มาเอง)", date:"วันที่", time:"เวลา", notified:"ส่งข้อความแจ้งลูกค้าทาง LINE แล้ว", nobook:"ยังไม่มีการจอง",
  // customers
  cust_t:"ลูกค้า LINE ของร้าน", cust_sub:"ลูกค้าที่เคยทักมา — ใช้ส่งโปรโมชั่นเฉพาะคนที่กดรับเท่านั้น", csv:"ดาวน์โหลดไฟล์ CSV", firstseen:"ทักครั้งแรก", lastseen:"ล่าสุด", promo:"รับโปร", delcust:"ลบข้อมูลลูกค้า",
  // test
  test_t:"ลองคุยกับบอทของคุณ", test_sub:"พิมพ์เหมือนเป็นลูกค้า ข้อความนี้ไม่ถูกบันทึกและไม่ส่งถึงลูกค้าจริง", send:"ส่ง", typehere:"พิมพ์ข้อความของลูกค้า…", reset:"เริ่มใหม่",
  sugg:["สวัสดีค่ะ","ร้านเปิดกี่โมง","ขอดูเมนู","ร้านอยู่ไหน","อยากจองโต๊ะ","มีเมนูแนะนำไหม","Do you have vegetarian food?","ยกเลิกการจอง"],
  // line
  line_t:"เชื่อมต่อ LINE Official Account", line_sub:"ทำครั้งเดียว ใช้เวลาประมาณ 10 นาที", webhook:"Webhook URL", secret:"Channel secret", token:"Channel access token (long-lived)", leave:"มีอยู่แล้ว — เว้นว่างไว้เพื่อใช้ค่าเดิม",
  l1:"เปิด LINE Developers (developers.line.biz) เข้าสู่ระบบ แล้วเลือกช่อง Messaging API ของร้าน", l2:"คัดลอก “Channel secret” (แท็บ Basic settings) และ “Channel access token (long-lived)” (แท็บ Messaging API) มาวางด้านล่าง แล้วกดบันทึก",
  l3:"กลับไปที่ LINE Developers → Messaging API → ช่อง Webhook URL วางลิงก์ด้านล่าง เปิด “Use webhook” แล้วกด Verify (ต้องขึ้น Success)",
  l4:"ใน LINE Official Account Manager → ตั้งค่าการตอบกลับ ปิด “ข้อความตอบกลับอัตโนมัติ” และ “ข้อความต้อนรับ” (บอทจะทำหน้าที่แทน)",
  owner_t:"เชื่อมไลน์เจ้าของร้าน", owner_sub:"รับรายงานประจำวันและแจ้งเตือนเมื่อมีการจองหรือลูกค้าขอคุยกับพนักงาน", owner_on:"เชื่อมแล้ว ✓", owner_off:"ยังไม่ได้เชื่อม",
  owner_step:"กดปุ่มด้านล่างเพื่อรับรหัส 6 หลัก (ใช้ได้ 15 นาที) แล้วพิมพ์ส่งในแชทของร้านด้วยไลน์ของคุณ:", getcode:"ขอรหัสเชื่อมต่อ", unlink:"ยกเลิกการเชื่อม", sendthis:"พิมพ์ในแชท LINE ของร้าน:",
},
en: {
  title:"Admin sign-in", loginsub:"Manage your shop's LINE chatbot", slug:"Shop ID", key:"Admin password", login:"Sign in",
  loginhelp:"Your shop ID and admin password (starts with lk_) were given at setup. If you lost them, contact your provider.", badlogin:"Wrong shop ID or password", locked:"Too many attempts — wait 10 minutes", logout:"Logout",
  dash:"Today", shop:"My shop", menu:"Menu", faq:"Answers", book:"Bookings", cust:"Customers", test:"Try the bot", line:"Connect LINE",
  on:"Bot is live", off:"LINE not connected",
  save:"Save", saved:"Saved ✓", err:"Something went wrong — please try again", add:"Add", del:"Delete", cancel:"Cancel", copy:"Copy", copied:"Copied ✓",
  confirmdel:"Delete this item? (tap again to confirm)",
  hello:"Today at a glance", msgs:"Messages from customers", autor:"Answered by the bot", afterh:"Answered while closed", resv:"Bookings today", newc:"New customers", optin:"Promo opt-ins",
  afterh_note:"Messages customers sent while you were closed — all answered, no lost customers", top:"What customers ask most", none:"No data yet",
  unans:"Questions the bot couldn't answer", unans_hint:"Tap “Add as answer”, type the reply, and next time the bot answers by itself", addans:"Add as answer",
  week:"Messages, last 7 days", report:"Daily report (same as sent on LINE)", peak:"Busiest hour",
  start:"Getting started", startsub:"Complete these steps so the bot is ready for real customers",
  s_info:"Add your address and phone", s_hours:"Set opening hours", s_menu:"Add at least 3 menu items", s_faq:"Add at least 3 answers (parking, wifi, payment…)",
  s_line:"Connect your LINE Official Account", s_owner:"Link the owner's LINE to get reports and alerts",
  shopinfo:"Shop details", name:"Shop name", phone:"Phone", addr:"Address", addr_ph:"e.g. 99/9 Soi Lamai, Koh Samui", maps:"Google Maps link", maps_ph:"Paste the Google Maps link",
  about:"About the shop (used by the AI)", about_ph:"e.g. Family Thai restaurant, 10 years, seaside tables",
  gth:"Welcome message (Thai)", gth_ph:"สวัสดีค่ะ ยินดีต้อนรับ 🌴", gen:"Welcome message (English)", lang:"Main language", part:"Politeness ending (Thai)",
  fem:"ค่ะ / คะ (female)", mal:"ครับ (male)", hours:"Opening hours", closed:"Closed", opens:"Opens", closes:"Closes",
  days:["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"], hours_hint:"If you close after midnight, enter e.g. 02:00 as closing time",
  closures:"Special closures", closures_hint:"Days you're closed (Songkran, renovation): the bot tells customers you're closed and refuses bookings that day", closure_add:"Add closure",
  notice:"Announcement", notice_ph:"e.g. Closed for renovation 1–5 Jan, reopening 6 Jan", notice_hint:"Shown when customers ask about opening hours",
  settings:"Bot settings", rsv:"Take bookings in chat", autoc:"Confirm bookings automatically", autoc_h:"Turn off to review each booking first (customers see “pending”)",
  cap:"Max seats per 90-minute slot", cap_h:"0 = unlimited. When full, the bot suggests other free times", remind:"Remind customers the day before",
  llm:"Let the free AI help with unusual questions", notify:"Notify the owner on LINE (bookings, human requests)",
  menu_t:"Menu & prices", menu_sub:"The bot uses this to answer about dishes and prices. Use the switches for instant changes", add_dish:"Add a dish", nth:"Dish name (Thai)", nth_ph:"e.g. ผัดกะเพราหมูสับ",
  nen:"Dish name (English)", nen_ph:"e.g. Pad Kra Pao", cat:"Category", cat_ph:"e.g. Single dishes", price:"Price (THB)", dth:"Description (Thai)", dth_ph:"e.g. mild/medium/spicy",
  den:"Description (English)", avail:"Available", soldout:"Sold out", rec:"Recommended ⭐", edit:"Edit", noitems:"No dishes yet — add the first one above",
  faq_t:"Ready-made answers", faq_sub:"Common questions with the exact answer you want. The bot replies instantly, word for word", q:"Question", q_ph:"e.g. Is there parking?", a:"Answer", a_ph:"e.g. Yes, about 10 spots in front",
  kw:"Words customers may type (comma separated)", kw_ph:"parking, park, จอดรถ", examples:"Suggested questions to cover (tap to prefill)",
  ex:[["Is there parking?","parking, park, จอดรถ, ที่จอด"],["Do you accept cards / PromptPay?","card, credit, promptpay, บัตร, พร้อมเพย์"],["Do you have Wi-Fi?","wifi, wi-fi, ไวไฟ"],
      ["Do you deliver?","delivery, deliver, grab, lineman, เดลิเวอรี่"],["Are pets allowed?","pet, dog, cat, สัตว์เลี้ยง"],["Is there air-con / outdoor seating?","air con, aircon, outdoor, แอร์, นอกร้าน"]],
  book_t:"Bookings", today_b:"Today & upcoming", past_b:"Past", who:"Name", when:"When", pax:"Guests", status:"Status", pending:"pending", confirmed:"confirmed", cancelled:"cancelled",
  addbook:"Add a booking (phone / walk-in)", date:"Date", time:"Time", notified:"Customer notified on LINE", nobook:"No bookings yet",
  cust_t:"Your LINE customers", cust_sub:"People who messaged you — promos only go to those who opted in", csv:"Download CSV", firstseen:"First seen", lastseen:"Last seen", promo:"Promo", delcust:"Delete customer data",
  test_t:"Try your chatbot", test_sub:"Type as a customer. Nothing is saved or sent to real customers", send:"Send", typehere:"Type a customer message…", reset:"Restart",
  sugg:["Hello","What time do you open?","Show me the menu","Where are you?","I'd like to book a table","What do you recommend?","สวัสดีค่ะ ขอดูเมนู","Cancel my booking"],
  line_t:"Connect your LINE Official Account", line_sub:"One-time setup, about 10 minutes", webhook:"Webhook URL", secret:"Channel secret", token:"Channel access token (long-lived)", leave:"already set — leave empty to keep it",
  l1:"Open LINE Developers (developers.line.biz), sign in and choose your shop's Messaging API channel", l2:"Copy the “Channel secret” (Basic settings tab) and the “Channel access token (long-lived)” (Messaging API tab) below, then Save",
  l3:"Back in LINE Developers → Messaging API → Webhook URL: paste the link below, enable “Use webhook” and click Verify (must show Success)",
  l4:"In LINE Official Account Manager → Response settings: turn OFF “Auto-response messages” and “Greeting message” (the bot replaces them)",
  owner_t:"Link the owner's LINE", owner_sub:"Get the daily report and alerts for bookings or customers asking for a human", owner_on:"Linked ✓", owner_off:"Not linked",
  owner_step:"Tap the button to get a 6-digit code (valid 15 minutes), then send it in your shop's LINE chat from your own phone:", getcode:"Get link code", unlink:"Unlink", sendthis:"Send in the shop's LINE chat:",
}};
let ui = LS.get("ui") || "th";
const T = (k) => (TXT[ui] && TXT[ui][k]) ?? TXT.th[k] ?? k;

let slug = LS.get("slug"), key = LS.get("key"), tab = "dash", profile = null, prefillFaq = null;
const TABS = [["dash","🏠"],["menu","🍽"],["book","📅"],["faq","💬"],["test","🧪"],["shop","🏪"],["cust","👥"],["line","🔗"]];

async function api(path, opts = {}) {
  const res = await fetch(`/api/c/${encodeURIComponent(slug)}${path}`, {
    ...opts, headers: { "X-Admin-Key": key, ...(opts.body ? {"Content-Type":"application/json"} : {}) },
    body: opts.body ? JSON.stringify(opts.body) : undefined });
  if (res.status === 401) { logout(); throw new Error("auth"); }
  if (res.status === 429) throw new Error(T("locked"));
  if (!res.ok) { let d = ""; try { d = (await res.json()).detail; } catch {} throw new Error(typeof d === "string" && d ? d : T("err")); }
  return res.headers.get("content-type")?.includes("json") ? res.json() : res.text();
}
let toastTimer;
function toast(msg, bad) { const t = $("#toast"); t.textContent = msg; t.style.background = bad ? "var(--warn)" : ""; t.classList.add("show");
  clearTimeout(toastTimer); toastTimer = setTimeout(() => t.classList.remove("show"), 2600); }
const guard = (fn) => async (...a) => { try { await fn(...a); } catch (e) { if (e.message !== "auth") toast(e.message || T("err"), true); } };

/* ---------- connexion ---------- */
function paintLogin() {
  $("#l-title").textContent = T("title"); $("#l-sub").textContent = T("loginsub"); $("#l-slug").textContent = T("slug");
  $("#l-key").textContent = T("key"); $("#loginbtn").textContent = T("login"); $("#l-help").textContent = T("loginhelp");
  document.documentElement.lang = ui; document.title = ui === "th" ? "แอดมินแชทบอท LINE" : "LINE chatbot admin";
}
function logout() { LS.del("key"); key = ""; $("#app").hidden = true; $("#login").hidden = false; paintLogin(); }
async function login() {
  slug = $("#slug").value.trim().toLowerCase(); key = $("#key").value.trim(); $("#loginerr").textContent = "";
  try { profile = await api("/profile"); LS.set("slug", slug); LS.set("key", key); start(); }
  catch (e) { $("#loginerr").textContent = e.message === "auth" ? T("badlogin") : e.message; }
}
async function start() {
  $("#login").hidden = true; $("#app").hidden = false; profile = await api("/profile"); paintHeader(); renderTabs(); show(tab);
}
function paintHeader() {
  $("#shopname").textContent = profile.name; $("#logout").textContent = T("logout"); $("#ui").textContent = ui === "th" ? "EN" : "ไทย";
  const s = $("#status"); s.className = "chip" + (profile.line_configured ? "" : " off");
  s.innerHTML = `<i class="dot"></i>${esc(profile.line_configured ? T("on") : T("off"))}`;
}
function renderTabs() {
  $("#tabs").innerHTML = TABS.map(([t, ic]) => `<button data-t="${t}" class="${t === tab ? "on" : ""}"><span aria-hidden="true">${ic}</span>${esc(T(t))}</button>`).join("");
}
function show(t) { tab = t; renderTabs(); TABS.forEach(([x]) => { $("#t-" + x).hidden = x !== t; }); window.scrollTo(0, 0); guard(RENDER[t])(); }

/* ---------- Aujourd'hui ---------- */
async function rDash() {
  const [s, cl] = await Promise.all([api("/stats"), api("/checklist")]);
  const max = Math.max(1, ...s.week.map((d) => d.messages));
  const steps = { info: "shop", hours: "shop", menu: "menu", faq: "faq", line: "line", owner: "line" };
  const guide = cl.done < cl.total ? `<div class="card"><h2>${esc(T("start"))} · ${cl.done}/${cl.total}</h2><p class="sub">${esc(T("startsub"))}</p>
    <div class="progress"><i style="width:${Math.round(cl.done / cl.total * 100)}%"></i></div>
    ${cl.steps.map((x) => `<div class="check ${x.done ? "done" : ""}"><span class="mark">${x.done ? "✓" : "·"}</span><span class="t" style="flex:1">${esc(T("s_" + x.key))}</span>${x.done ? "" : `<button class="sm" data-go="${steps[x.key]}">→</button>`}</div>`).join("")}</div>` : "";
  $("#t-dash").innerHTML = `${guide}
  <div class="card"><h2>${esc(T("hello"))}</h2><p class="sub">${esc(s.date)}</p><div class="grid">
    <div class="stat"><b>${s.messages_in}</b><span>${esc(T("msgs"))}</span></div>
    <div class="stat hero"><b>${s.messages_in ? s.auto_rate : 100}%</b><span>${esc(T("autor"))}</span></div>
    <div class="stat"><b>${s.reservations.length}</b><span>${esc(T("resv"))} (${s.covers})</span></div>
    <div class="stat"><b>${s.new_customers}</b><span>${esc(T("newc"))}</span></div></div>
    ${s.after_hours ? `<p class="ok" style="margin:12px 0 0">🌙 <b>${s.after_hours}</b> — ${esc(T("afterh_note"))}</p>` : ""}</div>
  <div class="card"><h2>${esc(T("top"))}</h2>${s.top_questions.length ? `<table>${s.top_questions.map(([l, n]) => `<tr><td>${esc(l)}</td><td style="text-align:right"><b>${n}</b></td></tr>`).join("")}</table>` : `<p class="muted">${esc(T("none"))}</p>`}
    ${s.peak_hour !== null ? `<p class="muted" style="margin-bottom:0">⏰ ${esc(T("peak"))}: ${String(s.peak_hour).padStart(2, "0")}:00</p>` : ""}</div>
  ${s.unanswered.length ? `<div class="card" style="border-color:var(--warn)"><h2 class="err">⚠ ${esc(T("unans"))}</h2><p class="sub">${esc(T("unans_hint"))}</p>
    ${s.unanswered.map((u, i) => `<div class="itemrow"><div class="nm">${esc(u)}</div><button class="sm" data-ua="${i}">${esc(T("addans"))}</button></div>`).join("")}</div>` : ""}
  <div class="card"><h2>${esc(T("week"))}</h2><div class="bars">${s.week.map((d) => `<div style="height:${Math.round(d.messages / max * 100)}%"><small>${esc(d.date.slice(8))}</small></div>`).join("")}</div></div>
  <div class="card"><h2>${esc(T("report"))}</h2><pre class="rep">${esc(s.text)}</pre></div>`;
  $("#t-dash").onclick = (e) => { const g = e.target.closest("[data-go]"); if (g) return show(g.dataset.go);
    const u = e.target.closest("[data-ua]"); if (u) { prefillFaq = { question: s.unanswered[+u.dataset.ua], keywords: "" }; show("faq"); } };
}

/* ---------- Mon commerce ---------- */
let closures = [];
async function rShop() {
  const p = profile = await api("/profile"), h = p.hours || {}; closures = [...(p.closures || [])];
  const hrs = T("days").map((d, i) => { const v = h[String(i)] === undefined ? ["10:00", "22:00"] : h[String(i)];
    return `<div class="hours"><b>${esc(d)}</b><input type="time" data-o="${i}" value="${v ? esc(v[0]) : ""}" ${v ? "" : "disabled"} aria-label="${esc(T("opens"))}">
    <input type="time" data-c="${i}" value="${v ? esc(v[1]) : ""}" ${v ? "" : "disabled"} aria-label="${esc(T("closes"))}">
    <label><input type="checkbox" data-x="${i}" ${v ? "" : "checked"}> ${esc(T("closed"))}</label></div>`; }).join("");
  const chk = (id, on, label, hint) => `<label style="display:flex;gap:10px;align-items:flex-start;margin:14px 0 0;color:var(--ink);font-size:16px"><input type="checkbox" id="${id}" ${on ? "checked" : ""}><span>${esc(label)}${hint ? `<br><small class="muted">${esc(hint)}</small>` : ""}</span></label>`;
  $("#t-shop").innerHTML = `<div class="card"><h2>${esc(T("shopinfo"))}</h2>
    <label>${esc(T("name"))}</label><input id="p-name" value="${esc(p.name)}">
    <div class="row"><div><label>${esc(T("phone"))}</label><input id="p-phone" type="tel" value="${esc(p.phone)}" placeholder="081-234-5678"></div>
    <div><label>${esc(T("lang"))}</label><select id="p-lang"><option value="th" ${p.default_lang === "th" ? "selected" : ""}>ไทย</option><option value="en" ${p.default_lang === "en" ? "selected" : ""}>English</option></select></div>
    <div><label>${esc(T("part"))}</label><select id="p-part"><option value="ค่ะ" ${p.particle === "ค่ะ" ? "selected" : ""}>${esc(T("fem"))}</option><option value="ครับ" ${p.particle === "ครับ" ? "selected" : ""}>${esc(T("mal"))}</option></select></div></div>
    <label>${esc(T("addr"))}</label><textarea id="p-addr" placeholder="${esc(T("addr_ph"))}">${esc(p.address)}</textarea>
    <label>${esc(T("maps"))}</label><input id="p-maps" inputmode="url" value="${esc(p.maps_url)}" placeholder="${esc(T("maps_ph"))}">
    <label>${esc(T("about"))}</label><textarea id="p-about" placeholder="${esc(T("about_ph"))}">${esc(p.about)}</textarea>
    <label>${esc(T("gth"))}</label><textarea id="p-gth" placeholder="${esc(T("gth_ph"))}">${esc(p.greeting_th)}</textarea>
    <label>${esc(T("gen"))}</label><textarea id="p-gen">${esc(p.greeting_en)}</textarea></div>
  <div class="card"><h2>${esc(T("hours"))}</h2><p class="sub">${esc(T("hours_hint"))}</p>${hrs}</div>
  <div class="card"><h2>${esc(T("closures"))}</h2><p class="sub">${esc(T("closures_hint"))}</p>
    <div class="row"><input type="date" id="p-cdate" aria-label="${esc(T("date"))}"><button id="p-cadd" class="sm" style="flex:0 0 auto">${esc(T("closure_add"))}</button></div><div class="tags" id="p-clist"></div>
    <label>${esc(T("notice"))}</label><input id="p-notice" maxlength="300" value="${esc(p.notice)}" placeholder="${esc(T("notice_ph"))}"><small class="muted">${esc(T("notice_hint"))}</small></div>
  <div class="card"><h2>${esc(T("settings"))}</h2>
    ${chk("p-rsv", p.reservations_enabled, T("rsv"))}${chk("p-auto", p.auto_confirm, T("autoc"), T("autoc_h"))}
    <label>${esc(T("cap"))}</label><input id="p-cap" type="number" min="0" max="5000" inputmode="numeric" value="${esc(p.capacity)}"><small class="muted">${esc(T("cap_h"))}</small>
    ${chk("p-rem", p.reminders_enabled, T("remind"))}${chk("p-llm", p.llm_enabled, T("llm"))}${chk("p-not", p.notify_owner, T("notify"))}</div>
  <button class="primary big" id="p-save">${esc(T("save"))}</button>`;
  const paintClosures = () => { $("#p-clist").innerHTML = closures.map((d) => `<span>${esc(d)}<button data-rm="${esc(d)}" aria-label="${esc(T("del"))}">✕</button></span>`).join(""); };
  paintClosures();
  $("#t-shop").onclick = (e) => { const r = e.target.closest("[data-rm]"); if (r) { closures = closures.filter((d) => d !== r.dataset.rm); paintClosures(); } };
  $("#p-cadd").onclick = () => { const v = $("#p-cdate").value; if (v && !closures.includes(v)) { closures.push(v); closures.sort(); paintClosures(); } $("#p-cdate").value = ""; };
  $("#t-shop").onchange = (e) => { const i = e.target.dataset.x; if (i === undefined) return;
    const on = !e.target.checked; $(`[data-o="${i}"]`).disabled = !on; $(`[data-c="${i}"]`).disabled = !on;
    if (on && !$(`[data-o="${i}"]`).value) { $(`[data-o="${i}"]`).value = "10:00"; $(`[data-c="${i}"]`).value = "22:00"; } };
  $("#p-save").onclick = guard(async () => {
    const hours = {}; for (let i = 0; i < 7; i++) hours[i] = $(`[data-x="${i}"]`).checked ? null : [$(`[data-o="${i}"]`).value, $(`[data-c="${i}"]`).value];
    profile = await api("/profile", { method: "PUT", body: { name: $("#p-name").value.trim() || profile.name, phone: $("#p-phone").value, default_lang: $("#p-lang").value,
      particle: $("#p-part").value, address: $("#p-addr").value, maps_url: $("#p-maps").value, about: $("#p-about").value,
      greeting_th: $("#p-gth").value, greeting_en: $("#p-gen").value, hours, closures, notice: $("#p-notice").value,
      capacity: parseInt($("#p-cap").value || "0", 10) || 0, auto_confirm: $("#p-auto").checked, reminders_enabled: $("#p-rem").checked,
      reservations_enabled: $("#p-rsv").checked, llm_enabled: $("#p-llm").checked, notify_owner: $("#p-not").checked } });
    paintHeader(); toast(T("saved")); });
}

/* ---------- Menu ---------- */
const fld = (card, f) => card.querySelector(`[data-f="${f}"]`);
const menuForm = (it = {}) => `<div data-id="${it.id || ""}">
  <div class="row"><div><label>${esc(T("nth"))}</label><input data-f="name_th" value="${esc(it.name_th)}" placeholder="${esc(T("nth_ph"))}"></div>
  <div><label>${esc(T("nen"))}</label><input data-f="name_en" value="${esc(it.name_en)}" placeholder="${esc(T("nen_ph"))}"></div></div>
  <div class="row"><div><label>${esc(T("cat"))}</label><input data-f="category" value="${esc(it.category)}" placeholder="${esc(T("cat_ph"))}"></div>
  <div><label>${esc(T("price"))}</label><input data-f="price" type="number" min="0" step="1" inputmode="decimal" value="${esc(it.price)}"></div></div>
  <div class="row"><div><label>${esc(T("dth"))}</label><input data-f="description_th" value="${esc(it.description_th)}" placeholder="${esc(T("dth_ph"))}"></div>
  <div><label>${esc(T("den"))}</label><input data-f="description_en" value="${esc(it.description_en)}"></div></div>
  <input type="hidden" data-f="available" value="${it.available === 0 ? 0 : 1}"><input type="hidden" data-f="featured" value="${it.featured ? 1 : 0}">
  <div class="row" style="margin-top:12px"><button class="primary" data-act="save">${esc(it.id ? T("save") : T("add"))}</button>${it.id ? `<button class="danger" data-act="del">${esc(T("del"))}</button>` : ""}</div></div>`;
const readMenu = (card) => { const pr = fld(card, "price").value;
  return { name_th: fld(card, "name_th").value, name_en: fld(card, "name_en").value, category: fld(card, "category").value, price: pr === "" ? null : Number(pr),
    description_th: fld(card, "description_th").value, description_en: fld(card, "description_en").value,
    available: fld(card, "available").value === "1", featured: fld(card, "featured").value === "1" }; };
async function rMenu() {
  const items = await api("/menu"), cats = [...new Set(items.map((i) => i.category || ""))];
  const rows = (list) => list.map((it) => `<div class="itemrow ${it.available ? "" : "off"}" data-id="${it.id}">
    <div class="nm"><b>${esc(it.name_th || it.name_en)}</b><span class="muted">${esc(it.name_th && it.name_en ? it.name_en : it.description_th)}</span></div>
    <div class="pr">${it.price === null ? "—" : esc(it.price) + "฿"}</div>
    <label class="tog" style="margin:0"><input type="checkbox" data-tg="featured" ${it.featured ? "checked" : ""}>${esc(T("rec"))}</label>
    <label class="tog" style="margin:0"><input type="checkbox" data-tg="available" ${it.available ? "checked" : ""}>${esc(it.available ? T("avail") : T("soldout"))}</label>
    <button class="sm" data-edit="${it.id}">${esc(T("edit"))}</button></div><div data-form="${it.id}" hidden></div>`).join("");
  $("#t-menu").innerHTML = `<div class="card"><h2>${esc(T("menu_t"))}</h2><p class="sub">${esc(T("menu_sub"))}</p></div>
  <details class="card" ${items.length ? "" : "open"}><summary>${esc(T("add_dish"))}</summary><div id="newdish">${menuForm()}</div></details>
  ${items.length ? cats.map((c) => `<div class="card">${c ? `<h3 style="margin-top:0">${esc(c)}</h3>` : ""}${rows(items.filter((i) => (i.category || "") === c))}</div>`).join("") : `<p class="muted">${esc(T("noitems"))}</p>`}`;
  const byId = Object.fromEntries(items.map((i) => [i.id, i]));
  $("#t-menu").onclick = guard(async (e) => {
    const ed = e.target.closest("[data-edit]");
    if (ed) { const box = $(`[data-form="${ed.dataset.edit}"]`); if (box.hidden) { box.innerHTML = menuForm(byId[ed.dataset.edit]); box.className = "card"; box.hidden = false; } else box.hidden = true; return; }
    const b = e.target.closest("button[data-act]"); if (!b) return; const card = b.closest("[data-id]"), id = card.dataset.id;
    if (b.dataset.act === "del") { if (!b.dataset.sure) { b.dataset.sure = 1; b.textContent = T("confirmdel"); return; } await api(`/menu/${id}`, { method: "DELETE" }); }
    else { const body = readMenu(card); if (!body.name_th.trim() && !body.name_en.trim()) return toast(T("nth"), true);
      await api(id ? `/menu/${id}` : "/menu", { method: id ? "PUT" : "POST", body }); }
    toast(T("saved")); rMenu(); });
  $("#t-menu").onchange = guard(async (e) => { const tg = e.target.dataset.tg; if (!tg) return; const id = e.target.closest("[data-id]").dataset.id;
    await api(`/menu/${id}`, { method: "PATCH", body: { [tg]: e.target.checked } }); toast(T("saved")); if (tg === "available") rMenu(); });
}

/* ---------- Réponses (FAQ) ---------- */
const faqForm = (f = {}) => `<div data-id="${f.id || ""}"><label>${esc(T("q"))}</label><input data-f="question" value="${esc(f.question)}" placeholder="${esc(T("q_ph"))}">
  <label>${esc(T("a"))}</label><textarea data-f="answer" placeholder="${esc(T("a_ph"))}">${esc(f.answer)}</textarea>
  <label>${esc(T("kw"))}</label><input data-f="keywords" value="${esc(f.keywords)}" placeholder="${esc(T("kw_ph"))}">
  <div class="row" style="margin-top:12px"><button class="primary" data-act="save">${esc(f.id ? T("save") : T("add"))}</button>${f.id ? `<button class="danger" data-act="del">${esc(T("del"))}</button>` : ""}</div></div>`;
async function rFaq() {
  const fs = await api("/faqs"), pre = prefillFaq; prefillFaq = null;
  $("#t-faq").innerHTML = `<div class="card"><h2>${esc(T("faq_t"))}</h2><p class="sub">${esc(T("faq_sub"))}</p>
    <p class="muted" style="margin-bottom:0">${esc(T("examples"))}</p><div class="sugg">${T("ex").map((x, i) => `<button data-ex="${i}">${esc(x[0])}</button>`).join("")}</div></div>
  <details class="card" ${pre || !fs.length ? "open" : ""}><summary>${esc(T("add"))}</summary><div id="newfaq">${faqForm(pre || {})}</div></details>
  ${fs.map((f) => `<div class="card">${faqForm(f)}</div>`).join("")}`;
  $("#t-faq").onclick = guard(async (e) => {
    const ex = e.target.closest("[data-ex]");
    if (ex) { const x = T("ex")[+ex.dataset.ex], box = $("#newfaq"); $("#t-faq details").open = true; fld(box, "question").value = x[0]; fld(box, "keywords").value = x[1]; fld(box, "answer").focus(); return; }
    const b = e.target.closest("button[data-act]"); if (!b) return; const card = b.closest("[data-id]"), id = card.dataset.id;
    if (b.dataset.act === "del") { if (!b.dataset.sure) { b.dataset.sure = 1; b.textContent = T("confirmdel"); return; } await api(`/faqs/${id}`, { method: "DELETE" }); }
    else { const body = { question: fld(card, "question").value.trim(), answer: fld(card, "answer").value.trim(), keywords: fld(card, "keywords").value };
      if (!body.question || !body.answer) return toast(T("a"), true);
      await api(id ? `/faqs/${id}` : "/faqs", { method: id ? "PUT" : "POST", body }); }
    toast(T("saved")); rFaq(); });
}

/* ---------- Réservations ---------- */
async function rBook() {
  const r = await api("/reservations"), today = new Date().toISOString().slice(0, 10);
  const up = r.filter((x) => x.rdate >= today).sort((a, b) => (a.rdate + a.rtime).localeCompare(b.rdate + b.rtime)), past = r.filter((x) => x.rdate < today);
  const tbl = (list) => list.length ? `<div class="scroll"><table><tr><th>${esc(T("when"))}</th><th>${esc(T("who"))}</th><th>${esc(T("pax"))}</th><th>${esc(T("phone"))}</th><th>${esc(T("status"))}</th></tr>
    ${list.map((x) => `<tr><td><b>${esc(x.rdate.slice(5))}</b> ${esc(x.rtime)}</td><td>${esc(x.name)}</td><td>${x.party_size}</td><td>${x.phone ? `<a href="tel:${esc(x.phone)}" target="_blank" rel="noopener">${esc(x.phone)}</a>` : "—"}</td>
    <td><select data-r="${x.id}" class="sm" style="min-height:40px">${["pending", "confirmed", "cancelled"].map((s) => `<option value="${s}" ${x.status === s ? "selected" : ""}>${esc(T(s))}</option>`).join("")}</select></td></tr>`).join("")}</table></div>` : `<p class="muted">${esc(T("nobook"))}</p>`;
  $("#t-book").innerHTML = `<div class="card"><h2>${esc(T("book_t"))}</h2><h3>${esc(T("today_b"))}</h3>${tbl(up)}</div>
  <details class="card"><summary>${esc(T("addbook"))}</summary>
    <div class="row"><div><label>${esc(T("who"))}</label><input id="b-name"></div><div><label>${esc(T("phone"))}</label><input id="b-phone" type="tel"></div></div>
    <div class="row"><div><label>${esc(T("date"))}</label><input id="b-date" type="date" value="${today}"></div><div><label>${esc(T("time"))}</label><input id="b-time" type="time" value="19:00"></div>
    <div><label>${esc(T("pax"))}</label><input id="b-pax" type="number" min="1" value="2" inputmode="numeric"></div></div>
    <p><button class="primary" id="b-add">${esc(T("add"))}</button></p></details>
  ${past.length ? `<div class="card"><h3 style="margin-top:0">${esc(T("past_b"))}</h3>${tbl(past)}</div>` : ""}`;
  $("#t-book").onchange = guard(async (e) => { if (!e.target.dataset.r) return;
    const res = await api(`/reservations/${e.target.dataset.r}`, { method: "PUT", body: { status: e.target.value } });
    toast(res.customer_notified ? T("notified") : T("saved")); });
  $("#b-add").onclick = guard(async () => { if (!$("#b-name").value.trim()) return toast(T("who"), true);
    await api("/reservations", { method: "POST", body: { name: $("#b-name").value.trim(), phone: $("#b-phone").value.trim(), party_size: parseInt($("#b-pax").value, 10) || 1,
      rdate: $("#b-date").value, rtime: $("#b-time").value } }); toast(T("saved")); rBook(); });
}

/* ---------- Clients ---------- */
async function rCust() {
  const c = await api("/customers");
  $("#t-cust").innerHTML = `<div class="card"><h2>${esc(T("cust_t"))} (${c.length})</h2><p class="sub">${esc(T("cust_sub"))}</p><p><button id="csv">${esc(T("csv"))}</button></p>
  <div class="scroll"><table><tr><th>${esc(T("who"))}</th><th>${esc(T("firstseen"))}</th><th>${esc(T("lastseen"))}</th><th>#</th><th>${esc(T("promo"))}</th><th></th></tr>
  ${c.map((x) => `<tr><td>${esc(x.display_name || x.line_user_id.slice(0, 10) + "…")}</td><td>${esc(x.first_seen.slice(0, 10))}</td><td>${esc(x.last_seen.slice(0, 10))}</td><td>${x.message_count}</td>
  <td>${x.promo_consent === 1 ? "✅" : x.promo_consent === -1 ? "⛔" : "—"}</td><td><button class="sm danger" data-del="${x.id}" title="${esc(T("delcust"))}">🗑</button></td></tr>`).join("") || `<tr><td colspan="6" class="muted">${esc(T("none"))}</td></tr>`}</table></div></div>`;
  $("#csv").onclick = guard(async () => { const txt = await api("/customers.csv"); const a = document.createElement("a");
    a.href = URL.createObjectURL(new Blob(["﻿" + txt], { type: "text/csv" })); a.download = `${slug}-customers.csv`; a.click(); });
  $("#t-cust").onclick = guard(async (e) => { const d = e.target.closest("[data-del]"); if (!d) return;
    if (!d.dataset.sure) { d.dataset.sure = 1; d.textContent = "?"; return; } await api(`/customers/${d.dataset.del}`, { method: "DELETE" }); toast(T("saved")); rCust(); });
}

/* ---------- Simulateur ---------- */
let chatState = {};
function rTest() {
  $("#t-test").innerHTML = `<div class="card"><h2>${esc(T("test_t"))}</h2><p class="sub">${esc(T("test_sub"))}</p><div class="chat" id="chat" aria-live="polite"></div>
  <div class="sugg">${T("sugg").map((s, i) => `<button data-s="${i}">${esc(s)}</button>`).join("")}</div>
  <div class="row" style="flex-wrap:nowrap"><input id="msg" placeholder="${esc(T("typehere"))}" style="flex:1" enterkeyhint="send"><button class="primary" id="sendm" style="flex:none">${esc(T("send"))}</button><button id="rst" style="flex:none">${esc(T("reset"))}</button></div></div>`;
  const chat = $("#chat"), add = (cls, txt) => { const d = document.createElement("div"); d.className = "b " + cls; d.textContent = txt; chat.appendChild(d); chat.scrollTop = chat.scrollHeight; };
  const send = guard(async (text) => { const v = (text ?? $("#msg").value).trim(); if (!v) return; $("#msg").value = ""; add("me", v);
    const r = await api("/test", { method: "POST", body: { text: v, state: chatState } }); chatState = r.state; add("bot", r.reply); });
  $("#sendm").onclick = () => send(); $("#msg").onkeydown = (e) => { if (e.key === "Enter") send(); };
  $("#rst").onclick = () => { chatState = {}; chat.innerHTML = ""; };
  $("#t-test").querySelector(".sugg").onclick = (e) => { const b = e.target.closest("[data-s]"); if (b) send(T("sugg")[+b.dataset.s]); };
}

/* ---------- Connexion LINE ---------- */
async function rLine() {
  const p = profile = await api("/profile"), cl = await api("/checklist");
  const copy = (txt) => navigator.clipboard.writeText(txt).then(() => toast(T("copied")), () => toast(txt));
  $("#t-line").innerHTML = `<div class="card"><h2>${esc(T("line_t"))}</h2><p class="sub">${esc(T("line_sub"))}</p>
    <ol class="steps"><li>${esc(T("l1"))}</li>
    <li>${esc(T("l2"))}
      <label>${esc(T("secret"))} ${p.line_configured ? `<span class="ok">✓ ${esc(T("leave"))}</span>` : ""}</label><input id="l-sec" type="password" autocomplete="off" spellcheck="false">
      <label>${esc(T("token"))}</label><input id="l-tok" type="password" autocomplete="off" spellcheck="false"><p><button class="primary" id="l-save">${esc(T("save"))}</button></p></li>
    <li>${esc(T("l3"))}<label>${esc(T("webhook"))}</label><div class="row" style="flex-wrap:nowrap"><input readonly id="l-url" value="${esc(p.webhook_url)}"><button id="l-copy" style="flex:none">${esc(T("copy"))}</button></div></li>
    <li>${esc(T("l4"))}</li></ol></div>
  <div class="card"><h2>${esc(T("owner_t"))} <span class="chip ${p.owner_linked ? "" : "off"}">${esc(p.owner_linked ? T("owner_on") : T("owner_off"))}</span></h2><p class="sub">${esc(T("owner_sub"))}</p>
    <p>${esc(T("owner_step"))}</p><div id="l-code"></div><div class="row tight"><button class="primary" id="l-pair">${esc(T("getcode"))}</button>${p.owner_linked ? `<button id="l-unlink">${esc(T("unlink"))}</button>` : ""}</div></div>`;
  $("#l-url").onclick = (e) => e.target.select();
  $("#l-copy").onclick = () => copy(p.webhook_url);
  $("#l-save").onclick = guard(async () => { const b = {}; if ($("#l-sec").value) b.line_channel_secret = $("#l-sec").value.trim(); if ($("#l-tok").value) b.line_access_token = $("#l-tok").value.trim();
    if (!Object.keys(b).length) return; await api("/profile", { method: "PUT", body: b }); toast(T("saved")); profile = await api("/profile"); paintHeader(); rLine(); });
  $("#l-pair").onclick = guard(async () => { const r = await api("/pair-code", { method: "POST" });
    $("#l-code").innerHTML = `<p class="muted" style="margin:0">${esc(T("sendthis"))}</p><div class="code">/owner ${esc(r.code)}</div>`; });
  const un = $("#l-unlink"); if (un) un.onclick = guard(async () => { await api("/owner", { method: "DELETE" }); toast(T("saved")); rLine(); });
}
const RENDER = { dash: rDash, shop: rShop, menu: rMenu, faq: rFaq, book: rBook, cust: rCust, test: rTest, line: rLine };

/* ---------- démarrage ---------- */
$("#tabs").onclick = (e) => { const b = e.target.closest("button[data-t]"); if (b) show(b.dataset.t); };
$("#loginbtn").onclick = login; $("#key").onkeydown = (e) => { if (e.key === "Enter") login(); };
$("#logout").onclick = logout;
const flip = () => { ui = ui === "th" ? "en" : "th"; LS.set("ui", ui); if (key && !$("#app").hidden) { paintHeader(); renderTabs(); show(tab); } else paintLogin(); };
$("#ui").onclick = flip; $("#l-lang").onclick = flip;
const q = new URLSearchParams(location.search).get("c"); if (q) $("#slug").value = q; else if (slug) $("#slug").value = slug;
paintLogin();
if (slug && key) guard(start)().then(() => { if ($("#app").hidden) $("#login").hidden = false; }); else $("#login").hidden = false;
})();
