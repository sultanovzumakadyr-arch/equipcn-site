"""Полный список товаров магазина Equipcn на Сату (https://equipcn.satu.kz/product_list) — для ИИ-помощника менеджеров.

Проходит только по страницам списка (без открытия карточек и фото), поэтому быстро даже для 4000+ товаров.
Результат: site/satu-catalog.txt — по строке на товар:
  название | цена | наличие | артикул | ссылка
Если собрать не удалось (меньше 500 товаров), старый файл не трогаем.
"""
import re, time, pathlib, sys
import requests
from bs4 import BeautifulSoup

BASE = "https://equipcn.satu.kz"
ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "site" / "satu-catalog.txt"
S = requests.Session()
S.headers.update({
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36",
    "Accept-Language": "ru-RU,ru;q=0.9",
})
PID = re.compile(r"/p\d+-[^\"'?#\s]*\.html")


def get(url, tries=4):
    for i in range(tries):
        try:
            r = S.get(url, timeout=40)
            if r.status_code == 200:
                return r.text
            print(f"  {r.status_code} {url}")
        except requests.RequestException as e:
            print(f"  error {e} {url}")
        time.sleep(3 * (i + 1))
    return None


def clean(s):
    return re.sub(r"\s+", " ", s or "").replace("|", "/").strip()


def parse(html):
    soup = BeautifulSoup(html, "html.parser")
    out = []
    for li in soup.select('li[data-qaid="product-block"]'):
        a = next((x for x in li.select("a[href]") if PID.search(x["href"])), None)
        if not a:
            continue
        path = PID.search(a["href"]).group(0)
        t = li.select_one(".cs-goods-title")
        name = clean(t.get_text(" ") if t else a.get("title", ""))
        p = li.select_one(".cs-goods-price__value_type_current") or li.select_one(".cs-goods-price")
        price = clean(p.get_text(" ") if p else "") or "цена по запросу"
        st = li.select_one('[data-qaid="presence_data"]')
        sku = li.select_one(".cs-goods-sku")
        if name:
            out.append((path, " | ".join([name, price, clean(st.get_text(" ") if st else ""),
                                          clean(sku.get_text(" ") if sku else ""), BASE + path])))
    return out


def main():
    found = {}
    page = 1
    while page <= 400:
        html = get(f"{BASE}/product_list" if page == 1 else f"{BASE}/product_list/page_{page}")
        if not html:
            break
        new = 0
        for path, line in parse(html):
            if path not in found:
                found[path] = line
                new += 1
        if page % 20 == 0 or new == 0:
            print(f"Страница {page}: +{new}, всего {len(found)}")
        if new == 0:
            break
        page += 1
        time.sleep(0.5)
    if len(found) < 500:
        print(f"Собрано только {len(found)} товаров — оставляю старый файл.")
        sys.exit(0)
    OUT.write_text("\n".join(found.values()) + "\n", "utf8")
    print(f"Готово: {len(found)} товаров → {OUT.name}")


if __name__ == "__main__":
    main()
