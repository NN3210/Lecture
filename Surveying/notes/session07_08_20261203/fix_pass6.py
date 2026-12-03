"""組み立て後の見本を統括が見て決めた直し（6 回目）。

    python notes/session07_08_20261203/fix_pass6.py

1. 「次の問い」の帯は、問いの形のときだけ画面に出す（build_deck.py 側で判定）。
   それに合わせて、帯に出る文から前置きを外し、進行の合図を問いに言い直す。
   - 07-05 → 07-06、08-05 → 08-06: 「最初の問い。」の前置きを外す。
   - 08-18 → 08-19、08-36 → 08-37: 「〜してみる」を問いにする。
2. 07-17: 3 列のカードでは 1 行 8 字で折れ、1 つの文が 2 つの箇条に割れていた。
   「視線を水平にするのは誰か」「目盛を読むのは誰か」の 2 列の表にして、3 種類を並べる。
   題も、表の見出しと合うように直す（自動レベルと電子レベルは水平の保ち方が同じため）。
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
D07 = ROOT / "materials/slides/第07回_水準測量I/spec/slides"
D08 = ROOT / "materials/slides/第08回_水準測量IIと間接水準測量/spec/slides"


def load(p):
    return json.loads(p.read_text(encoding="utf-8"))


def dump(p, d):
    p.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def rebridge(folder, a, b, old, new):
    """a の bridge_out と b の bridge_in を old → new に替える。"""
    pa, pb = folder / f"{a}.json", folder / f"{b}.json"
    da, db = load(pa), load(pb)
    if da["bridge_out"] == new and db["bridge_in"] == new:
        return
    assert da["bridge_out"] == old, (a, da["bridge_out"])
    assert db["bridge_in"] == old, (b, db["bridge_in"])
    da["bridge_out"] = new
    db["bridge_in"] = new
    dump(pa, da)
    dump(pb, db)


def main():
    rebridge(D07, "07-05", "07-06", "最初の問い。高さ 0 m はどこにあるか", "高さ 0 m はどこにあるか")
    rebridge(D08, "08-05", "08-06", "最初の問い。前回残した「往復の差 4 mm」は合格か", "前回残した「往復の差 4 mm」は合格か")
    rebridge(D08, "08-18", "08-19", "例題で、実際に配ってみる", "実際の路線で配ると、どうなるか")
    rebridge(D08, "08-36", "08-37", "数値を入れて計算してみる", "実際の数値では、いくらになるか")

    p = D07 / "07-17.json"
    d = load(p)
    new = {
        "id": "07-17",
        "session": 7,
        "section_no": 2,
        "layout": "table",
        "title": "水平と読みを誰がするかで、レベルは 3 種類",
        "table": {
            "columns": ["レベル", "視線を水平にする", "目盛を読む"],
            "align": ["l", "c", "c"],
            "rows": [
                ["ティルティングレベル", "人が気泡管で合わせる", "人が目で読む"],
                ["自動レベル", "振り子が自動で保つ", "人が目で読む"],
                ["電子レベル", "振り子が自動で保つ", "機械が読む"],
            ],
            "highlight_cells": [[1, 1], [2, 1], [2, 2]],
        },
        "bridge_in": d["bridge_in"],
        "bridge_out": d["bridge_out"],
        "notes": (
            "前の枚で、レベルは水平な視線をつくる望遠鏡だと見ました。では、その水平はどの器械も同じ仕組みでつくっているのでしょうか。"
            "レベルは 3 種類あり、視線を水平にするのは誰か、目盛を読むのは誰か、の 2 つで分かれます。"
            "ティルティングレベルは、人が気泡管を見て視線を合わせ、目盛も人が読みます。"
            "自動レベルは、内部の振り子、コンペンセータが視線を水平に保ちます。人は円形気泡管でおおよそ水平にするだけで、目盛は人が読みます。"
            "電子レベルは、水平の保ち方は自動レベルと同じで、目盛もバーコード標尺を機械が読みます。色を付けた欄が、器械に任せた仕事です。"
            "では、自動レベルはどうやって自動で水平に保っているのでしょうか。"
        ),
    }
    dump(p, new)
    print("fix_pass6: bridges 4 組, 07-17 → table")


if __name__ == "__main__":
    main()
