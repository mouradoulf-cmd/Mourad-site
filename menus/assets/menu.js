/* NM Studio · QR menu "La carta" — shared by every restaurant in /menus/<slug>/.
 * Content: window.NM_MENU (menus/<slug>/menu.js). Opening screen (photo + language), chapters with large dish
 * photos, a detail sheet per dish, an allergy filter, and "my selection" that the guest shows to the waiter in the
 * restaurant's own language (no order is sent anywhere). Subscription: menus/abonnements.json, fetched fresh on
 * every open so "paid"/"paused" takes effect right away; if it can't be read (offline) the menu stays open.
 * Preview the paused screen with ?apercu=pause. On a demo menu, ?shop=<name> shows the prospect's own shop name
 * (sales visit: the owner scans and sees "their" menu; the "sample menu" label stays). */
(function () {
  "use strict";
  var M = window.NM_MENU;
  if (!M) return;
  var root = document.getElementById("menu");
  if (M.noPrice) document.documentElement.classList.add("no-price");
  var shop = M.demo && (new URLSearchParams(location.search).get("shop") || "").trim().slice(0, 40);
  if (shop) { M.name = M.wordmark = shop; M.wordmarkSub = ""; M.tagline = { en: "" }; }
  var LN = { th: "ไทย", en: "English", zh: "简体中文", zt: "繁體中文", ru: "Русский", fr: "Français", it: "Italiano", de: "Deutsch", ja: "日本語", ko: "한국어", hi: "हिन्दी", ar: "العربية", ms: "Melayu", id: "Indonesia", lo: "ລາວ", vi: "Tiếng Việt", km: "ខ្មែរ", fil: "Filipino", he: "עברית", es: "Español" };
  // Language flags: SVG from flag-icons (MIT, menus/assets/flags/) so they look the same on every phone.
  var FLAG_DIR = (document.currentScript && document.currentScript.src) ? new URL("flags/", document.currentScript.src).href : "../assets/flags/";
  var FC = { th: "th", en: "gb", zh: "cn", zt: "tw", ru: "ru", fr: "fr", it: "it", de: "de", ja: "jp", ko: "kr", hi: "in", ar: "ae", ms: "my", id: "id", lo: "la", vi: "vn", km: "kh", fil: "ph", he: "il", es: "es" };
  function flag(l, cls) { return FC[l] ? '<img class="flag' + (cls ? " " + cls : "") + '" src="' + FLAG_DIR + FC[l] + '.svg" alt="" width="24" height="18" decoding="async">' : ""; }
  var LS = { th: "ไทย", en: "EN", zh: "简", zt: "繁", ru: "RU", fr: "FR", it: "IT", de: "DE", ja: "日本", ko: "한국", hi: "हिन्दी", ar: "عربي", ms: "MS", id: "ID", lo: "ລາວ", vi: "VI", km: "ខ្មែរ", fil: "FIL", he: "עברית", es: "ES" };
  //            th, en, zh, ru, fr, it
  var U = (function (o) { var r = {}, k = ["th", "en", "zh", "ru", "fr", "it"]; Object.keys(o).forEach(function (n) { r[n] = {}; k.forEach(function (l, i) { r[n][l] = o[n][i]; }); }); return r; })({
    choose: ["เลือกภาษา", "Choose your language", "选择语言", "Выберите язык", "Choisissez votre langue", "Scegliete la lingua"],
    cue: ["เมนูจะเปิดในภาษาของคุณ", "The menu opens in your language", "菜单将以您的语言打开", "Меню откроется на вашем языке", "La carte s’ouvre dans votre langue", "Il menù si apre nella vostra lingua"],
    see: ["ดูจาน", "See the dish", "查看菜品", "Посмотреть", "Voir le plat", "Vedi il piatto"],
    add: ["เพิ่มในรายการของฉัน", "Add to my selection", "加入我的选择", "В мой выбор", "Ajouter à ma sélection", "Aggiungi alla selezione"],
    added: ["เพิ่มแล้ว", "Added to your selection", "已加入", "Добавлено", "Ajouté à votre sélection", "Aggiunto"],
    sel: ["รายการของฉัน", "My selection", "我的选择", "Мой выбор", "Ma sélection", "La mia selezione"],
    view: ["ดู", "View", "查看", "Открыть", "Voir", "Vedi"],
    dishes: ["รายการ", "dishes", "道菜", "блюд", "plats", "piatti"],
    show: ["แสดงให้พนักงานดู", "Show the waiter", "给服务员看", "Показать официанту", "Montrer au serveur", "Mostra al cameriere"],
    clear: ["ล้าง", "Clear", "清空", "Очистить", "Vider", "Svuota"],
    empty: ["แตะ + ที่จานเพื่อเพิ่มที่นี่", "Tap + on a dish to add it here.", "点击菜品上的 + 即可加入。", "Нажмите + у блюда, чтобы добавить его сюда.", "Touchez + sur un plat pour l’ajouter ici.", "Toccate + su un piatto per aggiungerlo qui."],
    selnote: ["นี่ไม่ใช่การสั่งอาหาร แค่แสดงหน้าจอนี้ให้พนักงานดู", "This is not an order — simply show this screen to your waiter.", "这不是下单，只需把此页面给服务员看。", "Это не заказ — просто покажите экран официанту.", "Ce n’est pas une commande : montrez simplement cet écran au serveur.", "Non è un ordine: mostrate questa schermata al cameriere."],
    waiter: ["สำหรับพนักงาน", "For the waiter", "给服务员", "Для официанта", "Pour le serveur", "Per il cameriere"],
    wtitle: ["ลูกค้าขอสั่งรายการนี้ค่ะ", "The guest would like to order", "客人想点以下菜品", "Гость хотел бы заказать", "Le client souhaite commander", "Il cliente desidera ordinare"],
    wsub: ["รายการเดียวกันสำหรับคุณและพนักงาน", "The same list for you and for the staff", "您和服务员看到的是同一份清单", "Один и тот же список для вас и для официанта", "La même liste pour vous et pour le serveur", "La stessa lista per voi e per il cameriere"],
    wstaff: ["ลูกค้าเลือกจากเมนู QR กรุณารับออเดอร์ตามปกติค่ะ", "Chosen from the QR menu — please take the order as usual.", "客人从二维码菜单中选择，请照常点单。", "Выбрано в QR-меню — примите заказ как обычно.", "Choisi sur le menu QR : prenez la commande comme d’habitude.", "Scelto dal menù QR: prendete l’ordine come al solito."],
    walg: ["ลูกค้าแพ้อาหาร", "Food allergies", "食物过敏", "Пищевая аллергия", "Allergies alimentaires", "Allergie alimentari"],
    turn: ["หมุนให้พนักงาน", "Turn", "转给服务员看", "Повернуть", "Tourner l’écran", "Gira lo schermo"],
    back: ["กลับ", "Back", "返回", "Назад", "Retour", "Indietro"],
    total: ["รวม", "Total", "合计", "Итого", "Total", "Totale"],
    al: ["ภูมิแพ้", "Allergies", "过敏", "Аллергии", "Allergies", "Allergie"],
    alt: ["คุณแพ้อะไรบ้าง?", "Any allergies?", "您对什么过敏？", "Есть аллергия?", "Des allergies ?", "Avete allergie?"],
    als: ["จานที่มีส่วนผสมนี้จะถูกทำให้จางลง", "Dishes that contain them will fade out.", "含有这些成分的菜品会变暗。", "Блюда с ними станут бледнее.", "Les plats qui en contiennent s’effacent.", "I piatti che li contengono si attenuano."],
    alf: ["ข้อมูลจากร้าน กรุณายืนยันกับพนักงานทุกครั้ง", "Information from the restaurant — always confirm with our staff.", "信息由餐厅提供，请务必与服务员确认。", "Данные ресторана — всегда уточняйте у персонала.", "Informations du restaurant : confirmez toujours avec notre équipe.", "Informazioni del ristorante: confermate sempre con il personale."],
    alb: ["จานที่มีสารก่อภูมิแพ้ของคุณถูกทำให้จางลง กรุณายืนยันกับพนักงาน", "Dishes with your allergens are faded — please confirm with our staff.", "含有您过敏原的菜品已变暗，请与服务员确认。", "Блюда с вашими аллергенами приглушены — уточните у персонала.", "Les plats avec vos allergènes sont estompés : confirmez avec notre équipe.", "I piatti con i vostri allergeni sono attenuati: confermate con il personale."],
    done: ["เสร็จ", "Done", "完成", "Готово", "Terminé", "Fatto"],
    reset: ["ล้าง", "Reset", "重置", "Сбросить", "Effacer", "Azzera"],
    contains: ["มี", "Contains", "含", "Содержит", "Contient", "Contiene"],
    alls: ["สารก่อภูมิแพ้", "Allergens", "过敏原", "Аллергены", "Allergènes", "Allergeni"],
    menu: ["เมนู", "Menu", "菜单", "Меню", "La carte", "Il menù"],
    lang: ["ภาษา", "Language", "语言", "Язык", "Langue", "Lingua"],
    enjoy: ["ทานให้อร่อยนะคะ", "Enjoy your meal", "用餐愉快", "Приятного аппетита", "Bon appétit", "Buon appetito"],
    ask: ["แพ้อาหาร? แจ้งพนักงานของเราได้เลย", "Food allergy? Just tell our staff.", "如有食物过敏，请告知服务员。", "Есть аллергия? Скажите официанту.", "Une allergie ? Dites-le simplement à notre équipe.", "Allergie? Chiedete pure al nostro staff."],
    orig: ["ชื่อเดิม", "Original name", "原名", "Оригинал", "Nom d’origine", "Nome originale"],
    paused: ["เมนูออนไลน์กำลังปรับปรุง", "Our online menu is being updated", "我们的电子菜单正在更新", "Наше онлайн-меню обновляется", "Notre menu en ligne est en cours de mise à jour", "Il nostro menù online è in aggiornamento"],
    spice: ["ระดับความเผ็ด", "How spicy?", "辣度", "Насколько остро?", "Quel piquant ?", "Quanto piccante?"],
    s0: ["ไม่เผ็ด", "Not spicy", "不辣", "Не остро", "Pas épicé", "Non piccante"],
    s1: ["เผ็ดน้อย", "A little spicy", "微辣", "Слегка остро", "Un peu épicé", "Poco piccante"],
    s2: ["เผ็ดกลาง", "Medium", "中辣", "Средне", "Moyen", "Medio"],
    s3: ["เผ็ดมาก", "Very spicy", "特辣", "Очень остро", "Très épicé", "Molto piccante"],
    spiceq: ["ทุกจานในรายการนี้", "For every dish in this list", "适用于清单中所有菜品", "Для всех блюд в списке", "Pour tous les plats de la liste", "Per tutti i piatti della lista"],
    demo: ["ตัวอย่างเมนู", "Demo menu", "示例菜单", "Пример меню", "Menu d’exemple", "Menù di esempio"],
    paused2: ["ขออภัยในความไม่สะดวก กรุณาขอเมนูจากพนักงานได้เลยค่ะ", "Sorry for the inconvenience — please ask our staff for the menu.", "抱歉给您带来不便，请向服务员索取菜单。", "Извините за неудобство — попросите меню у официанта.", "Désolés pour le désagrément : demandez la carte à notre équipe.", "Ci scusiamo: chiedete pure il menù al nostro staff."]
  });
  // Korean (Pattaya has many Korean visitors)
  var KO = { choose: "언어를 선택하세요", cue: "메뉴가 선택한 언어로 열립니다", see: "메뉴 보기", add: "내 선택에 추가", added: "추가되었습니다", sel: "내 선택", view: "보기", dishes: "개",
    show: "직원에게 보여주기", clear: "비우기", empty: "메뉴의 + 를 눌러 여기에 추가하세요.", selnote: "주문이 아닙니다. 이 화면을 직원에게 보여주세요.", waiter: "직원용",
    wtitle: "손님이 주문하고 싶은 메뉴", wsub: "손님과 직원이 같은 목록을 봅니다", wstaff: "QR 메뉴에서 선택했습니다. 평소처럼 주문을 받아 주세요.", walg: "음식 알레르기",
    turn: "화면 돌리기", back: "돌아가기", total: "합계", al: "알레르기", alt: "알레르기가 있으신가요?", als: "해당 재료가 들어간 메뉴는 흐리게 표시됩니다.",
    alf: "식당 제공 정보입니다. 꼭 직원에게 확인하세요.", alb: "알레르기 재료가 든 메뉴는 흐리게 표시됩니다. 직원에게 확인하세요.", done: "완료", reset: "초기화",
    contains: "포함", alls: "알레르기 유발 성분", menu: "메뉴", lang: "언어", enjoy: "맛있게 드세요", ask: "음식 알레르기가 있으면 직원에게 말씀해 주세요.", orig: "원래 이름",
    paused: "온라인 메뉴를 업데이트하고 있습니다", paused2: "불편을 드려 죄송합니다. 직원에게 메뉴를 요청해 주세요.",
    spice: "맵기", s0: "안 맵게", s1: "조금 맵게", s2: "보통", s3: "아주 맵게", spiceq: "목록의 모든 메뉴에 적용", demo: "예시 메뉴" };
  Object.keys(KO).forEach(function (k) { if (U[k]) U[k].ko = KO[k]; });
  // Language pack for the other 10 languages (menus/assets/i18n-extra.js, loaded before this file by the menus that offer them)
  var X = window.NM_I18N_X || { ui: {}, tap: {} };
  Object.keys(X.ui).forEach(function (l) { Object.keys(X.ui[l]).forEach(function (k) { if (!U[k]) U[k] = {}; U[k][l] = X.ui[l][k]; }); });
  // Hindi, Arabic, German (Pattaya's Indian, Gulf and German visitors)
  var HI = { choose: "अपनी भाषा चुनें", cue: "मेनू आपकी भाषा में खुलेगा", see: "डिश देखें", add: "मेरी पसंद में जोड़ें", added: "आपकी पसंद में जोड़ा गया", sel: "मेरी पसंद", view: "देखें", dishes: "डिश",
    show: "वेटर को दिखाएँ", clear: "हटाएँ", empty: "किसी डिश पर + दबाकर उसे यहाँ जोड़ें।", selnote: "यह ऑर्डर नहीं है — बस यह स्क्रीन वेटर को दिखाएँ।", waiter: "वेटर के लिए",
    wtitle: "मेहमान यह ऑर्डर करना चाहते हैं", wsub: "आपके और स्टाफ़ के लिए एक ही सूची", wstaff: "QR मेनू से चुना गया — कृपया हमेशा की तरह ऑर्डर लें।", walg: "खाने से एलर्जी",
    turn: "स्क्रीन घुमाएँ", back: "वापस", total: "कुल", al: "एलर्जी", alt: "कोई एलर्जी?", als: "जिन डिश में ये हैं, वे धुंधली दिखेंगी।",
    alf: "यह जानकारी रेस्टोरेंट की है — हमेशा हमारे स्टाफ़ से पुष्टि करें।", alb: "आपकी एलर्जी वाली डिश धुंधली दिखाई गई हैं — कृपया स्टाफ़ से पुष्टि करें।", done: "हो गया", reset: "रीसेट",
    contains: "इसमें है", alls: "एलर्जन", menu: "मेनू", lang: "भाषा", enjoy: "खाने का आनंद लें", ask: "खाने से एलर्जी? बस हमारे स्टाफ़ को बताइए।", orig: "मूल नाम",
    paused: "हमारा ऑनलाइन मेनू अपडेट हो रहा है", paused2: "असुविधा के लिए खेद है — कृपया स्टाफ़ से मेनू माँगें।",
    spice: "कितना तीखा?", s0: "बिना तीखा", s1: "थोड़ा तीखा", s2: "मध्यम", s3: "बहुत तीखा", spiceq: "सूची की सभी डिश के लिए", demo: "डेमो मेनू" };
  var AR = { choose: "اختر لغتك", cue: "ستُفتح القائمة بلغتك", see: "عرض الطبق", add: "أضف إلى اختياري", added: "أُضيف إلى اختيارك", sel: "اختياري", view: "عرض", dishes: "أطباق",
    show: "أرِ النادل", clear: "مسح", empty: "اضغط + على أي طبق لإضافته هنا.", selnote: "هذا ليس طلبًا — فقط أرِ هذه الشاشة للنادل.", waiter: "للنادل",
    wtitle: "يرغب الضيف في طلب", wsub: "القائمة نفسها لك وللموظفين", wstaff: "تم الاختيار من قائمة QR — يُرجى أخذ الطلب كالمعتاد.", walg: "حساسية من الطعام",
    turn: "اقلب الشاشة", back: "رجوع", total: "المجموع", al: "الحساسية", alt: "هل لديك حساسية؟", als: "ستظهر الأطباق التي تحتوي عليها باهتة.",
    alf: "معلومات مقدَّمة من المطعم — تأكّد دائمًا مع موظفينا.", alb: "الأطباق التي تحتوي على مسبّبات الحساسية لديك باهتة — يُرجى التأكد مع الموظفين.", done: "تم", reset: "إعادة ضبط",
    contains: "يحتوي على", alls: "مسبّبات الحساسية", menu: "القائمة", lang: "اللغة", enjoy: "بالهناء والشفاء", ask: "حساسية من طعام ما؟ أخبر موظفينا ببساطة.", orig: "الاسم الأصلي",
    paused: "قائمتنا الإلكترونية قيد التحديث", paused2: "نعتذر عن الإزعاج — يُرجى طلب القائمة من موظفينا.",
    spice: "درجة الحرارة؟", s0: "بدون حار", s1: "حار قليلًا", s2: "متوسط", s3: "حار جدًا", spiceq: "لكل الأطباق في القائمة", demo: "قائمة تجريبية" };
  var DE = { choose: "Sprache wählen", cue: "Die Karte öffnet sich in Ihrer Sprache", see: "Gericht ansehen", add: "Zu meiner Auswahl", added: "Zu Ihrer Auswahl hinzugefügt", sel: "Meine Auswahl", view: "Ansehen", dishes: "Gerichte",
    show: "Dem Kellner zeigen", clear: "Leeren", empty: "Tippen Sie bei einem Gericht auf +, um es hier hinzuzufügen.", selnote: "Das ist keine Bestellung – zeigen Sie diesen Bildschirm einfach dem Kellner.", waiter: "Für den Kellner",
    wtitle: "Der Gast möchte bestellen", wsub: "Dieselbe Liste für Sie und das Personal", wstaff: "Aus der QR-Karte gewählt – bitte wie gewohnt die Bestellung aufnehmen.", walg: "Lebensmittelallergien",
    turn: "Bildschirm drehen", back: "Zurück", total: "Summe", al: "Allergien", alt: "Allergien?", als: "Gerichte, die sie enthalten, werden blasser.",
    alf: "Angaben des Restaurants – bitte immer beim Personal nachfragen.", alb: "Gerichte mit Ihren Allergenen sind blasser – bitte beim Personal nachfragen.", done: "Fertig", reset: "Zurücksetzen",
    contains: "Enthält", alls: "Allergene", menu: "Speisekarte", lang: "Sprache", enjoy: "Guten Appetit", ask: "Lebensmittelallergie? Sagen Sie es einfach unserem Team.", orig: "Originalname",
    paused: "Unsere Online-Karte wird gerade aktualisiert", paused2: "Entschuldigen Sie die Unannehmlichkeit – fragen Sie bitte unser Personal nach der Karte.",
    spice: "Wie scharf?", s0: "Nicht scharf", s1: "Leicht scharf", s2: "Mittel", s3: "Sehr scharf", spiceq: "Für alle Gerichte der Liste", demo: "Beispielkarte" };
  [["hi", HI], ["ar", AR], ["de", DE]].forEach(function (x) { Object.keys(x[1]).forEach(function (k) { if (U[k]) U[k][x[0]] = x[1][k]; }); });
  // fonts for scripts the menu fonts do not cover, loaded only when that language is chosen
  var FONT = { hi: "Noto+Sans+Devanagari:wght@400;500;600", ar: "Noto+Naskh+Arabic:wght@400;500;600", ja: "Noto+Sans+JP:wght@400;500;600", zt: "Noto+Sans+TC:wght@400;500;600", km: "Noto+Sans+Khmer:wght@400;500;600", lo: "Noto+Sans+Lao:wght@400;500;600", he: "Noto+Sans+Hebrew:wght@400;500;600" };
  function needFont(l) {
    if (!FONT[l] || document.getElementById("nmf-" + l)) return;
    var k = document.createElement("link"); k.id = "nmf-" + l; k.rel = "stylesheet";
    k.href = "https://fonts.googleapis.com/css2?family=" + FONT[l] + "&display=swap"; document.head.appendChild(k);
  }
  var HTMLANG = { zh: "zh-Hans", zt: "zh-Hant" }, RTL = { ar: 1, he: 1 };
  // the language names of non-Latin scripts must render even before their language is chosen: one tiny subset request
  (function () {
    var all = Object.keys(LN).map(function (k) { return LN[k]; }).join(""), have = langs && langs.length > 12;
    if (!M.langs || M.langs.length < 12) return;
    var k = document.createElement("link"); k.rel = "stylesheet";
    k.href = "https://fonts.googleapis.com/css2?family=Noto+Sans+Khmer:wght@400&family=Noto+Sans+Lao:wght@400&family=Noto+Sans+Hebrew:wght@400&family=Noto+Sans+JP:wght@400&family=Noto+Sans+TC:wght@400&family=Noto+Sans+Devanagari:wght@400&family=Noto+Naskh+Arabic:wght@400&display=swap&text=" + encodeURIComponent(all);
    document.head.appendChild(k);
  })();
  function setLang(l) { document.documentElement.lang = HTMLANG[l] || l; document.documentElement.dir = RTL[l] ? "rtl" : "ltr"; needFont(l); }
  var AI = ["🌾", "🦐", "🥚", "🐟", "🥜", "🫘", "🥛", "🌰", "🥬", "🟡", "⚪", "🍷", "🌸", "🦑"];
  /* "Touch a dish to see it": hint line + zoom badge on every photo (switched on per menu with "tapHint": true) */
  var TAP = { th: "แตะที่จานอาหารเพื่อดูรูปใหญ่", en: "Touch a dish to see it up close", zh: "点按菜品查看大图", ru: "Нажмите на блюдо, чтобы рассмотреть его", ko: "메뉴를 눌러 크게 보세요", hi: "डिश पर टैप करके बड़ी फ़ोटो देखें", ar: "المس الطبق لرؤيته بوضوح", de: "Gericht antippen, um es groß zu sehen", fr: "Touchez un plat pour le voir en grand", it: "Tocca un piatto per vederlo da vicino" };
  Object.keys(X.tap || {}).forEach(function (l) { TAP[l] = X.tap[l]; });
  var TAPICO = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="10.5" cy="10.5" r="6"/><path d="M15 15l5 5M10.5 8v5M8 10.5h5"/></svg>';
  var TAPHAND = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 11V5.5a1.5 1.5 0 013 0V10m0 0V8.5a1.5 1.5 0 013 0V11m0 0v-.5a1.5 1.5 0 013 0V15a6 6 0 01-6 6h-1.5a6 6 0 01-4.7-2.3L4 15.5a1.6 1.6 0 012.4-2L9 15.5V11z"/></svg>';
  function tapSeen() { try { return store.get("nm-tap-seen") === "1"; } catch (e) { return false; } }
  function markTap() { try { store.set("nm-tap-seen", "1"); } catch (e) {} document.body.classList.remove("tap-on"); var el = document.getElementById("tap"); if (el) el.remove(); }
  var ICO = {
    plus: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 5v14M5 12h14"/></svg>',
    x: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M6 6l12 12M18 6L6 18"/></svg>',
    shield: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7"><path d="M12 3l7 3v5c0 4.6-3 8.4-7 10-4-1.6-7-5.4-7-10V6z"/><path d="M9 12l2 2 4-4"/></svg>',
    arrow: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M5 12h14M13 6l6 6-6 6"/></svg>',
    eye: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/></svg>',
    cam: '<svg viewBox="0 0 24 24" width="11" height="11" fill="none" stroke="currentColor" stroke-width="2"><path d="M4 8h3l2-3h6l2 3h3v11H4z"/><circle cx="12" cy="13" r="3.5"/></svg>'
  };

  var store = { get: function (k) { try { return localStorage.getItem(k); } catch (e) { return null; } },
                set: function (k, v) { try { localStorage.setItem(k, v); } catch (e) {} } };
  var langs = M.langs, ol = M.origLang || M.defaultLang || langs[0];
  var LK = M.forceDefaultLang ? "nm-menu-lang-" + M.slug : "nm-menu-lang"; // owner-facing demos: open in the venue's own language first
  var qLang = new URLSearchParams(location.search).get("lang");
  var suggested = (function () {
    if (M.forceDefaultLang) return M.defaultLang || langs[0];
    var navs = navigator.languages || [navigator.language || ""];
    for (var i = 0; i < navs.length; i++) {
      var full = String(navs[i]).toLowerCase(), l = full.slice(0, 2);
      if (/^zh-(tw|hk|mo|hant)/.test(full) && langs.indexOf("zt") > -1) return "zt";
      if (l === "tl" || full.slice(0, 3) === "fil") l = "fil"; else if (l === "iw") l = "he"; else if (l === "no" || l === "nb") l = "en";
      if (langs.indexOf(l) > -1) return l;
    }
    return M.defaultLang || langs[0];
  })();
  var lang = (qLang && langs.indexOf(qLang) > -1) ? qLang : (langs.indexOf(store.get(LK)) > -1 ? store.get(LK) : suggested);
  var KEY = "nm-menu-" + M.slug;
  var sel = {}; try { sel = JSON.parse(store.get(KEY + "-sel") || "{}") || {}; } catch (e) { sel = {}; }
  var alg = []; try { alg = JSON.parse(store.get(KEY + "-alg") || "[]") || []; } catch (e) { alg = []; }
  var byId = {}; M.sections.forEach(function (s, si) { s.items.forEach(function (d) { d._s = si; byId[d.id] = d; }); });

  function tr(o, l) { return o == null ? "" : typeof o === "string" ? o : (o[l || lang] || o.en || o[ol] || ""); }
  function t(k) { return tr(U[k]); }
  function esc(s) { return String(s == null ? "" : s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
  function num(p) { return parseFloat(String(p).replace(",", ".")) || 0; }
  function money(v) {
    var s = (Math.round(v * 100) / 100).toFixed(v % 1 ? 2 : 0);
    if (M.currency === "€") s = s.replace(".", ",");
    return "\u2066" + (M.currency === "฿" ? s + " ฿" : s + " " + M.currency) + "\u2069";
  }
  // wrapped in a left-to-right isolate so "60 ฿" never turns into "฿ 60" inside Arabic text
  function price(p) { if (p === "" || p == null) return "\u2013"; return "\u2066" + (M.currency === "฿" ? p + " ฿" : p + " " + M.currency) + "\u2069"; }
  function aname(n) { var a = M.allergens && (M.allergens[lang] || M.allergens.en); return a ? a[n - 1] : n; }
  function img(base, w) { return M.photoOne ? base + ".webp" : base + "-" + w + ".webp"; }
  // photoHD: graded 4K-sourced photos in two crops: portrait 4:5 for the cards (-c-800/-c-1200), landscape 4:3 for the dish sheet (-w-1280/-w-2048)
  function cardPic(d, only) {
    if (!M.photoHD) return '<img src="' + img(d.img, 640) + '" srcset="' + img(d.img, 640) + " 640w, " + img(d.img, 1280) + ' 1280w" sizes="(min-width:760px) 340px, 80vw" alt="" loading="lazy" decoding="async">';
    var c = d.img + "-c-800.webp 800w, " + d.img + "-c-1200.webp 1200w", w = d.img + "-w-1280.webp 1280w, " + d.img + "-w-2048.webp 2048w";
    return "<picture>" + (only ? '<source media="(min-width:760px)" srcset="' + w + '" sizes="680px">' : "") +
      '<img src="' + d.img + '-c-800.webp" srcset="' + c + '" sizes="(min-width:760px) 340px, 80vw" alt="" loading="lazy" decoding="async"></picture>';
  }
  // square thumbnail in the dish row (the 4:5 card crop, centred)
  function thumb(d) {
    // HD menus: the card photo is the sharp 4:3 file (1280/2048 px) so phones with 3x screens are not served a 800 px crop
    if (M.cards && M.photoHD && M.plus && M.plus.atelier) return '<span class="dish__ph"><img src="' + d.img + '-c-800.webp" srcset="' + d.img + "-c-800.webp 800w, " + d.img + '-c-1200.webp 1200w" sizes="(min-width:1180px) 400px, (min-width:760px) 46vw, 100vw" alt="" width="800" height="1000" loading="lazy" decoding="async">' + "</span>";
    if (M.cards && M.photoHD) return '<span class="dish__ph"><img src="' + d.img + '-w-1280.webp" srcset="' + d.img + "-w-1280.webp 1280w, " + d.img + '-w-2048.webp 2048w" sizes="(min-width:760px) 360px, calc(100vw - 56px)" alt="" width="800" height="600" loading="lazy" decoding="async">' + (M.tapHint ? '<i class="dish__zoom" aria-hidden="true">' + TAPICO + "</i>" : "") + "</span>";
    var src = M.cards ? d.img + "-m.webp" : M.photoHD ? d.img + "-c-800.webp" : (M.thumbs ? d.img + "-t.webp" : img(d.img, 640));
    return '<span class="dish__ph"><img src="' + src + '" alt="" width="' + (M.cards ? 800 : 96) + '" height="' + (M.cards ? 600 : 96) + '" loading="lazy" decoding="async">' + (M.tapHint ? '<i class="dish__zoom" aria-hidden="true">' + TAPICO + "</i>" : "") + "</span>";
  }
  function sheetPic(d) {
    if (!M.photoHD) return '<img src="' + img(d.img, 1280) + '" alt="' + esc(title(d)) + '">';
    return '<img src="' + d.img + '-w-1280.webp" srcset="' + d.img + "-w-1280.webp 1280w, " + d.img + '-w-2048.webp 2048w" sizes="(min-width:760px) 560px, 100vw" alt="' + esc(title(d)) + '">';
  }
  // Menus written in Thai script: tourists read the dish name in their own language first, the Thai name below.
  function title(d) { return M.localTitles && lang !== ol && d.sn && d.sn[lang] ? d.sn[lang] : d.n; }
  function sub(d) { return title(d) !== d.n ? d.n : ""; }
  function hot(d) { return d.hot ? '<span class="chip hot" title="' + d.hot + '/3">' + new Array(d.hot + 1).join("🌶️") + "</span>" : ""; }
  var spice = store.get(KEY + "-spice");
  function hits(d) { return (d.a || []).filter(function (n) { return alg.indexOf(n) > -1; }); }
  function desc(d) { var x = d.d && (d.d[lang] || (lang === ol ? "" : d.d.en)); return x && x !== d.n ? x : ""; }
  if (M.theme) Object.keys(M.theme).forEach(function (k) { document.documentElement.style.setProperty("--" + k, M.theme[k]); });

  var svg = { logo: "", motif: "" };
  function get(u) { return u ? fetch(u).then(function (r) { return r.ok ? r.text() : ""; }).catch(function () { return ""; }) : Promise.resolve(""); }

  /* ─────────── page ─────────── */
  function render() {
    setLang(lang);
    document.title = M.name + " · " + t("menu");
    var h = [];
    h.push('<div class="grain" aria-hidden="true"></div>');
    // opening
    h.push('<section class="open' + (langs.length > 12 ? " open--many" : "") + '" id="top">');
    if (M.heroMobile) h.push('<div class="open__ph"><picture><source media="(max-width:760px)" srcset="' + M.heroMobile + '"><img src="' + M.heroWide + '" alt="" fetchpriority="high"></picture></div>');
    else if (M.hero) h.push('<div class="open__ph"><img src="' + img(M.hero, 1280) + '" srcset="' + img(M.hero, 640) + ' 640w, ' + img(M.hero, 1280) + ' 1280w" sizes="100vw" alt="" fetchpriority="high"></div>');
    h.push('<div class="open__top">' + (M.wordmark ? '<h1 class="open__word rise' + (M.wordmark.length > 12 ? " long" : "") + '" style="--d:.15s">' + esc(M.wordmark) + (M.wordmarkSub ? '<small lang="' + ol + '">' + esc(M.wordmarkSub) + "</small>" : "") + "</h1>" : svg.logo ? '<div class="open__logo rise" style="--d:.15s" role="img" aria-label="' + esc(M.name) + '">' + svg.logo + "</div>" : '<h1 class="open__name rise">' + esc(M.name) + "</h1>") +
      '<p class="open__tag rise" style="--d:.35s">' + esc(tr(M.tagline)) + "</p>" + (M.demo ? '<p class="demo rise" style="--d:.45s">' + esc(t("demo")) + "</p>" : "") + "</div>");
    if (langs.length > 12) {
      // many languages: no grid on the opening screen. The phone's language is already chosen; one button enters the menu,
      // and a small flag pill (top right) opens the full flag list.
      h.push('<button type="button" class="open__lang rise" style="--d:.5s" data-open="lang" aria-label="' + esc(t("lang")) + " · " + esc(LN[lang] || lang) + '">' + flag(lang, "round") + "<span>" + esc(LS[lang] || lang) + '</span><svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m6 9 6 6 6-6"/></svg></button>');
      h.push('<div class="open__bot"><button type="button" class="open__go rise" style="--d:.6s" data-pick="' + lang + '"><span>' + esc(t("menu")) + "</span>" + ICO.arrow + '</button><p class="open__cue rise" style="--d:.9s">' + esc(t("cue")) + "</p></div></section>");
    } else {
        h.push('<div class="open__bot"><p class="open__ask rise" style="--d:.55s">' + esc(t("choose")) + '</p><div class="langs' + (langs.length > 12 ? " many" : "") + '">' +
          langs.map(function (l, i) { return '<button type="button" class="rise' + (l === lang ? " sug" : "") + '" style="--d:' + (0.65 + i * 0.06).toFixed(2) + 's" data-pick="' + l + '" lang="' + l + '">' + flag(l) + "<span>" + (LN[l] || l) + "</span></button>"; }).join("") +
          '</div><p class="open__cue rise" style="--d:1.1s">' + esc(t("cue")) + "</p></div></section>");
    }
    // header
    h.push('<header class="hd" id="hd"><a class="hd__logo' + (svg.logo ? "" : " txt") + '" href="#top" aria-label="' + esc(M.name) + '">' + (svg.logo || esc(M.wordmark || M.name)) + "</a>" +
      '<button class="hd__ch" type="button" id="hdch" aria-label="' + esc(t("menu")) + '"><small></small><span></span></button>' +
      '<div class="hd__r"><button class="ib lb" type="button" data-open="lang" aria-label="' + esc(t("lang")) + " · " + (LN[lang] || lang) + '">' + flag(lang, "round") + "<span>" + (LS[lang] || lang) + "</span>" + (langs.length > 12 ? '<svg viewBox="0 0 24 24" width="13" height="13" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m6 9 6 6 6-6"/></svg>' : "") + "</button>" +
      '<button class="ib" type="button" data-open="alg" aria-label="' + esc(t("al")) + '">' + ICO.shield + '<span class="n' + (alg.length ? " on" : "") + '" id="algn">' + alg.length + "</span></button></div>" +
      '<nav class="tabs" id="tabs" aria-label="' + esc(t("menu")) + '">' + M.sections.map(function (s, i) { return '<button type="button" data-go="' + s.id + '"' + (i ? "" : ' class="on"') + ">" + esc(tr(s.t)) + "</button>"; }).join("") + "</nav>" +
      '<i class="prog" id="prog"></i></header>');
    // chapters
    h.push("<main>");
    M.sections.forEach(function (s, si) {
      h.push('<section class="ch" id="' + s.id + '" data-i="' + si + '"><div class="wrap">');
      h.push('<header class="ch__h rv"><p class="ch__no">' + String(si + 1).padStart(2, "0") + " / " + String(M.sections.length).padStart(2, "0") + '</p><h2 class="ch__t">' + esc(tr(s.t)) + "</h2>" +
        (lang !== ol && s.t[ol] ? '<p class="ch__o" lang="' + ol + '">' + esc(s.t[ol]) + "</p>" : "") + "</header>");
      if (si === 0) h.push('<p class="alb">' + esc(t("alb")) + "</p>");
      if (si === 0 && M.tapHint && !tapSeen()) h.push('<p class="tap" id="tap" role="note"><span class="tap__i">' + TAPHAND + "</span><span>" + esc(tr(TAP)) + "</span></p>");
      h.push('<ul class="list">');
      s.items.forEach(function (d, i) { h.push(dishRow(d, i)); });
      h.push("</ul>");
      if (s.note && M.notes && M.notes[s.note]) h.push('<p class="note rv">' + esc(tr(M.notes[s.note])) + "</p>");
      h.push("</div></section>");
    });
    // end
    h.push('<section class="end"><div class="wrap" style="display:grid;gap:18px;justify-items:center">' + (svg.motif ? '<div class="end__mark" aria-hidden="true">' + svg.motif + "</div>" : "") +
      "<h2>" + esc(t("enjoy")) + "</h2>" +
      (M.extras || []).map(function (x) { return '<div class="xrow"><span>' + esc(tr(x.t)) + "</span><span>" + price(x.p) + "</span></div>"; }).join("") +
      "<p>" + esc(t("ask")) + '</p><p class="by"><a href="https://mouradoulf-cmd.github.io/Mourad-site/nm/" target="_blank" rel="noopener">Menu · NM Studio</a></p></div></section>');
    if (M.footnote) h.push('<p class="foot">' + esc(tr(M.footnote)) + "</p>");
    h.push("</main>");
    // selection bar, sheets, waiter
    h.push('<div class="bag" id="bag"><span class="bag__t"><b id="bagn"></b><span id="bagp"></span></span><button class="bag__go" type="button" data-open="sel">' + esc(t("view")) + " " + ICO.arrow.replace("<svg", '<svg width="15" height="15"') + "</button></div>");
    h.push('<div class="scrim" id="scrim"></div><div class="sheet" id="sheet" role="dialog" aria-modal="true" aria-label="' + esc(M.name) + '"><div class="sheet__grab" id="grab"></div><button class="sheet__x" type="button" data-close aria-label="' + esc(t("back")) + '">' + ICO.x + '</button><div class="sheet__body" id="sb"></div></div>');
    h.push('<div class="waiter" id="waiter" role="dialog" aria-modal="true" aria-label="' + esc(M.name) + '"><div class="waiter__in" id="wi"></div><div class="waiter__f"><button class="cta ghost" type="button" data-turn aria-pressed="false"><svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2"><path d="M4 12a8 8 0 0 1 14-5.3L20 9M20 4v5h-5M20 12a8 8 0 0 1-14 5.3L4 15M4 20v-5h5"/></svg><span>' + esc(t("turn")) + '</span></button><button class="cta" type="button" data-wclose>' + esc(t("back")) + "</button></div></div>");
    h.push('<div class="toast" id="toast" role="status"></div>');
    root.innerHTML = h.join("");
    wire();
    if (M.tapHint && !tapSeen()) document.body.classList.add("tap-on");
    applyAlg(); bagUpdate();
  }

  function dishRow(d, i) {
    var dd = desc(d), hs = hits(d), q = sel[d.id] || 0;
    return '<li class="dish rv' + (d.img ? " has-ph" : "") + (hs.length ? " off" : "") + '" data-row="' + d.id + '" style="--d:' + Math.min(i * 0.04, 0.2).toFixed(2) + 's">' +
      '<button class="dish__o" type="button" data-dish="' + d.id + '" aria-label="' + esc(title(d)) + '"></button>' +
      '<span class="dish__txt"><span class="dish__n">' + esc(title(d)) + (sub(d) ? '<small lang="' + ol + '">' + esc(sub(d)) + "</small>" : "") + "</span>" +
      (dd ? '<span class="dish__d">' + esc(dd) + "</span>" : "") +
      '<span class="dish__m"><span class="dish__p">' + price(d.p) + "</span>" + hot(d) +
      (hs.length ? '<span class="chip warn">' + esc(t("contains")) + " · " + hs.map(function (n) { return AI[n - 1]; }).join(" ") + "</span>" : "") + "</span></span>" +
      (d.img ? thumb(d) : "") +
      '<button class="add' + (q ? " on" : "") + '" type="button" data-add="' + d.id + '" aria-label="' + esc(t("add")) + '">' + ICO.plus + '<span class="q">' + (q || "") + "</span></button></li>";
  }

  /* ─────────── behaviour ─────────── */
  // chapters far from the screen can be rendered lazily (content-visibility), so their real position is only known once they have been laid out: after a jump, re-align a couple of times until the heading sits where it should
  function settleTo(tg) {
    var n = 0;
    (function again() {
      setTimeout(function () {
        var want = tg.getBoundingClientRect().top - (document.getElementById("hd").offsetHeight + 16);
        if (Math.abs(want) > 6) scrollTo({ top: scrollY + want, behavior: n === 0 ? "smooth" : "auto" });
        if (++n < 4) again();
      }, n === 0 ? 650 : 450);
    })();
  }
  // one idempotent way to centre the active tab: absolute target (not relative to the current position), and never re-issued while an animation to the same target is running — avoids the strip jittering left/right on iOS
  var lastCenter = 0, lastTarget = -1;
  function centerTab(nav, on, smooth) {
    var na = nav.getBoundingClientRect(), oa = on.getBoundingClientRect(), target = Math.round(nav.scrollLeft + (oa.left + oa.width / 2) - (na.left + na.width / 2));
    target = Math.max(0, Math.min(nav.scrollWidth - nav.clientWidth, target));
    if (Math.abs(target - nav.scrollLeft) < 3) { lastTarget = target; return; }
    if (smooth && target === lastTarget && Date.now() - lastCenter < 900) return;
    lastTarget = target; lastCenter = Date.now();
    nav.scrollTo({ left: target, behavior: smooth ? "smooth" : "auto" });
  }
  var cur = -1, spyFn;
  function wire() {
    var hd = document.getElementById("hd"), prog = document.getElementById("prog"), chs = [].slice.call(root.querySelectorAll(".ch")), hdch = document.getElementById("hdch");
    if (spyFn) removeEventListener("scroll", spyFn);
    cur = -1;
    spyFn = function () {
      var y = scrollY, H = innerHeight;
      hd.classList.toggle("on", y > H * 0.55);
      var max = document.documentElement.scrollHeight - H;
      prog.style.setProperty("--p", Math.max(0, Math.min(1, (y - H * 0.5) / Math.max(1, max - H * 0.5))).toFixed(3));
      var c = 0;
      var line = hd.offsetHeight + 24; chs.forEach(function (s, i) { if (s.getBoundingClientRect().top < line) c = i; });
      if (c !== cur) {
        cur = c;
        var s = M.sections[c];
        hdch.querySelector("small").textContent = String(c + 1).padStart(2, "0") + " / " + String(M.sections.length).padStart(2, "0");
        hdch.querySelector("span").textContent = tr(s.t);
        hdch.classList.remove("swap"); void hdch.offsetWidth; hdch.classList.add("swap");
        var tabs = document.getElementById("tabs"), on = tabs && tabs.children[c];
        if (on) {
          [].forEach.call(tabs.children, function (x) { x.classList.toggle("on", x === on); x.removeAttribute("aria-current"); });
          on.setAttribute("aria-current", "true");
          centerTab(tabs, on, true);
        }
      }
      // the bar can end up stale (late-loading script fonts change tab widths, interrupted smooth scrolls): if the active tab is not fully on screen AND no centering animation is under way, bring it back
      var tb = document.getElementById("tabs"), ob = tb && tb.querySelector("button.on");
      if (ob && Date.now() - lastCenter > 900) { var ta = tb.getBoundingClientRect(), oa = ob.getBoundingClientRect(); if (oa.left < ta.left + 2 || oa.right > ta.right - 2) centerTab(tb, ob, false); }
    };
    addEventListener("scroll", spyFn, { passive: true }); spyFn();

    // reveal — visible by default, hidden only once IntersectionObserver is confirmed
    var rv = root.querySelectorAll(".rv");
    if ("IntersectionObserver" in window) {
      document.documentElement.classList.add("js-rv");
      var io = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); } }); }, { rootMargin: "0px 0px -8% 0px" });
      rv.forEach(function (el) { io.observe(el); });
      setTimeout(function () { rv.forEach(function (el) { if (el.getBoundingClientRect().top < innerHeight) el.classList.add("in"); }); }, 1200);
      // safety net: if IntersectionObserver callbacks are late or never delivered (embedded / transformed frames, throttled tabs), scrolling and a few timed checks reveal what is on screen
      var left = function () { return root.querySelectorAll(".rv:not(.in)"); }, ticking = false;
      var sweep = function () { ticking = false; left().forEach(function (el) { if (el.getBoundingClientRect().top < innerHeight * 0.92) el.classList.add("in"); }); };
      addEventListener("scroll", function () { if (!ticking) { ticking = true; requestAnimationFrame(sweep); } }, { passive: true });
      [1800, 3200, 6000].forEach(function (ms) { setTimeout(sweep, ms); });
    }
    // carousel dots
    root.querySelectorAll("[data-feat]").forEach(function (f) {
      var dots = f.nextElementSibling && f.nextElementSibling.classList.contains("dots2") ? f.nextElementSibling.children : null;
      if (!dots) return;
      f.addEventListener("scroll", function () {
        var w = f.firstElementChild.getBoundingClientRect().width + 12, i = Math.round(f.scrollLeft / w);
        [].forEach.call(dots, function (d, k) { d.classList.toggle("on", k === i); });
      }, { passive: true });
    });
    hdch.addEventListener("click", function () { openSheet("idx"); });
    var grab = document.getElementById("grab"); dragClose(grab);
  }

  root.addEventListener("click", function (e) {
    var b = e.target.closest("[data-pick],[data-add],[data-dish],[data-open],[data-close],[data-lang],[data-a],[data-q],[data-go],[data-wclose],[data-turn],[data-spice],[data-show],[data-clear],[data-areset]");
    if (!b) return;
    if (b.hasAttribute("data-pick")) {
      var l = b.getAttribute("data-pick"); store.set(LK, l);
      if (l !== lang) { lang = l; render(); }
      var first = document.getElementById(M.sections[0].id);
      requestAnimationFrame(function () { scrollTo({ top: first.getBoundingClientRect().top + scrollY - 70, behavior: "smooth" }); });
      return;
    }
    if (b.hasAttribute("data-add")) { e.stopPropagation(); add(b.getAttribute("data-add"), 1, b); return; }
    if (b.hasAttribute("data-dish")) { if (M.tapHint) markTap(); openSheet("dish", b.getAttribute("data-dish")); return; }
    if (b.hasAttribute("data-open")) { openSheet(b.getAttribute("data-open")); return; }
    if (b.hasAttribute("data-close")) { closeSheet(); return; }
    if (b.hasAttribute("data-lang")) {
      var y = M.sections[Math.max(cur, 0)].id, atTop = scrollY < innerHeight * 0.5;
      lang = b.getAttribute("data-lang"); store.set(LK, lang); closeSheet(true); render();
      if (!atTop) { var el = document.getElementById(y); scrollTo(0, el.getBoundingClientRect().top + scrollY - 70); }
      return;
    }
    if (b.hasAttribute("data-a")) {
      var n = +b.getAttribute("data-a"), k = alg.indexOf(n);
      if (k > -1) alg.splice(k, 1); else alg.push(n);
      b.setAttribute("aria-pressed", k < 0); saveAlg(); return;
    }
    if (b.hasAttribute("data-areset")) { alg = []; saveAlg(); openSheet("alg"); return; }
    if (b.hasAttribute("data-q")) { add(b.getAttribute("data-q"), +b.getAttribute("data-d")); openSheet("sel"); return; }
    if (b.hasAttribute("data-go")) { var g = document.getElementById(b.getAttribute("data-go")); closeSheet(); setTimeout(function () { var tg = g.querySelector(".ch__h") || g, tf = tg.style.transform, tt = tg.style.transition; tg.style.transition = "none"; tg.style.transform = "none"; var yy = tg.getBoundingClientRect().top + scrollY; tg.style.transform = tf; void tg.offsetHeight; tg.style.transition = tt; scrollTo({ top: yy - (document.getElementById("hd").offsetHeight + 16), behavior: "smooth" }); settleTo(tg); }, closeSheet && document.getElementById("sheet").classList.contains("on") ? 250 : 0); return; }
    if (b.hasAttribute("data-clear")) { sel = {}; saveSel(); refreshAdds(); openSheet("sel"); return; }
    if (b.hasAttribute("data-show")) { showWaiter(); return; }
    if (b.hasAttribute("data-spice")) { var k = b.getAttribute("data-spice"); spice = spice === k ? null : k; store.set(KEY + "-spice", spice || ""); b.parentNode.querySelectorAll("button").forEach(function (x) { x.setAttribute("aria-pressed", x === b && spice !== null); }); return; }
    if (b.hasAttribute("data-turn")) { var wi = document.getElementById("wi"), on = !wi.classList.contains("flip"); wi.classList.toggle("flip", on); b.setAttribute("aria-pressed", on); return; }
    if (b.hasAttribute("data-wclose")) { document.getElementById("waiter").classList.remove("on"); document.body.classList.remove("lock"); }
  });
  document.addEventListener("keydown", function (e) { if (e.key === "Escape") { closeSheet(); var w = document.getElementById("waiter"); if (w) w.classList.remove("on"); } });

  function saveSel() { store.set(KEY + "-sel", JSON.stringify(sel)); bagUpdate(); }
  function saveAlg() { store.set(KEY + "-alg", JSON.stringify(alg)); applyAlg(); }
  function add(id, d, btn) {
    sel[id] = Math.max(0, (sel[id] || 0) + d); if (!sel[id]) delete sel[id];
    saveSel(); refreshAdds();
    if (d > 0 && btn) { toast(t("added")); var bag = document.getElementById("bag"); bag.classList.remove("bump"); void bag.offsetWidth; }
  }
  function refreshAdds() {
    root.querySelectorAll("[data-add]").forEach(function (b) { var q = sel[b.getAttribute("data-add")] || 0; b.classList.toggle("on", !!q); var s = b.querySelector(".q"); if (s) s.textContent = q || ""; });
    document.dispatchEvent(new CustomEvent("nm-sel"));
  }
  // small, stable surface for the add-on layers (menu-plus*.js): quantity stepper, fly-to-bag, etc.
  window.__nmMenu = { qty: function (id) { return sel[id] || 0; }, add: function (id, d) { if (byId[id]) add(id, d, d > 0); }, ids: function () { return Object.keys(sel).filter(function (k) { return byId[k] && sel[k]; }); }, count: function () { var n = 0; Object.keys(sel).forEach(function (k) { if (byId[k]) n += sel[k]; }); return n; } };
  function selList() { return Object.keys(sel).filter(function (k) { return byId[k]; }).map(function (k) { return { d: byId[k], q: sel[k] }; }).sort(function (a, b) { return a.d._s - b.d._s; }); }
  function bagUpdate() {
    var L = selList(), n = 0, sum = 0; L.forEach(function (x) { n += x.q; sum += x.q * num(x.d.p); });
    var bag = document.getElementById("bag"); if (!bag) return;
    bag.classList.toggle("on", n > 0);
    document.getElementById("bagn").textContent = t("sel") + " · " + n;
    document.getElementById("bagp").textContent = money(sum);
  }
  function applyAlg() {
    document.body.classList.toggle("alg", alg.length > 0);
    var n = document.getElementById("algn"); if (n) { n.textContent = alg.length; n.classList.toggle("on", alg.length > 0); }
    root.querySelectorAll("[data-row]").forEach(function (li) {
      var d = byId[li.getAttribute("data-row")], hs = hits(d);
      li.classList.toggle("off", hs.length > 0);
      var m = li.querySelector(".dish__m"), w = m.querySelector(".warn");
      if (w) w.remove();
      if (hs.length) m.insertAdjacentHTML("beforeend", '<span class="chip warn">' + esc(t("contains")) + " · " + hs.map(function (k) { return AI[k - 1]; }).join(" ") + "</span>");
    });
  }
  function toast(m) { var el = document.getElementById("toast"); el.textContent = m; el.classList.add("on"); clearTimeout(toast.t); toast.t = setTimeout(function () { el.classList.remove("on"); }, 1400); }

  /* ─────────── sheets ─────────── */
  var lastFocus;
  function openSheet(kind, id) {
    var sh = document.getElementById("sheet"), sb = document.getElementById("sb"), h = "";
    sh.classList.remove("sheet--photo");
    if (kind === "dish") {
      var d = byId[id], s = M.sections[d._s], dd = desc(d), hs = hits(d), od = d.d && d.d[ol] && lang !== ol ? d.d[ol] : "";
      if (d.img) { sh.classList.add("sheet--photo"); h += '<div class="sd__ph">' + sheetPic(d) + "</div>"; }
      h += '<p class="sd__k">' + esc(tr(s.t)) + '</p><h3 class="sd__n">' + esc(title(d)) + "</h3>" + (sub(d) ? '<p class="sd__t" lang="' + ol + '">' + esc(sub(d)) + "</p>" : "") + (d.hot ? '<p class="sd__hot">' + hot(d) + "</p>" : "") + (dd ? '<p class="sd__d">' + esc(dd) + "</p>" : "") +
        (od && od !== dd ? '<p class="sd__o" lang="' + ol + '">' + esc(od) + "</p>" : "");
      if (d.a && d.a.length) h += '<p class="sd__h">' + esc(t("alls")) + '</p><div class="sd__al">' + d.a.map(function (n) { return '<span class="' + (hs.indexOf(n) > -1 ? "warn" : "") + '">' + AI[n - 1] + " " + esc(aname(n)) + "</span>"; }).join("") + "</div>";
      h += '<div class="sd__f"><span class="sd__p">' + price(d.p) + '</span><button class="cta" type="button" data-add="' + d.id + '">' + ICO.plus + esc(t("add")) + "</button></div>";
    } else if (kind === "idx") {
      h += '<p class="sd__k" style="margin-top:4px">' + esc(M.name) + '</p><h3 class="st">' + esc(t("menu")) + '</h3><ul class="idx">' + M.sections.map(function (s, i) {
        return '<li><button type="button" data-go="' + s.id + '" class="' + (i === cur ? "cur" : "") + '"><small>' + String(i + 1).padStart(2, "0") + "</small><b>" + esc(tr(s.t)) + "</b><i>" + s.items.length + "</i></button></li>";
      }).join("") + "</ul>";
    } else if (kind === "lang") {
      var many = langs.length > 12;
      var CK = '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m5 12.5 4.5 4.5L19 7.5"/></svg>', CV = '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m9 6 6 6-6 6"/></svg>';
      h += (many ? '<p class="lg-t">' + esc(t("choose")) + "</p>" : '<h3 class="st" style="margin-top:4px">' + esc(t("lang")) + "</h3>") + '<div class="lgrid' + (many ? " many" : "") + '" role="group" aria-label="' + esc(t("lang")) + '">' + langs.map(function (l) { return '<button type="button" data-lang="' + l + '" lang="' + l + '" aria-pressed="' + (l === lang) + '">' + flag(l) + "<span>" + (LN[l] || l) + "</span>" + (many ? '<i class="lgi">' + (l === lang ? CK : CV) + "</i>" : "") + "</button>"; }).join("") + "</div>";
    } else if (kind === "alg") {
      var A = M.allergens && (M.allergens[lang] || M.allergens.en) || [];
      h += '<h3 class="st" style="margin-top:4px">' + esc(t("alt")) + '</h3><p class="ss">' + esc(t("als")) + '</p><div class="agrid">' + A.map(function (a, i) {
        return '<button type="button" data-a="' + (i + 1) + '" aria-pressed="' + (alg.indexOf(i + 1) > -1) + '"><em>' + AI[i] + "</em>" + esc(a) + "</button>";
      }).join("") + '</div><p class="fine">' + esc(t("alf")) + '</p><div class="row2"><button class="cta ghost" type="button" data-areset>' + esc(t("reset")) + '</button><button class="cta" type="button" data-close>' + esc(t("done")) + "</button></div>";
    } else if (kind === "sel") {
      var L = selList(), sum = 0;
      h += '<h3 class="st" style="margin-top:4px">' + esc(t("sel")) + "</h3>";
      if (!L.length) h += '<p class="empty">' + esc(t("empty")) + "</p>";
      else {
        h += '<ul class="sel">' + L.map(function (x) { sum += x.q * num(x.d.p); return '<li><span class="n">' + esc(title(x.d)) + '</span><span class="p">' + price(x.d.p) + '</span><span class="qty"><button type="button" data-q="' + x.d.id + '" data-d="-1" aria-label="−">−</button><span>' + x.q + '</span><button type="button" data-q="' + x.d.id + '" data-d="1" aria-label="+">+</button></span></li>'; }).join("") + "</ul>";
        if (M.spice) h += '<div class="spi"><p class="sd__h">' + esc(t("spice")) + " · <span>" + esc(t("spiceq")) + '</span></p><div class="spg" role="group">' + [0, 1, 2, 3].map(function (k) {
          return '<button type="button" data-spice="' + k + '" aria-pressed="' + (String(k) === spice) + '"><em>' + (k ? new Array(k + 1).join("🌶️") : "○") + "</em>" + esc(t("s" + k)) + "</button>"; }).join("") + "</div></div>";
        h += '<div class="tot"><span>' + esc(t("total")) + "</span><b>" + money(sum) + '</b></div><p class="fine">' + esc(t("selnote")) + '</p><div class="col2"><button class="cta" type="button" data-show>' + ICO.eye + esc(t("show")) + '</button><button class="link" type="button" data-clear>' + esc(t("clear")) + "</button></div>";
      }
    }
    sb.innerHTML = h; sb.scrollTop = 0;
    if (!sh.classList.contains("on")) lastFocus = document.activeElement;
    sh.classList.add("on"); document.getElementById("scrim").classList.add("on"); document.body.classList.add("lock");
    sh.style.transform = "";
    setTimeout(function () { var x = sh.querySelector(".sheet__x"); if (x) x.focus({ preventScroll: true }); }, 50);
  }
  function closeSheet(instant) {
    var sh = document.getElementById("sheet"); if (!sh) return;
    sh.classList.remove("on"); sh.style.transform = "";
    document.getElementById("scrim").classList.remove("on"); document.body.classList.remove("lock");
    if (lastFocus && lastFocus.focus && !instant) lastFocus.focus({ preventScroll: true });
  }
  document.addEventListener("click", function (e) { if (e.target.id === "scrim") closeSheet(); });
  function dragClose(handle) {
    var sh = document.getElementById("sheet"), y0 = null, dy = 0;
    handle.addEventListener("pointerdown", function (e) { y0 = e.clientY; dy = 0; sh.classList.add("drag"); handle.setPointerCapture(e.pointerId); });
    handle.addEventListener("pointermove", function (e) { if (y0 == null) return; dy = Math.max(0, e.clientY - y0); sh.style.transform = "translateY(" + dy + "px)"; });
    function up() { if (y0 == null) return; y0 = null; sh.classList.remove("drag"); if (dy > 90) closeSheet(); else sh.style.transform = ""; }
    handle.addEventListener("pointerup", up); handle.addEventListener("pointercancel", up);
  }
  // The waiter screen: one list both people can read. Each line = the staff's language (big, for the waiter),
  // the guest's language (so they know what they picked) and the name as printed on the restaurant's menu.
  function sname(d, l) { return (d.sn && d.sn[l]) || (l === ol ? d.n : "") ; }
  function showWaiter() {
    var L = selList(), w = document.getElementById("waiter"), st = M.staffLang || ol, sum = 0;
    var two = lang !== st;
    var rows = L.map(function (x) {
      sum += x.q * num(x.d.p);
      var a = sname(x.d, st) || x.d.n, b = two ? sname(x.d, lang) : "", c = x.d.n, seen = [a];
      if (b && seen.indexOf(b) > -1) b = ""; if (b) seen.push(b);
      if (seen.indexOf(c) > -1) c = "";
      return '<li><span class="wq">' + x.q + '</span><div class="wn"><b lang="' + st + '">' + esc(a) + "</b>" + (b ? '<span lang="' + lang + '">' + esc(b) + "</span>" : "") + (c ? '<em lang="' + ol + '">' + esc(c) + "</em>" : "") + '</div><span class="wp">' + money(x.q * num(x.d.p)) + "</span></li>";
    }).join("");
    var al = "";
    if (M.spice && spice) al += '<div class="wspi"><b lang="' + st + '">🌶️ ' + esc(tr(U.spice, st)) + " : " + esc(tr(U["s" + spice], st)) + "</b>" + (two ? '<span lang="' + lang + '">' + esc(t("spice")) + " " + esc(t("s" + spice)) + "</span>" : "") + "</div>";
    if (alg.length && M.allergens) {
      var As = M.allergens[st] || M.allergens.en, Ac = M.allergens[lang] || M.allergens.en;
      al += '<div class="walg"><b lang="' + st + '">⚠️ ' + esc(tr(U.walg, st)) + " : " + alg.map(function (n) { return esc(As[n - 1]); }).join(", ") + "</b>" +
        (two ? '<span lang="' + lang + '">' + esc(t("walg")) + " : " + alg.map(function (n) { return esc(Ac[n - 1]); }).join(", ") + "</span>" : "") + "</div>";
    }
    document.getElementById("wi").innerHTML = '<div class="wcard">' + (svg.logo ? '<div class="waiter__logo">' + svg.logo + "</div>" : '<h1 class="wname">' + esc(M.wordmark || M.name) + (M.wordmarkSub ? '<small lang="' + ol + '">' + esc(M.wordmarkSub) + "</small>" : "") + "</h1>") +
      '<h2 lang="' + st + '">' + esc(tr(U.wtitle, st)) + "</h2>" + (two ? '<p class="wsub" lang="' + lang + '">' + esc(t("wtitle")) + " · " + esc(t("wsub")) + "</p>" : "") +
      '<ol class="wl">' + rows + "</ol>" + al +
      '<div class="wtot"><span><b lang="' + st + '">' + esc(tr(U.total, st)) + "</b>" + (two ? " · " + esc(t("total")) : "") + "</span><b>" + money(sum) + "</b></div>" +
      '<p class="waiter__note" lang="' + st + '">' + esc(tr(U.wstaff, st)) + "</p>" + (two ? '<p class="waiter__note" lang="' + lang + '">' + esc(t("selnote")) + "</p>" : "") + "</div>";
    var wi = document.getElementById("wi"); wi.classList.remove("flip"); wi.scrollTop = 0;
    var tb = w.querySelector("[data-turn]"); if (tb) tb.setAttribute("aria-pressed", "false");
    closeSheet(true); w.classList.add("on"); document.body.classList.add("lock");
  }

  /* ─────────── paused screen ─────────── */
  function paused() {
    setLang(lang);
    var others = langs.filter(function (l) { return l !== lang; }).slice(0, 4);
    root.innerHTML = '<div class="grain" aria-hidden="true"></div><div class="pause">' + (svg.logo ? '<div class="open__logo">' + svg.logo + "</div>" : '<h1 class="open__name">' + esc(M.name) + "</h1>") +
      "<h1>" + esc(t("paused")) + "</h1><p>" + esc(t("paused2")) + '</p><div class="others">' +
      others.map(function (l) { return '<span lang="' + l + '">' + esc(U.paused[l] || "") + "</span>"; }).join("") + "</div></div>";
  }

  // subscription status (same rule as the admin page nm/menus.html)
  function status(sub, grace) {
    if (!sub || sub.demo) return "ok"; // the sample menu shown to prospects never pauses
    if (sub.pause) return "pause";
    var end = new Date(sub.paidUntil + "T23:59:59");
    return new Date() <= new Date(end.getTime() + (grace || 4) * 864e5) ? "ok" : "pause";
  }

  var preview = new URLSearchParams(location.search).get("apercu");
  var subP = fetch("../abonnements.json?t=" + Date.now(), { cache: "no-store" }).then(function (r) { return r.ok ? r.json() : null; }).catch(function () { return null; });
  function verdict(data) { var sub = data && data.restaurants && data.restaurants.filter(function (r) { return r.slug === M.slug; })[0]; return preview === "pause" || (data && status(sub, data.graceDays) === "pause"); }
  // The first screen no longer waits for the subscription file on a slow network: it waits at most 700 ms, and if the file arrives later and says "paused", the paused screen replaces the menu.
  Promise.all([
    get(M.logo).then(function (s) { svg.logo = s; }),
    get(M.motif).then(function (s) { svg.motif = s; })
  ]).then(function () {
    return Promise.race([subP.then(function (d) { return { d: d }; }), new Promise(function (r) { setTimeout(function () { r(null); }, preview ? 0 : 700); })]);
  }).then(function (res) {
    if (res) { if (verdict(res.d)) paused(); else { render(); enter(); } return; }
    render(); enter(); subP.then(function (d) { if (verdict(d)) paused(); });
  });
  // ?enter=1 skips the opening screen (used by the sales showcase, where the menu itself must be visible straight away)
  function enter() { if (!/[?&]enter=1/.test(location.search)) return; setTimeout(function () { var b = root.querySelector(".open__go"); if (b) b.click(); }, 120); }
})();

/* Instant reopen and offline use on a weak signal (menus/sw.js). Skipped in previews (?shop=, ?preview=). */
(function () {
  if (!("serviceWorker" in navigator) || /[?&](shop|preview)=/.test(location.search)) return;
  var src = document.currentScript && document.currentScript.src;
  if (!src) return;
  window.addEventListener("load", function () {
    navigator.serviceWorker.register(new URL("../sw.js", src).href, { scope: new URL("../", src).href }).catch(function () {});
    // first visit: the page and its files were loaded before the worker took control, so they are not saved yet. Once it controls the page, fetch them again (served from the browser cache) so a reload on a lost connection still works.
    if (!navigator.serviceWorker.controller) navigator.serviceWorker.addEventListener("controllerchange", function () {
      setTimeout(function () {
        try {
          var seen = {}, urls = [location.href].concat(performance.getEntriesByType("resource").map(function (e) { return e.name; })).filter(function (u) { if (seen[u] || !/^https?:/.test(u)) return false; return (seen[u] = 1); }).slice(0, 140), i = 0;
          (function next() { var batch = urls.slice(i, i + 6); i += 6; if (!batch.length) return; Promise.all(batch.map(function (u) { return fetch(u).catch(function () {}); })).then(next); })();
        } catch (e) {}
      }, 1500);
    }, { once: true });
  });
})();
