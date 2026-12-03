"""fix_pass6.py の直しを構成案（outline_07.md、outline_08.md）へ写す。

    python notes/session07_08_20261203/sync_outline_pass6.py
"""
from pathlib import Path

HERE = Path(__file__).resolve().parent

OLD_0717 = """### 07-17 | compare | sonnet
題: 視線を水平にする方法で 3 種類に分かれる
受: 視線を水平にする仕組みは、どの器械も同じか
核: 3 列の並置。
- ティルティングレベル（g）: 気泡管を見て人が合わせる／読むたびに合わせ直す
- 自動レベル（g）: 振り子（コンペンセータ）が保つ／円形気泡管を合わせれば使える
- 電子レベル（g）: 水平は自動レベルと同じ／バーコード標尺を機械が読む
"""

NEW_0717 = """### 07-17 | table | 統括が直した（fix_pass6）
題: 水平と読みを誰がするかで、レベルは 3 種類
受: 視線を水平にする仕組みは、どの器械も同じか
核: 3 行の表。列は「レベル」「視線を水平にする」「目盛を読む」。器械に任せた欄（振り子、機械）に色を付ける。
- ティルティングレベル: 人が気泡管で合わせる／人が目で読む
- 自動レベル: 振り子が自動で保つ／人が目で読む
- 電子レベル: 振り子が自動で保つ／機械が読む
"""

# (ファイル, 古い文, 新しい文, 置き換える回数)
REPL = [
    ("outline_07.md", "渡: 最初の問い。高さ 0 m はどこにあるか", "渡: 高さ 0 m はどこにあるか", 1),
    ("outline_07.md", "受: 最初の問い。高さ 0 m はどこにあるか", "受: 高さ 0 m はどこにあるか", 1),
    ("outline_07.md", OLD_0717, NEW_0717, 1),
    ("outline_08.md", "渡: 最初の問い。前回残した「往復の差 4 mm」は合格か", "渡: 前回残した「往復の差 4 mm」は合格か", 1),
    ("outline_08.md", "受: 前回残した問い。片道 1.0 km、往 +2.531 m、復 −2.527 m", "受: 前回残した「往復の差 4 mm」は合格か", 1),
    ("outline_08.md", "渡: 例題で、実際に配ってみる", "渡: 実際の路線で配ると、どうなるか", 1),
    ("outline_08.md", "受: 例題で、実際に配ってみる", "受: 実際の路線で配ると、どうなるか", 1),
    ("outline_08.md", "渡: 数値を入れて計算してみる", "渡: 実際の数値では、いくらになるか", 1),
    ("outline_08.md", "受: 数値を入れて計算してみる", "受: 実際の数値では、いくらになるか", 1),
]


def main():
    texts = {}
    for name, old, new, n in REPL:
        text = texts.setdefault(name, (HERE / name).read_text(encoding="utf-8"))
        if text.count(old) < n:
            raise SystemExit(f"{name}: 見つからない: {old[:40]}")
        texts[name] = text.replace(old, new, n)
    for name, text in texts.items():
        (HERE / name).write_text(text, encoding="utf-8", newline="\n")
        print(name, "ok")


if __name__ == "__main__":
    main()
