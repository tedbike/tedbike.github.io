#!/usr/bin/env python3
"""計算器瀏覽器測試（手機 390px 與桌機 1440px）：
輸入→結果、錯誤欄位提示、分享網址還原、無勾上限、版面不溢出、GA4 事件不含身體或胎壓數值。
執行：python3 tests/visual/calc_check.py（會在本機啟動暫時的 http.server）"""
import http.server, json, os, re, socketserver, sys, threading
from functools import partial
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "tests", "visual", "output")
os.makedirs(OUT, exist_ok=True)
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
H = partial(Q, directory=ROOT)
srv = socketserver.TCPServer(("127.0.0.1", 0), H); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = f"http://127.0.0.1:{port}"
fails = []
def check(cond, msg):
    print(("  ok   " if cond else "  FAIL ") + msg)
    if not cond: fails.append(msg)

with sync_playwright() as p:
    b = p.chromium.launch()
    for w, h, tag in [(390, 844, "mobile"), (1440, 900, "desktop")]:
        print(f"[{tag} {w}px]")
        ctx = b.new_context(viewport={"width": w, "height": h}, has_touch=(tag == "mobile"))
        ctx.route("**/*", lambda r: r.abort() if not r.request.url.startswith(BASE) else r.continue_())
        pg = ctx.new_page()
        # 胎壓
        pg.goto(BASE + "/calculators/tire-pressure/")
        check(pg.text_content("#fp") == "63" and pg.text_content("#rp") == "67", "胎壓預設 70+8kg 28c 21mm → 63/67 psi")
        pg.fill("#rw", "85"); pg.wait_for_timeout(100)
        check(int(pg.text_content("#rp")) > 67, "改體重後結果更新")
        pg.click("#hl"); pg.fill("#rw", "130"); pg.select_option("#tw", "25"); pg.wait_for_timeout(100)
        check(float(pg.text_content("#rp")) <= 72.5 and "5 bar" in pg.text_content("#w1"), "無勾輪框限制在 72.5 psi 並提醒")
        pg.click("#hk"); pg.fill("#mx", "6"); pg.select_option("#mxu", "bar"); pg.wait_for_timeout(100)
        check(float(pg.text_content("#rp")) <= 87.1, "填入 6 bar 上限後不超過 87 psi")
        pg.fill("#mx", ""); pg.fill("#rw", "130"); pg.fill("#bw", "10"); pg.wait_for_timeout(100)
        check("46～120" in pg.text_content("#w1"), "系統總重超出適用範圍時畫面有提醒")
        pg.click("#hl"); pg.fill("#mx", "8"); pg.wait_for_timeout(100)
        check(int(pg.text_content("#rp")) <= 72 and float(pg.text_content("#rb")) <= 5.0, "無勾輪框就算填 8 bar，仍限制在 5 bar")
        pg.click("#hk"); pg.fill("#mx", ""); pg.fill("#rim", "30"); pg.wait_for_timeout(100)
        check("原廠相容表" in pg.text_content("#w1"), "外胎與輪框內寬不相配時提醒核對原廠相容表")
        pg.fill("#rim", "21"); pg.fill("#bw", "8"); pg.fill("#mx", "6")
        pg.fill("#rw", "10"); pg.wait_for_timeout(100)
        check(pg.get_attribute("#rw", "aria-invalid") == "true" and pg.text_content("#fp") == "–" and pg.is_visible("#rw-err"), "體重 10 kg 顯示欄位錯誤且不出結果")
        pg.fill("#rw", "70"); pg.wait_for_timeout(1500)
        check(pg.get_attribute("#rw", "aria-invalid") is None, "修正後錯誤消失")
        pg.screenshot(path=f"{OUT}/calc-tire-{tag}.png", full_page=True)
        check(pg.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), "胎壓頁沒有水平溢出")
        pg.goto("about:blank"); pg.goto(BASE + "/calculators/tire-pressure/#rw=95&bw=9&tw=30&rim=23&hl=1"); pg.wait_for_timeout(200)
        check(pg.input_value("#rw") == "95" and pg.input_value("#tw") == "30" and pg.get_attribute("#hl", "aria-pressed") == "true", "分享網址可還原設定")
        # 尺寸
        pg.goto(BASE + "/calculators/frame-size/")
        txt = pg.text_content("#fl")
        check("485" in txt and "原廠尺寸表" in txt and "網站推估" in txt, "尺寸預設 175/82：Colnago 485，並分開標示原廠／推估")
        pg.fill("#ht", "300"); pg.wait_for_timeout(100)
        check(pg.get_attribute("#ht", "aria-invalid") == "true" and pg.text_content("#fl").strip() == "", "身高 300 顯示欄位錯誤")
        pg.fill("#ht", "182"); pg.fill("#ins", "87"); pg.wait_for_timeout(1500)
        check("530" in pg.text_content("#fl"), "182/87 → Colnago 530")
        pg.screenshot(path=f"{OUT}/calc-frame-{tag}.png", full_page=True)
        check(pg.evaluate("document.documentElement.scrollWidth<=window.innerWidth"), "尺寸頁沒有水平溢出")
        pg.click("#cp"); pg.wait_for_timeout(200)
        ev = pg.evaluate("(window.dataLayer||[]).map(function(a){return Array.prototype.slice.call(a)}).filter(function(a){return a[0]==='event'})")
        names = [e[1] for e in ev]
        check("calculator_start" in names and "calculator_complete" in names and "calculator_share" in names, "GA4 事件 start／complete／share 有送出：" + ",".join(names))
        bad = [e for e in ev if re.search(r'"(height|inseam|rider|bike|psi|bar|value)"|\b(182|87)\b', json.dumps(e[2] if len(e) > 2 else {}))]
        check(not bad, "GA4 事件參數不含身體或胎壓數值")
        ctx.close()
    b.close()
srv.shutdown()
print("檢查通過" if not fails else f"檢查失敗：{len(fails)} 項")
sys.exit(1 if fails else 0)
