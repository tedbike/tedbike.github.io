#!/usr/bin/env python3
"""TEDBIKE 共用元件同步：Header、Footer、首頁共用樣式、延伸閱讀

    python3 tools/layout.py          # 同步
    python3 tools/layout.py --check  # 只檢查（任何一頁不一致就回傳錯誤）

唯一來源：
  tools/partials/header.html、footer.html → 全站每一頁（含首頁、404）；選單目前位置（aria-current）依網址自動加上
  assets/style.css 的 layout:start～layout:end → 首頁 <style id="layout-css">（首頁不載入 style.css）
  data/related.json → 各頁「延伸閱讀」，連結文字取自目標頁 H1
"""
import glob, html, json, os, re, sys

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/"
CUR = {"bikes": "/bikes/", "brands": "/bikes/", "gear": "/gear/", "parts": "/parts/", "fitting": "/fitting/", "services": "/services/",
       "calculators": "/services/", "about": "/about/", "news": "/news/", "articles": "/news/", "contact": "/contact/"}


def rd(p):
    with open(R + p, encoding="utf-8") as f:
        return f.read()


def header(tpl, path):
    cur = CUR.get(path.split("/")[0]) if "/" in path else None
    if not cur:
        return tpl
    a = tpl.index('<nav class="dn"')
    return tpl[:a] + tpl[a:].replace(f'<a href="{cur}">', f'<a href="{cur}" aria-current="page">', 1)


def h1(url):
    m = re.search(r"<h1[^>]*>(.*?)</h1>", rd(url.strip("/") + "/index.html"), re.S)
    return html.escape(html.unescape(re.sub(r"<[^>]+>", "", m.group(1))).strip())


def related(s, urls):
    links = "、".join(f'<a href="{u}" style="text-decoration:underline">{h1(u)}</a>' for u in urls)
    box = f'<p class="pnote rel" style="margin-top:14px">延伸閱讀：{links}</p>'
    if '<p class="pnote rel"' in s:
        return re.sub(r'<p class="pnote rel".*?</p>', lambda m: box, s, count=1, flags=re.S)
    a, b = s.index("<main"), s.index("</main>")
    m = s[a:b]
    i = m.rfind('<p class="src">')
    if i >= 0:                                   # 商品頁、消息頁：接在資料來源之後
        j = m.index("</p>", i) + 4
    elif '<div class="faq">' in m:               # Fitting 頁：接在常見問題之後
        j = m.rindex("</details>") + 10
    else:                                        # 其他：接在最後一組按鈕之後
        i = m.rindex('<div class="bt">')
        j = m.index("</div>", i) + 6
    return s[:a] + m[:j] + box + m[j:] + s[b:]


def main(check):
    hd, ft = rd("tools/partials/header.html").strip(), rd("tools/partials/footer.html").strip()
    css = re.search(r"/\* layout:start.*?\*/\n(.*?)/\* layout:end \*/", rd("assets/style.css"), re.S).group(1)
    rel = json.loads(rd("data/related.json"))["pages"]
    pages = sorted(f for f in glob.glob("**/*.html", root_dir=R, recursive=True) if not f.startswith(("tools/", "tests/", "docs/")))
    for p, us in rel.items():
        for u in [p] + us:
            if not os.path.exists(R + u.strip("/") + "/index.html"):
                print("related.json 找不到頁面", u); return 1
    bad = []
    for f in pages:
        s = t = rd(f)
        for pat, new in ((r'<header class="hd">.*?</header>', header(hd, f)), (r'<footer class="fto">.*?</footer>', ft)):
            t, n = re.subn(pat, lambda m: new, t, flags=re.S)
            if n != 1:
                print(f"{f}: 找不到共用 Header／Footer"); return 1
        if f == "index.html":
            t = re.sub(r'<style id="layout-css">.*?</style>', lambda m: '<style id="layout-css">\n' + css + "</style>", t, count=1, flags=re.S)
        url = "/" + f[:-10]
        if url in rel:
            t = related(t, rel[url])
        if t != s:
            bad.append(f)
            if not check:
                with open(R + f, "w", encoding="utf-8") as o:
                    o.write(t)
    if check and bad:
        print("共用元件不一致，請執行 python3 tools/layout.py：", "、".join(bad[:10]), f"（共 {len(bad)} 頁）"); return 1
    print(f"檢查通過：{len(pages)} 頁 Header／Footer 與延伸閱讀一致" if check else f"同步完成：更新 {len(bad)} 頁")
    return 0


if __name__ == "__main__":
    sys.exit(main("--check" in sys.argv))
