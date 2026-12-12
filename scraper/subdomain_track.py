"""Единый учёт на поддоменах *.equipcngroup.com: GTM-NK97GKV7, общий eq-track.js, единая отправка заявок,
номер Улугбека (+7 778 758-63-54) для звонков и WhatsApp. Идемпотентно: можно запускать повторно.
Запуск: python3 subdomain_track.py /path/to/equipcn-moloko [...]"""
import pathlib, re, sys, json

GTM = json.loads((pathlib.Path(__file__).resolve().parent.parent / "data/tracking.json").read_text("utf8"))["gtm_id"]
HEAD = (f"<!--ECG-GTM--><script>(function(w,d,s,l,i){{w[l]=w[l]||[];w[l].push({{'gtm.start':new Date().getTime(),event:'gtm.js'}});"
        f"var f=d.getElementsByTagName(s)[0],j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;"
        f"j.src='https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);}})(window,document,'script','dataLayer','{GTM}');</script>"
        f"<script src=\"https://equipcngroup.com/assets/eq-track.js?v=1\"></script><!--/ECG-GTM-->")
BODY = (f'<!--ECG-GTMNS--><noscript><iframe src="https://www.googletagmanager.com/ns.html?id={GTM}" height="0" width="0" '
        f'style="display:none;visibility:hidden"></iframe></noscript>')
PHONES = [(r"\+7 \(708\) 208-34-47", "+7 (778) 758-63-54"), (r"\+7 708 208-34-47", "+7 778 758-63-54"),
          (r"\+7 708 208 34 47", "+7 778 758 63 54"), (r"\+?77082083447", "+77787586354"),
          (r"8618811309532", "77787586354"), (r"\+86 188 1130 9532", "+7 778 758-63-54")]

SEND = r'''function sendLead(form) {
  // единая отправка заявок EQUIP CN GROUP: те же поля атрибуции и события, что на equipcngroup.com
  var T = window.EQT;
  var d = new FormData(form);
  var note = form.querySelector('.lead-note');
  var btn = form.querySelector('button[type=submit]');
  if (d.get('_honey')) return false; // бот
  var phone = String(d.get('phone') || '').replace(/[^\d+]/g, '');
  if (phone.replace(/\D/g, '').length < 10) {
    if (note) note.textContent = 'Проверьте номер телефона: нужно не меньше 10 цифр.';
    if (T) T.ev('form_error', {form_location: location.hostname, error_type: 'phone'});
    return false;
  }
  var site = form.getAttribute('data-site') || location.origin;
  var id = form.getAttribute('data-lead-id') || (T ? T.newId() : 'L' + Date.now().toString(36).toUpperCase());
  form.setAttribute('data-lead-id', id); // повторная отправка той же формы = та же заявка
  var data = {
    _subject: 'Заявка с сайта ' + site.replace(/^https?:\/\//, '') + ' · ' + id,
    _template: 'table',
    'Имя': d.get('name') || '',
    'Телефон': d.get('phone') || '',
    'Город': d.get('city') || '',
    'Оборудование': d.get('product') || '',
    'Задача': d.get('msg') || '',
    'Страница': location.href,
    'Направление': location.hostname.split('.')[0]
  };
  if (T) { var F = T.fields(); for (var k in F) if (F[k]) data[k] = F[k]; }
  data['ID заявки'] = id;
  if (btn) { btn.disabled = true; btn.textContent = 'Отправляем…'; }
  var ac = window.AbortController ? new AbortController() : null;
  if (ac) setTimeout(function () { ac.abort(); }, 45000);
  fetch(form.getAttribute('data-endpoint'), {
    signal: ac ? ac.signal : undefined,
    method: 'POST',
    headers: { 'Content-Type': 'application/json', 'Accept': 'application/json' },
    body: JSON.stringify(data)
  }).then(function (r) { return r.json(); }).then(function (r) {
    if (!(r && String(r.success) === 'true')) throw new Error('not sent');
    if (T) T.lead(id, location.hostname + location.pathname); // generate_lead — один раз на заявку
    form.removeAttribute('data-lead-id');
    form.reset();
    if (note) note.textContent = 'Спасибо! Заявка отправлена. Менеджер свяжется с вами и уточнит цену с доставкой.';
    if (btn) btn.textContent = 'Заявка отправлена';
  }).catch(function () {
    if (T) T.ev('form_error', {form_location: location.hostname, error_type: 'send'});
    if (note) note.textContent = 'Не получилось отправить заявку. Позвоните нам или напишите в WhatsApp — кнопка ниже.';
    if (btn) { btn.disabled = false; btn.textContent = 'Отправить заявку'; }
  });
  return false;
}
// form_start — первое касание формы
document.addEventListener('focusin', function (e) {
  var f = e.target.closest && e.target.closest('form.lead');
  if (!f || f.__started || !window.EQT) return;
  f.__started = 1; EQT.ev('form_start', {form_location: location.hostname + location.pathname});
});
'''

def fix_app(p):
    s = p.read_text("utf8")
    if "единая отправка заявок EQUIP CN GROUP" in s:
        s = re.sub(r"function sendLead\(form\) \{.*?\n// form_start.*?\n\}\);\n", lambda m: SEND, s, flags=re.S)
    else:
        a = s.index("function sendLead(form) {")
        b = s.index("\n  return false;\n}", a) + len("\n  return false;\n}\n")
        s = s[:a] + SEND + s[b:]
    p.write_text(s, "utf8")

def fix_html(p, HEAD):
    s = p.read_text("utf8"); o = s
    for a, b in PHONES: s = re.sub(a, b, s)
    s = re.sub(r"<!--ECG-GTM-->.*?<!--/ECG-GTM-->", "", s, flags=re.S)
    s = s.replace(BODY, "")
    s = re.sub(r'(<meta charset="?utf-8"?[^>]*>)', lambda m: m.group(1) + HEAD, s, count=1, flags=re.I)
    if HEAD not in s: s = s.replace("<head>", "<head>" + HEAD, 1)
    s = re.sub(r"(<body[^>]*>)", lambda m: m.group(1) + BODY, s, count=1)
    if s != o: p.write_text(s, "utf8")
    return s.count("googletagmanager.com/gtm.js"), s.count("ns.html?id=")

for root in map(pathlib.Path, sys.argv[1:]):
    # на сайтах со своим lead.js (лазер) клики WhatsApp/телефон уже считает lead.js — eq-track их не дублирует
    HEAD_ = HEAD.replace('eq-track.js?v=1"', 'eq-track.js?v=1" data-clicks="off"') if (root / "assets/lead.js").exists() else HEAD
    if (root / "app.js").exists(): fix_app(root / "app.js")
    n = bad = 0
    for p in root.rglob("*.html"):
        if ".git" in p.parts: continue
        g, ns = fix_html(p, HEAD_); n += 1
        if (g, ns) != (1, 1): bad += 1
    for p in list(root.rglob("*.txt")) + list(root.rglob("*.xml")) + list(root.rglob("*.js")):
        if ".git" in p.parts: continue
        s = p.read_text("utf8", "ignore"); o = s
        for a, b in PHONES: s = re.sub(a, b, s)
        if s != o: p.write_text(s, "utf8")
    print(root.name, "страниц:", n, "без/с двойным GTM:", bad)
