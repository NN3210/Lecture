# -*- coding: utf-8 -*-
"""
印刷用のカンペ（A4 縦、1 枚 1 ページ。上にスライドの画像、下にカンペ）を PDF にする。

使い方:
  python scripts/deck_v2/kanpe_pdf.py --deck "<回のフォルダ>" [--out <pdf>] [--font-pt 16] [--min-font-pt 13] [--allow-missing]

- 画像は <回のフォルダ>/preview/slide_NNN.png（deck.json の order の順）、
  カンペは spec/slides/<id>.json の notes（文字列の配列）。出力の既定は <回のフォルダ>/カンペ.pdf。
- 収まらないページだけ字を 0.5 pt ずつ小さくする。下限でも収まらないページと、字形の無い文字は報告する。
- 画像が足りない・カンペが配列でないときは、PDF を作らずに終了コード 1。下限でも収まらないページがあれば、
  PDF は作ったうえで終了コード 1。
- PowerPoint は使わない（PyMuPDF だけ）。
"""
import argparse
import json
import os
import re
import sys
from pathlib import Path

import fitz

FONT_DIR = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts"
FONT_CACHE = Path(__file__).resolve().parent / "_fontcache"

PW, PH = 7560000 / 12700, 10692000 / 12700      # A4 縦（pt）。build_deck.py のノートのページと同じ
MX, MY, GAP = 0.45 * 72, 0.40 * 72, 0.15 * 72
BODY_W = PW - 2 * MX
IMG = fitz.Rect(MX, MY, PW - MX, MY + BODY_W * 9 / 16)
BODY_Y0, BODY_Y1 = IMG.y1 + GAP, PH - MY
LEADING = 1.45
LABEL_RATE = 13 / 16                            # 【】の行の字の大きさ（読む文に対する比）
FOOT_PT = 8


def rgb(h):
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


INK, MUTED, RULE = rgb("1F2933"), rgb("6B7280"), rgb("D0D5DB")


def load_font(weight):
    """BIZ-UDGothic{R,B}.ttc から BIZ UDPGothic を取り出して使う（figlib.py と同じ置き場。git には入れない）。"""
    out = FONT_CACHE / f"BIZ-UDPGothic{weight}.ttf"
    if not out.exists():
        from fontTools.ttLib import TTCollection
        FONT_CACHE.mkdir(exist_ok=True)
        for face in TTCollection(FONT_DIR / f"BIZ-UDGothic{weight}.ttc").fonts:
            if face["name"].getDebugName(1) == "BIZ UDPGothic":
                tmp = out.with_suffix(f".{os.getpid()}.tmp")
                face.save(tmp)
                os.replace(tmp, out)
                break
        else:
            raise RuntimeError(f"BIZ-UDGothic{weight}.ttc に BIZ UDPGothic がありません")
    return fitz.Font(fontfile=str(out))


def runs(line):
    """[(文字列, 太字か)]"""
    bold, out = line.startswith("▶"), []
    inner = bold
    for part in re.split(r"(</?b>)", line.strip()):
        if part in ("<b>", "</b>"):
            inner = bold or part == "<b>"
        elif part:
            out.append((part, inner))
    return out


def layout(lines, pt, fonts):
    """(行のリスト, 収まるか)。行は (ベースラインの y, 字の大きさ, 色, [(文字列, 太字か)])。"""
    y, rows, ok = BODY_Y0, [], True
    for line in lines:
        if not line.strip():
            y += pt * LEADING / 2
            continue
        label = line.startswith("【")
        size = pt * LABEL_RATE if label else pt
        h = size * LEADING
        rs = runs(line)
        ok = ok and sum(fonts[b].text_length(t, size) for t, b in rs) <= BODY_W
        # 字の枠（上 0.88・下 0.12）を行の高さの中央に置く
        rows.append((y + (h - size) / 2 + size * 0.88, size, MUTED if label else INK, rs))
        y += h
    return rows, ok and y <= BODY_Y1 + 0.01


def draw_rows(page, rows, fonts):
    for color in (INK, MUTED):
        tw = fitz.TextWriter(page.rect)
        for y, size, col, rs in rows:
            if col != color:
                continue
            x = MX
            for text, bold in rs:
                tw.append((x, y), text, font=fonts[bold], fontsize=size)
                x += fonts[bold].text_length(text, size)
        if tw.text_rect.is_valid and not tw.text_rect.is_empty:
            tw.write_text(page, color=color)


def main():
    ap = argparse.ArgumentParser(description="スライドの画像とカンペを 1 ページに並べた印刷用 PDF を作る")
    ap.add_argument("--deck", required=True, help="回のフォルダ（spec/deck.json がある所）")
    ap.add_argument("--out", help="出力 pdf（既定: <deck>/カンペ.pdf）")
    ap.add_argument("--font-pt", type=float, default=16)
    ap.add_argument("--min-font-pt", type=float, default=13)
    ap.add_argument("--allow-missing", action="store_true", help="画像の無い枚を灰色の枠にして続ける")
    a = ap.parse_args()
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    root = Path(a.deck)
    out = Path(a.out) if a.out else root / "カンペ.pdf"
    deck = json.loads((root / "spec" / "deck.json").read_text(encoding="utf-8-sig"))
    order = deck.get("order", [])

    pages, missing, bad = [], [], []
    for i, sid in enumerate(order, start=1):
        notes = json.loads((root / "spec" / "slides" / f"{sid}.json").read_text(encoding="utf-8-sig")).get("notes")
        if not isinstance(notes, list) or not all(isinstance(x, str) for x in notes):
            bad.append(sid)
        img = root / "preview" / f"slide_{i:03d}.png"
        if not img.exists():
            missing.append(f"{sid}（{img.name}）")
        pages.append((sid, notes, img))
    if bad:
        print(f"ERROR notes が文字列の配列ではない枚: {', '.join(bad)}")
    if missing:
        print(f"{'WARN ' if a.allow_missing else 'ERROR'} 画像が無い枚: {', '.join(missing)}")
    if not order:
        print("ERROR deck.json の order が空")
    if bad or not order or (missing and not a.allow_missing):
        return 1

    fonts = {False: load_font("R"), True: load_font("B")}
    footer = deck.get("footer") or deck.get("title", "")
    doc = fitz.open()
    over, shrunk, no_glyph = [], [], {}
    for i, (sid, notes, img) in enumerate(pages, start=1):
        page = doc.new_page(width=PW, height=PH)
        if img.exists():
            page.insert_image(IMG, filename=str(img))
            page.draw_rect(IMG, color=RULE, width=0.75)
        else:
            page.draw_rect(IMG, color=RULE, fill=rgb("F3F5F7"), width=0.75)
        pt = a.font_pt
        rows, ok = layout(notes, pt, fonts)
        while not ok and pt > a.min_font_pt:
            pt = max(a.min_font_pt, pt - 0.5)
            rows, ok = layout(notes, pt, fonts)
        if not ok:
            over.append(sid)
        elif pt < a.font_pt:
            shrunk.append(f"{sid}（{pt:g} pt）")
        lost = {c for r in rows for t, b in r[3] for c in t if not fonts[b].has_glyph(ord(c))}
        if lost:
            no_glyph[sid] = "".join(sorted(lost))
        right = f"{i} / {len(pages)}　{sid}"
        foot_y = PH - MY / 2 + FOOT_PT * 0.38
        rows.append((foot_y, FOOT_PT, MUTED, [(footer, False)]))
        draw_rows(page, rows, fonts)
        tw = fitz.TextWriter(page.rect)
        tw.append((PW - MX - fonts[False].text_length(right, FOOT_PT), foot_y), right, font=fonts[False], fontsize=FOOT_PT)
        tw.write_text(page, color=MUTED)
    doc.subset_fonts()
    doc.set_metadata({})
    doc.del_xml_metadata()
    doc.save(str(out), garbage=4, deflate=True)
    print(f"書き出し: {out}（{len(pages)} ページ、{out.stat().st_size / 1e6:.1f} MB）")
    print(f"字を小さくしたページ: {', '.join(shrunk) or 'なし'}")
    for sid, chars in no_glyph.items():
        print(f"WARN  {sid}: 書体に無い文字 {chars}")
    if over:
        print(f"ERROR {a.min_font_pt:g} pt でも収まらないページ: {', '.join(over)}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
