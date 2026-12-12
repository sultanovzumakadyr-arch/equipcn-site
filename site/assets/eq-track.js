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
  var LS = window.localStorage, SS = window.sessionStorage;
  function get(s, k) { try { return JSON.parse(s.getItem(k) || 'null'); } catch (e) { return null; } }
  function set(s, k, v) { try { s.setItem(k, JSON.stringify(v)); } catch (e) {} }
  function denied() { try { return LS.getItem('eq_consent') === 'denied'; } catch (e) { return false; } }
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
    if (denied()) { writeCookie({}); return; }
    var p = new URLSearchParams(location.search), q = {}, tagged = false;
    KEYS.forEach(function (k) { var v = p.get(k); if (v) { q[k] = v.slice(0, 200); tagged = true; } });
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
    try { (window.dataLayer = window.dataLayer || []).push(Object.assign({event: name}, params || {})); } catch (e) {}
  }
  function attr() { return cur || readCookie() || {}; }
  function fields() {
    var a = attr(), q = a.q || {}, out = {
      'Канал': a.ch || 'Прямой заход',
      'Страница входа': a.lp || '',
      'Referrer': a.ref || '',
      'Страница заявки': location.href.split('#')[0]
    };
    ['utm_source', 'utm_medium', 'utm_campaign', 'utm_term', 'utm_content', 'gclid', 'yclid', 'oppref'].forEach(function (k) { if (q[k]) out[k] = q[k]; });
    out['Устройство'] = (matchMedia('(max-width:820px)').matches ? 'mobile' : 'desktop') + ' · ' + navigator.language;
    return out;
  }
  function firstLead(id) {
    if (!id) return false;
    var done = get(LS, 'eq_leads') || [];
    if (done.indexOf(id) >= 0) return false;
    done.push(id); set(LS, 'eq_leads', done.slice(-50));
    return true;
  }
  function lead(id, place) {
    if (!firstLead(id)) return false;
    ev('generate_lead', {lead_id: id, transaction_id: id, form_location: place || location.hostname, traffic_channel: attr().ch || 'Прямой заход',
                         landing_page: (attr().lp || '').replace(/^https?:\/\//, '').split('?')[0], currency: 'KZT', value: 1});
    return true;
  }
  function newId() { return 'L' + Date.now().toString(36).toUpperCase() + Math.random().toString(36).slice(2, 5).toUpperCase(); }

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

  window.EQT = {channelOf: channelOf, attr: attr, fields: fields, lead: lead, newId: newId, ev: ev, firstLead: firstLead};
})();
