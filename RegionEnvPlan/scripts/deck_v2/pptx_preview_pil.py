# -*- coding: utf-8 -*-
"""
build_deck.py が作った pptx を、PowerPoint を使わずに PIL で近似描画して PNG にする（点検用）。
四角・角丸・楕円・右矢印・直線・画像・テキスト（明示改行・行送り固定）だけに対応する。
文字の行が枠の幅を超えていれば赤枠で示す（PowerPoint では折り返されて下にあふれる）。

使い方:
  python scripts/deck_v2/pptx_preview_pil.py --pptx <slides.pptx> --out <PNG の出力先> [--width 1280] [--pages 1,5,9]
"""
import argparse
import io
import os
import sys

from PIL import Image, ImageDraw, ImageFont
from pptx import Presentation
from pptx.enum.dml import MSO_FILL
from pptx.enum.shapes import MSO_SHAPE, MSO_SHAPE_TYPE
from pptx.oxml.ns import qn

FONT_DIR = os.path.join(os.environ.get("WINDIR", "C:/Windows"), "Fonts")
_cache = {}


def font(kind, px):
    px = max(1.0, round(px, 2))
    key = (kind, px)
    if key not in _cache:
        name, idx = {"ud": ("BIZ-UDGothicR.ttc", 1), "udb": ("BIZ-UDGothicB.ttc", 1),
                     "it": ("cambriai.ttf", 0), "math": ("cambria.ttc", 1),
                     "mono": ("consola.ttf", 0)}[kind]
        # Pillow 10.1 以降は小数の大きさを受け付ける（整数に丸めると幅が数 % ずれる）
        _cache[key] = ImageFont.truetype(os.path.join(FONT_DIR, name), px, index=idx)
    return _cache[key]


def hex2rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def render(prs, idx, width):
    sw, sh = prs.slide_width, prs.slide_height
    k = width / sw  # px / EMU
    img = Image.new("RGB", (width, int(round(sh * k))), "white")
    dr = ImageDraw.Draw(img)
    slide = prs.slides[idx]
    for shp in slide.shapes:
        x, y = shp.left * k, shp.top * k
        w, h = shp.width * k, shp.height * k
        st = shp.shape_type
        if st == MSO_SHAPE_TYPE.PICTURE:
            im = Image.open(io.BytesIO(shp.image.blob)).convert("RGBA")
            im = im.resize((max(1, int(round(w))), max(1, int(round(h)))), Image.LANCZOS)
            img.paste(im, (int(round(x)), int(round(y))), im)
            continue
        if st == MSO_SHAPE_TYPE.LINE or shp._element.tag == qn("p:cxnSp"):
            col = hex2rgb(str(shp.line.color.rgb)) if shp.line.color and shp.line.color.type else (0, 0, 0)
            lw = max(1, int(round((shp.line.width or 12700) / 12700 / 72 * 96 * width / 1280)))
            x1, y1 = shp.begin_x * k, shp.begin_y * k
            x2, y2 = shp.end_x * k, shp.end_y * k
            dr.line([(x1, y1), (x2, y2)], fill=col, width=lw)
            continue
        if st == MSO_SHAPE_TYPE.AUTO_SHAPE:
            fill = None
            if shp.fill.type == MSO_FILL.SOLID:
                fill = hex2rgb(str(shp.fill.fore_color.rgb))
            line = None
            lw = 1
            ln = shp._element.spPr.find(qn("a:ln"))
            if ln is not None and ln.find(qn("a:noFill")) is None and ln.find(qn("a:solidFill")) is not None:
                line = hex2rgb(str(shp.line.color.rgb))
                lw = max(1, int(round((shp.line.width or 12700) / 12700 / 72 * 96 * width / 1280)))
            t = shp.auto_shape_type
            box = [x, y, x + w, y + h]
            if t == MSO_SHAPE.OVAL:
                dr.ellipse(box, fill=fill, outline=line, width=lw)
            elif t == MSO_SHAPE.ROUNDED_RECTANGLE:
                r = min(w, h) * float(shp.adjustments[0]) if len(shp.adjustments) else min(w, h) * 0.16
                dr.rounded_rectangle(box, radius=r, fill=fill, outline=line, width=lw)
            elif t == MSO_SHAPE.RIGHT_ARROW:
                pts = [(x, y + h * 0.25), (x + w * 0.5, y + h * 0.25), (x + w * 0.5, y), (x + w, y + h / 2),
                       (x + w * 0.5, y + h), (x + w * 0.5, y + h * 0.75), (x, y + h * 0.75)]
                dr.polygon(pts, fill=fill, outline=line)
            else:
                dr.rectangle(box, fill=fill, outline=line, width=lw)
        if shp.has_text_frame and shp.text_frame.text.strip():
            draw_text(img, dr, shp, x, y, w, h, k)
    return img


def draw_text(img, dr, shp, x, y, w, h, k):
    pxpt = k * 12700  # px / pt
    tf = shp.text_frame
    anchor = tf._bodyPr.get("anchor", "t")
    paras = []
    for p in tf.paragraphs:
        pPr = p._p.find(qn("a:pPr"))
        algn = pPr.get("algn", "l") if pPr is not None else "l"
        spc = None
        if pPr is not None:
            sp = pPr.find(qn("a:lnSpc"))
            if sp is not None and sp.find(qn("a:spcPts")) is not None:
                spc = int(sp.find(qn("a:spcPts")).get("val")) / 100.0
        lines = [[]]
        for el in p._p:
            if el.tag == qn("a:br"):
                lines.append([])
            elif el.tag == qn("a:r"):
                rPr = el.find(qn("a:rPr"))
                t = el.find(qn("a:t")).text or ""
                sz = int(rPr.get("sz", "1800")) / 100.0 if rPr is not None else 18.0
                b = rPr is not None and rPr.get("b") == "1"
                it = rPr is not None and rPr.get("i") == "1"
                base = int(rPr.get("baseline", "0")) if rPr is not None else 0
                col = (0, 0, 0)
                if rPr is not None:
                    c = rPr.find(qn("a:solidFill"))
                    if c is not None and c.find(qn("a:srgbClr")) is not None:
                        col = hex2rgb(c.find(qn("a:srgbClr")).get("val"))
                    lat = rPr.find(qn("a:latin"))
                    face = lat.get("typeface") if lat is not None else ""
                else:
                    face = ""
                if face == "Consolas":
                    kind = "mono"
                elif it:
                    kind = "it"
                elif face == "Cambria Math":
                    kind = "math"
                else:
                    kind = "udb" if b else "ud"
                lines[-1].append((t, sz, kind, base, col))
        paras.append((algn, spc, lines))
    # 高さ
    layout = []
    total = 0.0
    for algn, spc, lines in paras:
        for ln in lines:
            mx = max([r[1] for r in ln] + [12.0])
            lh = (spc if spc else mx * 1.2) * pxpt
            layout.append((algn, ln, lh, mx))
            total += lh
    top = y if anchor == "t" else (y + (h - total) / 2 if anchor == "ctr" else y + h - total)
    over = False
    for algn, ln, lh, mx in layout:
        segs = []
        lw = 0.0
        for t, sz, kind, base, col in ln:
            s = sz * (0.67 if base else 1.0)
            f = font(kind, s * pxpt)
            # 幅は大きな字で測って縮める（小さな字ではヒンティングで幅が 1〜2 % 増える）
            wl = font(kind, 1000).getlength(t) / 1000.0 * s * pxpt
            segs.append((t, f, base, sz, col, wl))
            lw += wl
        if lw > w + 1.5:
            over = True
        if algn == "ctr":
            cx = x + (w - lw) / 2
        elif algn == "r":
            cx = x + w - lw
        else:
            cx = x
        baseline = top + (lh - mx * pxpt) / 2 + 0.88 * mx * pxpt
        for t, f, base, sz, col, wl in segs:
            by = baseline - base / 100000.0 * sz * pxpt
            dr.text((cx, by), t, font=f, fill=col, anchor="ls")
            cx += wl
        top += lh
    if over:
        dr.rectangle([x, y, x + w, y + h], outline=(255, 0, 0), width=2)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pptx", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--width", type=int, default=1280)
    ap.add_argument("--pages", default="")
    a = ap.parse_args()
    prs = Presentation(a.pptx)
    os.makedirs(a.out, exist_ok=True)
    pages = [int(p) for p in a.pages.split(",") if p.strip()] or list(range(1, len(prs.slides) + 1))
    for p in pages:
        img = render(prs, p - 1, a.width)
        img.save(os.path.join(a.out, f"slide_{p:03d}.png"))
    print(f"{len(pages)} 枚を {a.out} に描いた", file=sys.stderr)


if __name__ == "__main__":
    main()
