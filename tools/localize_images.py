#!/usr/bin/env python3
"""把外連商品圖片下載回自家網站（img/x-*.webp），並改寫全站連結。

由 GitHub Actions 執行（.github/workflows/localize-images.yml），因為需要對外網路。
下載失敗的圖片保留原外連，列在 tools/localize_report.txt。
"""
import glob
import hashlib
import html
import io
import json
import os
import re
import time
import urllib.request

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://tedbike.com.tw"
HOSTS = r"(?:shop\.visiontechusa\.com|www\.visiontechusa\.com|pro\.100percent\.com|blublube\.com|www\.salloy\.com\.tw|zero-sport\.tw|cdn\.shopify\.com|img\.shoplineapp\.com|www\.no6\.racing|www\.krex\.com\.tw|cdn-general\.cybassets\.com|img\.91app\.com|www\.maxxis\.com|dxm\.contentcenter\.michelin\.com|embed\.widencdn\.net|panaracer\.com|www\.sunrimoon\.com|juvin\.biz|www\.besv\.com\.tw|images\.bike24\.com|img\.blact\.co|jetrider\.com\.tw/cdn|www\.ax-lightness\.com/media|www\.sram\.com|dassets\.shimano\.com|www\.campagnolo\.com|www\.garmin\.com\.tw/m/tw/g)"
URL = re.compile(r"https?://" + HOSTS + r"/[^\"\s,)'<>]+")
WIDTHS = (600, 1200)
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_0) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"


def key_of(u):
    u = html.unescape(u)
    if "cdn.shopify.com" in u or "no6.racing" in u:
        u = re.sub(r"([?&])width=\d+&?", r"\1", u).rstrip("?&")
    return u


def fetch(u):
    if "cdn.shopify.com" in u or "no6.racing" in u:
        u += ("&" if "?" in u else "?") + "width=1600"
    last = None
    for _ in range(3):
        try:
            req = urllib.request.Request(u, headers={"User-Agent": UA, "Accept": "image/avif,image/webp,image/*,*/*"})
            with urllib.request.urlopen(req, timeout=40) as r:
                return r.read()
        except Exception as e:  # noqa: BLE001
            last = e
            time.sleep(2)
    raise last


def save(key, data):
    h = hashlib.sha1(key.encode()).hexdigest()[:10]
    im = Image.open(io.BytesIO(data))
    im.load()
    if im.mode in ("P", "LA", "L", "CMYK", "I;16"):
        im = im.convert("RGBA" if "A" in im.mode or im.mode == "P" else "RGB")
    if im.mode == "RGBA" and im.getchannel("A").getextrema()[0] == 255:
        im = im.convert("RGB")
    out = {}
    for w in WIDTHS:
        tw = min(w, im.width)
        th = round(im.height * tw / im.width)
        name = f"img/x-{h}-{w}.webp"
        im.resize((tw, th), Image.LANCZOS).save(os.path.join(ROOT, name), "WEBP", quality=82, method=6)
        out[w] = ("/" + name, tw, th)
    return out


def main():
    files = sorted(glob.glob("**/*.html", root_dir=ROOT, recursive=True)) + ["search.json", "data/products.json"]
    texts = {f: open(os.path.join(ROOT, f), encoding="utf-8").read() for f in files}
    keys = sorted({key_of(u) for t in texts.values() for u in URL.findall(t)})
    print(f"{len(keys)} 張外連圖片")
    local, failed = {}, []
    for i, k in enumerate(keys, 1):
        try:
            local[k] = save(k, fetch(k))
        except Exception as e:  # noqa: BLE001
            failed.append(f"{k}\t{e}")
        if i % 50 == 0:
            print(f"  {i}/{len(keys)}")

    def img_tag(m):
        tag = m.group(0)
        src = re.search(r'\ssrc="([^"]+)"', tag)
        if not src or not URL.match(html.unescape(src.group(1))):
            return tag
        k = key_of(src.group(1))
        if k not in local:
            return tag
        big, small = local[k][1200], local[k][600]
        tag = tag.replace(src.group(0), f' src="{big[0]}"')
        has_sizes = ' sizes="' in tag
        ss = f'{small[0]} {small[1]}w, {big[0]} {big[1]}w' if big[0] != small[0] and big[1] != small[1] else None
        if ' srcset="' in tag:
            tag = re.sub(r'\ssrcset="[^"]*"', f' srcset="{ss}"' if ss and has_sizes else "", tag)
        elif ss and has_sizes:
            tag = tag.replace("<img", f'<img srcset="{ss}"', 1)
        tag = re.sub(r'\sreferrerpolicy="[^"]*"', "", tag)
        tag = re.sub(r'\swidth="\d+"', "", tag)
        tag = re.sub(r'\sheight="\d+"', "", tag)
        tag = tag.replace("<img", f'<img width="{big[1]}" height="{big[2]}"', 1)
        return tag

    def leftovers(text, absolute_in_ld):
        def rep(m):
            k = key_of(m.group(0))
            if k not in local:
                return m.group(0)
            return local[k][1200][0]
        if not absolute_in_ld:
            return URL.sub(rep, text)
        out, last = [], 0
        for m in re.finditer(r'<script type="application/ld\+json">.*?</script>|<meta [^>]*>', text, re.S):
            out.append(URL.sub(rep, text[last:m.start()]))
            out.append(URL.sub(lambda x: SITE + rep(x) if key_of(x.group(0)) in local else x.group(0), m.group(0)))
            last = m.end()
        out.append(URL.sub(rep, text[last:]))
        return "".join(out)

    changed = 0
    for f, t in texts.items():
        n = t
        if f.endswith(".html"):
            n = re.sub(r"<img\b[^>]*>", img_tag, n)
            n = leftovers(n, True)
        elif f == "data/products.json":
            n = URL.sub(lambda m: SITE + local[key_of(m.group(0))][1200][0] if key_of(m.group(0)) in local else m.group(0), n)
        else:
            n = leftovers(n, False)
        if n != t:
            open(os.path.join(ROOT, f), "w", encoding="utf-8").write(n)
            changed += 1

    with open(os.path.join(ROOT, "tools/localize_report.txt"), "w", encoding="utf-8") as r:
        r.write(f"外連圖片 {len(keys)} 張；成功 {len(local)}；失敗 {len(failed)}；改寫檔案 {changed}\n")
        r.write("\n".join(failed) + ("\n" if failed else ""))
    print(f"成功 {len(local)}，失敗 {len(failed)}，改寫 {changed} 個檔案")


def groupset_parts():
    """下載整套圖用的官網單品照（tools/groupset_sources.json）到 tools/groupset_src/，已存在的略過。"""
    out = os.path.join(ROOT, "tools/groupset_src")
    os.makedirs(out, exist_ok=True)
    for k, u in json.load(open(os.path.join(ROOT, "tools/groupset_sources.json"), encoding="utf-8")).items():
        p = os.path.join(out, k + ".webp")
        if os.path.exists(p):
            continue
        try:
            im = Image.open(io.BytesIO(fetch(u))).convert("RGBA")
            im.thumbnail((1000, 1000), Image.LANCZOS)
            im.save(p, "WEBP", quality=88)
        except Exception as e:  # noqa: BLE001
            print("整套圖單品下載失敗", k, e)


if __name__ == "__main__":
    main()
    groupset_parts()
# stage cc-02 2026-12-04 BESV
# stage cc-03 2026-12-11 ACOL
# stage cc-04 2026-12-11 X-LAB
# stage 2026-12-28 SRAM
# stage 2026-12-28 SRAM 1x XPLR Apex
# stage 2026-12-28 SHIMANO Di2
# stage 2026-12-28 SHIMANO Di2 renditions
# stage 2026-12-29 Campagnolo
# stage 2026-12-29 Garmin
# stage 2026-12-31 KREX bikes
