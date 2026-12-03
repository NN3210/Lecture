"""fix_pass5.py の直しを構成案（outline_07.md、outline_08.md）へ写す。

    python notes/session07_08_20261203/sync_outline_pass5.py
"""
from pathlib import Path

HERE = Path(__file__).resolve().parent

REPL = {
    "outline_07.md": [
        ("bullets: 「水路・ほ場の設計は cm 単位の高低差で決まる」「水準測量は mm まで読む」",
         "bullets: 「水路・ほ場の設計は cm 単位」「水準測量は mm まで読む」"),
        ("- ティルティングレベル（g）: 気泡管を見ながら／人が 1 回ごとに合わせる",
         "- ティルティングレベル（g）: 気泡管を見て人が合わせる／読むたびに合わせ直す"),
        ("- 自動レベル（l）: 内部の振り子（コンペンセータ）が／自動で水平に保つ",
         "- 自動レベル（g）: 振り子（コンペンセータ）が保つ／円形気泡管を合わせれば使える"),
        ("- 電子レベル（k）: 自動で水平／バーコード標尺を機械が読む",
         "- 電子レベル（g）: 水平は自動レベルと同じ／バーコード標尺を機械が読む"),
    ],
    "outline_08.md": [
        (r"= -39.662\U{m} \end{aligned}`、`H_B = 120.50 - 39.662 = 80.84\U{m}`" + "\n" + r"result: tex `H_B = 80.84\U{m}`",
         r"= -39.662\U{m} \end{aligned}`" + "\n" + r"result: tex `H_B = 120.50 - 39.662 = 80.84\U{m}`"),
    ],
}


def main():
    for name, pairs in REPL.items():
        p = HERE / name
        text = p.read_text(encoding="utf-8")
        for old, new in pairs:
            if old not in text:
                raise SystemExit(f"{name}: 見つからない: {old[:40]}")
            text = text.replace(old, new, 1)
        p.write_text(text, encoding="utf-8", newline="\n")
        print(name, len(pairs))


if __name__ == "__main__":
    main()
