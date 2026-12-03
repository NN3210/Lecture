#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""演習プリントとスライドの突き合わせ（統括）で決めた修正。1 回だけ実行する記録用スクリプト。

- 08-51 の問 2 (2) は「ΔH と B の標高を 0.01 m まで」だが、答えの枚 08-56 は ΔH = −39.662 m（0.001 m の桁）。
  計算例（08-38: +34.668 m）と同じく ΔH は 0.001 m の桁まで出し、0.01 m に丸めるのは B の標高だけにそろえる。
- 演習プリントの見出しの回の書き方を「第07回」「第08回」にそろえる（既存の第03回などと同じ）。

実行: python notes/session07_08_20261203/fix_pass4.py   （Surveying/ で）
"""
import sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

ROOT = Path(__file__).resolve().parents[2]
S8 = ROOT / "materials/slides/第08回_水準測量IIと間接水準測量/spec/slides"
E7 = ROOT / "materials/exercises/第07回_水準測量I"
E8 = ROOT / "materials/exercises/第08回_水準測量IIと間接水準測量"
OUT8 = ROOT / "notes/session07_08_20261203/outline_08.md"


def sub(path, pairs):
    t = path.read_text(encoding="utf-8")
    n = 0
    for old, new in pairs:
        if old in t:
            t = t.replace(old, new)
            n += 1
        elif new not in t:
            print(f"!! {path.name}: 見つからない: {old[:40]}")
    path.write_text(t, encoding="utf-8")
    print(f"ok {path.relative_to(ROOT)}: {n} 箇所")


sub(S8 / "08-51.json", [
    ("(2) 高低差 Δ<i>H</i> と B の標高を 0.01 m まで求めよ",
     "(2) 高低差 Δ<i>H</i> を計算し、B の標高を 0.01 m まで求めよ"),
])
sub(OUT8, [
    ("「(2) 高低差 ΔH と B の標高を 0.01 m まで求めよ」",
     "「(2) 高低差 ΔH を計算し、B の標高を 0.01 m まで求めよ」"),
])
sub(E8 / "exercise.md", [
    ("# 第8回 水準測量 II と間接水準測量 — 演習", "# 第08回 水準測量 II と間接水準測量 — 演習"),
    (r"$d$ は $0.001\,\mathrm{m}$、$s\sin\alpha$ と $c$ は $0.0001\,\mathrm{m}$ まで求めてから足す。",
     r"$d$ と $\Delta H$ は $0.001\,\mathrm{m}$ まで、$s\sin\alpha$ と $c$ は $0.0001\,\mathrm{m}$ まで求める。"),
    (r"(2) 高低差 $\Delta H$ と B の標高を $0.01\,\mathrm{m}$ まで求めよ。",
     r"(2) 高低差 $\Delta H$ を計算し、B の標高を $0.01\,\mathrm{m}$ まで求めよ。"),
])
sub(E8 / "exercise_answers.md", [
    ("# 第8回 水準測量 II と間接水準測量 — 演習", "# 第08回 水準測量 II と間接水準測量 — 演習"),
    (r"答：$\Delta H = -39.662\,\mathrm{m}$（$0.01\,\mathrm{m}$ まで書くと $-39.66\,\mathrm{m}$）、$H_B = 80.84\,\mathrm{m}$",
     r"答：$\Delta H = -39.662\,\mathrm{m}$、$H_B = 80.84\,\mathrm{m}$"),
    (r"$\Delta H$ は $-39.66\,\mathrm{m}$ でも可、$H_B = 80.84\,\mathrm{m}$ は共通。",
     r"$\Delta H$ を $-39.66\,\mathrm{m}$ と丸めて書いていても、$H_B$ は同じ $80.84\,\mathrm{m}$ になる。"),
])
sub(E7 / "exercise.md", [
    ("制限時間25分・2問。関数電卓使用可。", "制限時間 25 分・2 問。関数電卓使用可。"),
])
