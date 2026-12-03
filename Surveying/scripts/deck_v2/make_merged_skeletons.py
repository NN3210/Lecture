#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""第7回・第8回の統合版（78-NN）で、種別 S（写す）の枚の「骨組み」の仕様 JSON を機械で作る。

読むもの:
  notes/session07_08_merged_20261203/base_map.json   枚ごとの元・種別・図・section_no
  notes/session07_08_merged_20261203/outline_78.md   各項（### 78-NN | …）の「受: 」「渡: 」の行
  元のデッキの spec/slides/<主の元>.json            （utf-8-sig で読む）

主の元を写し、次の項目だけを置き換える。ほかの項目は一字も変えず、キーの順も元のまま。
  id          → 78-NN
  session     → 78
  section_no  → 対応表の sec
  figure / figures の各要素 → {"id", "box", "reuse": true} の 3 項目だけ（kind・brief・labels を消す）
  bridge_in   → 構成案の「受: 」（無い枚は元のまま）
  bridge_out  → 構成案の「渡: 」（無い枚は止める）
面の変更・notes の直しは、ここではやらない。種別 M・N の枚は作らない。

使い方（Surveying から）:
  python scripts/deck_v2/make_merged_skeletons.py            # まだ無い枚だけ作る
  python scripts/deck_v2/make_merged_skeletons.py --force    # 既にあっても作り直す

食い違い（図の並びが対応表と違う、渡が無い など）が 1 つでもあれば、何も書かずに止まる。
"""
import argparse
import json
import re
import sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass

ROOT = Path(__file__).resolve().parents[2]  # Surveying
NOTES = ROOT / "notes" / "session07_08_merged_20261203"
BASE_MAP = NOTES / "base_map.json"
OUTLINE = NOTES / "outline_78.md"
SESSION = 78

HEAD_RE = re.compile(r"^### (78-\d{2}) \|")


def parse_outline(text):
    """outline_78.md から {78-NN: {"受": 文 or None, "渡": 文 or None}} を返す。"""
    items = {}
    cur = None
    for line in text.splitlines():
        m = HEAD_RE.match(line)
        if m:
            cur = m.group(1)
            if cur in items:
                raise SystemExit(f"構成案に同じ項が 2 つある: {cur}")
            items[cur] = {"受": None, "渡": None}
            continue
        if line.startswith("#") or line.startswith("---"):
            cur = None
            continue
        if cur is None:
            continue
        for key in ("受", "渡"):
            if line.startswith(key + ": "):
                if items[cur][key] is not None:
                    raise SystemExit(f"{cur}: 「{key}: 」の行が 2 つある")
                items[cur][key] = line[len(key) + 2:].strip()
    return items


def reuse_fig(fig):
    return {"id": fig["id"], "box": fig["box"], "reuse": True}


def build(sid, entry, bases, outline, errors):
    """1 枚分の仕様を作って返す。食い違いは errors に足して None を返す。"""
    src_id = entry["base"][0]
    src = ROOT / bases[src_id[:2]] / "spec" / "slides" / f"{src_id}.json"
    if not src.is_file():
        errors.append(f"{sid}: 主の元の仕様が無い: {src_id}")
        return None
    spec = json.loads(src.read_text(encoding="utf-8-sig"))

    item = outline.get(sid)
    if item is None:
        errors.append(f"{sid}: 構成案に「### {sid} | …」の項が無い")
        return None
    if not item["渡"]:
        errors.append(f"{sid}: 構成案の項に「渡: 」の行が無い")
        return None

    out = {}
    figs = []
    for k, v in spec.items():
        if k == "id":
            v = sid
        elif k == "session":
            v = SESSION
        elif k == "section_no":
            v = entry["sec"]
        elif k == "figure" and isinstance(v, dict):
            v = reuse_fig(v)
            figs.append([v["id"], v["box"]])
        elif k == "figures" and isinstance(v, list):
            v = [reuse_fig(f) for f in v]
            figs.extend([f["id"], f["box"]] for f in v)
        elif k == "bridge_in" and item["受"]:
            v = item["受"]
        elif k == "bridge_out":
            v = item["渡"]
        out[k] = v

    for k in ("id", "session", "section_no", "bridge_out"):
        if k not in spec:
            errors.append(f"{sid}: 主の元 {src_id} に {k} が無い")
            return None
    if item["受"] and "bridge_in" not in spec:
        errors.append(f"{sid}: 主の元 {src_id} に bridge_in が無い（受を入れる場所が決まらない）")
        return None

    want = [list(f) for f in entry["figures"]]
    if figs != want:
        errors.append(f"{sid}: 図の並びが対応表と違う: 元 {src_id} = {figs}、対応表 = {want}")
        return None
    return out


def main():
    ap = argparse.ArgumentParser(description="統合版 78-NN の種別 S の枚の骨組みを作る")
    ap.add_argument("--force", action="store_true", help="既にある枚も作り直す")
    a = ap.parse_args()

    bm = json.loads(BASE_MAP.read_text(encoding="utf-8"))
    outline = parse_outline(OUTLINE.read_text(encoding="utf-8"))
    out_dir = ROOT / bm["deck"] / "spec" / "slides"

    errors = []
    built = {}
    for sid, entry in bm["slides"].items():
        if entry["mode"] != "S":
            continue
        spec = build(sid, entry, bm["bases"], outline, errors)
        if spec is not None:
            built[sid] = spec

    if errors:
        print("止めた（何も書いていない）:", file=sys.stderr)
        for e in errors:
            print("  " + e, file=sys.stderr)
        sys.exit(1)

    out_dir.mkdir(parents=True, exist_ok=True)
    wrote, skipped = [], []
    for sid, spec in built.items():
        path = out_dir / f"{sid}.json"
        if path.exists() and not a.force:
            skipped.append(sid)
            continue
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(spec, ensure_ascii=False, indent=2) + "\n")
        wrote.append(sid)

    no_in = [sid for sid in built if not outline[sid]["受"]]
    print(f"種別 S {len(built)} 枚: 書いた {len(wrote)}、既にあるので飛ばした {len(skipped)}"
          + ("（--force で作り直す）" if skipped else ""))
    if no_in:
        print("受が構成案に無いので bridge_in を元のままにした枚: " + "、".join(no_in))


if __name__ == "__main__":
    main()
