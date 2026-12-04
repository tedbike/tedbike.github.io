#!/usr/bin/env python3
"""TEDBIKE 商品資料同步工具

data/products.json 是商品價格的唯一資料來源。
修改 products.json 的 price_text 後執行：

    python3 tools/sync.py          # 同步全站
    python3 tools/sync.py --check  # 只檢查，不修改（資料與網頁不一致時回傳錯誤）

同步範圍（依商品網址自動找出所有位置）：
  1. 商品頁價格區（p.pbig）與「售價／參考售價」欄位
  2. 商品頁 meta description、og:description
  3. 商品頁 Product JSON-LD 的 offers.price（僅限單一固定價格，「起」的價格不建立 Offer）
  4. 全站所有連到該商品的商品卡片（首頁、品牌頁、分類頁、相關商品）
  5. search.json 站內搜尋索引
  6. sitemap.xml：只有內容實際變動的頁面才更新 lastmod
"""
import datetime
import glob
import html
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://tedbike.com.tw"
AMT = re.compile(r"NT\$[0-9][0-9,]*")
CARD = re.compile(r'<a class="card" href="([^"]+)">.*?</a>', re.S)


def rd(p):
    with open(os.path.join(ROOT, p), encoding="utf-8") as f:
        return f.read()


def wr(p, s):
    with open(os.path.join(ROOT, p), "w", encoding="utf-8") as f:
        f.write(s)


def page_file(url):
    return url.strip("/") + "/index.html"


def amounts(texts):
    return [a for t in texts for a in AMT.findall(t)]


def num(a):
    return int(a[3:].replace(",", ""))


def swap(text, mapping):
    return AMT.sub(lambda m: mapping.get(m.group(0), m.group(0)), text)


def outside_cards(s, fn):
    """Apply fn to page text that is NOT inside a product card (cards of other products)."""
    out, last = [], 0
    for m in CARD.finditer(s):
        out.append(fn(s[last:m.start()]))
        out.append(m.group(0))
        last = m.end()
    out.append(fn(s[last:]))
    return "".join(out)


def main(check=False):
    data = json.loads(rd("data/products.json"))
    prods = data["products"]
    errors, files, search_changed = [], {}, False

    def get(p):
        if p not in files:
            files[p] = rd(p)
        return files[p]

    search = json.loads(rd("search.json"))
    by_url = {e["u"]: e for e in search}
    all_html = sorted(glob.glob("**/*.html", root_dir=ROOT, recursive=True))

    for pr in prods:
        url, new_txt = pr["url"], pr["price_text"]
        pf = page_file(url)
        if not os.path.exists(os.path.join(ROOT, pf)):
            errors.append(f"{pr['id']}: 找不到商品頁 {pf}")
            continue
        s = get(pf)
        old_txt = [html.unescape(x) for x in re.findall(r'<p class="pbig">(.*?)</p>', s)]
        old_a, new_a = amounts(old_txt), amounts(new_txt)
        if len(old_txt) != len(new_txt) or len(old_a) != len(new_a):
            errors.append(f"{pr['id']}: price_text 行數或金額數量與網頁不同（網頁 {old_txt}，資料 {new_txt}）")
            continue
        if old_txt == new_txt:
            continue
        if check:
            errors.append(f"{pr['id']}: 網頁價格 {old_txt} ≠ 資料 {new_txt}")
            continue
        mp = {o: n for o, n in zip(old_a, new_a) if o != n}

        # 1-3 product page (excluding cards of other products)
        def fix_page(chunk):
            for o, n in zip(old_txt, new_txt):
                chunk = chunk.replace(f'<p class="pbig">{html.escape(o, quote=False)}</p>',
                                      f'<p class="pbig">{html.escape(n, quote=False)}</p>')
            chunk = re.sub(r'(<dt>(?:售價|參考售價)</dt><dd>)([^<]*)', lambda m: m.group(1) + swap(m.group(2), mp), chunk)
            chunk = re.sub(r'(<title>)([^<]*)', lambda m: m.group(1) + swap(m.group(2), mp), chunk)
            chunk = re.sub(r'(<meta property="og:title" content=")([^"]*)', lambda m: m.group(1) + swap(m.group(2), mp), chunk)
            chunk = re.sub(r'(<meta (?:name="description"|property="og:description") content=")([^"]*)',
                           lambda m: m.group(1) + swap(m.group(2), mp), chunk)
            for o, n in mp.items():
                chunk = chunk.replace(f'"price": "{num(o)}"', f'"price": "{num(n)}"')
                chunk = chunk.replace(f'"price":"{num(o)}"', f'"price":"{num(n)}"')
            return chunk
        files[pf] = outside_cards(s, fix_page)

        # 4 every card linking to this product
        for hf in all_html:
            t = get(hf)
            if f'href="{url}"' not in t:
                continue
            files[hf] = CARD.sub(lambda m: re.sub(r'(<div class="price">)([^<]*)', lambda k: k.group(1) + swap(k.group(2), mp), m.group(0))
                                 if m.group(1) == url else m.group(0), t)

        # 5 search index
        e = by_url.get(url)
        if e:
            for k in ("p", "d", "x"):
                if k in e:
                    e[k] = swap(e[k], mp)
            search_changed = True

    if errors:
        print("\n".join(errors))
        if check:
            print(f"檢查未通過：{len(errors)} 項")
        return 1
    if check:
        print(f"檢查通過：{len(prods)} 項商品，資料與網頁一致")
        return 0

    changed = [p for p, s in files.items() if s != rd(p)]
    for p in changed:
        wr(p, files[p])
    if search_changed:
        wr("search.json", json.dumps(search, ensure_ascii=False, separators=(",", ":")))

    # 6 sitemap lastmod only for pages that really changed
    if changed:
        today = datetime.date.today().isoformat()
        sm = rd("sitemap.xml")
        for p in changed:
            loc = SITE + "/" + (p[:-10] if p.endswith("index.html") else p)
            sm = re.sub(rf"(<loc>{re.escape(loc)}</loc><lastmod>)[^<]*", rf"\g<1>{today}", sm)
        wr("sitemap.xml", sm)
    print(f"同步完成：更新 {len(changed)} 個頁面" + ("、search.json" if search_changed and changed else ""))
    for p in changed:
        print("  ", p)
    return 0


if __name__ == "__main__":
    sys.exit(main(check="--check" in sys.argv))
