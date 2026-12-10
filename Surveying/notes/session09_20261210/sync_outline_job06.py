# -*- coding: utf-8 -*-
"""Codex job 06（数式の整え）で変わった TeX を、構成案 outline_09.md に写す。
仕様（spec/slides/*.json）が正で、構成案はその写し。Surveying/ で実行する。"""
import io

P = "notes/session09_20261210/outline_09.md"
PAIRS = [
    (r"\sqrt{(\kn{X_i}-\tg{x})^2+(\kn{Y_i}-\tg{y})^2+(\kn{Z_i}-\tg{z})^2}\;+\;c\,\er{\delta t}",
     r"\sqrt{(\kn{X_i} - \tg{x})^2 + (\kn{Y_i} - \tg{y})^2 + (\kn{Z_i} - \tg{z})^2} + c\,\er{\delta t}"),
    (r"`i = 1,\ 2,\ 3,\ 4`", r"`i = 1, 2, 3, 4`"),
    (r"`\er{w_E},\ \er{w_U}`", r"`\er{w_E}, \er{w_U}`"),
    (r"\lvert\er{w_N}\rvert,\ \lvert\er{w_E}\rvert", r"\lvert\er{w_N}\rvert, \lvert\er{w_E}\rvert"),
    (r"`n = 3:\quad 20\U{mm}\times\sqrt{3} = 34.6\U{mm} \qquad 30\U{mm}\times\sqrt{3} = 52.0\U{mm}`",
     r"`n = 3{:}\; 20\U{mm}\times\sqrt{3} = 34.6\U{mm} \quad 30\U{mm}\times\sqrt{3} = 52.0\U{mm}`"),
    (r"`\er{w_N},\ \er{w_E}`", r"`\er{w_N}, \er{w_E}`"),
    (r"H_C &= 39.404 - 37.098 = 2.306\U{m}", r"H_C &= 39.404 - 37.098 = \phantom{0}2.306\U{m}"),
]

t = io.open(P, encoding="utf-8").read()
for a, b in PAIRS:
    assert t.count(a) == 1, (t.count(a), a)
    t = t.replace(a, b)
io.open(P, "w", encoding="utf-8", newline="\n").write(t)
print("outline synced:", len(PAIRS))
