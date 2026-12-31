#!/usr/bin/env python3
"""全站 SEO 與連結檢查：Title／Description／Canonical／H1、JSON-LD 可解析、sitemap 與實際頁面一致、
站內連結與圖片存在、八大品牌一致、計算器 WebApplication 結構化資料。執行：python3 tests/seo_check.py"""
import glob, html, json, os, re, sys
from collections import Counter
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(R)
SITE = "https://tedbike.com.tw"
SKIP = {"404.html"}
fails, warns = [], []
pages = sorted(f for f in glob.glob("**/index.html", recursive=True) if not f.startswith(("tests/", "docs/", "tools/")))
sm = open("sitemap.xml", encoding="utf-8").read()
locs = re.findall(r"<loc>([^<]+)</loc>", sm)
titles, descs = Counter(), Counter()
BRANDS = ["Colnago", "Wilier", "Pinarello", "Cannondale", "ACOL", "X-LAB", "Thompson", "KREX"]
for f in pages:
    s = open(f, encoding="utf-8").read()
    url = SITE + "/" + f[: -len("index.html")]
    t = re.findall(r"<title>(.*?)</title>", s, re.S)
    d = re.findall(r'<meta name="description" content="([^"]*)"', s)
    c = re.findall(r'<link rel="canonical" href="([^"]+)"', s)
    h1 = re.findall(r"<h1[ >]", s)
    if len(t) != 1: fails.append(f"{f}: title 數量 {len(t)}")
    else: titles[t[0]] += 1
    if len(d) != 1 or len(d[0]) < 40: fails.append(f"{f}: description 缺少或太短")
    else: descs[d[0]] += 1
    if c != [url]: fails.append(f"{f}: canonical {c} 應為 {url}")
    if len(h1) != 1: fails.append(f"{f}: H1 數量 {len(h1)}")
    if url not in locs and "noindex" not in s: fails.append(f"{f}: 不在 sitemap")
    for blk in re.findall(r'<script type="application/ld\+json">(.*?)</script>', s, re.S):
        try: json.loads(blk)
        except Exception as e: fails.append(f"{f}: JSON-LD 解析失敗 {e}")
    for m in re.findall(r'(?:href|src)="(/[^"#?]*)', s):
        path = m.lstrip("/")
        if path == "" or path.startswith(("cdn-cgi",)): continue
        if not (os.path.exists(path) or os.path.exists(os.path.join(path, "index.html"))):
            fails.append(f"{f}: 站內連結不存在 {m}")
    if 'class="dn"' in s:
        for b in ["colnago", "wilier", "pinarello", "cannondale", "acol", "xlab", "thompson", "krex"]:
            if f'href="/brands/{b}/"' not in s: fails.append(f"{f}: 選單缺少品牌 {b}")
    if re.search(r"(四|五|六|七)大品牌", s): fails.append(f"{f}: 出現四大／五大／六大品牌舊用語")
for loc in locs:
    p = loc.replace(SITE + "/", "") + ("index.html" if loc.endswith("/") else "")
    if not os.path.exists(p): fails.append(f"sitemap 有不存在的頁面 {loc}")
dup = [k for k, v in Counter(locs).items() if v > 1]
if dup: fails.append(f"sitemap 重複：{dup}")
for k, v in titles.items():
    if v > 1: fails.append(f"Title 重複 {v} 次：{k}")
for k, v in descs.items():
    if v > 1: warns.append(f"Description 重複 {v} 次：{k[:40]}…")
for f in ["calculators/tire-pressure/index.html", "calculators/frame-size/index.html"]:
    s = open(f, encoding="utf-8").read()
    if '"@type":"WebApplication"' not in s or '"@type":"BreadcrumbList"' not in s: fails.append(f"{f}: 缺少 WebApplication／BreadcrumbList")
    if "免責聲明" not in s or "計算方式" not in s and "怎麼推估的" not in s: fails.append(f"{f}: 公式說明或免責聲明不在 HTML")
for f in ["index.html", "contact/index.html"]:
    s = open(f, encoding="utf-8").read()
    for b in BRANDS:
        if f'"name":"{b}"' not in s: fails.append(f"{f}: 結構化資料品牌缺少 {b}")
for f in pages:
    if f.split("/")[0] in ("bikes", "brands", "gear", "parts"):
        s = open(f, encoding="utf-8").read(); s = s[s.find("<main"):s.find("</main>")]
        for a in re.findall(r'<a class="btn[^"]*" href="(?:tel:|https://www\.facebook\.com/TedBike)[^>]*>', s):
            if "data-evt" not in a: fails.append(f"{f}: 詢價按鈕沒有 data-evt，GA4 不會計入商品詢價"); break
ll = open("llms.txt", encoding="utf-8").read()
fv = re.search(r"formula: '(v[\d.]+)'", open("assets/calc.js", encoding="utf-8").read()).group(1)
if f"公式 {fv}" not in ll or any(b not in ll for b in BRANDS): fails.append("llms.txt 的胎壓公式版本或品牌與網站不一致")
rb = open("robots.txt", encoding="utf-8").read()
if "Sitemap: https://tedbike.com.tw/sitemap.xml" not in rb or re.search(r"Disallow:\s*/\s*$", rb, re.M): fails.append("robots.txt 異常")
# 主要搜尋與 AI 搜尋爬蟲：依 robots.txt 規則實際判斷重要頁面可讀取、維護資料夾不可讀取
import urllib.robotparser
rp = urllib.robotparser.RobotFileParser(); rp.parse(rb.splitlines())
for bot in ["Googlebot", "Bingbot", "Applebot", "OAI-SearchBot", "ChatGPT-User", "GPTBot", "PerplexityBot", "ClaudeBot", "Claude-SearchBot", "Google-Extended"]:
    for path in ["/", "/fitting/", "/calculators/tire-pressure/", "/llms.txt", "/sitemap.xml"]:
        if not rp.can_fetch(bot, SITE + path): fails.append(f"robots.txt 擋住 {bot} 讀取 {path}")
    if rp.can_fetch(bot, SITE + "/tests/"): fails.append(f"robots.txt 沒有排除 /tests/（{bot}）")
# 營業時間：首頁結構化資料是基準，首頁、聯絡頁、全站頁尾與 llms.txt 的文字必須一致
def ld(f):
    for blk in re.findall(r'<script type="application/ld\+json">(.*?)</script>', open(f, encoding="utf-8").read(), re.S):
        d = json.loads(blk)
        if d.get("openingHoursSpecification"): return d
hrs = {d: (o["opens"], o["closes"]) for o in ld("index.html")["openingHoursSpecification"] for d in o["dayOfWeek"]}
wk, sat = "–".join(hrs["Monday"]), "–".join(hrs["Saturday"])
if any(hrs[d] != hrs["Monday"] for d in ["Tuesday", "Wednesday", "Thursday", "Friday"]) or "Sunday" in hrs: fails.append("營業時間結構化資料與「週一至週五、週日店休」不符")
for f in ["index.html", "contact/index.html", "tools/partials/footer.html", "llms.txt"]:
    t = re.sub(r"<script.*?</script>", "", open(f, encoding="utf-8").read(), flags=re.S)
    if f"週一至週五 {wk}" not in t or f"週六 {sat}" not in t: fails.append(f"{f}: 營業時間文字與結構化資料不一致")
print(f"檢查 {len(pages)} 頁、sitemap {len(locs)} 筆")
for w in warns: print("  提醒 " + w)
for x in fails: print("  FAIL " + x)
print("檢查通過" if not fails else f"檢查失敗：{len(fails)} 項")
sys.exit(1 if fails else 0)
