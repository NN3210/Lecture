"""仕様（spec/slides/*.json）の題・受・渡・lead を、構成案（outline_07.md、outline_08.md）へ写す。

fix_pass7〜7d のあとに実行する。何度実行しても同じ結果になる。

    python notes/session07_08_20261203/sync_outline_pass7.py          # 書き換える
    python notes/session07_08_20261203/sync_outline_pass7.py --dry    # 違いを表示するだけ

構成案の各枚（`### 07-12 | figure | sonnet` で始まる段）のうち、次の行だけを仕様に合わせる。
    題:   <- title
    受:   <- bridge_in
    渡:   <- bridge_out
    lead: <- lead（構成案に lead の行がある枚だけ）
見出しの割付（layout）が仕様と違うときは、見出しも直す。
核・式・図・凡例・bullets の行は構成案を書いた時点のまま残す（最終の中身は仕様が正）。
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DECKS = {
    "outline_07.md": ROOT / "materials" / "slides" / "第07回_水準測量I",
    "outline_08.md": ROOT / "materials" / "slides" / "第08回_水準測量IIと間接水準測量",
}
HEAD = re.compile(r"^### (\d\d-\d\d) \| ([a-z_]+) \| (.*)$")
TAG = re.compile(r"</?[a-z]+>")
FIELDS = [("題", "title"), ("受", "bridge_in"), ("渡", "bridge_out"), ("lead", "lead")]
NOTE = ("> 題・受・渡・lead の行と割付は、仕上がった仕様（`spec/slides/*.json`）に合わせてある"
        "（`sync_outline_pass7.py`）。核・式・図の行は構成案を書いた時点のもので、最終の中身は仕様が正。")


SUB = str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")
SUP = str.maketrans("0123456789", "⁰¹²³⁴⁵⁶⁷⁸⁹")


def plain(text):
    """色や斜体のタグを外す。添え字の数字は ₁ ² の形に直し、文字の添え字は _A の形にする。"""
    text = text or ""
    text = re.sub(r"<sub>(\d+)</sub>", lambda m: m.group(1).translate(SUB), text)
    text = re.sub(r"<sup>(\d+)</sup>", lambda m: m.group(1).translate(SUP), text)
    text = re.sub(r"<sub>([^<]+)</sub>", r"_\1", text)
    return TAG.sub("", text).strip()


def sync(name, deck, dry):
    specs = {}
    for p in sorted((deck / "spec" / "slides").glob("*.json")):
        d = json.loads(p.read_text(encoding="utf-8"))
        specs[d["id"]] = d
    path = HERE / name
    lines = path.read_text(encoding="utf-8").split("\n")
    out, cur, changed = [], None, 0
    for line in lines:
        m = HEAD.match(line)
        if m:
            cur = specs.get(m.group(1))
            if cur and cur["layout"] != m.group(2):
                new = f"### {m.group(1)} | {cur['layout']} | {m.group(3)}"
                if dry:
                    print(f"{name} {m.group(1)} 割付: {m.group(2)} -> {cur['layout']}")
                line, changed = new, changed + 1
        elif line.startswith("## "):
            cur = None
        elif cur:
            for label, key in FIELDS:
                if line.startswith(label + ": "):
                    want = plain(cur.get(key))
                    if want and line != f"{label}: {want}":
                        if dry:
                            print(f"{name} {cur['id']} {label}: {line[len(label) + 2:]}\n"
                                  f"{' ' * (len(name) + 7)}-> {want}")
                        line, changed = f"{label}: {want}", changed + 1
                    break
        out.append(line)
    if NOTE not in out:
        # 1 行目の見出しのすぐ下に、同期済みの注記を入れる
        out[1:1] = ["", NOTE]
        changed += 1
    if not dry:
        path.write_text("\n".join(out), encoding="utf-8", newline="\n")
    print(f"{name}: {changed} 行{'（表示だけ）' if dry else 'を直した'}")


def main():
    dry = "--dry" in sys.argv
    for name, deck in DECKS.items():
        sync(name, deck, dry)


if __name__ == "__main__":
    main()
