# -*- coding: utf-8 -*-
"""Codex 依頼 6 の直しの案（formula_patch.json、28 件）を、統括が仕分けたうえで make_specs.py に入れる。

採否は notes/session11_20261224/review/formula_triage.md に書いた。
ここにあるのは「採ったもの」と「形を変えて採ったもの」だけ。1 回だけ走らせる（2 回目は old が無いので止まる）。

使い方（Surveying/ で）: python notes/session11_20261224/codex/apply_formula_patch.py
"""
import io
import sys

PATH = "notes/session11_20261224/make_specs.py"

# (枚, old, new)。old は make_specs.py の中に 1 回だけ現れる形で書く。
PATCH = [
    # 11-10: 掛け算の記号は残す（数値の式「0.003 mm × 5000」と同じ形）。数値の式だけ 2 行に。
    ("11-10", r'F("M", r"G = 0.003\U{mm}\times 5000 = 15\U{mm} = 1.5\U{cm}")',
     r'F("M", r"\begin{aligned} G &= 0.003\U{mm}\times 5000 \\ &= 15\U{mm} = 1.5\U{cm} \end{aligned}")'),
    # 11-11: 求める S を橙、わかっている n と G を青（掛け算の記号は残す）。
    ("11-11", r'F("L", r"S = n\times\tg{G}")', r'F("L", r"\tg{S} = \kn{n}\times\kn{G}")'),
    ("11-11", r'L(r"S", "写る範囲の長さ"), L(r"n", "その向きの画素数")',
     r'L(r"\tg{S}", "写る範囲の長さ"), L(r"\kn{n}", "その向きの画素数")'),
    # 11-13: 求める H を橙、与える G を青（掛け算の記号は残す）。数値の式は 2 行に。
    ("11-13", r'F("L", r"\kn{H} \le \dfrac{\tg{G}}{\kn{\delta}}\times\kn{f}")',
     r'F("L", r"\tg{H} \le \dfrac{\kn{G}}{\kn{\delta}}\times\kn{f}")'),
    ("11-13", r'F("M", r"H \le \dfrac{10\U{mm}}{0.003\U{mm}}\times 12\U{mm} = 40000\U{mm} = 40\U{m}")',
     r'F("M", r"\begin{aligned} H &\le \dfrac{10\U{mm}}{0.003\U{mm}}\times 12\U{mm} \\ H &\le 40000\U{mm} = 40\U{m} \end{aligned}")'),
    # 11-14: 求める H を橙、与える H_c と z を青。
    ("11-14", r'F("M", r"\kn{H} = H_c - z")', r'F("M", r"\tg{H} = \kn{H_c} - \kn{z}")'),
    ("11-14", r'L(r"H_c", "海面からの撮影高度"), L(r"z", "地面の標高")',
     r'L(r"\kn{H_c}", "海面からの撮影高度"), L(r"\kn{z}", "地面の標高")'),
    # 11-16: この枚では h は与える値なので青。Δr は同じ枚の図で緑に描いてあるので緑のまま。
    ("11-16", r'F("L", r"\lv{\Delta r} = \lv{r}\times\dfrac{\tg{h}}{\kn{H}}")',
     r'F("L", r"\lv{\Delta r} = \lv{r}\times\dfrac{\kn{h}}{\kn{H}}")'),
    ("11-16", r'L(r"\tg{h}", "物の高さ"), L(r"\kn{H}", "根元からの対地高度")',
     r'L(r"\kn{h}", "物の高さ"), L(r"\kn{H}", "根元からの対地高度")'),
    # 11-20: 数値の式は黒。単位の書き方（12 m ÷ 1.5 cm）は変えない。
    ("11-20", r'F("M", r"\kn{b} = \dfrac{12\U{m}}{1.5\U{cm}} = 800\U{px}")',
     r'F("M", r"b = \dfrac{12\U{m}}{1.5\U{cm}} = 800\U{px}")'),
    # 11-22: 差の全体に px。h の式は 2 行に。
    ("11-22", r'F("M", r"\Delta p = 960 - 800 = 160\U{px}")',
     r'F("M", r"\Delta p = (960 - 800)\U{px} = 160\U{px}")'),
    ("11-22", r'F("M", r"h = \dfrac{60\U{m}\times 160}{800 + 160} = \dfrac{9600}{960}\U{m} = 10\U{m}")',
     r'F("M", r"\begin{aligned} h &= \dfrac{60\U{m}\times 160}{800 + 160} \\ &= \dfrac{9600}{960}\U{m} = 10\U{m} \end{aligned}")'),
    # 11-26・11-27: わかっている S と重複度を青。
    ("11-26", r'F("L", r"\tg{B} = S_1\,(1 - \mathrm{OL})")', r'F("L", r"\tg{B} = \kn{S_1}\,(1 - \kn{\mathrm{OL}})")'),
    ("11-26", r'L(r"S_1", "進む向きに写る長さ"), L(r"\mathrm{OL}", "オーバーラップ")',
     r'L(r"\kn{S_1}", "進む向きに写る長さ"), L(r"\kn{\mathrm{OL}}", "オーバーラップ")'),
    ("11-27", r'F("M", r"\tg{C} = S_2\,(1 - \mathrm{SL})")', r'F("M", r"\tg{C} = \kn{S_2}\,(1 - \kn{\mathrm{SL}})")'),
    # 11-46: 図の線の色に合わせる（橙 = DSM、青 = DTM、緑 = 差）。5 節の面の見分けの色。
    ("11-46", r'F("M", r"\tg{h} = \mathrm{DSM} - \mathrm{DTM}")',
     r'F("M", r"\lv{h} = \tg{\mathrm{DSM}} - \kn{\mathrm{DTM}}")'),
    # 11-57・11-58: 長い式を 2 行に。
    ("11-57", r'F("M", r"G = 0.003\U{mm}\times 3000 = 9\U{mm} = 0.9\U{cm}")',
     r'F("M", r"\begin{aligned} G &= 0.003\U{mm}\times 3000 \\ &= 9\U{mm} = 0.9\U{cm} \end{aligned}")'),
    ("11-57", r'F("M", r"B = 4000\times 0.9\U{cm}\times(1 - 0.80) = 7.2\U{m}")',
     r'F("M", r"\begin{aligned} S_1 &= 4000\times 0.9\U{cm} = 36\U{m} \\ B &= 36\U{m}\times(1 - 0.80) = 7.2\U{m} \end{aligned}")'),
    ("11-57", r'F("M", r"C = 5000\times 0.9\U{cm}\times(1 - 0.60) = 18\U{m}")',
     r'F("M", r"\begin{aligned} S_2 &= 5000\times 0.9\U{cm} = 45\U{m} \\ C &= 45\U{m}\times(1 - 0.60) = 18\U{m} \end{aligned}")'),
    ("11-58", r'F("M", r"H = \dfrac{100\U{mm}}{0.005\U{mm}}\times 100\U{mm} = 2000\U{m}")',
     r'F("M", r"\begin{aligned} H &= \dfrac{100\U{mm}}{0.005\U{mm}}\times 100\U{mm} \\ &= 2000000\U{mm} = 2000\U{m} \end{aligned}")'),
    ("11-58", r'F("M", r"B = 8000\times 0.10\U{m}\times(1 - 0.60) = 320\U{m}")',
     r'F("M", r"\begin{aligned} S_1 &= 8000\times 0.10\U{m} = 800\U{m} \\ B &= 800\U{m}\times(1 - 0.60) = 320\U{m} \end{aligned}")'),
    # 11-59: 差の全体に px。丸めた値の前は ≈。
    ("11-59", r'F("M", r"\Delta p = 900 - 800 = 100\U{px}")',
     r'F("M", r"\Delta p = (900 - 800)\U{px} = 100\U{px}")'),
    ("11-59", r'''F("M", r"h' = \dfrac{36\U{m}\times 101}{800 + 101} = 4.036\U{m}")''',
     r'''F("M", r"h' = \dfrac{36\U{m}\times 101}{800 + 101} \approx 4.036\U{m}")'''),
]


def main():
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
    text = open(PATH, encoding="utf-8").read()
    for slide, old, new in PATCH:
        n = text.count(old)
        if n != 1:
            print("止めた: %s の old が %d 回（1 回のはず）: %s" % (slide, n, old))
            sys.exit(1)
        text = text.replace(old, new)
    open(PATH, "w", encoding="utf-8", newline="\n").write(text)
    print("入れた直し: %d 件" % len(PATCH))


if __name__ == "__main__":
    main()
