# -*- coding: utf-8 -*-
"""
組み立てた pptx の中で、数式の画像が「本文の何 pt 相当」で置かれているかを一覧にする（点検用）。

build_deck.py は、枠に収まらない式を縮めて置く。縮みすぎた式（後ろの席から読めない式）を
出来上がりの画像を見る前に見つけるための道具。

使い方:
  python scripts/deck_v2/formula_sizes.py --deck <デッキ> [--pptx <pptx>] [--below 22]
"""
import argparse
import hashlib
import io
import json
import os
import sys

from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE


def main():
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--deck", required=True)
    ap.add_argument("--pptx")
    ap.add_argument("--below", type=float, default=0.0, help="この pt より小さいものだけ出す")
    a = ap.parse_args()
    fdir = os.path.join(a.deck, "assets", "formulas")
    with open(os.path.join(fdir, "manifest.json"), encoding="utf-8-sig") as f:
        manifest = json.load(f)
    by_blob = {}
    for h, ent in manifest.items():
        p = os.path.join(fdir, ent.get("file") or h + ".png")
        if os.path.exists(p):
            with open(p, "rb") as g:
                by_blob[hashlib.sha1(g.read()).hexdigest()] = ent
    prs = Presentation(a.pptx or os.path.join(a.deck, "slides.pptx"))
    n = small = 0
    for i, sl in enumerate(prs.slides, 1):
        for sh in sl.shapes:
            if sh.shape_type != MSO_SHAPE_TYPE.PICTURE:
                continue
            ent = by_blob.get(hashlib.sha1(sh.image.blob).hexdigest())
            if not ent:
                continue
            pt = sh.height / 914400.0 * 72.0 / (float(ent["height_ex"]) * 0.5)
            n += 1
            if a.below and pt >= a.below:
                continue
            small += 1
            print("%3d 枚目  %5.1f pt  幅 %4.1f in  %s" % (i, pt, sh.width / 914400.0, ent["tex"][:70]))
    print("数式 %d 個、表示 %d 個" % (n, small))


if __name__ == "__main__":
    main()
