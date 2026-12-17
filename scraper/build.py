"""Собирает site/index.html из шаблона и данных.

data/curated.txt — наши проверенные группы, названия и цены (id|группа|название|цена|фото).
data/scraped.json — то, что собрал scrape.py (описания, фото, новые товары).
Новые товары, которых нет в curated.txt, получают группу автоматически по ключевым словам.
"""
import json, re, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
RULES = [
    ("fish", r"рыб|узв|аэратор|озонатор|икр|аквакульт|лосос"),
    ("mine", r"щеков|конусн|мельниц|флотац|золот|грохот|концентрац|руд"),
    ("wood", r"mingan|мебел|лдсп|мдф|древесин|дерев|кромкооблиц|фасад"),
    ("glass", r"стекл|окон|оконн|триплекс"),
    ("build", r"бетон|блок|брусчат|бордюр|асфальт|кирпич|газоблок|пенобетон|профнастил|металлочерепиц|сетк|забор|желоб|сухих строит|арматур"),
    ("auto", r"автомо|шиномонт|балансир|автосерв|стиральн|поломоечн|форсун|прачечн"),
    ("elec", r"smt|pcb|печатн|пайк|паяльн|hmi|сенсорн"),
    ("air", r"vrf|фанкойл|кондицион|приточно|осушител|вентилятор|hvac"),
    ("power", r"компрессор|генератор|энерг|насос|частотн"),
    ("agro", r"корм|комбикорм|зерн|комбайн|доильн|инкубатор|птиц|медогон|пчел|соломы|силос|теплиц"),
    ("food", r"розлив|молок|макарон|лапш|консерв|мяс|коптил|хлеб|печь|маслопресс|сушил|овощ|фрукт|куттер|льдо|лёд|холодильн|пищев"),
    ("pack", r"упаков|фасовк|бумажн|стакан|тарел|гофрокартон|пакет|принтер|паллет|запайщик"),
    ("plast", r"пластик|экструз|экструдер|шредер|pet|шин|резинов|текстил|мусор|отход|кабел|макулатур|полистирол|пленк|плёнк|перчат|салфет"),
    ("metal", r"лазер|станок|cnc|чпу|гиб|токарн|фрезер|пресс|плазм|свар|ножниц|пил|сверл|проволок|маркир"),
]


def guess_group(name):
    low = name.lower()
    for g, rx in RULES:
        if re.search(rx, low):
            return g
    return "other"


def clean_name(n):
    n = re.sub(r"\s+", " ", n).replace("Краткое описание", "").strip()
    n = re.split(r" \| | \|\| | — ", n)[0].strip()
    return n[:1].upper() + n[1:]


def to_webp(products):
    """Фото товаров в WebP (меньше вес → быстрее загрузка). Исходные JPG остаются."""
    try:
        from PIL import Image
    except ImportError:
        return
    for p in products:
        out = []
        for u in p.get("images") or []:
            if u.startswith("img/") and u.lower().endswith((".jpg", ".jpeg", ".png")):
                src = ROOT / "site" / u
                dst = src.with_suffix(".webp")
                if src.exists() and not dst.exists():
                    try:
                        im = Image.open(src).convert("RGB")
                        im.thumbnail((1000, 1000))
                        im.save(dst, "WEBP", quality=80, method=5)
                    except Exception:
                        pass
                if dst.exists():
                    u = "img/" + dst.name
            out.append(u)
        p["images"] = out
    fetch_remote(products)
    make_thumbs(products)


def fetch_remote(products):
    """Фото с made-in-china скачиваются к нам (на сервере GitHub) — грузятся быстрее и не зависят от чужого сайта.
    Если скачать не вышло, остаётся прежняя ссылка."""
    import hashlib
    try:
        import requests
        from PIL import Image
    except ImportError:
        return
    sess = requests.Session()
    sess.headers["User-Agent"] = "Mozilla/5.0"
    fails = 0
    for p in products:
        out = []
        for u in p.get("images") or []:
            if u.startswith("http"):
                name = "r_" + hashlib.md5(u.encode()).hexdigest()[:12] + ".webp"
                dst = ROOT / "site" / "img" / name
                if not dst.exists() and fails < 5:
                    try:
                        r = sess.get(u, timeout=20)
                        r.raise_for_status()
                        from io import BytesIO
                        im = Image.open(BytesIO(r.content)).convert("RGB")
                        im.thumbnail((1000, 1000))
                        im.save(dst, "WEBP", quality=80, method=5)
                    except Exception:
                        fails += 1
                if dst.exists():
                    u = "img/" + name
            out.append(u)
        p["images"] = out


def make_thumbs(products):
    """Маленькие превью 480px для карточек каталога (полное фото — на странице товара)."""
    from PIL import Image
    (ROOT / "site" / "img" / "th").mkdir(parents=True, exist_ok=True)
    for p in products:
        im0 = (p.get("images") or [""])[0]
        if not im0.startswith("img/"):
            continue
        src = ROOT / "site" / im0
        dst = ROOT / "site" / "img" / "th" / (src.stem + ".webp")
        if src.exists() and not dst.exists():
            try:
                im = Image.open(src).convert("RGB")
                im.thumbnail((480, 480))
                im.save(dst, "WEBP", quality=72, method=6)
            except Exception:
                continue
        if dst.exists():
            p["thumb"] = "img/th/" + dst.name


def tracking_html():
    """Настройки заявок и аналитики из data/tracking.json → <head> каждой страницы.
    GA4 и Google Ads ставятся напрямую (gtag), GTM — по желанию. Если задан GTM, события
    отправляются только в dataLayer, чтобы не было дублей; GA4 тогда настраивается внутри GTM."""
    tp = ROOT / "data" / "tracking.json"
    t = json.loads(tp.read_text("utf8")) if tp.exists() else {}
    ads, ga, gtm = (t.get(k, "").strip() for k in ("google_ads_id", "ga4_id", "gtm_id"))
    conv = {k: f"{ads}/{v}" for k, v in (t.get("conversions") or {}).items() if v and ads}
    ym = "".join(ch for ch in str(t.get("ym_id", "")) if ch.isdigit())
    eq = {"endpoint": t.get("lead_endpoint", "").strip(), "conv": conv, "gtm": bool(gtm), "wa": "77787586354"}
    if t.get("ai_endpoint", "").strip():
        eq["ai"] = t["ai_endpoint"].strip()
    if ym:
        eq["ym"] = int(ym)
    out = "<script>window.EQ_CFG=" + json.dumps(eq, ensure_ascii=False) + ";</script>"
    if ym:  # Яндекс Метрика; цели: generate_lead (заявка отправлена), whatsapp_click, phone_click, form_start, form_error
        out += ("<script>(function(m,e,t,r,i,k,a){m[i]=m[i]||function(){(m[i].a=m[i].a||[]).push(arguments)};"
                "m[i].l=1*new Date();for(var j=0;j<document.scripts.length;j++){if(document.scripts[j].src===r){return;}}"
                "k=e.createElement(t),a=e.getElementsByTagName(t)[0],k.async=1,k.src=r,a.parentNode.insertBefore(k,a)})"
                "(window,document,'script','https://mc.yandex.ru/metrika/tag.js','ym');"
                f"ym({ym},'init',{{clickmap:true,trackLinks:true,accurateTrackBounce:true,webvisor:true}});</script>"
                f"<noscript><div><img src=\"https://mc.yandex.ru/watch/{ym}\" style=\"position:absolute;left:-9999px\" alt=\"\"></div></noscript>")
    if gtm:
        out += "<!-- Google Tag Manager -->"
        out += ("<script>(function(w,d,s,l,i){w[l]=w[l]||[];w[l].push({'gtm.start':new Date().getTime(),event:'gtm.js'});"
                "var f=d.getElementsByTagName(s)[0],j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;"
                "j.src='https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);})"
                f"(window,document,'script','dataLayer','{gtm}');</script><!-- End Google Tag Manager -->")
    tags = [i for i in (ads, "" if gtm else ga) if i]
    if tags:
        out += ("<script async src=\"https://www.googletagmanager.com/gtag/js?id=" + tags[0] + "\"></script>"
                "<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}gtag('js',new Date());"
                + "".join(f"gtag('config','{i}');" for i in tags) + "</script>")
    return out


def gtm_body_all():
    """Вторая часть кода GTM (noscript) — сразу после <body> на всех страницах сайта."""
    tp = ROOT / "data" / "tracking.json"
    gtm = (json.loads(tp.read_text("utf8")).get("gtm_id", "") if tp.exists() else "").strip()
    if not gtm:
        return
    tag = (f'<!-- Google Tag Manager (noscript) --><noscript><iframe src="https://www.googletagmanager.com/ns.html?id={gtm}" '
           'height="0" width="0" style="display:none;visibility:hidden"></iframe></noscript><!-- End Google Tag Manager (noscript) -->')
    for f in (ROOT / "site").rglob("*.html"):
        if "lazertruba" in f.parts:  # там только переадресация на laser.equipcngroup.com
            continue
        h = f.read_text("utf8")
        if "googletagmanager.com/ns.html" in h or "<body" not in h:
            continue
        # основной код GTM — как можно выше в <head>, сразу после meta charset (по инструкции Google)
        m = re.search(r"<!-- Google Tag Manager -->.*?<!-- End Google Tag Manager -->", h, re.S)
        if m and '<meta charset="utf-8">' in h:
            h = h.replace(m.group(0), "", 1).replace('<meta charset="utf-8">', '<meta charset="utf-8">' + m.group(0), 1)
        h = re.sub(r"(<body[^>]*>)", lambda m: m.group(1) + tag, h, count=1)
        f.write_text(h, "utf8")


def jpg_for(u):
    """Многие площадки не принимают WebP — для фида отдаём JPG (исходник или копия в img/jpg/)."""
    src = ROOT / "site" / u
    for ext in (".jpg", ".jpeg", ".png"):
        if src.with_suffix(ext).exists():
            return u[: -len(src.suffix)] + ext
    dst = ROOT / "site" / "img" / "jpg" / (src.stem + ".jpg")
    if not dst.exists() and src.exists():
        from PIL import Image
        dst.parent.mkdir(exist_ok=True)
        Image.open(src).convert("RGB").save(dst, "JPEG", quality=85)
    return "img/jpg/" + dst.name if dst.exists() else u


def write_feed(products, groups):
    """YML-фид (формат Яндекс.Маркета) /feed.xml — для автозагрузки каталога на Пульс цен, Satu, All.biz и др.
    Площадка сама забирает файл по ссылке и обновляет товары."""
    from xml.sax.saxutils import escape as e
    import datetime
    base = "https://equipcngroup.com"
    gid = {g: i + 1 for i, (g, _) in enumerate(groups)}
    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           f'<yml_catalog date="{datetime.datetime.now():%Y-%m-%d %H:%M}"><shop>',
           "<name>Equipcn</name><company>Equipcn — оборудование из Китая</company>",
           f"<url>{base}/</url><currencies><currency id=\"KZT\" rate=\"1\"/></currencies><categories>"]
    out += [f'<category id="{gid[g]}">{e(n)}</category>' for g, n in groups]
    out.append("</categories><offers>")
    for p in products:
        price = re.sub(r"\D", "", str(p.get("price", "")))
        imgs = [(base + "/" + jpg_for(i)) if not i.startswith("http") else i for i in p.get("images") or []][:10]
        if not price or not imgs:
            continue
        d = re.sub(r"\n{2,}", "\n", p.get("desc") or "").strip()[:3000]
        desc = ("Цена от " + f"{int(price):,}".replace(",", " ") + " ₸ без доставки, точную цену с доставкой рассчитает менеджер.\n\n"
                + d + "\n\nПрямые поставки с заводов Китая. Договор, проверка перед отправкой, доставка по Казахстану и СНГ."
                "\nТел.: +7 778 758-63-54, WhatsApp: +7 778 758-63-54")
        out.append(f'<offer id="{p["id"]}" available="true"><url>{base}/p/{p["id"]}/</url><price>{price}</price>'
                   f'<currencyId>KZT</currencyId><categoryId>{gid.get(p["cat"], len(groups))}</categoryId>'
                   + "".join(f"<picture>{e(i)}</picture>" for i in imgs)
                   + f"<name>{e(p['name'])}</name><vendor>Equipcn</vendor><country_of_origin>Китай</country_of_origin>"
                   f"<description><![CDATA[{desc.replace(']]>', '')}]]></description><sales_notes>Цена от, без доставки</sales_notes></offer>")
    out.append("</offers></shop></yml_catalog>")
    (ROOT / "site" / "feed.xml").write_text("\n".join(out), "utf8")


def write_legacy_product_redirects(site_dir):
    # Старые ссылки Сату остаются рабочими после переноса каталога.
    # GitHub Pages обслуживает статические файлы, поэтому используем meta refresh.
    legacy_products = {
        "p135898751-avtomaticheskij-stanok-dlya.html": "135898751",
        "p132671384-liniya-fasovki-sypuchih.html": "132671384",
        "p136253831-avtomaticheskij-kromkooblitsovochnyj-stanok.html": "136253831",
        "p133424860-avtomaticheskij-sverlilnyj-stanok.html": "133424860",
    }
    # все старые адреса товаров Сату (/p123-slug.html) → наши карточки /p/123
    sp = ROOT / "data" / "scraped.json"
    if sp.exists():
        for x in json.loads(sp.read_text("utf8")):
            path = str(x.get("path", "")).lstrip("/")
            if re.fullmatch(r"p\d+-[a-z0-9-]+\.html", path):
                legacy_products.setdefault(path, str(x["id"]))
    for old_file, product_id in legacy_products.items():
        if not (site_dir / "p" / f"{product_id}.html").is_file():
            continue
        target = f"https://equipcngroup.com/p/{product_id}"
        html = (
            '<!doctype html>\n<html lang="ru"><head><meta charset="utf-8">\n'
            f'<link rel="canonical" href="{target}">\n'
            f'<script>location.replace({json.dumps(target)} + location.search + location.hash)</script>\n'
            f'<meta http-equiv="refresh" content="0; url={target}">\n'
            '<title>Карточка товара перемещена</title></head>\n'
            f'<body><a href="{target}">Открыть карточку товара</a></body></html>\n'
        )
        (site_dir / old_file).write_text(html, encoding="utf-8")


def attach_models(products, site):
    """Optional manufacturer models: site/models/<product-id>.glb or .gltf.
    Keep assets in the repository so catalogue refreshes do not erase links.
    """
    folder = site / "models"
    if not folder.is_dir():
        return
    for product in products:
        key = str(product["id"])
        if not re.fullmatch(r"[A-Za-z0-9_-]+", key):
            continue
        for ext in (".glb", ".gltf"):
            file = folder / (key + ext)
            if not file.is_file():
                continue
            try:
                if ext == ".glb":
                    with file.open("rb") as stream:
                        header = stream.read(12)
                    if (header[:4] != b"glTF" or int.from_bytes(header[4:8], "little") != 2
                            or int.from_bytes(header[8:12], "little") != file.stat().st_size
                            or file.stat().st_size < 24):
                        continue
                else:
                    doc = json.loads(file.read_text("utf8"))
                    if not isinstance(doc, dict) or not isinstance(doc.get("asset"), dict):
                        continue
                    if doc["asset"].get("version") != "2.0" or not doc.get("meshes"):
                        continue
            except (ValueError, OSError):
                continue
            product["model3dUrl"] = "/models/" + file.name
            break


def main():
    curated = {}
    for line in (ROOT / "data" / "curated.txt").read_text("utf8").strip().splitlines():
        pid, g, name, price, img = (line.split("|") + [""] * 5)[:5]
        curated[pid] = {"id": pid, "cat": g, "name": name, "price": price, "img": img}
    sp = ROOT / "data" / "scraped.json"
    scraped = json.loads(sp.read_text("utf8")) if sp.exists() else []
    hp = ROOT / "data" / "hidden.txt"
    hidden = set(hp.read_text("utf8").split()) if hp.exists() else set()
    scraped = [x for x in scraped if x["id"] not in hidden]
    # решение владельца 24.11: спецтехнику, подъёмное оборудование, электроинструмент и мотопомпы на сайт не берём
    # (только для новых товаров с Сату; проверенные вручную позиции из curated.txt не трогаем)
    EXCLUDE = re.compile(r"экскаватор|погрузчик|ножничн\w* подъ|самоходн\w* подъ|автовышк|вышка-тур|кран[- ]|кран-балк|тельфер|"
                         r"электротал|\bтал[ьи]\b|штабел[её]р|бульдозер|грейдер|каток дорож|самосвал|спецтехник|мотопомп|"
                         r"перфоратор|\bдрел|шуруповерт|шуруповёрт|болгарк|углошлиф|электроинструмент|лобзик|бензопил", re.I)
    scraped = [x for x in scraped if x["id"] in curated or not EXCLUDE.search(x.get("name", ""))]
    products = []
    if scraped:
        for s in scraped:
            c = curated.get(s["id"])
            p = {
                "id": s["id"],
                "cat": c["cat"] if c else guess_group(s["name"]),
                "name": c["name"] if c else clean_name(s["name"]),
                "price": c["price"] if c and c["price"] else s.get("price", ""),
                "images": s.get("images") or [],
                "desc": s.get("desc", ""),
                "specs": s.get("specs", []),
            }
            products.append(p)
    else:  # данных сборщика ещё нет — используем список и фото с Сату
        for c in curated.values():
            products.append({"id": c["id"], "cat": c["cat"], "name": c["name"], "price": c["price"],
                             "images": [f"https://images.satu.kz/{c['img']}_w640_h640_p.jpg"] if c["img"] else [],
                             "desc": "", "specs": []})
    # товары, добавленные напрямую на сайт (без Сату): data/extra.json
    # + data/manual.json — товары, добавленные вручную (например, из каталогов заводов)
    for ep in (ROOT / "data" / "extra.json", ROOT / "data" / "manual.json"):
        if not ep.exists():
            continue
        known = {p["id"] for p in products}
        for e in json.loads(ep.read_text("utf8")):
            if e.get("id") in hidden or e.get("id") in known:
                continue
            products.append({"id": e["id"], "cat": e.get("cat") or guess_group(e["name"]), "name": e["name"],
                                 "price": str(e.get("price", "")), "images": e.get("images", []),
                                 "desc": e.get("desc", ""), "specs": e.get("specs", [])})
    products.sort(key=lambda p: (p["price"] == "", p["cat"]))
    attach_models(products, ROOT / "site")
    to_webp(products)
    tpl = (ROOT / "template.html").read_text("utf8")
    # на главной — короткие описания (страница легче, быстрее на телефоне); полное описание — на странице товара /p/<код>
    if (ROOT / "site" / "assets" / "factory.mp4").is_file():
        tpl = tpl.replace('alt="" fetchpriority="high"></div>',
            'alt="" fetchpriority="high"><video muted playsinline loop preload="none" data-src="/assets/factory.mp4"></video></div>', 1)
    def short(p):
        d = p.get("desc") or ""
        if len(d) > 360:
            d = d[:360].rsplit(" ", 1)[0] + "…\n\nПолное описание и характеристики — на странице товара."
        return dict(p, desc=d, specs=(p.get("specs") or [])[:8])
    data = json.dumps([short(p) for p in products], ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    html = re.sub(r"/\*DATA\*/.*?/\*END\*/", lambda m: data, tpl, count=1, flags=re.S)
    html = html.replace("</head>", tracking_html() + "</head>", 1)
    html = html.replace("277 позиций", f"{len(products)} позиций")
    # отдельные страницы товаров и направлений для поисковиков + sitemap.xml
    import pages
    groups = json.loads(re.search(r"const GROUPS=(\[.*?\])\.concat", tpl).group(1)) + [["other", "Другое оборудование"]]
    n_urls, dirs, lands = pages.build(products, groups, ROOT / "site", tracking_html(),
                                 (re.search(r'<a class="logo" href="#top">(<svg.*?</svg>)', tpl, re.S) or [None, None])[1])
    import seo_pages
    seo_links = "".join(f'<a href="/{x["slug"]}">{x["h1"]}</a>' for x in seo_pages.PAGES)
    sub_links = "".join(f'<a href="https://{s_}.equipcngroup.com/">{n_}</a>' for s_, n_ in seo_pages.SUBDOMAINS)
    html = html.replace("<!--DIRS-->", '<nav class="fdirs" aria-label="Направления">' + dirs + "</nav>"
                        '<nav class="fdirs" aria-label="Подбор оборудования">' + lands + seo_links + "</nav>"
                        '<nav class="fdirs" aria-label="Сайты по направлениям">' + sub_links + "</nav>"
                        '<nav class="fdirs" aria-label="Компания"><a href="/about">О компании</a><a href="/voprosy">Вопросы и ответы</a>'
                        '<a href="/privacy">Политика обработки данных</a></nav>', 1)
    site_ld = [seo_pages.org_ld(),
               {"@context": "https://schema.org", "@type": "WebSite", "@id": seo_pages.SITE + "/#website", "name": seo_pages.BRAND,
                "alternateName": "Equipcn", "url": seo_pages.SITE + "/", "inLanguage": "ru", "publisher": {"@id": seo_pages.ORG_ID}},
               {"@context": "https://schema.org", "@type": "WebPage", "name": "Промышленное оборудование из Китая с доставкой по Казахстану",
                "url": seo_pages.SITE + "/", "isPartOf": {"@id": seo_pages.SITE + "/#website"}, "about": {"@id": seo_pages.ORG_ID}, "inLanguage": "ru"}]
    html = html.replace("<!--ORG_LD-->", "".join(seo_pages.ld(x) for x in site_ld), 1)
    out = ROOT / "site" / "index.html"
    out.parent.mkdir(exist_ok=True)
    out.write_text(html, "utf8")
    write_feed(products, groups)
    gtm_body_all()
    write_legacy_product_redirects(ROOT / "site")
    new = [p for p in products if p["id"] not in curated]
    print(f"Страниц в sitemap: {n_urls}")
    print(f"Собрано: {len(products)} товаров, новых без ручной группы: {len(new)}")


if __name__ == "__main__":
    main()
