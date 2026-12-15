/* EQUIP CN GROUP — ИИ-ассистент на сайте. Включается, когда в EQ_CFG.ai задан адрес Worker. */
(function () {
  var cfg = window.EQ_CFG || {};
  var API = cfg.ai;
  if (!API || window.__eqAI) return;
  window.__eqAI = 1;
  var KEY = "eq_ai_chat";
  var msgs = [];
  try { msgs = JSON.parse(sessionStorage.getItem(KEY) || "[]"); } catch (e) { msgs = []; }
  var busy = false;
  var voiceIds = []; try { voiceIds = JSON.parse(sessionStorage.getItem("eq_ai_voice") || "[]"); } catch (e) {}
  var CID = sessionStorage.getItem('eq_ai_cid') || ('A' + Date.now().toString(36) + Math.random().toString(36).slice(2, 7));
  try { sessionStorage.setItem('eq_ai_cid', CID); } catch (e) {}

  function track(ev, p) {
    try { (window.dataLayer = window.dataLayer || []).push(Object.assign({ event: ev }, p || {})); } catch (e) {}
    try { if (window.gtag && !cfg.gtm) window.gtag("event", ev, p || {}); } catch (e) {}
    try { if (cfg.ym && window.ym) window.ym(cfg.ym, "reachGoal", ev); } catch (e) {}
  }

  var css = ""
    + ".eqai-btn{position:fixed;right:20px;bottom:92px;z-index:9998;display:flex;align-items:center;gap:8px;background:#1d4ed8;color:#fff;border:0;border-radius:999px;padding:12px 18px 12px 14px;font:600 15px/1.2 'Golos Text',system-ui,sans-serif;box-shadow:0 10px 30px rgba(29,78,216,.35);cursor:pointer}"
    + ".eqai-btn svg{width:22px;height:22px}.eqai-btn .dot{width:8px;height:8px;border-radius:50%;background:#22c55e;box-shadow:0 0 0 3px rgba(34,197,94,.3)}"
    + ".eqai-box{position:fixed;right:20px;bottom:92px;z-index:9999;width:380px;max-width:calc(100vw - 24px);height:560px;max-height:calc(100vh - 120px);background:#fff;border-radius:20px;box-shadow:0 20px 60px rgba(8,24,51,.25);display:none;flex-direction:column;overflow:hidden;font:15px/1.45 'Golos Text',system-ui,sans-serif;color:#0f172a}"
    + ".eqai-box.open{display:flex}.eqai-hd{background:#0b1f44;color:#fff;padding:14px 16px;display:flex;align-items:center;gap:10px}"
    + ".eqai-hd b{display:block;font-size:15px}.eqai-hd small{opacity:.75;font-size:12px}.eqai-x{margin-left:auto;background:none;border:0;color:#fff;font-size:24px;cursor:pointer;line-height:1}"
    + ".eqai-av{width:36px;height:36px;border-radius:50%;background:#1d4ed8;display:grid;place-items:center;font-weight:700}"
    + ".eqai-body{flex:1;overflow-y:auto;padding:14px;background:#f5f7fb;display:flex;flex-direction:column;gap:8px}"
    + ".eqai-m{max-width:85%;padding:9px 12px;border-radius:14px;white-space:pre-wrap;word-wrap:break-word}"
    + ".eqai-m a{color:#1d4ed8;overflow-wrap:anywhere}.eqai-a{background:#fff;border:1px solid #e5e9f2;align-self:flex-start;border-bottom-left-radius:4px}"
    + ".eqai-u{background:#1d4ed8;color:#fff;align-self:flex-end;border-bottom-right-radius:4px}.eqai-u a{color:#fff}"
    + ".eqai-typing{align-self:flex-start;color:#64748b;font-size:13px;padding:4px 8px}"
    + ".eqai-chips{display:flex;flex-wrap:wrap;gap:6px}.eqai-chips button{border:1px solid #c7d2fe;background:#eef2ff;color:#1e3a8a;border-radius:999px;padding:6px 10px;font:500 13px/1.2 inherit;cursor:pointer}"
    + ".eqai-ft{display:flex;gap:8px;padding:10px;border-top:1px solid #e5e9f2;background:#fff}"
    + ".eqai-box .eqai-ft textarea{flex:1;resize:none;border:1px solid #d6dce8!important;border-radius:12px;padding:9px 11px!important;font-family:inherit;font-size:16px!important;line-height:1.35;font-weight:400;min-height:42px!important;height:42px;max-height:110px;outline:none;color:#0f172a!important;-webkit-text-fill-color:#0f172a;background:#fff!important;caret-color:#1d4ed8}"
    + ".eqai-box .eqai-ft textarea::placeholder{color:#94a3b8!important;-webkit-text-fill-color:#94a3b8}"
    + ".eqai-box .eqai-ft textarea:focus{border-color:#1d4ed8!important}.eqai-ft button{background:#1d4ed8;color:#fff;border:0;border-radius:12px;padding:0 14px;font-weight:600;cursor:pointer}"
    + ".eqai-ft .mic{background:#eef2ff;color:#1d4ed8;padding:0 12px;font-size:18px}.eqai-ft .mic.rec{background:#dc2626;color:#fff;animation:eqp 1s infinite}"
    + "@keyframes eqp{50%{opacity:.6}}"
    + ".eqai-ft button:disabled{opacity:.5}.eqai-note{font-size:11px;color:#94a3b8;text-align:center;padding:0 10px 8px;background:#fff}"
    + "@media(max-width:560px){.eqai-btn{bottom:76px;right:12px;padding:11px 14px}.eqai-btn .t{display:none}.eqai-box{right:0;left:0;bottom:0;width:100%;max-width:100%;height:100%;max-height:100%;border-radius:0}}";
  var st = document.createElement("style"); st.textContent = css; document.head.appendChild(st);

  var btn = document.createElement("button");
  btn.className = "eqai-btn"; btn.type = "button"; btn.setAttribute("aria-label", "Онлайн-консультант");
  btn.innerHTML = '<span class="dot"></span><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/></svg><span class="t">Задать вопрос</span>';
  var box = document.createElement("div");
  box.className = "eqai-box"; box.setAttribute("role", "dialog"); box.setAttribute("aria-label", "Онлайн-консультант EQUIP CN GROUP");
  box.innerHTML = '<div class="eqai-hd"><div class="eqai-av">EQ</div><div><b>Консультант EQUIP CN GROUP</b><small>ИИ-ассистент · отвечает сразу</small></div><button class="eqai-x" type="button" aria-label="Закрыть">×</button></div>'
    + '<div class="eqai-body"></div>'
    + '<form class="eqai-ft"><textarea rows="1" placeholder="Напишите вопрос или запишите голосовое…" maxlength="1500"></textarea><button type="button" class="mic" aria-label="Записать голосовое" title="Записать голосовое">🎤</button><button type="submit">➤</button></form>'
    + '<div class="eqai-note">Ответы готовит ИИ, точную цену подтвердит менеджер</div>';
  document.body.appendChild(btn); document.body.appendChild(box);
  var body = box.querySelector(".eqai-body"), form = box.querySelector("form"), ta = box.querySelector("textarea"), send = form.querySelector("button[type=submit]"), mic = form.querySelector(".mic");

  function linkify(t) {
    var e = t.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
    return e.replace(/(https?:\/\/[^\s<)]+[^\s<).,!?;:»"])/g, function (u) { return '<a href="' + u + '" target="_blank" rel="noopener">' + u + "</a>"; })
      .replace(/\*\*([^*]+)\*\*/g, "<b>$1</b>");
  }
  function add(role, text) {
    var d = document.createElement("div");
    d.className = "eqai-m " + (role === "user" ? "eqai-u" : "eqai-a");
    d.innerHTML = linkify(text);
    body.appendChild(d); body.scrollTop = body.scrollHeight;
  }
  function save() { try { sessionStorage.setItem(KEY, JSON.stringify(msgs.slice(-30))); } catch (e) {} }
  var HELLO = "Здравствуйте! Я консультант EQUIP CN GROUP. Помогу подобрать оборудование из Китая, сориентирую по цене и доставке в Казахстан. Что вас интересует?";
  function chips() {
    var c = document.createElement("div"); c.className = "eqai-chips";
    ["Нужна производственная линия", "Сколько стоит доставка?", "Как вы проверяете заводы?", "Хочу КП на оборудование"].forEach(function (q) {
      var b = document.createElement("button"); b.type = "button"; b.textContent = q;
      b.onclick = function () { c.remove(); ask(q); }; c.appendChild(b);
    });
    body.appendChild(c);
  }
  function render() {
    body.innerHTML = ""; add("assistant", HELLO);
    msgs.forEach(function (m) { add(m.role, m.content); });
    if (!msgs.length) chips();
  }
  var opened = false;
  function open() {
    box.classList.add("open"); btn.style.display = "none";
    if (!opened) { opened = true; render(); track("ai_chat_start"); }
    setTimeout(function () { ta.focus(); }, 50);
  }
  function close() { box.classList.remove("open"); btn.style.display = ""; }
  btn.onclick = open; box.querySelector(".eqai-x").onclick = close;

  var sentIds = {};
  function sendLead(L, sid) {
    var ep = cfg.endpoint;
    var chat = msgs.map(function (m) { return (m.role === "user" ? "Клиент: " : "Ассистент: ") + m.content; }).join("\n\n").slice(-6000);
    function fail() { add("assistant", "Не получилось передать заявку автоматически. Пожалуйста, напишите нам в WhatsApp: https://wa.me/77787586354"); }
    if (!ep) { fail(); return; }
    var fd = new FormData();
    fd.append("_subject", "Заявка из ИИ-чата на сайте: " + String(L.need || "оборудование").slice(0, 60));
    fd.append("_template", "table"); fd.append("_captcha", "false");
    fd.append("Источник", "ИИ-ассистент на сайте");
    fd.append("Телефон", L.phone || ""); fd.append("Имя", L.name || ""); fd.append("Что нужно", L.need || "");
    fd.append("Город", L.city || ""); fd.append("Страница", location.href.split('#')[0]); fd.append("ID заявки", sid || ""); fd.append("Переписка", chat);
    fetch(ep, { method: "POST", headers: { Accept: "application/json" }, body: fd })
      .catch(function () {}); // резервное письмо; заявка уже сохранена на сервере (CRM + Telegram)
  }
  function ask(q) {
    q = (q || "").trim(); if (!q || busy) return;
    busy = true; send.disabled = true;
    var ch = body.querySelector(".eqai-chips"); if (ch) ch.remove();
    msgs.push({ role: "user", content: q }); add("user", q); save();
    if (msgs.filter(function (m) { return m.role === "user"; }).length === 1) track("ai_chat_message");
    var t = document.createElement("div"); t.className = "eqai-typing"; t.textContent = "Консультант печатает…"; body.appendChild(t); body.scrollTop = body.scrollHeight;
    fetch(API, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ messages: msgs, page: location.href.split('#')[0], chat_id: CID, voice_ids: voiceIds.slice(-10), attr: window.EQT ? (function (a) { return { ch: a.ch, q: a.q, lp: a.lp, ref: a.ref, t: a.t }; })(EQT.attr()) : {} }) })
      .then(function (r) { return r.json(); })
      .then(function (d) {
        var reply = (d && d.reply) || "Извините, не получилось ответить. Напишите нам в WhatsApp: https://wa.me/77787586354";
        msgs.push({ role: "assistant", content: reply }); add("assistant", reply); save();
        if (d && d.lead_data && d.submission_id && !sentIds[d.submission_id]) {
          sentIds[d.submission_id] = 1;
          track("phone_provided", { lead_channel: "ai_chat" });
          if (d.crm === "sent") { if (window.EQT) EQT.lead(d.submission_id, "ai_chat"); else track("generate_lead", { lead_source: "ai_chat", lead_channel: "ai_chat" }); }
          sendLead(d.lead_data, d.submission_id);
        }
      })
      .catch(function () { add("assistant", "Нет связи с консультантом. Напишите нам в WhatsApp: https://wa.me/77787586354"); })
      .then(function () { t.remove(); busy = false; send.disabled = false; ta.focus(); });
  }

  /* голосовое: запись до 60 с → расшифровка на сервере → обычное сообщение в чат (оригинал уходит менеджерам) */
  var rec = null, chunks = [], recT = null;
  if (!(navigator.mediaDevices && window.MediaRecorder)) mic.style.display = "none";
  function stopRec() { if (rec && rec.state === "recording") rec.stop(); }
  mic.onclick = function () {
    if (rec && rec.state === "recording") { stopRec(); return; }
    if (busy) return;
    navigator.mediaDevices.getUserMedia({ audio: true }).then(function (stream) {
      var types = ["audio/webm;codecs=opus", "audio/webm", "audio/mp4", "audio/ogg"], type = "";
      for (var i = 0; i < types.length; i++) if (MediaRecorder.isTypeSupported && MediaRecorder.isTypeSupported(types[i])) { type = types[i]; break; }
      rec = new MediaRecorder(stream, type ? { mimeType: type } : undefined); chunks = [];
      rec.ondataavailable = function (e) { if (e.data && e.data.size) chunks.push(e.data); };
      rec.onstop = function () {
        clearTimeout(recT); stream.getTracks().forEach(function (t) { t.stop(); });
        mic.classList.remove("rec"); mic.textContent = "🎤"; ta.placeholder = "Напишите вопрос или запишите голосовое…";
        var blob = new Blob(chunks, { type: (rec.mimeType || type || "audio/webm").split(";")[0] });
        if (blob.size < 2000) return;
        busy = true; send.disabled = true; mic.disabled = true;
        var t = document.createElement("div"); t.className = "eqai-typing"; t.textContent = "Расшифровываю голосовое…"; body.appendChild(t); body.scrollTop = body.scrollHeight;
        track("ai_voice_message");
        fetch(API.replace(/\/?$/, "/voice") + "?page=" + encodeURIComponent(location.href.split("#")[0]), { method: "POST", headers: { "Content-Type": blob.type }, body: blob })
          .then(function (r) { return r.json(); })
          .then(function (d) { t.remove(); busy = false; send.disabled = false; mic.disabled = false;
            if (d && d.voice_id) { voiceIds.push(d.voice_id); try { sessionStorage.setItem("eq_ai_voice", JSON.stringify(voiceIds.slice(-10))); } catch (e) {} }
            if (d && d.text) ask("🎤 " + d.text);
            else add("assistant", "Не получилось разобрать голосовое. Попробуйте ещё раз или напишите текстом."); })
          .catch(function () { t.remove(); busy = false; send.disabled = false; mic.disabled = false; add("assistant", "Не получилось отправить голосовое. Напишите текстом или в WhatsApp: https://wa.me/77787586354"); });
      };
      rec.start(); mic.classList.add("rec"); mic.textContent = "■"; ta.placeholder = "Идёт запись… нажмите ■, чтобы отправить";
      recT = setTimeout(stopRec, 60000);
    }).catch(function () { add("assistant", "Нет доступа к микрофону. Разрешите микрофон в браузере или напишите текстом."); });
  };
  form.onsubmit = function (e) { e.preventDefault(); var q = ta.value; ta.value = ""; ask(q); };
  ta.addEventListener("keydown", function (e) { if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); form.onsubmit(e); } });
  ta.addEventListener("input", function () { ta.style.height = "auto"; ta.style.height = Math.max(42, Math.min(ta.scrollHeight, 110)) + "px"; });
})();
