#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""数式の幅の全体チェック（統括）で決めた修正を仕様 JSON に反映する。1 回だけ実行する記録用スクリプト。

図（half 5.6 in）と並ぶ式の欄は幅 6.1 in。L（38 pt）の 1 行の式がこれを超えると、
組み立て側で 5〜7 割に縮められて「小さい式」になる。長い式は等号の位置で 2 行に組む。

実行: python notes/session07_08_20261203/fix_pass3.py   （Surveying/ で）
"""
import json
import sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

ROOT = Path(__file__).resolve().parents[2]
D7 = ROOT / "materials/slides/第07回_水準測量I/spec/slides"
D8 = ROOT / "materials/slides/第08回_水準測量IIと間接水準測量/spec/slides"


def swap(sid, old, new):
    p = (D7 if sid.startswith("07") else D8) / f"{sid}.json"
    s = json.loads(p.read_text(encoding="utf-8"))
    hit = 0
    for f in s.get("formulas", []):
        if f["tex"] == old:
            f["tex"] = new
            hit += 1
    if hit == 1:
        p.write_text(json.dumps(s, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"ok {sid}")
    elif any(f["tex"] == new for f in s.get("formulas", [])):
        print(f"-- {sid}: 反映済み")
    else:
        print(f"!! {sid}: 元の式が見つからない")


swap("07-35",
     r"\er{d\,\varepsilon} = 50\U{m} \times \dfrac{20''}{206265''} = 4.8\U{mm}",
     r"\begin{aligned} \er{d\,\varepsilon} &= 50\U{m} \times \dfrac{20''}{206265''} \\ &= 4.8\U{mm} \end{aligned}")

swap("07-36",
     r"(\BS + \er{d_1\varepsilon}) - (\FS + \er{d_2\varepsilon}) = (\BS - \FS) + \er{(d_1 - d_2)\,\varepsilon}",
     r"\begin{aligned} &(\BS + \er{d_1\varepsilon}) - (\FS + \er{d_2\varepsilon}) \\ &\quad = (\BS - \FS) + \er{(d_1 - d_2)\,\varepsilon} \end{aligned}")

swap("07-39",
     r"a_1 - b_1 = 1.537 - 1.284 = 0.253\U{m}",
     r"\begin{aligned} a_1 - b_1 &= 1.537 - 1.284 \\ &= 0.253\U{m} \end{aligned}")

swap("07-40",
     r"a_2 - b_2 = 1.421 - 1.180 = 0.241\U{m}",
     r"\begin{aligned} a_2 - b_2 &= 1.421 - 1.180 \\ &= 0.241\U{m} \end{aligned}")

swap("07-41",
     r"\er{e} = (a_1 - b_1) - (a_2 - b_2) = 0.253 - 0.241 = 0.012\U{m}",
     r"\begin{aligned} \er{e} &= (a_1 - b_1) - (a_2 - b_2) \\ &= 0.253 - 0.241 = 0.012\U{m} \end{aligned}")

swap("07-49",
     r"2.531 - 2.527 = 0.004\U{m} = \er{4\U{mm}}",
     r"\begin{aligned} 2.531 - 2.527 &= 0.004\U{m} \\ &= \er{4\U{mm}} \end{aligned}")

swap("08-56",
     r"\begin{aligned} d &= 1500.000\times\cos 1^\circ 30' 00'' = 1499.486\U{m} \\ \er{c} &= (1 - 0.13)\times\dfrac{1499.486^2}{2\times 6\,370\,000} = +0.1535\U{m} \\ \Delta H &= 1500.000\times\sin(-1^\circ 30' 00'') + 1.45 - 2.00 + 0.1535 = -39.662\U{m} \end{aligned}",
     r"\begin{aligned} d &= 1500.000\times\cos 1^\circ 30' 00'' = 1499.486\U{m} \\ \er{c} &= (1 - 0.13)\times\dfrac{1499.486^2}{2\times 6\,370\,000} = +0.1535\U{m} \\ \Delta H &= 1500.000\times\sin(-1^\circ 30' 00'') + 1.45 - 2.00 + 0.1535 \\ &= -39.662\U{m} \end{aligned}")
