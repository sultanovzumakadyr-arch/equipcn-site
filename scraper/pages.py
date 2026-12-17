"""Отдельные страницы для поисковиков: /p/<код> (товар), /c/<группа> (направление) и sitemap.xml.

Вызывается из build.py после сборки index.html. Дизайн — облегчённая версия главной.
"""
import datetime
import html
import json
import re

SITE = "https://equipcngroup.com"
WA = "https://wa.me/77787586354"
PHONE = "+7 778 758-63-54"
TODAY = datetime.date.today().isoformat()

CSS = """
:root{--bg:#f5f8fd;--navy:#0B3D91;--accent:#2F80ED;--logo:#1F5FC9;--text:#0f1d33;--muted:#5b6b82;--edge:#dbe4f1;
--display:"Manrope",system-ui,sans-serif;--body:"Golos Text",system-ui,-apple-system,"Segoe UI",sans-serif}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--text);font:16px/1.6 var(--body)}
a{color:var(--logo)}.wrap{max-width:1120px;margin:0 auto;padding:0 20px}
header{background:#fff;border-bottom:1px solid var(--edge)}header .wrap{display:flex;align-items:center;justify-content:space-between;height:64px;gap:12px}
.logo{display:flex;align-items:center;gap:8px;text-decoration:none;color:var(--navy);font:800 1.05rem var(--display);letter-spacing:.02em;white-space:nowrap}
.pnav{display:flex;gap:18px;font-size:.95rem}.pnav a{color:var(--text);text-decoration:none}.pnav a:hover{color:var(--logo)}
.btn{display:inline-flex;align-items:center;justify-content:center;gap:8px;border-radius:999px;padding:13px 22px;font-weight:600;text-decoration:none;border:0}
.btn.wa{background:var(--accent);color:#fff}.btn.tel{background:#fff;color:var(--navy);border:1px solid var(--edge)}
.crumbs{font-size:.88rem;color:var(--muted);margin:18px 0}.crumbs a{color:var(--muted)}
h1{font:800 clamp(1.5rem,3.4vw,2.3rem)/1.15 var(--display);margin:0 0 12px;color:var(--text)}
.prod{display:grid;grid-template-columns:1.05fr 1fr;gap:28px;align-items:start}
.gal{background:#fff;border:1px solid var(--edge);border-radius:20px;padding:12px}
.gal .main{width:100%;aspect-ratio:1;object-fit:contain;border-radius:14px;background:#fff}
.thumbs{display:flex;gap:8px;margin-top:8px;flex-wrap:wrap}.thumbs img{width:74px;height:74px;object-fit:cover;border-radius:10px;border:1px solid var(--edge);cursor:pointer}
.price{font:800 1.7rem var(--display);color:var(--navy);margin:6px 0 4px}.price small{font:500 1rem var(--body);color:var(--muted)}
.note{color:var(--muted);font-size:.9rem;margin:0 0 18px}.cta{display:flex;flex-wrap:wrap;gap:10px;margin-bottom:22px}
.card{background:#fff;border:1px solid var(--edge);border-radius:18px;padding:20px 22px;margin-bottom:18px}
.card h2{font:700 1.15rem var(--display);margin:0 0 10px}.card p{margin:0 0 10px}
table{width:100%;border-collapse:collapse}td{padding:8px 0;border-bottom:1px solid var(--edge);vertical-align:top}td:first-child{color:var(--muted);width:45%;padding-right:12px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:14px;margin:18px 0 30px}
.it{background:#fff;border:1px solid var(--edge);border-radius:16px;overflow:hidden;text-decoration:none;color:var(--text);display:flex;flex-direction:column}
.it img{width:100%;aspect-ratio:4/3;object-fit:cover;background:#eaf1fc}.it .ph{aspect-ratio:4/3;background:#eaf1fc}
.it b{display:block;padding:12px 14px 4px;font-weight:600;line-height:1.35}.it span{padding:0 14px 14px;color:var(--navy);font-weight:700}
.dirs{display:flex;flex-wrap:wrap;gap:8px;margin:10px 0 0}.dirs a{background:#fff;border:1px solid var(--edge);border-radius:999px;padding:7px 14px;text-decoration:none;color:var(--text);font-size:.92rem}
footer{border-top:1px solid var(--edge);margin-top:40px;padding:26px 0;color:var(--muted);font-size:.9rem}
.btn-main{background:var(--accent);color:#fff}.btn-line{background:#fff;color:var(--navy);border:1px solid var(--edge)}
.lead-box{display:grid;grid-template-columns:1fr 420px;gap:28px;align-items:start;background:linear-gradient(135deg,#0B3D91,#1F5FC9);color:#fff;border-radius:24px;padding:clamp(22px,4vw,40px);margin:24px 0}
.lead-box h2{font:800 clamp(1.4rem,3vw,2rem)/1.2 var(--display);margin:0 0 10px}.lead-box p{color:#d5e3fa;margin:0 0 10px}
.nf{display:flex;align-items:center;justify-content:space-between;gap:16px;flex-wrap:wrap;background:#fff;border:1px dashed #b9cbe6;border-radius:18px;padding:18px 22px;margin:20px 0}
.nf p{margin:4px 0 0;color:var(--muted)}
.ben{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:12px;margin:18px 0}
.ben div{background:#fff;border:1px solid var(--edge);border-radius:16px;padding:16px}.ben b{display:block;margin-bottom:4px}.ben span{color:var(--muted);font-size:.93rem}
.faq details{background:#fff;border:1px solid var(--edge);border-radius:14px;padding:14px 18px;margin-bottom:10px}.faq summary{font-weight:600;cursor:pointer}.faq p{margin:10px 0 0;color:#334155}
.steps{counter-reset:s;display:grid;grid-template-columns:repeat(auto-fill,minmax(160px,1fr));gap:10px;margin:14px 0}
.steps div{background:#fff;border:1px solid var(--edge);border-radius:14px;padding:14px;font-size:.92rem}.steps div:before{counter-increment:s;content:counter(s);display:block;font:800 1.3rem var(--display);color:var(--accent)}
.hero2{background:#fff;border:1px solid var(--edge);border-radius:24px;padding:clamp(20px,4vw,36px);margin:0 0 24px}
.lead2{font-size:1.1rem;color:#334155;margin:0 0 14px}.chk{list-style:none;padding:0;margin:0 0 18px;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px 18px}
.chk li:before{content:"✓ ";color:#128C3E;font-weight:800}.btn.wag{background:#128C3E;color:#fff}
.trust2{display:flex;flex-wrap:wrap;gap:8px 18px;color:var(--muted);font-size:.92rem}.trust2 b{color:var(--text)}
.rv2{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:12px;margin:14px 0 8px}.rv2 div{background:#fff;border:1px solid var(--edge);border-radius:16px;padding:16px}
.rv2 .st{color:#E8A317;letter-spacing:2px}.rv2 p{margin:6px 0}.rv2 small{color:var(--muted)}
@media(max-width:600px){.chk{grid-template-columns:1fr}}
@media(max-width:820px){.prod{grid-template-columns:1fr}.cta .btn{flex:1}.lead-box{grid-template-columns:1fr}.hide-m{display:none}}
:root{--bg:#060f1c;--bg2:#0c192a;--navy:#e8f1ff;--accent:#1257fa;--light:#87b9ff;--logo:#83b7ff;--text:#f5f8ff;--muted:#b5c5da;--glass:#101e30;--edge:#253951;color-scheme:dark}
body{background:var(--bg)}body>header{background:#040c17ed;backdrop-filter:blur(16px);border-bottom:1px solid #ffffff18}
body .btn,.eq-open3d,.eq-3d button{border-radius:9px;font-weight:650;box-shadow:none}
body .btn-line,body .btn.tel{background:#13233a;color:#fff;border-color:#37506c}
body .btn-main,body .btn.wa,.eq-open3d,.eq-3d button{background:#104ffe;color:#fff}
.eq-open3d,.eq-3d button{cursor:pointer;border:0;font:600 16px/1.4 var(--body);padding:13px 20px}
.eq-open3d{display:block;width:calc(100% - 24px);margin:12px}
dialog.eq-3d{width:min(98vw,1280px);max-height:96dvh;background:#071425;color:white;border:1px solid #324961;border-radius:18px;padding:16px;margin:auto}
.eq-3d::backdrop,#eq-request::backdrop{background:#010612cf;backdrop-filter:blur(6px)}
.eq-3d header{display:flex;align-items:center;justify-content:space-between;gap:12px;background:transparent;padding-bottom:10px}
.eq-3d header button{font-size:24px;padding:4px 14px}
.eq-3d model-viewer{display:block;width:100%;height:65vh;height:65dvh;background:radial-gradient(#42576d,#111e30);border-radius:12px}
.eq-3d [role=status]{padding:12px 0;color:#c6d6eb}.eq-3d footer{margin:0;padding:12px 0 0}
.eq-3d footer[hidden]{display:none}
body [data-leadform],body .lf{color-scheme:light;--text:#101c2c;--navy:#103f80;--muted:#4c607b;--edge:#cdd9e9;--glass:white;--bg:#f3f7ff;--bg2:#edf4fe;color:#101c2c}
@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto!important}*,*::before,*::after{transition:none!important;animation:none!important}}
body .gal,body .card,body .it,body .dirs a,body .nf,body .ben div,body .faq details,body .steps div,body .hero2,body .rv2 div,body .mbar{background:#101e30;color:#f5f8ff;border-color:#273d57}
body .lead2,body .chk,body .lead-box h2{color:#e2ecff}body .price,body .it span{color:#93c1ff}
body .gal .main,body .it img{object-fit:contain;background:white}
body .it{transition:transform .22s,border-color .22s}body .it:hover{transform:translateY(-3px);border-color:#4e90ff}
body .logo{color:white;--logo:#fff}
body .prod>*{min-width:0}body .wrap{overflow-wrap:anywhere}
body .grid{grid-template-columns:repeat(auto-fill,minmax(min(230px,100%),1fr))}
body .lead-box [data-leadform]{color:#15213a}
body .mbar .m1{background:#104fff;color:white}
"""

MODEL_VIEW = r"""<script>
function equipViewer(host,p){
  const path=p.model3dUrl||p.modelUrl;
  if(!host||p.model3dAvailable===false||typeof path!=='string'||!path.trim())return;
  let src;
  try{src=new URL(path,document.baseURI)}catch{return}
  if(!/\.(glb|gltf)$/i.test(src.pathname)||src.username||src.password||
    (src.protocol!=='https:'&&src.origin!==location.origin))return;
  const launch=document.createElement('button');
  launch.type='button';launch.className='eq-open3d';launch.textContent='Смотреть в 3D';
  host.append(launch);
  launch.onclick=async()=>{
    const panel=document.createElement('dialog');
    panel.className='eq-3d';panel.setAttribute('aria-label','3D-обзор');
    panel.innerHTML='<header><strong></strong><button type="button" aria-label="Закрыть">×</button></header><div role="status">Загружаем 3D-модель…</div><footer hidden><button type="button">Сбросить ракурс</button></footer>';
    panel.querySelector('strong').textContent=p.name;
    const status=panel.querySelector('[role=status]'),controls=panel.querySelector('footer');
    document.body.append(panel);panel.showModal();
    let view,ended=false;
    const fail=()=>{ended=true;view?.remove();controls.hidden=true;status.textContent='Модель недоступна. Закройте окно, чтобы вернуться к фотографиям.'};
    const timeout=setTimeout(fail,30000);
    panel.querySelector('header button').onclick=()=>panel.close();
    panel.onclose=()=>{ended=true;clearTimeout(timeout);panel.remove();launch.focus()};
    try{
      if(!customElements.get('model-viewer'))await import('https://cdn.jsdelivr.net/npm/@google/model-viewer@4.0.0/dist/model-viewer.min.js');
      if(ended)return;
      view=document.createElement('model-viewer');
      view.setAttribute('camera-controls','');view.setAttribute('touch-action','pan-y');
      view.setAttribute('shadow-intensity','1');view.alt=p.name;
      view.addEventListener('load',()=>{
        clearTimeout(timeout);controls.hidden=false;
        status.textContent='Вращайте мышью или пальцем. Для приближения прокрутите колесо или разведите два пальца.';
        window.EQ?.ev?.('view_3d',{item_id:p.id});
      },{once:true});
      controls.querySelector('button').onclick=()=>{view.cameraOrbit='0deg 75deg 105%';view.cameraTarget='auto auto auto';view.fieldOfView='auto';view.jumpCameraToGoal()};
      view.addEventListener('error',fail,{once:true});
      view.addEventListener('camera-change',function moved(e){
        if(e.detail.source!=='user-interaction')return;
        view.removeEventListener('camera-change',moved);window.EQ?.ev?.('interact_3d',{item_id:p.id});
      });
      view.src=src.href;status.after(view);
    }catch{fail()}
  };
}
const item=document.querySelector('.prod[data-model]');
if(item)equipViewer(item.querySelector('.gal'),{name:item.dataset.name,id:item.dataset.viewItem,model3dUrl:item.dataset.model});
</script>"""

LOGO = ('<svg width="28" height="28" viewBox="0 0 48 48" aria-hidden="true"><g fill="#1F5FC9">'
        '<circle cx="24" cy="24" r="13"/>' + "".join(
            f'<rect x="20" y="2" width="8" height="10" rx="2" transform="rotate({a} 24 24)"/>' for a in range(0, 360, 45)) +
        '</g><circle cx="24" cy="24" r="5" fill="#fff"/></svg>')


def esc(s):
    return html.escape(str(s or ""), quote=True)


def img_url(u):
    return u if u.startswith("http") else "/" + u.lstrip("/")


def abs_img(u):
    return u if u.startswith("http") else SITE + "/" + u.lstrip("/")


def price_parts(price):
    p = str(price or "").strip()
    n = int(re.sub(r"\D", "", p) or 0)
    if not n:
        return None, "Цену уточняйте у менеджера"
    txt = f"{n:,}".replace(",", " ") + " ₸"
    return n, ("от " + txt if p.startswith("~") else txt)


def page(title, desc, canonical, body, head_extra="", image=None):
    og = image or SITE + "/og.jpg"
    return f"""<!DOCTYPE html>
<html lang="ru"><head><meta charset="utf-8"><link rel="icon" href="/favicon.ico" sizes="48x48"><link rel="icon" type="image/png" sizes="96x96" href="/favicon-96.png"><link rel="icon" type="image/svg+xml" href="/favicon.svg"><link rel="apple-touch-icon" href="/apple-touch-icon.png"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title><meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{canonical}">
<meta property="og:type" content="website"><meta property="og:site_name" content="EQUIP CN GROUP"><meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}"><meta property="og:url" content="{canonical}"><meta property="og:image" content="{esc(og)}">
<meta name="referrer" content="no-referrer">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Manrope:wght@700;800&family=Golos+Text:wght@400;500;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/lead.css"><style>{CSS}</style>{head_extra}</head><body>
<header><div class="wrap"><a class="logo" href="/">{LOGO}EQUIP CN GROUP</a><nav class="pnav hide-m"><a href="/#catalog">Каталог</a><a href="/about">О компании</a><a href="/voprosy">Вопросы</a></nav><div style="display:flex;gap:8px"><a class="btn tel hide-m" href="tel:+77787586354">{PHONE}</a><a class="btn wa" href="#lead">Получить расчёт</a></div></div></header>
<main class="wrap">{body}</main>
<footer><div class="wrap">© 2020–2026 EQUIP CN GROUP · Подбор и поставка промышленного оборудования из Китая · Алматы, ул. Жандосова, 4В · <a href="tel:+77787586354">{PHONE}</a> · WhatsApp <a href="https://wa.me/77787586354">+7 778 758-63-54</a> · <a href="mailto:sales@equipcngroup.com">sales@equipcngroup.com</a> · Доставка по Казахстану и СНГ
<div class="dirs">{{DIRS}}</div><div class="dirs">{{LANDS}}</div><div class="dirs">{{SEO_LINKS}}</div><div class="dirs">{{SUB_LINKS}}</div><p><a href="/about">О компании</a> · <a href="/voprosy">Вопросы и ответы</a> · <a href="/privacy">Политика обработки данных</a></p></div></footer>
<div class="mbar"><a class="m1" href="#lead">Получить расчёт</a><a class="m2" href="{WA}" target="_blank" rel="noopener">WhatsApp</a></div>
<script defer src="/assets/eq-track.js?v=3" data-clicks="off"></script><script defer src="/assets/lead.js?v=7"></script><script defer src="/assets/assistant.js?v=5"></script>
</body></html>"""


def assistant_kb(products, gname, sp):
    """База знаний для ИИ-ассистента на сайте (Cloudflare Worker читает /assistant-kb.txt)."""
    strip = lambda t: re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", t)).strip()
    out = ["# EQUIP CN GROUP — справка для ассистента", "",
           sp.org_ld()["description"],
           f"Контакты: {sp.ADDR}; телефон и WhatsApp {sp.PHONE}; почта {sp.EMAIL}; сайт {sp.SITE}; Instagram @equipcngroup. Работаем Пн–Пт 10:00–18:00. С 2020 года. Рейтинг 5,0 в 2ГИС.",
           "Условия: договор с ТОО, НДС к зачёту, ЭСФ; видео-проверка оборудования на заводе до оплаты; доставка обычно 30–45 дней по Казахстану; монтаж, запуск и запчасти по договорённости; КП от 3 проверенных заводов за 48 часов. Цены в каталоге «от» — за базовую комплектацию без доставки; точная цена с доставкой — в коммерческом предложении. Поставляем любое оборудование из Китая, даже если его нет в каталоге.",
           "", "## Отдельные сайты направлений"]
    out += [f"- {n}: https://{s}.equipcngroup.com/" for s, n in sp.SUBDOMAINS]
    out += ["", "## Страницы направлений"]
    out += [f"- {x['h1']}: {sp.SITE}/{x['slug']}" for x in sp.PAGES]
    out += ["", "## Частые вопросы"]
    seen = set()
    for q, a in [(q, a) for _, q, a in sp.QA] + [qa for x in sp.PAGES for qa in x["faq"]]:
        if q in seen:
            continue
        seen.add(q)
        out.append(f"В: {q}\nО: {strip(a)}")
    out += ["", f"## Каталог (название | цена от | раздел | ссылка — добавляй к {sp.SITE})"]
    for p in products:
        price = price_parts(p.get("price"))[1] if str(p.get("price") or "").strip() else "цена по запросу"
        nm = re.split(r"\s+[|—]\s+", p["name"])[0][:90]
        out.append(f"- {nm} | {price} | {gname.get(p.get('cat'), '')} | /p/{p['id']}")
    return "\n".join(out) + "\n"


def assistant_kb_full(products, gname):
    """Расширенный каталог для ИИ-помощника менеджеров: описание, характеристики, ссылка на Сату."""
    strip = lambda t: re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", str(t or ""))).strip()
    out = ["# Каталог EQUIP CN GROUP для менеджеров (сайт + Сату)", ""]
    for p in products:
        price = price_parts(p.get("price"))[1] if str(p.get("price") or "").strip() else "цена по запросу"
        specs = "; ".join(f"{a}: {b}" for a, b in (p.get("specs") or [])[:8])
        satu = ("https://satu.kz" + p["path"]) if str(p.get("path") or "").startswith("/p") else ""
        out.append(f"## {p['name'][:140]}\nЦена: {price} | Раздел: {gname.get(p.get('cat'), '')} | Сайт: {SITE}/p/{p['id']}" + (f" | Сату: {satu}" if satu else "")
                   + (f"\nХарактеристики: {specs[:600]}" if specs else "") + (f"\nОписание: {strip(p.get('desc'))[:350]}" if p.get("desc") else ""))
    return "\n".join(out) + "\n"


NOT_FOUND = ('<div class="nf"><div><b>Не нашли нужное оборудование?</b><p>Отправьте нам фото или техническое задание — '
             'подберём подходящий вариант в Китае.</p></div><a class="btn btn-main" href="#lead">Отправить фото или ТЗ</a></div>')


def lead_box(title, text, place, need=""):
    return (f'<section class="lead-box" data-place="{place}"><div><h2>{esc(title)}</h2><p>{esc(text)}</p>'
            '<p>Без регистрации: достаточно описания и телефона. Можно приложить фото или ТЗ.</p></div>'
            f'<div id="lead" data-leadform data-need="{esc(need)}"></div></section>')


def build(products, groups, out_dir, tracking="", logo=None):
    global LOGO
    if logo: LOGO = logo
    """products: список товаров как в index.html; groups: [(ключ, название)]."""
    gname = dict(groups)
    by_cat = {}
    for p in products:
        by_cat.setdefault(p["cat"], []).append(p)
    live = [(k, v) for k, v in groups if by_cat.get(k)]
    dirs = "".join(f'<a href="/c/{k}">{esc(v)} ({len(by_cat[k])})</a>' for k, v in live)

    pdir, cdir = out_dir / "p", out_dir / "c"
    for d in (pdir, cdir):
        d.mkdir(parents=True, exist_ok=True)
        for f in d.glob("*.html"):
            f.unlink()

    urls = [(SITE + "/", "1.0")]
    for k, v in live:
        items = by_cat[k]
        cards = []
        for p in items:
            _, ptxt = price_parts(p.get("price"))
            im = p.get("images") or []
            pic = f'<img loading="lazy" src="{esc(img_url(im[0]))}" alt="{esc(p["name"])}">' if im else '<div class="ph"></div>'
            cards.append(f'<a class="it" href="/p/{esc(p["id"])}">{pic}<b>{esc(p["name"])}</b><span>{esc(ptxt)}</span></a>')
        title = f"{v} из Китая — купить в Казахстане | EQUIP CN GROUP"
        desc = (f"{v}: {len(items)} позиций напрямую с заводов Китая. "
                f"Подбор под задачу, под ключ, доставка по Казахстану и СНГ. Цены и КП в WhatsApp.")
        body = (f'<div class="crumbs"><a href="/">Главная</a> / {esc(v)}</div><h1>{esc(v)}</h1>'
                f'<p class="note">{len(items)} позиций под заказ напрямую с заводов Китая. Не нашли нужное — пришлите ТЗ или фото, подберём.</p>'
                f'<div class="cta"><a class="btn wa" href="{WA}?text={esc("Здравствуйте! Интересует: " + v)}" target="_blank" rel="noopener">Подобрать в WhatsApp</a>'
                f'<a class="btn tel" href="tel:+77787586354">{PHONE}</a></div><div class="grid" data-view-list="{k}" data-name="{esc(v)}">{"".join(cards)}</div>'
                + NOT_FOUND + lead_box("Получите расчёт стоимости с доставкой", "Опишите, что нужно, — подберём производителя в Китае и посчитаем стоимость до вашего объекта.", "category"))
        ld = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Главная", "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": v, "item": f"{SITE}/c/{k}"}]}
        il = {"@context": "https://schema.org", "@type": "ItemList", "name": v, "numberOfItems": len(items),
              "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": f"{SITE}/p/{q['id']}", "name": q["name"]} for i, q in enumerate(items[:100])]}
        h = page(title, desc, f"{SITE}/c/{k}", body, tracking + "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in (ld, il)))
        (cdir / f"{k}.html").write_text(h.replace("{DIRS}", dirs), "utf8")
        urls.append((f"{SITE}/c/{k}", "0.8"))

    name_cnt = {}
    for p in products:
        name_cnt[p["name"]] = name_cnt.get(p["name"], 0) + 1
    for p in products:
        pid, name, cat = p["id"], p["name"], p["cat"]
        if name_cnt[name] > 1:  # одинаковые названия у разных товаров — различаем кодом (уникальные title и H1)
            name = f"{name} (код {pid})"
        g = gname.get(cat, "Оборудование")
        n, ptxt = price_parts(p.get("price"))
        ims = [img_url(u) for u in (p.get("images") or [])]
        desc_txt = re.sub(r"\s+", " ", p.get("desc") or "").strip()
        meta = f"{name} — {ptxt.lower() if n else 'цену уточняйте у менеджера'}. Напрямую с завода в Китае, доставка по Казахстану и СНГ. " + desc_txt
        meta = meta[:157].rsplit(" ", 1)[0] + "…" if len(meta) > 160 else meta
        gal = ""
        if ims:
            th = "".join(f'<img src="{esc(u)}" alt="{esc(name)} — фото {i + 1}" onclick="document.getElementById(\'mi\').src=this.src">' for i, u in enumerate(ims[:6]))
            gal = f'<div class="gal"><img id="mi" class="main" src="{esc(ims[0])}" alt="{esc(name)}">' + (f'<div class="thumbs">{th}</div>' if len(ims) > 1 else "") + "</div>"
        else:
            gal = '<div class="gal"><div class="main" style="background:#eaf1fc"></div></div>'
        paras = "".join(f"<p>{esc(x)}</p>" for x in re.split(r"\n\s*\n|\n", p.get("desc") or "") if x.strip())
        specs = "".join(f"<tr><td>{esc(a)}</td><td>{esc(b)}</td></tr>" for a, b in (p.get("specs") or []))
        wa_text = f"Здравствуйте! Интересует {name} (код {pid}), {SITE}/p/{pid}"
        info = (f'<div><div class="crumbs"><a href="/">Главная</a> / <a href="/c/{esc(cat)}">{esc(g)}</a></div>'
                f'<h1>{esc(name)}</h1><div class="price">{esc(ptxt)}</div>'
                f'<p class="note">Под заказ · Код товара: {esc(pid)}' + (" · Цена за базовую комплектацию, без доставки" if n else "") + '</p>'
                '<p class="note">Доставка по Казахстану и СНГ — стоимость доставки включим в расчёт.</p>'
                f'<div id="lead" data-place="product-page" data-leadform data-title="Узнать стоимость с доставкой" data-product="{esc(name)} (код {esc(pid)})" data-need="Нужна стоимость с доставкой: {esc(name)}"></div>'
                f'<div class="cta" style="margin-top:12px"><a class="btn tel" href="{WA}?text={esc(wa_text)}" target="_blank" rel="noopener">Спросить в WhatsApp</a>'
                f'<a class="btn tel" href="tel:+77787586354">Позвонить: {PHONE}</a></div>'
                + (f'<div class="card"><h2>Характеристики</h2><table>{specs}</table></div>' if specs else "") + "</div>")
        model_attr = f' data-model="{esc(p["model3dUrl"])}"' if p.get("model3dUrl") else ""
        body = (f'<div class="prod"{model_attr} data-view-item="{esc(pid)}" data-name="{esc(name)}" data-cat="{esc(g)}">{gal}{info}</div>'
                + (f'<div class="card"><h2>Описание</h2>{paras}</div>' if paras else "")
                + f'<p><a href="/c/{esc(cat)}">← Все товары: {esc(g)}</a> · <a href="/#p-{esc(pid)}">Открыть в каталоге</a></p>')
        if model_attr:
            body += MODEL_VIEW
        ld = {"@context": "https://schema.org", "@type": "Product", "name": name, "sku": pid, "category": g,
              "description": desc_txt[:500] or name,
              "url": f"{SITE}/p/{pid}"}
        if ims:
            ld["image"] = [abs_img(u) for u in ims[:3]]
        mf = dict(p.get("specs") or []).get("Производитель", "")
        if mf and mf != "Собственное производство":
            ld["brand"] = {"@type": "Brand", "name": mf}
        if n:  # цена «от» за базовую комплектацию — как минимальная цена, без выдумывания точной
            ld["offers"] = {"@type": "Offer", "url": f"{SITE}/p/{pid}", "priceCurrency": "KZT", "price": n,
                            "priceSpecification": {"@type": "PriceSpecification", "minPrice": n, "priceCurrency": "KZT"},
                            "availability": "https://schema.org/PreOrder", "itemCondition": "https://schema.org/NewCondition",
                            "seller": {"@id": SITE + "/#org", "@type": "Organization", "name": "EQUIP CN GROUP"}}
        bc = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Главная", "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": g, "item": f"{SITE}/c/{cat}"},
            {"@type": "ListItem", "position": 3, "name": name, "item": f"{SITE}/p/{pid}"}]}
        extra = tracking + "".join('<script type="application/ld+json">' + json.dumps(x, ensure_ascii=False).replace("</", "<\\/") + "</script>" for x in (ld, bc))
        title = f"{name} — купить в Казахстане | EQUIP CN GROUP"
        h = page(title, meta, f"{SITE}/p/{pid}", body, extra, abs_img(ims[0]) if ims else None)
        (pdir / f"{pid}.html").write_text(h.replace("{DIRS}", dirs), "utf8")
        urls.append((f"{SITE}/p/{pid}", "0.6"))

    lands = "".join(f'<a href="/l/{s}">{esc(h)}</a>' for s, h, _, _ in LANDINGS if s not in LANDING_CANON)
    urls += build_landings(products, gname, out_dir, tracking, dirs, lands)
    import seo_pages, sys
    urls += seo_pages.build_all(products, gname, out_dir, sys.modules[__name__], tracking, dirs, lands)
    counts = {k: len(v) for k, v in by_cat.items()}
    (out_dir / "llms.txt").write_text(seo_pages.llms_txt(groups, counts), "utf8")
    (out_dir / "assistant-kb.txt").write_text(assistant_kb(products, gname, seo_pages), "utf8")
    (out_dir / "assistant-kb-full.txt").write_text(assistant_kb_full(products, gname), "utf8")
    (out_dir / "privacy.html").write_text(page("Политика обработки данных | EQUIP CN GROUP", "Как EQUIP CN GROUP обрабатывает данные из заявок.",
                                               f"{SITE}/privacy", PRIVACY, tracking).replace("{DIRS}", dirs).replace("{LANDS}", lands), "utf8")
    import seo_pages
    seo_links = "".join(f'<a href="/{x["slug"]}">{esc(x["h1"])}</a>' for x in seo_pages.PAGES)
    sub_links = "".join(f'<a href="https://{s_}.equipcngroup.com/">{esc(n_)}</a>' for s_, n_ in seo_pages.SUBDOMAINS)
    for f in list(pdir.glob("*.html")) + list(cdir.glob("*.html")) + list((out_dir / "l").glob("*.html")) + [out_dir / f"{x}.html" for x in ["privacy", "about", "voprosy", "projects"] + [y["slug"] for y in seo_pages.PAGES]]:
        if f.exists():
            f.write_text(f.read_text("utf8").replace("{LANDS}", lands).replace("{SEO_LINKS}", seo_links).replace("{SUB_LINKS}", sub_links), "utf8")
    # lastmod: дата меняется только когда меняется содержимое страницы
    import hashlib
    lm_path = out_dir.parent / "data" / "lastmod.json"
    lm = json.loads(lm_path.read_text("utf8")) if lm_path.exists() else {}
    def page_file(u):
        path = u[len(SITE):].strip("/")
        return out_dir / ("index.html" if not path else path + ".html")
    for u, _ in urls:
        f = page_file(u)
        if not f.exists():
            continue
        txt = re.sub(r'<script[^>]*>window\.EQ_CFG.*?</script>', "", f.read_text("utf8"), flags=re.S)
        hsh = hashlib.md5(txt.encode()).hexdigest()[:12]
        if lm.get(u, {}).get("h") != hsh:
            lm[u] = {"h": hsh, "d": TODAY}
    lm_path.write_text(json.dumps(lm, ensure_ascii=False, indent=0), "utf8")
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    sm += [f"<url><loc>{u}</loc><lastmod>{lm.get(u, {}).get('d', TODAY)}</lastmod><priority>{pr}</priority></url>" for u, pr in urls]
    sm.append("</urlset>")
    (out_dir / "sitemap.xml").write_text("\n".join(sm) + "\n", "utf8")
    return len(urls), dirs, lands


# ---------- посадочные страницы для рекламы: /l/<slug> ----------
BEN = [("Прямые поставки", "Покупаем у производителя, без цепочки посредников."),
       ("Официальный договор", "Цена, комплектация и сроки фиксируются в договоре."),
       ("Проверка перед отправкой", "Проверяем оборудование до отгрузки с завода."),
       ("Закупка и логистика", "Сопровождаем закупку и доставку до вашего объекта.")]
STEPS = ["Вы оставляете заявку", "Уточняем техническое задание", "Подбираем производителей в Китае",
         "Присылаем коммерческое предложение", "Заключаем договор и организуем закупку", "Проверяем и доставляем оборудование"]
FAQ = [("Как узнать точную стоимость?", "Оставьте заявку: что нужно и телефон. Мы уточним задачу и пришлём коммерческое предложение со стоимостью оборудования и доставки до вашего города."),
       ("Можно заказать оборудование, которого нет на сайте?", "Да. Пришлите название, фото или техническое задание — подберём подходящие варианты у производителей в Китае."),
       ("Как проходит оплата?", "Работаем по официальному договору. Порядок и условия оплаты фиксируются в договоре до начала закупки."),
       ("Как вы проверяете оборудование?", "Проверяем оборудование перед отправкой с завода и сопровождаем закупку до доставки."),
       ("Куда доставляете?", "По Казахстану и в страны СНГ — до вашего объекта. Стоимость доставки включаем в расчёт."),
       ("Сколько времени занимает поставка?", "Срок зависит от изготовления на заводе и маршрута доставки. Точный срок указываем в коммерческом предложении.")]
LANDINGS = [
    ("proizvodstvennoe-oborudovanie", "Производственное оборудование из Китая", "Линии и станки для запуска и расширения производства: переработка пластика, упаковка, стекло и окна, электроника, компрессоры и генераторы.", {"cats": ["plast", "pack", "glass", "power", "weld", "elec", "metal"]}),
    ("pishchevoe-oborudovanie", "Пищевое оборудование из Китая", "Оборудование для мясных, молочных и пищевых цехов, холодильные камеры и склады — от отдельной машины до цеха под ключ.", {"cats": ["food", "meat", "dairy", "cold"]}),
    ("oborudovanie-dlya-restoranov-i-kafe", "Оборудование для ресторанов и кафе из Китая", "Печи, слайсеры, мясорубки, льдогенераторы, холодильные камеры и оборудование для заготовочных цехов. Чего нет в каталоге — подберём под ваш проект.", {"kw": r"печь|слайсер|мясоруб|волчок|ледоген|льдоген|пельмен|котлет|холодильн|шоков|лапш|макарон|коптильн|куттер|фаршемеш|чиллер|розлив воды"}),
    ("upakovochnoe-oborudovanie", "Упаковочное оборудование из Китая", "Фасовочные и упаковочные машины, линии для пакетов, бумажных стаканов, гофрокартона и маркировки.", {"cats": ["pack"]}),
    ("derevoobrabatyvayushchie-stanki", "Деревообрабатывающие станки из Китая", "Раскроечные и кромкооблицовочные станки, ЧПУ, линии для корпусной мебели и деревообработки.", {"cats": ["wood"]}),
    ("metalloobrabatyvayushchie-stanki", "Металлообрабатывающие станки из Китая", "Лазерные и плазменные станки, листогибы, гильотины, токарные и фрезерные станки, сварочное оборудование.", {"cats": ["metal", "weld"]}),
    ("stroitelnoe-oborudovanie", "Оборудование для производства стройматериалов из Китая", "Вибропрессы, линии газоблоков и брусчатки, бетонные заводы, профилегибы и оборудование для сухих смесей.", {"cats": ["build"]}),
    ("podbor-oborudovaniya", "Индивидуальный подбор оборудования в Китае", "Опишите задачу или пришлите фото и ТЗ — подберём производителей в Китае, сравним варианты и посчитаем стоимость с доставкой до вашего объекта.", {}),
]


# посадочные для рекламы, которые совпадают по смыслу с новыми SEO-страницами: адрес оставляем (реклама),
# canonical — на SEO-страницу, в sitemap не включаем
LANDING_CANON = {"proizvodstvennoe-oborudovanie": "oborudovanie-dlya-proizvodstva", "podbor-oborudovaniya": "poisk-oborudovaniya-v-kitae"}


def build_landings(products, gname, out_dir, tracking, dirs, lands):
    ldir = out_dir / "l"
    ldir.mkdir(parents=True, exist_ok=True)
    for f in ldir.glob("*.html"):
        f.unlink()
    urls = []
    for slug, h1, sub, sel in LANDINGS:
        if sel.get("cats"):
            pools = [[p for p in products if p["cat"] == c] for c in sel["cats"]]
            items, i = [], 0
            while len(items) < 24 and any(i < len(pl) for pl in pools):  # по очереди из каждого направления
                items += [pl[i] for pl in pools if i < len(pl)]
                i += 1
            items = items[:24]
        elif sel.get("kw"):
            items = [p for p in products if re.search(sel["kw"], p["name"], re.I)][:24]
        else:
            items = []
        cards = "".join(
            f'<div class="it"><a href="/p/{esc(p["id"])}" style="text-decoration:none;color:inherit">'
            + (f'<img loading="lazy" src="{esc(img_url(p["images"][0]))}" alt="{esc(p["name"])}">' if p.get("images") else '<div class="ph"></div>')
            + f'<b>{esc(p["name"])}</b></a><span>{esc(price_parts(p.get("price"))[1])}</span>'
            f'<a class="btn btn-main" style="margin:0 14px 14px;padding:10px" href="#lead" data-ask="{esc(p["name"])} (код {esc(p["id"])})">Узнать стоимость</a></div>'
            for p in items)
        cats = sel.get("cats") or []
        more = " · ".join(f'<a href="/c/{c}">{esc(gname.get(c, c))}</a>' for c in cats)
        body = (f'<div class="crumbs"><a href="/">Главная</a> / {esc(h1)}</div>'
                f'<section class="lead-box" data-place="landing-top"><div><h1 style="color:#fff">{esc(h1)}</h1><p>{esc(sub)}</p>'
                '<p>✓ Прямые поставки от производителей<br>✓ Работа по официальному договору<br>✓ Проверка оборудования перед отправкой<br>'
                '✓ Сопровождение закупки и логистики<br>✓ Индивидуальный подбор оборудования</p></div>'
                '<div id="lead" data-leadform data-title="Получить расчёт стоимости"></div></section>'
                + ('<h2>Оборудование в каталоге</h2>' + (f'<p class="note">Полный список: {more}</p>' if more else '')
                   + f'<div class="grid" data-view-list="landing-{slug}" data-name="{esc(h1)}">{cards}</div>' if cards else "")
                + NOT_FOUND
                + '<div class="ben">' + "".join(f"<div><b>{a}</b><span>{b}</span></div>" for a, b in BEN) + '</div>'
                + '<h2>Как мы работаем</h2><div class="steps">' + "".join(f"<div>{s}</div>" for s in STEPS) + '</div>'
                + '<h2>Частые вопросы</h2><div class="faq">' + "".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in FAQ) + '</div>'
                + '<section class="lead-box" data-place="landing-bottom"><div><h2>Получите стоимость с доставкой</h2><p>Опишите оборудование и оставьте телефон — менеджер свяжется и уточнит детали.</p></div>'
                '<div data-leadform data-title=""></div></section>')
        ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]}
        extra = tracking + '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + "</script>"
        canon = f"{SITE}/{LANDING_CANON[slug]}" if slug in LANDING_CANON else f"{SITE}/l/{slug}"
        h = page(f"{h1} — доставка в Казахстан | EQUIP CN GROUP", sub[:158], canon, body, extra)
        (ldir / f"{slug}.html").write_text(h.replace("{DIRS}", dirs).replace("{LANDS}", lands), "utf8")
        if slug not in LANDING_CANON:
            urls.append((f"{SITE}/l/{slug}", "0.7"))
    return urls


PRIVACY = """<div class="crumbs"><a href="/">Главная</a> / Политика обработки данных</div><h1>Политика обработки персональных данных</h1>
<div class="card"><p>Сайт equipcngroup.com (EQUIP CN GROUP) собирает только данные, которые вы сами указываете в форме заявки: номер телефона, описание нужного оборудования и прикреплённые файлы, а также технические данные о переходе на сайт (рекламный источник, UTM-метки, страница заявки).</p>
<p>Данные используются только для связи с вами по заявке и подготовки коммерческого предложения. Мы не передаём их третьим лицам, кроме случаев, предусмотренных законодательством Республики Казахстан.</p>
<p>Доступ к заявкам есть только у сотрудников EQUIP CN GROUP, которые обрабатывают обращения. Чтобы удалить свои данные, напишите нам в WhatsApp или позвоните: <a href="tel:+77787586354">+7 778 758-63-54</a>.</p>
<p>Сайт использует Google Analytics и Google Ads для оценки эффективности рекламы. Эти сервисы могут сохранять cookie в вашем браузере.</p></div>"""
