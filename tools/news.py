#!/usr/bin/env python3
"""TEDBIKE 最新消息與內容頁同步工具

data/news.json 是最新消息的唯一資料來源。新增或修改消息後執行：

    python3 tools/news.py          # 同步
    python3 tools/news.py --check  # 只檢查（網頁與資料不一致時回傳錯誤）

同步範圍：
  1. 首頁頂部公告輪播（最新 3 則）
  2. 首頁「最新消息」區塊（最新消息、交車實錄、改裝升級、專業知識各取最新 1 篇，含圖片、分類與日期）
  3. /news/ 文章總覽：最新消息、交車實錄、改裝升級分區列出（依日期新到舊），專業知識沿用 /articles/ 列表
  4. 各消息頁：缺少 NewsArticle 結構化資料時補上；og:image 若仍是預設圖則改為消息主圖；
     交車實錄／改裝升級加上 <body data-case>（GA4 case_view）與統一的「案例相關連結」區塊
  5. sitemap.xml：消息頁不存在時新增；只有實際變動的頁面才更新 lastmod
  6. search.json：消息、專業文章與服務頁（t 欄位）重新產生；商品條目不動，價格仍由 sync.py 管理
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
NEW_DAYS = 14  # 與最新一則相差 14 天內標示 NEW
E = lambda s: html.escape(s, quote=True)


def rd(p):
    with open(os.path.join(ROOT, p), encoding="utf-8") as f:
        return f.read()


def wr(p, s):
    with open(os.path.join(ROOT, p), "w", encoding="utf-8") as f:
        f.write(s)


def thumb(it, sizes):
    img = it["image"]
    m = re.match(r"(/img/.+)-1200\.webp$", img)
    srcset = ""
    if m and os.path.exists(os.path.join(ROOT, m.group(1).lstrip("/") + "-640.webp")):
        srcset = f' srcset="{m.group(1)}-640.webp 640w, {img} 1200w" sizes="{sizes}"'
    if it.get("fit") == "cover":
        pos = f' style="object-position:{it["pos"]}"' if it.get("pos") else ""
        return f'<div class="ph"><img src="{img}"{srcset} loading="lazy" decoding="async" class="dk"{pos} alt=""></div>'
    return f'<div class="ph wb"><img src="{img}"{srcset} loading="lazy" decoding="async" class="wb" alt=""></div>'


def banner(items):
    newest = datetime.date.fromisoformat(items[0]["date"])
    links = []
    for i, it in enumerate(items[:3]):
        fresh = (newest - datetime.date.fromisoformat(it["date"])).days <= NEW_DAYS
        badge = "NEW" if fresh else "消息"
        cls = "nw n2" if i == 2 else "nw"
        links.append(f'<a class="{cls}" href="/news/{it["id"]}/"><span class="nb">{badge}</span><span class="nt">{E(it["banner"])}</span><span class="na" aria-hidden="true">›</span></a>')
    dots = "".join('<i class="on"></i>' if i == 0 else "<i></i>" for i in range(len(links)))
    return ('<div class="nwc" role="region" aria-roledescription="carousel" aria-label="最新消息公告">'
            f'<div class="nws" tabindex="-1">{"".join(links)}</div>'
            f'<div class="nwd"><span aria-hidden="true">{dots}</span>'
            '<button type="button" class="nwp" aria-label="暫停公告輪播" aria-pressed="false"></button></div></div>')


def latest_article():
    """專業知識最新一篇：取 /articles/ 中發布日期最新者（同日以列表順序在前者為準），標題、日期、圖片與摘要都取自文章與列表。"""
    best = None
    for slug, title, lead in re.findall(r'<li><a href="/articles/([^/"]+)/">(.*?)</a><p>(.*?)</p></li>', rd("articles/index.html"), re.S):
        a = rd(f"articles/{slug}/index.html")
        d = re.search(r'"datePublished":\s*"(\d{4}-\d{2}-\d{2})', a)
        body = a[a.index("<main"):]
        m = re.search(r'<img[^>]*? src="(/img/[^"]+)"', body) or re.search(r'<img src="(/img/[^"]+)"', body)
        if d and m and (best is None or d.group(1) > best["date"]):
            img = m.group(1)
            big = re.sub(r"-640\.webp$", "-1200.webp", img)
            if os.path.exists(os.path.join(ROOT, big.lstrip("/"))):
                img = big
            best = {"date": d.group(1), "url": f"/articles/{slug}/", "title": html.unescape(title), "summary": html.unescape(lead), "image": img, "fit": "cover", "pos": "50% 30%"}
    return best


def home_block(items):
    # 四個分類（最新消息、交車實錄、改裝升級、專業知識）各取最新一篇
    picks = []
    for g, n, _ in GROUPS:
        it = next((i for i in items if group(i) == g), None)
        if it:
            title = it["title"].split("｜")[-1] if it["title"].startswith(it["category"]) else it["title"]
            picks.append((n, f"/news/{it['id']}/", title, it))
    art = latest_article()
    if art:
        picks.append(("專業知識", art["url"], art["title"], art))
    cards = []
    for n, url, title, it in picks:
        cards.append(f'<a class="card" href="{url}">{thumb(it, "(max-width:900px) 200px, 480px")}'
                     f'<div class="cb"><div class="yr">{E(n)}｜<time datetime="{it["date"]}">{it["date"]}</time></div>'
                     f'<h3>{E(title)}</h3><p>{E(it["summary"])}</p><span class="go">查看詳情 ›</span></div></a>')
    return ('<section class="sec"><div class="shd"><h2>最新消息</h2><a class="more" href="/news/">更多消息</a></div><div class="grid c4 nwg">\n'
            + "\n".join(cards) + '</div><div class="hcase"><span>精選案例</span><a href="/news/#delivery">交車實錄 ›</a><a href="/news/#mods">改裝升級 ›</a></div></section>')


GROUPS = [("latest", "最新消息", "到貨通知、新產品、新色與店內動態。"),
          ("delivery", "交車實錄", "每一台交到車主手上的車。"),
          ("mods", "改裝升級", "零件升級與客製配置案例。")]


def group(it):
    return {"交車實錄": "delivery", "改裝升級": "mods"}.get(it["category"], "latest")


def group_name(it):
    return {g: n for g, n, _ in GROUPS}[group(it)]


def news_list(items, alist):
    """/news/ 文章總覽：最新消息、交車實錄、改裝升級三類由 news.json 產生，專業知識沿用 /articles/ 的列表。"""
    tabs = [f'<a href="#{g}">{n}</a>' for g, n, _ in GROUPS] + ['<a href="#knowledge">自行車專業知識</a>']
    out = ['<div class="ncat"><section class="sec" style="padding-top:0;padding-bottom:0"><nav class="chips" aria-label="文章分類">' + "".join(tabs) + "</nav></section>"]
    for g, n, lead in GROUPS:
        li = []
        for it in items:
            if group(it) != g:
                continue
            li.append(f'<li><a href="/news/{it["id"]}/">{thumb(it, "160px")}<span class="nlt">'
                      f'<span class="yr">{E(it["category"])}｜<time datetime="{it["date"]}">{it["date"]}</time></span>'
                      f'<b>{E(it["title"])}</b><span class="nls">{E(it["summary"])}</span></span></a></li>')
        body = '<ul class="nlist">' + "".join(li) + "</ul>" if li else '<p class="lead">即將上線。</p>'
        out.append(f'<section class="sec" id="{g}" style="scroll-margin-top:90px"><div class="shd"><h2>{n}</h2></div><p>{lead}</p>{body}</section>')
    out.append('<section class="sec" id="knowledge" style="scroll-margin-top:90px"><div class="shd"><h2>自行車專業知識</h2>'
               '<a class="more" href="/articles/">全部知識文章</a></div><p>Bike Fitting、車架尺寸與買車前的準備。</p>' + alist + "</section>")
    return "".join(out) + "</div>"


BRANDS = {"colnago": "Colnago", "wilier": "Wilier", "pinarello": "Pinarello", "cannondale": "Cannondale", "acol": "ACOL", "xlab": "X-LAB", "thompson": "Thompson"}


def case_box(it):
    """交車實錄／改裝升級文章底部的統一連結區塊（品牌、相關商品、Fitting、詢價、同類案例）。"""
    c, g = it.get("case") or {}, group(it)
    links = []
    if c.get("brand") in BRANDS:
        links.append(f'<a href="/brands/{c["brand"]}/">{BRANDS[c["brand"]]} 品牌與車款</a>')
    links += [f'<a href="{E(u)}" data-evt="case_to_product">{E(t)}</a>' for u, t in c.get("related", [])]
    links.append('<a href="/fitting/" data-evt="fitting_inquiry">專業 Bike Fitting</a>')
    links.append(f'<a href="/news/#{g}">更多{group_name(it)}案例</a>')
    return ('<div class="casebox"><h2>想要一台相同配置的車？</h2>'
            '<p>車架尺寸、輪組與零件都可以依你的身體條件與預算調整。先 Fitting 再決定配置，交車時一起完成座艙設定。</p>'
            '<ul class="ft2">' + "".join(f"<li>{x}</li>" for x in links) + '</ul>'
            '<div class="bt"><a class="btn cu" href="tel:0916026267" data-evt="product_inquiry">電話詢價 0916-026267</a>'
            '<a class="btn" href="https://www.facebook.com/TedBikeTaiwan/" target="_blank" rel="noopener" data-evt="product_inquiry">Facebook 私訊詢價</a></div></div>')


def article_ld(it, page):
    return json.dumps({
        "@context": "https://schema.org", "@type": "NewsArticle",
        "headline": it["title"], "description": it["summary"],
        "datePublished": it["date"], "dateModified": it.get("updated", it["date"]),
        "image": [SITE + it["image"]],
        "author": {"@type": "Person", "name": "陳彥霖"},
        "publisher": {"@id": SITE + "/#store"},
        "mainEntityOfPage": SITE + f"/news/{it['id']}/",
    }, ensure_ascii=False, separators=(",", ":"))


def meta(s, prop):
    m = re.search(rf'<meta (?:name|property)="{prop}" content="([^"]*)"', s)
    return html.unescape(m.group(1)) if m else ""


def page_entries(items):
    """search.json entries for news, articles and service/info pages."""
    out = []
    for it in items:
        out.append({"n": it["title"], "u": f"/news/{it['id']}/", "p": "", "i": it["image"], "c": group_name(it),
                    "b": "", "d": it["summary"], "x": it["category"] + " 消息 新聞 公告", "k": 0, "t": "news"})
    for f in sorted(glob.glob("articles/*/index.html", root_dir=ROOT)):
        s = rd(f)
        title = re.search(r"<title>([^<｜]+)", s).group(1).strip()
        img = meta(s, "og:image").replace(SITE, "")
        out.append({"n": html.unescape(title), "u": "/" + f[:-10], "p": "", "i": img, "c": "專業文章",
                    "b": "", "d": meta(s, "description"), "x": "文章 知識 Fitting 騎姿", "k": 0, "t": "article"})
    pages = [("bikes/index.html", "車款總覽", "車款", "車款 公路車 整車 車架 電輔車 Colnago Wilier Pinarello Cannondale ACOL X-LAB Thompson"),
             ("gear/index.html", "人身部品", "人身部品", "車衣 車褲 車鞋 安全帽 眼鏡 TTBICI JE22 GSG"),
             ("gear/shoes/index.html", "車鞋", "人身部品", "車鞋 卡鞋 SHIMANO"),
             ("gear/helmets/index.html", "安全帽", "人身部品", "安全帽 KARMOR SUNRIMOON 森瑞夢"),
             ("gear/eyewear/index.html", "眼鏡", "人身部品", "眼鏡 風鏡 太陽眼鏡 100%"),
             ("parts/index.html", "零件", "零件", "零件 卡踏 輪組 輪胎 內胎 鏈條潤滑 碼錶 打氣機"),
             ("fitting/index.html", "專業 Bike Fitting", "Fitting", "Fitting 騎姿 調整 座墊 Velogicfit 3D 動態分析 車架尺寸 預約"),
             ("fitting/triathlon/index.html", "三鐵車 Bike Fitting", "Fitting", "三鐵 三鐵車 鐵人三項 鐵人 休息把 空力 騎姿 Fitting 計時車 113 226 51.5"),
             ("services/index.html", "維修、組裝與調校", "服務", "維修 保養 組裝 調校 變速 煞車 Shimano SSC SRAM Campagnolo"),
             ("calculators/frame-size/index.html", "公路車尺寸推估器", "工具", "尺寸 車架尺寸 身高 跨高 跨下長度 座墊高度 stack reach Colnago Wilier Pinarello Cannondale 工具"),
             ("calculators/tire-pressure/index.html", "公路車胎壓計算器", "工具", "胎壓 計算器 psi bar 輪胎 外胎 內寬 無勾 hookless 工具"),
             ("about/index.html", "關於我們", "關於我們", "品牌故事 鐵德 Ted 陳彥霖 李牧鴻"),
             ("contact/index.html", "門市資訊與預約", "聯絡", "地址 電話 營業時間 交通 停車 預約 彰化"),
             ("brands/colnago/index.html", "Colnago 品牌與車款", "品牌", "Colnago 柯納哥 義大利 V5Rs C72 Y1Rs 經銷 公路車"),
             ("brands/wilier/index.html", "Wilier 品牌與車款", "品牌", "Wilier Triestina 威廉 義大利 Filante Rapida 經銷 公路車"),
             ("brands/pinarello/index.html", "Pinarello 品牌與車款", "品牌", "Pinarello 皮納瑞羅 義大利 Dogma F Dogma X 經銷 公路車"),
             ("brands/cannondale/index.html", "Cannondale 品牌與車款", "品牌", "Cannondale 美國 SuperSix EVO LAB71 HiMod 經銷 公路車"),
             ("brands/acol/index.html", "ACOL 品牌與車款", "品牌", "ACOL Alessandro Colnago WIAWIS 石墨烯 碳纖 IMPERO DIVINUS TUSCIA 經銷 公路車"),
             ("brands/xlab/index.html", "X-LAB 品牌與車款", "品牌", "X-LAB XDS 喜德盛 Astana AD9 RT9 經銷 公路車"),
             ("brands/thompson/index.html", "Thompson 品牌與車款", "品牌", "THOMPSON 比利時 Grammont 經銷 公路車"),
             ("news/index.html", "文章總覽：最新消息、交車實錄、改裝升級", "文章", "文章 最新消息 交車實錄 交車 改裝 升級 案例 知識")]
    for f, n, c, x in pages:
        s = rd(f)
        out.append({"n": n, "u": "/" + f[:-10], "p": "", "i": meta(s, "og:image").replace(SITE, ""), "c": c,
                    "b": "", "d": meta(s, "description"), "x": x, "k": 0, "t": "page"})
    return out


def main(check=False):
    items = sorted(json.loads(rd("data/news.json"))["items"], key=lambda x: x["date"], reverse=True)
    errors, files = [], {}

    def get(p):
        if p not in files:
            files[p] = rd(p)
        return files[p]

    for it in items:
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", it["date"]):
            errors.append(f"{it['id']}: date 格式錯誤")
        if not os.path.exists(os.path.join(ROOT, f"news/{it['id']}/index.html")):
            errors.append(f"{it['id']}: 找不到 news/{it['id']}/index.html")
        if not os.path.exists(os.path.join(ROOT, it["image"].lstrip("/"))):
            errors.append(f"{it['id']}: 找不到圖片 {it['image']}")
    if errors:
        print("\n".join(errors)); return 1

    # 1-2 home
    s = get("index.html")
    s = re.sub(r'<div class="nwc".*?</button></div></div>|<div class="nwc".*?<div class="nwd"[^>]*>(?:<i[^>]*></i>)*</div></div>',
               lambda m: banner(items), s, count=1, flags=re.S)
    s = re.sub(r'<section class="sec"><div class="shd"><h2>最新消息</h2>.*?</section>', lambda m: home_block(items), s, count=1, flags=re.S)
    files["index.html"] = s

    # 3 list
    alist = re.search(r'<ul class="alist">.*?</ul>', get("articles/index.html"), re.S).group(0)
    files["news/index.html"] = re.sub(r'<div class="ncat">.*?</div>(?=\s*</main>)|<section class="sec"><ul class="(?:alist|nlist)">.*?</ul></section>',
                                      lambda m: news_list(items, alist), get("news/index.html"), count=1, flags=re.S)

    # 4 article pages
    for it in items:
        p = f"news/{it['id']}/index.html"
        t = get(p)
        if '"@type":"NewsArticle"' not in t:
            t = t.replace("</head>", f'<script type="application/ld+json">{article_ld(it, t)}</script>\n</head>', 1)
        t = t.replace(f'property="og:image" content="{SITE}/img/og-home.jpg"', f'property="og:image" content="{SITE}{it["image"]}"')
        if group(it) in ("delivery", "mods"):
            t = re.sub(r'<body(?: data-case="[a-z]+")?>', f'<body data-case="{group(it)}">', t, count=1)
            box = case_box(it)
            if '<div class="casebox">' in t:
                t = re.sub(r'<div class="casebox">.*?</div></div>', lambda m: box, t, count=1, flags=re.S)
            else:
                t = t.replace('<p class="src">', box + '\n<p class="src">', 1)
        files[p] = t

    changed = [p for p, t in files.items() if t != rd(p)]

    # 5 sitemap
    sm = rd("sitemap.xml")
    sm_new = sm
    for it in items:
        loc = f"{SITE}/news/{it['id']}/"
        if f"<loc>{loc}</loc>" not in sm_new:
            sm_new = sm_new.replace("</urlset>", f"<url><loc>{loc}</loc><lastmod>{it['date']}</lastmod></url>\n</urlset>")
    if not check:
        today = datetime.date.today().isoformat()
        for p in changed:
            loc = SITE + "/" + (p[:-10] if p.endswith("index.html") else p)
            sm_new = re.sub(rf"(<loc>{re.escape(loc)}</loc><lastmod>)[^<]*", rf"\g<1>{today}", sm_new)

    # 6 search
    search = json.loads(rd("search.json"))
    search_new = [e for e in search if "t" not in e] + page_entries(items)
    search_changed = search_new != search

    if check:
        bad = changed + (["sitemap.xml"] if sm_new != sm else []) + (["search.json"] if search_changed else [])
        if bad:
            print("最新消息與網頁不一致，請執行 python3 tools/news.py：", ", ".join(bad)); return 1
        print(f"檢查通過：{len(items)} 則最新消息，首頁、列表、搜尋與 sitemap 一致"); return 0

    for p in changed:
        wr(p, files[p])
    if sm_new != sm:
        wr("sitemap.xml", sm_new)
    if search_changed:
        wr("search.json", json.dumps(search_new, ensure_ascii=False, separators=(",", ":")))
    print(f"同步完成：更新 {len(changed)} 個頁面" + ("、search.json" if search_changed else "") + ("、sitemap.xml" if sm_new != sm else ""))
    for p in changed:
        print("  ", p)
    return 0


if __name__ == "__main__":
    sys.exit(main(check="--check" in sys.argv))
