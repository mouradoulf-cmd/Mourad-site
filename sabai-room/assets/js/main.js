/* Sabai Room — interactions. Vanilla JS, no dependencies. */
(function () {
  "use strict";
  var C = window.SABAI || {}, I = window.SABAI_I18N || {};
  var root = document.documentElement;
  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* ---------- contact links from config ---------- */
  var waBase = "https://wa.me/" + (C.whatsapp || "66985511956");
  document.querySelectorAll(".js-wa").forEach(function (a) { a.href = waBase; });
  /* No calls: WhatsApp and LINE only. The LINE buttons copy the number (LINE has no link to add a phone number). */
  function toast(msg) {
    var el = document.querySelector(".toast");
    if (!el) { el = document.createElement("div"); el.className = "toast"; el.setAttribute("role", "status"); document.body.appendChild(el); }
    el.textContent = msg; el.classList.add("is-on");
    clearTimeout(toast.t); toast.t = setTimeout(function () { el.classList.remove("is-on"); }, 3200);
  }
  document.querySelectorAll(".js-copy").forEach(function (a) {
    a.addEventListener("click", function (e) {
      e.preventDefault();
      var n = C.line_number || a.getAttribute("data-num");
      var ok = function () { toast(t("cta.copied") || "Number copied: add it in LINE"); };
      var ask = function () { window.prompt("LINE", n); };
      if (navigator.clipboard && window.isSecureContext) navigator.clipboard.writeText(n).then(ok, ask); else ask();
    });
  });
  document.querySelectorAll(".js-line").forEach(function (a) { if (C.line) { a.href = C.line; a.hidden = false; } });

  /* ---------- i18n ---------- */
  var LANGS = ["en", "ru", "zh", "ko", "hi", "th"];
  /* each language has its own baked page (/, /ru/, /zh/, …) so search engines index all six */
  var PAGE = root.getAttribute("data-page-lang") || "en";
  var BASE = location.pathname.replace(/(ru|zh|ko|hi|th)\/(index\.html)?$/, "").replace(/index\.html$/, "");
  function go(l) { try { localStorage.setItem("sabaiLang", l); } catch (e) {} location.href = BASE + (l === "en" ? "" : l + "/") + location.hash; }
  var HTML_LANG = { en: "en", ru: "ru", zh: "zh-CN", ko: "ko", hi: "hi", th: "th" };
  var FONTS = {
    th: "Noto+Sans+Thai:wght@300;400;500;600",
    zh: "Noto+Sans+SC:wght@300;400;500;600",
    ko: "Noto+Sans+KR:wght@300;400;500;600",
    hi: "Noto+Sans+Devanagari:wght@300;400;500;600"
  };
  var EN = {}, ENPH = {}, enTitle = document.title;
  var descEl = document.querySelector('meta[name="description"]'), enDesc = descEl ? descEl.content : "";
  document.querySelectorAll("[data-i18n]").forEach(function (el) { EN[el.getAttribute("data-i18n")] = el.textContent; });
  document.querySelectorAll("[data-i18n-ph]").forEach(function (el) { ENPH[el.getAttribute("data-i18n-ph")] = el.getAttribute("placeholder"); });
  var lang = "en";

  function loadFont(l) {
    if (!FONTS[l] || document.querySelector('link[data-font="' + l + '"]')) return;
    var k = document.createElement("link");
    k.rel = "stylesheet"; k.setAttribute("data-font", l);
    k.href = "https://fonts.googleapis.com/css2?family=" + FONTS[l] + "&display=swap";
    document.head.appendChild(k);
  }
  function t(key) { var d = I[lang]; return (d && d[key] != null) ? d[key] : EN[key]; }
  function apply(l) {
    if (LANGS.indexOf(l) < 0) l = "en";
    lang = l; loadFont(l);
    root.lang = HTML_LANG[l];
    document.querySelectorAll("[data-i18n]").forEach(function (el) {
      var v = t(el.getAttribute("data-i18n")); if (v != null) el.textContent = v;
    });
    document.querySelectorAll("[data-i18n-ph]").forEach(function (el) {
      var k = el.getAttribute("data-i18n-ph"), d = I[lang];
      el.setAttribute("placeholder", (d && d[k]) || ENPH[k]);
    });
    var m = I.meta && I.meta[l];
    document.title = m ? m[0] : enTitle;
    if (descEl) descEl.content = m ? m[1] : enDesc;
    document.querySelectorAll(".lang__code").forEach(function (el) { el.textContent = l.toUpperCase(); });
    var FLAG = { en: "gb", th: "th", ru: "ru", zh: "cn", ko: "kr", hi: "in" };
    document.querySelectorAll(".lang__flag").forEach(function (el) { el.src = (PAGE === "en" ? "" : "../") + "assets/flags/" + FLAG[l] + ".svg"; });
    document.querySelectorAll("[data-lang]").forEach(function (b) { b.setAttribute("aria-current", b.getAttribute("data-lang") === l ? "true" : "false"); });
    renderDur(); total();
  }
  function detect() {
    try { var q = new URLSearchParams(location.search).get("lang"); if (q && LANGS.indexOf(q) > -1) return q; } catch (e) {}
    try { var s = localStorage.getItem("sabaiLang"); if (s && LANGS.indexOf(s) > -1) return s; } catch (e) {}
    var n = (navigator.language || "en").toLowerCase().slice(0, 2);
    return LANGS.indexOf(n) > -1 ? n : "en";
  }

  /* language menu */
  var lb = document.querySelector(".lang__btn"), ll = document.querySelector(".lang__list");
  function closeLang() { ll.hidden = true; lb.setAttribute("aria-expanded", "false"); }
  lb.addEventListener("click", function (e) {
    e.stopPropagation();
    var open = ll.hidden; ll.hidden = !open; lb.setAttribute("aria-expanded", String(open));
  });
  ll.addEventListener("click", function (e) {
    var b = e.target.closest("[data-lang]"); if (!b) return;
    var l = b.getAttribute("data-lang"); closeLang();
    if (l === PAGE) { lb.focus(); return; }
    go(l);
  });
  document.addEventListener("click", function (e) { if (!ll.hidden && !e.target.closest(".lang")) closeLang(); });
  document.addEventListener("keydown", function (e) { if (e.key === "Escape" && !ll.hidden) { closeLang(); lb.focus(); } });

  /* ---------- booking ---------- */
  var P = C.prices || {};
  var form = document.getElementById("bk"), durBox = document.getElementById("bk-dur");
  var timeIn = document.getElementById("bk-time"), whereIn = document.getElementById("bk-where"), totalEl = document.getElementById("bk-total");
  var NAMES = {
    en: { thai: "Traditional Thai massage", oil: "Oil & aromatherapy massage", foot: "Foot reflexology", neck: "Back, neck & shoulders" },
    th: { thai: "นวดแผนไทย", oil: "นวดน้ำมันอโรมา", foot: "นวดฝ่าเท้า", neck: "นวดหลัง คอ บ่า ไหล่" }
  };
  function val(name) { var r = form.querySelector('input[name="' + name + '"]:checked'); return r ? r.value : ""; }
  function baht(n) { return "฿" + Number(n).toLocaleString("en-US"); }
  function renderDur() {
    var svc = val("svc"), prev = val("dur"), list = P[svc] || {};
    var mins = Object.keys(list);
    durBox.innerHTML = "";
    mins.forEach(function (m, i) {
      var lab = document.createElement("label");
      var inp = document.createElement("input");
      inp.type = "radio"; inp.name = "dur"; inp.value = m;
      inp.checked = prev ? prev === m : i === 0;
      var sp = document.createElement("span"); sp.textContent = m + " " + t("min");
      lab.appendChild(inp); lab.appendChild(sp); durBox.appendChild(lab);
    });
    if (!durBox.querySelector("input:checked") && durBox.querySelector("input")) durBox.querySelector("input").checked = true;
  }
  function total() {
    var svc = val("svc"), d = val("dur"), n = +val("ppl") || 1, p = (P[svc] || {})[d] || 0;
    totalEl.textContent = baht(p * n);
    return p * n;
  }
  form.addEventListener("change", function (e) {
    if (e.target.name === "svc") renderDur();
    if (e.target.name === "when") { timeIn.hidden = val("when") !== "time"; if (!timeIn.hidden) timeIn.focus(); }
    total();
  });
  form.addEventListener("submit", function (e) {
    e.preventDefault();
    var svc = val("svc"), d = val("dur"), n = +val("ppl") || 1, sum = total();
    var when = val("when") === "time" && timeIn.value.trim() ? timeIn.value.trim() : "ASAP";
    var whenTh = when === "ASAP" ? "เร็วที่สุด" : when;
    var where = whereIn.value.trim() || "(I will send it)";
    var whereTh = whereIn.value.trim() || "(จะส่งให้ทีหลัง)";
    var msg = [
      "Hello Sabai Room! I'd like to book:",
      "• " + NAMES.en[svc] + ", " + d + " min, " + n + (n > 1 ? " people" : " person") + " — " + baht(sum),
      "• When: " + when,
      "• Where: " + where,
      lang !== "en" ? "• My language: " + (document.querySelector('[data-lang="' + lang + '"]') || {}).textContent : "",
      "",
      "— ภาษาไทย —",
      "จองนวด: " + NAMES.th[svc] + " " + d + " นาที " + n + " ท่าน รวม " + sum.toLocaleString("en-US") + " บาท",
      "เวลา: " + whenTh,
      "สถานที่: " + whereTh
    ].filter(function (x, i) { return x !== "" || i === 5; }).join("\n");
    window.open(waBase + "?text=" + encodeURIComponent(msg), "_blank", "noopener");
  });
  document.querySelectorAll("[data-book]").forEach(function (b) {
    b.addEventListener("click", function () {
      var r = form.querySelector('input[name="svc"][value="' + b.getAttribute("data-book") + '"]');
      if (r) { r.checked = true; renderDur(); total(); }
      document.getElementById("book").scrollIntoView({ behavior: reduce ? "auto" : "smooth", block: "start" });
    });
  });

  /* ---------- scroll effects ---------- */
  var top = document.querySelector(".top"), hero = document.querySelector(".hero");
  var hanger = document.querySelector(".hanger"), dock = document.getElementById("dock");
  var bandImg = document.querySelector(".band__bg img"), band = document.querySelector(".band");
  var finalSec = document.querySelector(".final");
  var ticking = false;
  function onScroll() {
    ticking = false;
    var y = window.scrollY, h = hero.offsetHeight;
    top.classList.toggle("is-solid", y > 40);
    hanger.classList.toggle("is-flipped", y > h * 0.28);
    var fr = finalSec.getBoundingClientRect();
    dock.classList.toggle("is-on", y > h * 0.7 && fr.top > window.innerHeight * 0.6);
    if (!reduce && bandImg && window.innerWidth > 760) {
      var r = band.getBoundingClientRect();
      if (r.bottom > 0 && r.top < window.innerHeight) {
        var p = (r.top + r.height) / (window.innerHeight + r.height); // 1 → 0
        bandImg.style.transform = "translate3d(0," + ((p - 0.5) * -14).toFixed(2) + "%,0)";
      }
    }
  }
  window.addEventListener("scroll", function () { if (!ticking) { ticking = true; requestAnimationFrame(onScroll); } }, { passive: true });
  window.addEventListener("resize", onScroll);

  /* reveals: hidden state only once IntersectionObserver is confirmed */
  if ("IntersectionObserver" in window && !reduce) {
    root.classList.add("rv");
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (en) { if (en.isIntersecting) { en.target.classList.add("in"); io.unobserve(en.target); } });
    }, { rootMargin: "0px 0px -8% 0px", threshold: 0.08 });
    document.querySelectorAll(".reveal").forEach(function (el) { io.observe(el); });
    setTimeout(function () { document.querySelectorAll(".reveal:not(.in)").forEach(function (el) { if (el.getBoundingClientRect().top < window.innerHeight) el.classList.add("in"); }); }, 1500);
  }

  /* old ?lang= links and first visits in a supported language land on the matching page */
  var q = null; try { q = new URLSearchParams(location.search).get("lang"); } catch (e) {}
  var stored = null; try { stored = localStorage.getItem("sabaiLang"); } catch (e) {}
  if (q && LANGS.indexOf(q) > -1 && q !== PAGE) { go(q); return; }
  if (!q && PAGE === "en" && !stored) {
    var nav = (navigator.language || "en").toLowerCase().slice(0, 2);
    if (nav !== "en" && LANGS.indexOf(nav) > -1) { go(nav); return; }
  }
  apply(PAGE);
  onScroll();
})();
