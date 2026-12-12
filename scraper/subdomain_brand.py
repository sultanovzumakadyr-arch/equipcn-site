"""Единый бренд и блок «О компании» на нишевых сайтах-поддоменах EQUIP CN GROUP (ТЗ 12.12.2026, п. 4 и 8).

Запуск: python3 scraper/subdomain_brand.py /home/claude/equipcn-moloko [/путь/к/другому/сайту ...]
Повторный запуск безопасен: блок вставляется один раз (метка <!--ECG-BLOCK-->).
После перегенерации сайта (например, lazertruba/build.py для laser) скрипт нужно запустить снова.
"""
import json
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import seo_pages as S  # noqa: E402

MARK = "<!--ECG-BLOCK-->"


def block(own):
    A = 'style="display:inline-block;margin:0 16px 4px 0;white-space:nowrap"'
    others = "".join(f'<a {A} href="https://{s}.equipcngroup.com/">{n}</a>' for s, n in S.SUBDOMAINS if s != own)
    return (f'{MARK}<div class="ecg" style="border-top:1px solid rgba(127,140,160,.25);margin-top:22px;padding:18px 0 4px;font-size:.92rem;line-height:1.6">'
            f'<div style="max-width:1200px;margin:0 auto;padding:0 20px">'
            f'<p style="margin:0 0 10px"><b>{S.BRAND}</b> — компания из Алматы, с 2020 года подбирает и поставляет промышленное оборудование '
            f'из Китая: поиск и проверка завода, закупка по договору, контроль качества до отгрузки, доставка по Казахстану и СНГ. '
            f'Этот сайт — одно из направлений компании. {S.ADDR}, <a style="display:inline" href="tel:{S.TEL}">{S.PHONE}</a>.</p>'
            f'<p style="margin:0 0 10px"><a {A} href="{S.SITE}/">Главный сайт и каталог</a><a {A} href="{S.SITE}/about">О компании</a>'
            f'<a {A} href="{S.SITE}/voprosy">Вопросы и ответы</a><a {A} href="mailto:{S.EMAIL}">{S.EMAIL}</a></p>'
            f'<p style="margin:0">Другие направления:<br>{others}</p></div></div>')


def fix_json(raw):
    try:
        d = json.loads(raw)
    except Exception:
        return raw
    items = d if isinstance(d, list) else [d]
    changed = False
    for it in items:
        if isinstance(it, dict) and it.get("@type") in ("Organization", "LocalBusiness", ["Organization", "LocalBusiness"]):
            if it.get("name") != S.BRAND:
                alt = it.get("alternateName") or []
                alt = [alt] if isinstance(alt, str) else alt
                for a in ("Equipcn", "Eqiupcn", it.get("name") or ""):
                    if a and a not in alt and a != S.BRAND:
                        alt.append(a)
                it["name"], it["alternateName"] = S.BRAND, alt
            it["parentOrganization"] = {"@type": "Organization", "@id": S.ORG_ID, "name": S.BRAND, "url": S.SITE + "/"}
            changed = True
    def walk(x):  # продавец «Equipcn» → EQUIP CN GROUP; «бренд Equipcn» у товара убираем (мы не производитель)
        nonlocal changed
        if isinstance(x, dict):
            b = x.get("brand")
            if isinstance(b, dict) and b.get("name") in ("Equipcn", "Eqiupcn", S.BRAND):
                del x["brand"]; changed = True
            for k, v in list(x.items()):
                if k == "alternateName":
                    continue
                if isinstance(v, str) and v in ("Equipcn", "Eqiupcn"):
                    x[k] = S.BRAND; changed = True
                else:
                    walk(v)
        elif isinstance(x, list):
            for v in x:
                walk(v)
    walk(d)
    if not changed:
        return raw
    return json.dumps(d, ensure_ascii=False).replace("</", "<\\/")


def process(root):
    root = pathlib.Path(root)
    cname = (root / "CNAME").read_text().strip() if (root / "CNAME").exists() else ""
    own = cname.split(".")[0]
    n = 0
    for f in root.rglob("*.html"):
        if ".git" in f.parts:
            continue
        h = f.read_text("utf8")
        o = h
        h = h.replace("<b>equipcn</b>", f"<b>{S.BRAND}</b>")
        # видимые упоминания бренда: Equipcn → EQUIP CN GROUP (адреса equipcngroup.com и аккаунты @eqiupcn не трогаем)
        parts = re.split(r'(<script type="application/ld\+json">.*?</script>)', h, flags=re.S)
        for i, part in enumerate(parts):
            if part.startswith('<script type="application/ld+json">'):
                body = part[len('<script type="application/ld+json">'):-len("</script>")]
                parts[i] = '<script type="application/ld+json">' + fix_json(body) + "</script>"
            else:
                parts[i] = re.sub(r"(?<![\w@/.\-])Equipcn(?![\w.@])", S.BRAND, part)
        h = "".join(parts)
        if MARK not in h and "</footer>" in h:
            h = h.replace("</footer>", block(own) + "</footer>", 1)
        if h != o:
            f.write_text(h, "utf8")
            n += 1
    return n


if __name__ == "__main__":
    for r in sys.argv[1:]:
        print(r, "изменено страниц:", process(r))
