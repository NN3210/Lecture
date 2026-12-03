#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""書き出した画像（スライド、ページ、図）を格子に並べた確認用の画像を作る。

出来上がりを 1 枚ずつ開く代わりに、数枚を 1 画面で見るための道具。直しの前後を左右に並べることもできる。

    python contact_sheet.py --out sheets --dir preview --glob "slide_*.png"              # 全部を 2x2 で
    python contact_sheet.py --out sheets --dir preview --glob "slide_*.png" --pick 2,8-11,14
    python contact_sheet.py --out sheets a.png b.png c.png --cols 3 --rows 1
    python contact_sheet.py --before old/fig.png --after new/fig.png --out cmp/fig.png   # 直しの前後

標準出力に「どの画像がどの位置か」を出す。縮めて見ているので、小さい字の判定は元の画像でも確かめること。
"""
import argparse
import sys
from pathlib import Path

from PIL import Image, ImageDraw

BG = (60, 60, 60)


def parse_pick(text, n):
    """'2,8-11,14' → [2, 8, 9, 10, 11, 14]（1 始まり）。範囲外は捨てる。"""
    out = []
    for part in text.split(","):
        part = part.strip()
        if not part:
            continue
        lo, _, hi = part.partition("-")
        lo, hi = int(lo), int(hi or lo)
        out += [i for i in range(lo, hi + 1) if 1 <= i <= n]
    return out


def fit(im, w, h=None):
    """縦横比を保って w（と h）に収める。拡大はしない。"""
    scale = min(w / im.width, (h / im.height) if h else 1e9, 1.0)
    if scale >= 1.0:
        return im
    return im.resize((max(1, round(im.width * scale)), max(1, round(im.height * scale))), Image.LANCZOS)


def sheets(files, out, cols, rows, cell_w, gap, prefix, number):
    out.mkdir(parents=True, exist_ok=True)
    first = Image.open(files[0])
    cell_h = round(cell_w * first.height / first.width)
    per = cols * rows
    for k in range(0, len(files), per):
        chunk = files[k:k + per]
        sheet = Image.new("RGB", (cols * cell_w + (cols - 1) * gap, rows * cell_h + (rows - 1) * gap), BG)
        draw = ImageDraw.Draw(sheet)
        for j, f in enumerate(chunk):
            im = fit(Image.open(f).convert("RGB"), cell_w, cell_h)
            x = (j % cols) * (cell_w + gap) + (cell_w - im.width) // 2
            y = (j // cols) * (cell_h + gap) + (cell_h - im.height) // 2
            sheet.paste(im, (x, y))
            if number:
                tag = str(k + j + 1)
                draw.rectangle([x, y, x + 14 + 9 * len(tag), y + 22], fill=(0, 0, 0))
                draw.text((x + 6, y + 5), tag, fill=(255, 255, 255))
        name = f"{prefix}_{k // per + 1:02d}.png"
        sheet.save(out / name)
        print(name + ": " + "  ".join(f"{k + j + 1}={f.name}" for j, f in enumerate(chunk)))


def compare(before, after, out, width):
    a, b = Image.open(before).convert("RGB"), Image.open(after).convert("RGB")
    same = a.size == b.size and a.tobytes() == b.tobytes()
    fa, fb = fit(a, width), fit(b, width)
    h = max(fa.height, fb.height)
    sheet = Image.new("RGB", (fa.width + fb.width + 30, h + 10), (200, 60, 60))
    sheet.paste(fa, (5, 5))
    sheet.paste(fb, (fa.width + 25, 5))
    ImageDraw.Draw(sheet).line([(fa.width + 15, 0), (fa.width + 15, h + 10)], fill=(0, 0, 0), width=4)
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out)
    print(f"{out.name}: 左=前 {a.size}  右=後 {b.size}  {'同じ（変わっていない）' if same else '変わった'}")


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    ap = argparse.ArgumentParser(description="画像を格子に並べた確認用の画像を作る")
    ap.add_argument("images", nargs="*")
    ap.add_argument("--out", required=True, help="格子: 出力ディレクトリ／前後比較: 出力ファイル")
    ap.add_argument("--dir")
    ap.add_argument("--glob", default="*.png")
    ap.add_argument("--pick", help="--dir の並びから取り出す番号（1 始まり）。例 2,8-11,14")
    ap.add_argument("--cols", type=int, default=2)
    ap.add_argument("--rows", type=int, default=2)
    ap.add_argument("--cell-width", type=int, default=1000)
    ap.add_argument("--gap", type=int, default=10)
    ap.add_argument("--prefix", default="sheet")
    ap.add_argument("--number", action="store_true", help="左上に通し番号を入れる")
    ap.add_argument("--before")
    ap.add_argument("--after")
    a = ap.parse_args()
    if a.before or a.after:
        if not (a.before and a.after):
            ap.error("--before と --after は両方要る")
        compare(Path(a.before), Path(a.after), Path(a.out), a.cell_width)
        return 0
    files = [Path(p) for p in a.images]
    if a.dir:
        found = sorted(Path(a.dir).glob(a.glob))
        files += [found[i - 1] for i in parse_pick(a.pick, len(found))] if a.pick else found
    if not files:
        ap.error("画像が 1 枚も指定されていない")
    sheets(files, Path(a.out), a.cols, a.rows, a.cell_width, a.gap, a.prefix, a.number)
    return 0


if __name__ == "__main__":
    sys.exit(main())
