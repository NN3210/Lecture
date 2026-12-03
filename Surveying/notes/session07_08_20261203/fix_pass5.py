"""組み立て担当の報告を受けた仕様 JSON の直し（5 回目）。

    python notes/session07_08_20261203/fix_pass5.py

- 07-17: 1 つの文が 2 つの箇条に割れていた → 箇条ごとに 1 つの事実にする。
- 07-03: 箇条が左の欄で「cm / 単位の…」と割れていた → 1 行に収まる長さにする。
- 08-56: 答えの帯と最後の式が同じ H_B を 2 度出していた → 最後の式を答えの帯に移す。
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


def main():
    p = D07 / "07-17.json"
    d = load(p)
    d["compare"][0]["items"] = ["気泡管を見て人が合わせる", "読むたびに合わせ直す"]
    d["compare"][1]["items"] = ["振り子（コンペンセータ）が保つ", "円形気泡管を合わせれば使える"]
    d["compare"][2]["items"] = ["水平は自動レベルと同じ", "バーコード標尺を機械が読む"]
    d["notes"] = (
        "前の枚で、レベルは水平な視線をつくる望遠鏡だと見ました。では、その水平はどの器械も同じ仕組みでつくっているのでしょうか。"
        "大きく 3 種類あります。ティルティングレベルは、気泡管を見ながら人が視線を合わせます。標尺を読むたびに合わせ直します。"
        "自動レベルは、内部の振り子、コンペンセータが視線を水平に保ちます。人は円形気泡管でおおよそ水平にするだけです。"
        "電子レベルは、水平の保ち方は自動レベルと同じで、さらにバーコード標尺を機械が読み取ります。"
        "では、自動レベルはどうやって自動で水平に保っているのでしょうか。"
    )
    dump(p, d)

    p = D07 / "07-03.json"
    d = load(p)
    d["bullets"] = ["水路・ほ場の設計は cm 単位", "水準測量は mm まで読む"]
    dump(p, d)

    p = D08 / "08-56.json"
    d = load(p)
    assert d["formulas"][1]["tex"].startswith("H_B = 120.50")
    d["result"] = {"tex": d["formulas"][1]["tex"]}
    d["formulas"] = d["formulas"][:1]
    dump(p, d)
    print("fix_pass5: 07-17, 07-03, 08-56")


if __name__ == "__main__":
    main()
