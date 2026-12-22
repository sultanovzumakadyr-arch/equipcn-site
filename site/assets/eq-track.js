/* EQUIP CN GROUP — единый учёт визитов и заявок для equipcngroup.com и всех поддоменов *.equipcngroup.com.
   Подключается на каждой странице: <script src="https://equipcngroup.com/assets/eq-track.js"></script>
   - определяет канал прихода (нейросети, поиск, реклама, соцсети) и хранит атрибуцию 90 дней
     в cookie на домене .equipcngroup.com — общая для главного сайта и поддоменов;
   - отправляет события в dataLayer (контейнер GTM-NK97GKV7): traffic_source, form_start, generate_lead,
     form_error, whatsapp_click, phone_click. generate_lead — только после успешной отправки, одна заявка = одно событие;
   - персональные данные (телефон, имя, текст заявки) в события не передаются.
   API: EQT.fields() — поля атрибуции для письма с заявкой; EQT.newId(); EQT.lead(id, place); EQT.ev(name, params). */
(function () {
  'use strict';
  if (window.EQT) return;
  var DAY = 864e5, KEEP = 90 * DAY, COOKIE = 'eq_attr';
  var LS = null, SS = null;
  try { LS = window.localStorage; } catch (e) {}
  try { SS = window.sessionStorage; } catch (e) {}
  var memoryLeads = Object.create(null);
  function get(s, k) { try { return JSON.parse(s.getItem(k) || 'null'); } catch (e) { return null; } }
  function set(s, k, v) { try { s.setItem(k, JSON.stringify(v)); } catch (e) {} }
  function denied() { try { return LS ? LS.getItem('eq_consent') === 'denied' : true; } catch (e) { return true; } }
  // The common script also runs on category/product pages and subdomains that
  // do not have the OpenAI base tag in their own HTML.
  (function initPixel() {
    if (typeof window.oaiq === 'function') {
      if (denied()) { try { window.oaiq('consent', false); } catch (e) {} }
      return;
    }
    var queue = function () { queue.q.push(arguments); };
    queue.q = []; window.oaiq = queue;
    if (denied()) queue('consent', false);
    queue('init', {pixelId: 'P3xpJatHWh4gMaWyDTz7Mr'});
    try {
      var script = document.createElement('script');
      script.async = true; script.src = 'https://bzrcdn.openai.com/sdk/oaiq.min.js';
      (document.head || document.documentElement).appendChild(script);
    } catch (e) {}
  })();
  function readCookie() {
    var m = document.cookie.match(new RegExp('(?:^|; )' + COOKIE + '=([^;]*)'));
    try { return m ? JSON.parse(decodeURIComponent(m[1])) : null; } catch (e) { return null; }
  }
  function writeCookie(v) {
    var dom = /(^|\.)equipcngroup\.com$/.test(location.hostname) ? '; domain=.equipcngroup.com' : '';
    document.cookie = COOKIE + '=' + encodeURIComponent(JSON.stringify(v)) + '; path=/; max-age=' + (KEEP / 1000) + dom + '; samesite=lax' + (location.protocol === 'https:' ? '; secure' : '');
  }
  var PAID = /^(cpc|ppc|paid|paidsearch|paid_search|cpm|ads?|display|paid[-_]?social)$/;

  /* Канал прихода. ChatGPT: реклама (ChatGPT Ads добавляет к ссылке oppref; рекламные ссылки размечаются utm_medium=cpc)
     отдельно от органических ответов ChatGPT (referrer chatgpt.com или utm_source=chatgpt.com без платного medium).
     Часть переходов из нейросетей приходит без referrer и меток — они попадут в «Прямой заход». */
  function channelOf(ref, q) {
    var h = ''; try { h = ref ? new URL(ref).hostname.replace(/^www\./, '') : ''; } catch (e) {}
    var s = String(q.utm_source || '').toLowerCase(), m = String(q.utm_medium || '').toLowerCase(), paid = PAID.test(m);
    if (q.oppref || (/chatgpt|openai/.test(s) && paid)) return 'ChatGPT Ads';
    if (q.gclid || q.gbraid || q.wbraid || (/google/.test(s) && paid)) return 'Google Ads';
    if (q.yclid || (/yandex|direct/.test(s) && paid)) return 'Яндекс Директ';
    if (q.fbclid && paid) return 'Meta Ads';
    if (/(^|\.)(chatgpt\.com|chat\.openai\.com|openai\.com)$/.test(h) || /chatgpt|openai/.test(s)) return 'ChatGPT Organic';
    if (/(^|\.)(gemini\.google\.com|bard\.google\.com)$/.test(h) || /gemini|bard/.test(s)) return 'Gemini';
    if (/(^|\.)perplexity\.ai$/.test(h) || /perplexity/.test(s)) return 'Perplexity';
    if (/(^|\.)claude\.ai$/.test(h) || /claude|anthropic/.test(s)) return 'Claude';
    if (/(^|\.)(copilot\.microsoft\.com|copilot\.cloud\.microsoft)$/.test(h) || /copilot/.test(s)) return 'Microsoft Copilot';
    if (/(^|\.)deepseek\.com$/.test(h) || /deepseek/.test(s)) return 'DeepSeek';
    if (/(^|\.)alice\.yandex\.ru$/.test(h) || /alice|alisa/.test(s)) return 'Алиса (Яндекс)';
    if (s) return (paid ? 'Реклама: ' : 'Метка: ') + s.slice(0, 40);
    if (/(^|\.)google\./.test(h)) return 'Google Organic';
    if (/(^|\.)bing\.com$/.test(h)) return 'Bing Organic';
    if (/(^|\.)(yandex\.|ya\.ru)/.test(h)) return 'Яндекс Organic';
    if (/(instagram|facebook|threads|tiktok|t\.me|telegram|whatsapp|vk\.com|youtube)/.test(h)) return 'Соцсети: ' + h;
    if (h) return 'Сайт: ' + h;
    return 'Прямой заход';
  }

  var KEYS = ['utm_source', 'utm_medium', 'utm_campaign', 'utm_term', 'utm_content', 'utm_id', 'gclid', 'gbraid', 'wbraid', 'yclid', 'fbclid', 'oppref'];
  var cur = null;
  (function capture() {
    if (denied()) {
      var dom = /(^|\.)equipcngroup\.com$/.test(location.hostname) ? '; domain=.equipcngroup.com' : '';
      document.cookie = COOKIE + '=; path=/; max-age=0' + dom + '; samesite=lax';
      return;
    }
    var p = new URLSearchParams(location.search), q = {}, tagged = false;
    KEYS.forEach(function (k) { var v = p.get(k); if (v) q[k] = v.slice(0, 200); });
    // A partial internal UTM tag must not erase the original ad click.
    tagged = !!(q.utm_source || q.gclid || q.gbraid || q.wbraid || q.yclid || q.fbclid || q.oppref);
    var ref = document.referrer && !/(^|\.)equipcngroup\.com$/.test((function () { try { return new URL(document.referrer).hostname; } catch (e) { return ''; } })()) ? document.referrer : '';
    var old = readCookie();
    var fresh = !old || !old.t || Date.now() - old.t > KEEP;
    // новый визит с меткой/рекламным кликом или с внешнего сайта перезаписывает атрибуцию; переходы внутри наших сайтов — нет
    if (tagged || ref || fresh) {
      cur = {ch: channelOf(ref, q), q: q, lp: location.href.split('#')[0].slice(0, 300), ref: ref.slice(0, 300), t: Date.now()};
      if (!tagged && !ref && old && !fresh) cur = old;
      writeCookie(cur);
    } else cur = old;
    if (!get(SS, 'eq_seen')) {
      set(SS, 'eq_seen', 1);
      ev('traffic_source', {traffic_channel: cur.ch, landing_page: location.hostname + location.pathname});
    }
  })();

  function ev(name, params) {
    if (denied()) return;
    try { (window.dataLayer = window.dataLayer || []).push(Object.assign({event: name}, params || {})); } catch (e) {}
  }
  function attr() { return denied() ? {} : (cur || readCookie() || {}); }
  function fields() {
    var a = attr(), q = a.q || {}, out = {
      'Канал': a.ch || 'Прямой заход',
      'Страница входа': a.lp || '',
      'Referrer': a.ref || '',
      'Страница заявки': location.href.split('#')[0]
    };
    KEYS.forEach(function (k) { if (q[k]) out[k] = q[k]; });
    out['Устройство'] = (matchMedia('(max-width:820px)').matches ? 'mobile' : 'desktop') + ' · ' + navigator.language;
    return out;
  }
  function firstLead(id) {
    if (!id || denied() || memoryLeads[id]) return false;
    var done = get(LS, 'eq_leads') || [];
    if (!Array.isArray(done)) done = [];
    if (done.indexOf(id) >= 0) return false;
    memoryLeads[id] = true;
    done.push(id); set(LS, 'eq_leads', done.slice(-100));
    return true;
  }
  function newId() {
    // Random opaque IDs, not derived from phone, name or message text.
    try { return 'L' + window.crypto.randomUUID().replace(/-/g, ''); } catch (e) {}
    try {
      var bytes = new Uint8Array(16); window.crypto.getRandomValues(bytes);
      return 'L' + Array.from(bytes, function (v) { return ('0' + v.toString(16)).slice(-2); }).join('');
    } catch (e) {}
    return 'L' + Date.now().toString(36).toUpperCase() + Math.random().toString(36).slice(2, 10).toUpperCase();
  }
  function lead(id, place, proof, attribution) {
    // Only a confirmed CRM write is a lead. Mail, queue acceptance and button clicks aren't.
    if (!proof || proof.crm !== true || proof.status !== 'sent' || !firstLead(id)) return false;
    var a = attribution || attr();
    // Chat submission IDs can incorporate fragments of a phone number: never transmit them as analytics IDs.
    var eventId = place === 'ai_chat' ? newId() : id;
    try {
      if (typeof window.oaiq === 'function') window.oaiq('measure', 'lead_created', {type: 'customer_action'}, {event_id: eventId});
    } catch (e) {}
    var params = {lead_id: eventId, transaction_id: eventId, form_location: place || location.hostname,
                  traffic_channel: a.ch || 'Прямой заход', landing_page: (a.lp || '').replace(/^https?:\/\//, '').split('?')[0],
                  currency: 'KZT', value: 1};
    // GTM owns Google/GA4 when enabled: a single event, not a competing direct Ads tag.
    ev('generate_lead', params);
    var cfg = window.EQ_CFG || {};
    try {
      if (!cfg.gtm && cfg.conv && cfg.conv.form && typeof window.gtag === 'function')
        window.gtag('event', 'conversion', {send_to: cfg.conv.form, transaction_id: eventId});
    } catch (e) {}
    try { if (cfg.ym && typeof window.ym === 'function') window.ym(cfg.ym, 'reachGoal', 'generate_lead', params); } catch (e) {}
    return true;
  }

  // WhatsApp-переход с рекламы: добавляем в текст сообщения короткий код (GA — Google Ads, CG — ChatGPT Ads, IG — Instagram),
  // по нему сервер записывает заявку из WhatsApp с правильным источником. Без рекламного канала ссылка не меняется.
  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a[href]'); if (!a) return;
    var h = a.getAttribute('href') || '';
    if (!/^https:\/\/(wa\.me|api\.whatsapp\.com)/.test(h) || /код заявки/i.test(decodeURIComponent(h))) return;
    var ch = (attr().ch || ''), q = attr().q || {}, pre = ch === 'Google Ads' ? 'GA' : ch === 'ChatGPT Ads' ? 'CG' :
      (/instagram/i.test(ch) || /instagram|^ig$/i.test(String(q.utm_source || ''))) ? 'IG' : '';
    if (!pre) return;
    try {
      var u = new URL(h), t = u.searchParams.get('text') || '', code = 'Код заявки: ' + pre + '-' + (1000 + Math.floor(Math.random() * 9000));
      u.searchParams.delete('text');
      var rest = u.searchParams.toString();
      a.setAttribute('href', u.origin + u.pathname + '?' + (rest ? rest + '&' : '') + 'text=' + encodeURIComponent(t ? t + '\n\n' + code : 'Здравствуйте! ' + code));
    } catch (err) {}
  }, true);

  // клики по WhatsApp и телефону — дополнительные события (не основная конверсия)
  var me = document.currentScript;
  if (!(me && me.getAttribute('data-clicks') === 'off')) {
    document.addEventListener('click', function (e) {
      var a = e.target.closest && e.target.closest('a[href]'); if (!a) return;
      var h = a.getAttribute('href') || '';
      if (/^https:\/\/(wa\.me|api\.whatsapp\.com)/.test(h)) ev('whatsapp_click', {link_text: (a.textContent || '').trim().slice(0, 60), page_location: location.href});
      else if (h.indexOf('tel:') === 0) ev('phone_click', {page_location: location.href});
    }, true);
  }

  /* Заявки в CRM: каждая отправка формы (главный сайт и поддомены) параллельно уходит на сервер заявок
     (Cloudflare Worker → CRM + Telegram). Письмо на почту формы отправляют как раньше — это резервный канал.
     Одна отправка = один submission_id (он же ID заявки в письме), повторный клик не создаёт вторую сделку. */
  var LEAD_API = 'https://equipcn-assistant.sultanovzumakadyr.workers.dev/lead';
  function val(f, n) { var el = f.elements && f.elements[n]; return el && typeof el.value === 'string' ? el.value.trim() : ''; }
  function isConfirmed(d) { return !!(d && d.ok && d.crm === true && d.status === 'sent'); }
  function waitForConfirmation(o, place) {
    // Read-only status checks, never re-POST a lead (which could duplicate it).
    // Legacy Worker versions return the health payload, so stop if no status is provided.
    if (!/^L[0-9a-f]{32}$/.test(o.submission_id)) return;
    var delays = [2000, 4000, 8000, 15000, 30000], n = 0;
    function schedule() {
      if (n >= delays.length || denied()) return;
      setTimeout(function () {
        fetch(LEAD_API + '/status?id=' + encodeURIComponent(o.submission_id), {method: 'GET', cache: 'no-store', credentials: 'omit'})
          .then(function (r) { return r.ok ? r.json() : null; }).then(function (d) {
            if (isConfirmed(d)) lead(o.submission_id, place, d, o.attr);
            else if (d && /^(pending|processing|accepted)$/.test(d.status || '')) schedule();
          }).catch(function () {});
      }, delays[n++]);
    }
    schedule();
  }
  function crm(o, place) {
    return fetch(LEAD_API, {method: 'POST', headers: {'Content-Type': 'text/plain;charset=utf-8'}, body: JSON.stringify(o), keepalive: true})
      .then(function (r) { return r.json(); })
      .then(function (d) {
        if (isConfirmed(d)) lead(o.submission_id, place, d, o.attr);
        else if (d && d.ok && /^(pending|processing|accepted)$/.test(d.status || '')) waitForConfirmation(o, place);
        else if (!d || !d.ok || /^(review|failed)$/.test(d.status || '')) ev('crm_error', {error_type: String(d && (d.error || d.status) || 'server').slice(0, 30), form_location: place});
        return d;
      })
      .catch(function () { ev('crm_error', {error_type: 'network', form_location: place}); });
  }
  document.addEventListener('input', function (e) {
    var f = e.target && e.target.form; if (f && !f.__eqT0) f.__eqT0 = Date.now();
  }, true);
  document.addEventListener('submit', function (e) {
    var f = e.target;
    if (!f || !f.matches || !f.matches('form[data-lead], form.lead')) return;
    if (val(f, 'website') || val(f, '_honey')) return;                 // бот
    var fi = f.querySelector('input[type=file]');
    if (fi && fi.files && fi.files[0] && fi.files[0].size > 10 * 1024 * 1024) return;
    var phone = val(f, 'phone');
    if (phone.replace(/\D/g, '').length < 10) return;                  // форма сама покажет ошибку
    var product = val(f, 'product'), need = val(f, 'need') || val(f, 'msg');
    var sid = f.getAttribute('data-lead-id');
    var sig = phone.replace(/\D/g, '') + '|' + need + '|' + product;
    if (!sid || f.__eqSig !== sig) { sid = newId(); f.setAttribute('data-lead-id', sid); } // новая потребность = новая заявка
    if (f.__eqSent === sid) return;                                     // двойной клик
    f.__eqSent = sid; f.__eqSig = sig;
    var a = attr(), place = location.hostname + location.pathname;
    f.__eqCrm = crm({submission_id: sid, name: val(f, 'name'), phone: phone, email: val(f, 'email'), city: val(f, 'city'),
         need: need, product: product, page: location.href.split('#')[0],
         lead_channel: (product || /^\/(p|product)\//.test(location.pathname)) ? 'product_form' : 'form',
         attr: {ch: a.ch, q: a.q, lp: a.lp, ref: a.ref, t: a.t}, t_fill: f.__eqT0 ? Date.now() - f.__eqT0 : 0}, place);
    f.__eqCrm.then(function (d) {
      // A retry reuses the same submission_id; never create a new ID for the same attempt.
      if (!d || !d.ok) f.__eqSent = null;
      if (f.matches('form.lead') && d && d.ok && /^(sent|pending|processing|accepted)$/.test(d.status || '')) okSub(f);
    });
  }, true);
  /* Поддомены: заявка сохранена на сервере → показываем «Спасибо», даже если письмо-дубль на почту не ушло. */
  var OK_TXT = 'Спасибо! Заявка отправлена. Менеджер свяжется с вами и уточнит цену с доставкой.';
  function okSub(f) {
    var note = f.querySelector('.lead-note'), btn = f.querySelector('button[type=submit]');
    function apply() {
      if (note && note.textContent !== OK_TXT) note.textContent = OK_TXT;
      if (btn) { btn.disabled = true; btn.textContent = 'Заявка отправлена'; }
    }
    apply();
    if (note && window.MutationObserver && !f.__eqObs) {
      f.__eqObs = new MutationObserver(function () { if (/Не получилось/.test(note.textContent)) apply(); });
      f.__eqObs.observe(note, {childList: true, characterData: true, subtree: true});
      setTimeout(function () { f.__eqObs.disconnect(); f.__eqObs = null; if (btn) btn.disabled = false; }, 60000);
    }
  }

  window.EQT = {channelOf: channelOf, attr: attr, fields: fields, lead: lead, newId: newId, ev: ev, firstLead: firstLead, crm: crm};
})();

/* Логотип в шапке и подвале поддоменов ведёт на главную equipcngroup.com */
(function () {
  if (location.hostname === 'equipcngroup.com' || !/(^|\.)equipcngroup\.com$/.test(location.hostname)) return;
  var HOME = 'https://equipcngroup.com/';
  function fix() {
    var ls = document.querySelectorAll('a.logo');
    for (var i = 0; i < ls.length; i++) ls[i].href = HOME;
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', fix); else fix();
  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a.logo');
    if (a && a.href !== HOME) a.href = HOME;
  }, true);
})();
