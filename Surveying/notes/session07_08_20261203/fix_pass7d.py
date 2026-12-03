"""fix_pass7・7b のあと --strict の組み立てで本文がはみ出した 4 枚（07-15、08-03、08-20、08-39）を詰める。

何度実行しても同じ結果になる。
使い方: python notes/session07_08_20261203/fix_pass7d.py
"""
from fix_pass7 import D07, D08, F, L, edit


def s0715(d):
    # 結論（B が高い・低い）を見出しに上げ、項目を 1 行にする
    up, down = d["compare"]
    up["head"] = "上り: B が高い"
    up["items"] = ["<k>後視</k> 1.582 m > <t>前視</t> 0.947 m"]
    down["head"] = "下り: B が低い"
    down["items"] = ["<k>後視</k> 0.854 m < <t>前視</t> 1.492 m"]


def s0803(d):
    # 補正後の高低差の足し算は答えの帯に移し、式を 3 行にする。
    # 与えられた値の表は横 1 行に組み、式の上に置く（縦 5 行だと式の横で列が狭くなり、値が折り返す）
    d["result"] = {"text": "補正後の高低差 30.0000 − 0.0004 = 29.9996 m"}
    d["table"] = {
        "columns": ["<i>C</i><sub>0</sub>", "<i>T</i>", "<i>T</i><sub>0</sub>", "<i>α</i>", "Δ<i>H</i>"],
        "align": ["c", "c", "c", "c", "c"],
        "rows": [["−5.0 μm/m", "12 ℃", "20 ℃", "1.0×10<sup>−6</sup> /℃", "+30.0000 m"]],
        "total_row": False,
    }
    d["formulas"] = [F(
        "\\begin{aligned} \\er{\\Delta C} &= \\{C_0 + (T - T_0)\\,\\alpha\\}\\,\\Delta H \\\\ "
        "&= \\{-5.0 + (12 - 20)\\times 1.0\\}\\times 10^{-6}\\times 30.0000 \\\\ "
        "&= -0.00039\\U{m} \\approx -0.0004\\U{m} \\end{aligned}", "M")]


def s0820(d):
    # 既知の標高差は 08-15 で説明済み。記号の説明を 3 行、箇条書きを 1 行にする
    d["legend"] = [L("\\er{w}", "閉合差"), L("\\sum\\Delta H", "観測高低差の合計"),
                   L("S", "路線の距離 (km)")]
    d["bullets"] = ["既知点から既知点へ: 3 級の係数は 15 mm"]


def s0839(d):
    # 記号の説明を 1 行ずつに収める（図の横の狭い列で 2 行に折れていた）
    d["legend"] = [L("\\Delta H_{AB}", "A から B を測った値"),
                   L("\\Delta H_{BA}", "B から A を測った値"),
                   L("\\er{c}", "両差")]


def main():
    edit(D07, "07-15", s0715)
    edit(D08, "08-03", s0803)
    edit(D08, "08-20", s0820)
    edit(D08, "08-39", s0839)
    print("fix_pass7d: done")


if __name__ == "__main__":
    main()
