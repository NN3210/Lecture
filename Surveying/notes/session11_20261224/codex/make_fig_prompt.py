#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Codex への図の依頼文の「描くもの」の節を、仕様 JSON から作る。

使い方（Surveying/ で）:
  python notes/session11_20261224/codex/make_fig_prompt.py diagram            # 線画をすべて
  python notes/session11_20261224/codex/make_fig_prompt.py illustration       # 絵をすべて
  python notes/session11_20261224/codex/make_fig_prompt.py 11-08-fig 11-15-fig  # 図 ID を指定
"""
import json
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
DECK = Path("materials/slides/第11回_写真測量・UAV・点群")
BOX = {"wide": "12.1×4.9", "side": "7.4×4.9", "half": "5.6×4.9", "col2": "5.7×2.8",
       "col3": "3.7×2.4", "cover": "6.4×7.5", "door": "5.0×5.0"}


def cell(c):
    if isinstance(c, dict):
        return c.get("text") or ("`" + c.get("tex", "") + "`")
    return str(c)


def beside(spec):
    out = []
    if spec.get("lead"):
        out.append("lead: " + spec["lead"])
    for f in spec.get("formulas", []):
        out.append("式: `" + f["tex"] + "`")
    for g in spec.get("legend", []):
        out.append("凡例: `" + g["tex"] + "` … " + g["text"])
    if spec.get("big"):
        b = spec["big"]
        out.append("大きな数字: %s %s（%s）" % (b.get("value", ""), b.get("unit", ""), b.get("caption", "")))
    for b in spec.get("bullets", []):
        out.append("箇条: " + b)
    for c in spec.get("compare", []):
        out.append("列「%s」: %s" % (c.get("head", ""), "／".join(c.get("items", []))))
    for s in spec.get("steps", []):
        out.append("手順「%s」: %s" % (s.get("head", ""), s.get("body", "")))
    return out


def main(args):
    order = json.loads((DECK / "spec/deck.json").read_text(encoding="utf-8"))["order"]
    figs = []
    for sid in order:
        spec = json.loads((DECK / "spec/slides" / (sid + ".json")).read_text(encoding="utf-8-sig"))
        cand = ([spec["figure"]] if spec.get("figure") else []) + list(spec.get("figures", []))
        for f in cand:
            if not f.get("reuse"):
                figs.append((f, spec))
    want_kind = [a for a in args if a in ("diagram", "illustration")]
    want_ids = [a for a in args if a.endswith("-fig")]
    n = 0
    for f, spec in figs:
        if want_ids and f["id"] not in want_ids:
            continue
        if want_kind and not want_ids and f.get("kind") not in want_kind:
            continue
        n += 1
        print("### `%s` — 枠 %s（%s インチ）" % (f["id"], f["box"], BOX[f["box"]]))
        print("- スライド `%s`（%s）「%s」" % (spec["id"], spec["layout"], spec["title"]))
        print("- 描く内容: " + f["brief"])
        if f.get("labels"):
            print("- 図に入れる文字（labels）: " + " ／ ".join(f["labels"]))
        elif f.get("kind") == "illustration":
            print("- 図に入れる文字: なし")
        b = beside(spec)
        if b and f.get("kind") != "illustration":
            print("- この枚で図のとなりに書かれること（図には入れない。記号と数値を合わせるための参考）:")
            for x in b:
                print("  - " + x)
        print()
    print("<!-- %d 図 -->" % n)


if __name__ == "__main__":
    main(sys.argv[1:])
