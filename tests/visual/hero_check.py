"""首頁 Hero 視覺回歸測試（Playwright + Chromium）

用法（在 repo 根目錄）：
  python3 tests/visual/hero_check.py            # 檢查：幾何規則 + 與基準截圖比對
  python3 tests/visual/hero_check.py --update   # 確認新版畫面後，更新基準截圖

檢查項目：
  - 桌機 1366/1440/1920/2560/3440：自行車完整呈現（不裁切）、在圖片欄水平/垂直置中（±2px）、
    車身寬度 760–820px（hero v2 約 645–650px，放大約 20–25%）、頁面無水平捲軸
  - 手機 390：與基準截圖逐像素相同（手機版不得被桌機調整影響）
  - 桌機截圖與基準平均差異 < 1.5%
"""
import os, sys, subprocess, time
from playwright.sync_api import sync_playwright
from PIL import Image, ImageChops, ImageStat

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
BASE = os.path.join(os.path.dirname(__file__), "baseline")
OUT = os.path.join(os.path.dirname(__file__), "output")
PORT = "8765"
UPDATE = "--update" in sys.argv
DESKTOP = [(1366, 768), (1440, 900), (1920, 1080), (2560, 1440), (3440, 1440)]
MOBILE = [(390, 844)]
# 自行車主體在各圖檔中的位置（比例：x0, y0, x1, y1）
BOX = {
    "hero-wilier-desk": (30 / 946, 85 / 717, 916 / 946, 633 / 717),
    "d2b068e1eb": (52 / 1000, 597 / 1500, 938 / 1000, 1145 / 1500),
}
JS = """(BOX)=>{const im=document.querySelector('.hero img');const r=im.getBoundingClientRect();
const pr=im.closest('picture').getBoundingClientRect();
const b=BOX[Object.keys(BOX).find(k=>im.currentSrc.includes(k))];
const cs=getComputedStyle(im),nw=im.naturalWidth,nh=im.naturalHeight;
const s=cs.objectFit=='contain'?Math.min(r.width/nw,r.height/nh):Math.max(r.width/nw,r.height/nh);
const [px,py]=cs.objectPosition.split(' ').map(v=>parseFloat(v)/100);
const dw=nw*s,dh=nh*s,ox=r.left+(r.width-dw)*px,oy=r.top+(r.height-dh)*py;
const x0=ox+b[0]*dw,x1=ox+b[2]*dw,y0=oy+b[1]*dh,y1=oy+b[3]*dh;
return {src:im.currentSrc.split('/').pop(),w:x1-x0,clip:x0<pr.left-.5||x1>pr.right+.5||y0<pr.top-.5||y1>pr.bottom+.5,
 cx:(x0+x1)/2-(pr.left+pr.width/2),cy:(y0+y1)/2-(pr.top+pr.height/2),ovx:document.documentElement.scrollWidth>innerWidth}}"""

os.makedirs(BASE, exist_ok=True); os.makedirs(OUT, exist_ok=True)
srv = subprocess.Popen([sys.executable, "-m", "http.server", PORT, "-d", ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1.2)
fails = []
try:
    with sync_playwright() as p:
        br = p.chromium.launch()
        for w, h in DESKTOP + MOBILE:
            pg = br.new_page(viewport={"width": w, "height": h}, reduced_motion="reduce")
            pg.route("**/*googletagmanager*", lambda r: r.abort())
            pg.route("**/*cloudflareinsights*", lambda r: r.abort())
            pg.goto(f"http://127.0.0.1:{PORT}/", wait_until="networkidle")
            pg.wait_for_timeout(300)
            m = pg.evaluate(JS, BOX)
            shot = os.path.join(OUT if not UPDATE else BASE, f"hero-{w}.png")
            # 頂部公告會隨最新消息變動，截圖前隱藏文字，避免每次發文都誤判為版面改變
            pg.add_style_tag(content=".nwc .nt,.nwc .nb{visibility:hidden!important}")
            pg.screenshot(path=shot)
            pg.close()
            print(f"{w}px  {m['src']}  bike {m['w']:.0f}px  center ({m['cx']:+.1f},{m['cy']:+.1f})  clip={m['clip']}")
            if m["ovx"]: fails.append(f"{w}: 水平捲軸")
            if (w, h) in DESKTOP:
                if m["clip"]: fails.append(f"{w}: 自行車被裁切")
                if abs(m["cx"]) > 2 or abs(m["cy"]) > 2: fails.append(f"{w}: 自行車未置中")
                if not 760 <= m["w"] <= 820: fails.append(f"{w}: 車身寬度 {m['w']:.0f}px 不在 760–820")
            if not UPDATE:
                ref = os.path.join(BASE, f"hero-{w}.png")
                if not os.path.exists(ref):
                    fails.append(f"{w}: 缺少基準截圖"); continue
                a, b = Image.open(ref).convert("RGB"), Image.open(shot).convert("RGB")
                if a.size != b.size: fails.append(f"{w}: 截圖尺寸不同"); continue
                diff = ImageChops.difference(a, b)
                if (w, h) in MOBILE:
                    if diff.getbbox(): fails.append(f"{w}: 手機版畫面與基準不同")
                else:
                    pct = sum(ImageStat.Stat(diff).mean) / 3 / 255 * 100
                    if pct > 1.5: fails.append(f"{w}: 與基準差異 {pct:.2f}%")
        br.close()
finally:
    srv.terminate()
if UPDATE: print("基準截圖已更新：tests/visual/baseline/")
print("檢查通過" if not fails else "檢查失敗：\n  " + "\n  ".join(fails))
sys.exit(1 if fails else 0)
