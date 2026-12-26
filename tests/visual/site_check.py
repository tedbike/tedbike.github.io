#!/usr/bin/env python3
"""全站視覺回歸測試：主要頁面在手機 390px 與桌機 1440px 的整頁截圖，與 tests/visual/baseline/site-*.jpg（半尺寸）比對。
同時檢查：手機版沒有水平溢出、沒有 JavaScript 錯誤。
執行：python3 tests/visual/site_check.py　確認新畫面正確後：python3 tests/visual/site_check.py --update"""
import http.server, os, socketserver, sys, threading
from functools import partial
from PIL import Image, ImageChops, ImageStat
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BASE = os.path.join(ROOT, "tests", "visual", "baseline"); OUT = os.path.join(ROOT, "tests", "visual", "output")
os.makedirs(BASE, exist_ok=True); os.makedirs(OUT, exist_ok=True)
UPDATE = "--update" in sys.argv
PAGES = ["/", "/bikes/", "/brands/xlab/", "/news/", "/news/xlab-ad9-delivery/", "/calculators/tire-pressure/",
         "/calculators/frame-size/", "/fitting/", "/fitting/triathlon/", "/parts/", "/gear/", "/about/", "/contact/"]
SIZES = [(390, 844, "m"), (1440, 900, "d")]
LIMIT = 0.3  # 明顯改變的像素比例（%）超過即視為版面改變
MASK = ".nwc .nt,.nwc .nb,video{visibility:hidden!important}*{animation:none!important;transition:none!important;caret-color:transparent!important}"
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = socketserver.TCPServer(("127.0.0.1", 0), partial(Q, directory=ROOT)); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
fails = []
with sync_playwright() as p:
    b = p.chromium.launch()
    for w, h, k in SIZES:
        ctx = b.new_context(viewport={"width": w, "height": h})
        ctx.route("**/*", lambda r: r.abort() if not r.request.url.startswith(f"http://127.0.0.1:{port}") else r.continue_())
        for path in PAGES:
            pg = ctx.new_page(); errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.goto(f"http://127.0.0.1:{port}{path}", wait_until="networkidle")
            pg.add_style_tag(content=MASK)
            pg.evaluate("document.querySelectorAll('img[loading=lazy]').forEach(function(i){i.loading='eager'})")
            pg.evaluate("new Promise(function(r){var y=0,t=setInterval(function(){window.scrollTo(0,y+=600);if(y>document.body.scrollHeight){clearInterval(t);window.scrollTo(0,0);r()}},30)})")
            pg.wait_for_load_state("networkidle")
            # 等所有圖片解碼完成，避免截到載入中的畫面
            pg.evaluate("Promise.all([].map.call(document.images,function(i){return i.complete?(i.decode?i.decode().catch(function(){}):0):new Promise(function(r){i.onload=i.onerror=r})}))")
            pg.evaluate("document.querySelectorAll('.gls,.nws').forEach(function(e){e.scrollLeft=0})")
            pg.wait_for_timeout(400)
            name = "site-" + (path.strip("/").replace("/", "_") or "home") + f"-{k}.jpg"
            shot = os.path.join(OUT, name); raw = shot[:-4] + ".png"; pg.screenshot(path=raw, full_page=True)
            im = Image.open(raw).convert("RGB"); im = im.resize((im.width // 2, im.height // 2), Image.LANCZOS)
            im.save(shot, quality=82); os.remove(raw)  # 基準以半尺寸 JPEG 保存，控制檔案大小
            if errs: fails.append(f"{path} {w}px JavaScript 錯誤：{errs[0][:80]}")
            if k == "m" and not pg.evaluate("document.documentElement.scrollWidth<=window.innerWidth+1"):
                fails.append(f"{path} 手機版水平溢出")
            ref = os.path.join(BASE, name)
            if UPDATE:
                Image.open(shot).save(ref)
            elif not os.path.exists(ref):
                fails.append(f"{name} 沒有基準截圖，請先執行 --update")
            else:
                a, c = Image.open(ref).convert("RGB"), Image.open(shot).convert("RGB")
                if a.size != c.size:
                    fails.append(f"{name} 頁面尺寸改變 {a.size}→{c.size}")
                else:
                    # 只計算明顯改變的像素（灰階差 > 40），忽略 JPEG 與字型反鋸齒的細微雜訊
                    d = ImageChops.difference(a.convert("L"), c.convert("L")).point(lambda v: 255 if v > 40 else 0)
                    pct = ImageStat.Stat(d).mean[0] / 255 * 100
                    print(f"{name}  差異 {pct:.2f}%")
                    if pct > LIMIT: fails.append(f"{name} 與基準差異 {pct:.2f}%")
            pg.close()
        ctx.close()
    b.close()
srv.shutdown()
if UPDATE: print("基準截圖已更新：tests/visual/baseline/site-*.jpg")
for f in fails: print("  FAIL " + f)
print("檢查通過" if not fails else f"檢查失敗：{len(fails)} 項")
sys.exit(1 if fails else 0)
