#!/usr/bin/env python3
"""變速套件整套圖：用官網單品照排成一張白底圖（1200×800、600×400），輸出 img/gs-<商品 id>-*.webp。

單品照：商品頁相簿（變把、後變速器、大盤、卡鉗、前變速器）＋ tools/groupset_src/（來源清單 tools/groupset_sources.json）。
只能放套件實際包含的零件，不改動產品外觀。執行：python3 tools/groupset_sets.py
"""
import os
import re
import sys

from PIL import Image, ImageChops

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# id: (飛輪, 鏈條, 碟盤, 前變速器, 卡鉗, 大盤)；前變速器 None＝單盤；卡鉗／大盤 None＝用商品頁相簿的照片
SETS = {
    "sram-rival-axs-e1": ("cs-1250", "cn-riv", "rt-pln", "fd-riv", None, None),
    "sram-force-axs-e1": ("cs-1270-30", "cn-frc", "rt-pln", "fd-frc", None, None),
    "sram-red-axs-e1": ("cs-1290", "cn-red", "rt-plnx", "fd-red", None, None),
    "sram-red-axs-1x": ("cs-1290", "cn-red", "rt-plnx", None, None, None),
    "sram-force-axs-1x": ("cs-1270-36", "cn-frc", "rt-pln", None, None, None),
    "sram-rival-axs-1x": ("cs-1250", "cn-riv", "rt-pln", None, None, "fc-riv-assy"),
    "sram-red-xplr-axs": ("cs-1391", "cn-red", "rt-plnx", None, None, None),
    "sram-force-xplr-axs": ("cs-1371", "cn-frc", "rt-plnx", None, None, None),
    "sram-rival-xplr-axs": ("cs-1351", "cn-riv", "rt-pln", None, None, None),
    "sram-apex-axs": ("cs-1251", "cn-apx", "rt-pln", None, None, None),
    "sram-apex-mechanical": ("cs-1251", "cn-apx", "rt-pln", None, None, None),
    "shimano-dura-ace-di2-r9200": ("cs-r9200", "cn-m9100", "rt-cl900", "前變速器", "br-r9270", None),
    "shimano-ultegra-di2-r8100": ("cs-r8101", "cn-m8100", "rt-cl800", "前變速器", "br-r8170", None),
    "shimano-105-di2-r7100": ("cs-r7101", "cn-m7100", "rt-cl700", "前變速器", "br-r7170", None),
}

# Campagnolo：(左變把, 飛輪, 前變速器, 後變速器, 大盤)；單盤款左手是純煞車把。單品照都在 tools/groupset_src/，
# 商品頁相簿的單品圖（img/cp-*-1000.webp）也由這裡輸出。
CAMPAGNOLO = {
    "campagnolo-super-record-13": ("ep-2", "cs-1", "fd-1", "rd-1", "fc2-1"),
    "campagnolo-super-record-13-all-road": ("ep-2", "cs-1", "fd-1", "rdnc-2", "fc2-1"),
    "campagnolo-super-record-1x13": ("epl-1", "cs-1", None, "rdnc-2", "fc1-1"),
    "campagnolo-super-record-x": ("epl-1", "csx-1", None, "rdx-1", "fcx-1"),
}


def cut(im):
    """去掉四周白邊，回傳白底 RGB。"""
    im = im.convert("RGBA")
    bg = Image.new("RGBA", im.size, "white")
    bg.alpha_composite(im)
    rgb = bg.convert("RGB")
    diff = ImageChops.difference(rgb, Image.new("RGB", rgb.size, "white")).convert("L")
    return rgb.crop(diff.point(lambda v: 255 if v > 10 else 0).getbbox())


def src(key):
    return Image.open(os.path.join(ROOT, "tools/groupset_src", key + ".webp"))


def gallery(pid):
    t = open(os.path.join(ROOT, "parts", pid, "index.html"), encoding="utf-8").read()
    return {c: Image.open(ROOT + s) for s, c in re.findall(r'<figure><img[^>]* src="(/img/[^"]+)"[^>]*><figcaption hidden>([^<]*)', t)}


def chain(key):
    im = src(key).convert("RGBA")
    if key.startswith("cn-m"):  # SHIMANO 鏈條照是斜的，轉平後裁掉兩端
        bg = Image.new("RGBA", im.size, "white")
        bg.alpha_composite(im)
        im = cut(bg.rotate(-ANGLE, expand=True, fillcolor="white", resample=Image.BICUBIC))
        return im.crop((round(im.width * .05), 0, round(im.width * .95), im.height))
    return cut(im)


ANGLE = 20.6


def compose(pid):
    cs, cn, rt, fd, br, fc = SETS[pid]
    g = gallery(pid)
    c = Image.new("RGB", (1200, 800), "white")

    def put(im, cx, cy, w, h):
        k = min(w / im.width, h / im.height)
        im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
        layer = Image.new("RGB", c.size, "white")
        layer.paste(im, (round(cx - im.width / 2), round(cy - im.height / 2)))
        c.paste(ImageChops.darker(c, layer))  # 白底相疊不會蓋掉隔壁零件

    put(cut(g["變把"]), 165, 205, 230, 350)
    put(cut(src(cs)), 460, 205, 290, 290)
    put(cut(src(fc) if fc else g["大盤"]), 885, 205, 530, 350)
    put(chain(cn), 600, 428, 1090, 34)
    if fd:
        put(cut(g[fd] if fd in g else src(fd)), 420, 622, 190, 270)
    put(cut(g["後變速器"]), 165 if fd else 200, 622, 260, 300)
    put(cut(src(br) if br else g["碟煞卡鉗"]), 635 if fd else 540, 640, 190, 200)
    for x in (865, 1070) if fd else (815, 1040):  # 碟盤 2 片
        put(cut(src(rt)), x, 628, 200, 200)
    return c


def put_on(c, im, cx, cy, w, h):
    k = min(w / im.width, h / im.height)
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    layer = Image.new("RGB", c.size, "white")
    layer.paste(im, (round(cx - im.width / 2), round(cy - im.height / 2)))
    c.paste(ImageChops.darker(c, layer))


def compose_campagnolo(pid):
    left, cs, fd, rd, fc = CAMPAGNOLO[pid]
    c = Image.new("RGB", (1200, 800), "white")

    def put(key, *box):
        put_on(c, cut(src("cp-" + key)), *box)

    put(left, 110, 210, 170, 340)
    put("ep-1", 270, 210, 170, 340)
    put(cs, 520, 210, 270, 270)
    put(fc, 915, 210, 500, 330)
    if fd:
        put(rd, 135, 610, 220, 300)
        put(fd, 350, 610, 170, 250)
        put("br-1", 540, 610, 160, 190)
        put("cn-2", 740, 610, 200, 200)
        rotors = (945, 1110)
    else:
        put(rd, 160, 610, 250, 300)
        put("br-1", 410, 610, 180, 200)
        put("cn-2", 645, 610, 220, 220)
        rotors = (890, 1080)
    for x in rotors:  # 碟盤 2 片
        put("rt-1", x, 610, 155 if fd else 180, 180)
    return c


def campagnolo_photos():
    """商品頁相簿單品圖；變把為左右一對。"""
    for name, left in (("ep", "ep-2"), ("ep1x", "epl-1")):
        c = Image.new("RGB", (1000, 1000), "white")
        put_on(c, cut(src("cp-" + left)), 280, 500, 420, 800)
        put_on(c, cut(src("cp-ep-1")), 720, 500, 420, 800)
        c.save(os.path.join(ROOT, f"img/cp-{name}-1000.webp"), "WEBP", quality=86, method=6)
    for key in ("rd-1", "rdnc-2", "rdx-1", "fd-1", "fc2-1", "fc1-1", "fcx-1", "br-1", "cs-1", "csx-1"):
        im = src("cp-" + key).convert("RGB")
        im.save(os.path.join(ROOT, f"img/cp-{key.split('-')[0]}-1000.webp"), "WEBP", quality=86, method=6)


def main():
    campagnolo_photos()
    for pid in [*SETS, *CAMPAGNOLO]:
        if pid in SETS and os.path.exists(os.path.join(ROOT, f"img/gs-{pid}-1200.webp")) and "--all" not in sys.argv:
            continue  # 既有整套圖不重做；要全部重做加 --all
        im = compose(pid) if pid in SETS else compose_campagnolo(pid)
        im.save(os.path.join(ROOT, f"img/gs-{pid}-1200.webp"), "WEBP", quality=86, method=6)
        im.resize((600, 400), Image.LANCZOS).save(os.path.join(ROOT, f"img/gs-{pid}-600.webp"), "WEBP", quality=84, method=6)
    print(f"整套圖 {len(SETS) + len(CAMPAGNOLO)} 款")


if __name__ == "__main__":
    main()
