"""assets/formulas/ から、manifest.json に載っていない数式画像（.png / .svg）を消す。

式を書き直すと、前の式の画像が残る。render_formulas.mjs を流したあとに使う。

    python scripts/deck_v2/prune_formulas.py --deck "<回のフォルダ>"           # 消す対象を数えるだけ
    python scripts/deck_v2/prune_formulas.py --deck "<回のフォルダ>" --apply   # 実際に消す
"""
import argparse
import json
from pathlib import Path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--deck", required=True)
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()

    d = Path(a.deck) / "assets" / "formulas"
    manifest = json.loads((d / "manifest.json").read_text(encoding="utf-8"))
    keep = {Path(v["file"]).stem for v in manifest.values()}
    missing = sorted(s for s in keep if not (d / f"{s}.png").exists())
    if missing:
        raise SystemExit(f"manifest にあるのに画像が無い: {missing}")

    orphans = sorted(p for p in d.iterdir()
                     if p.suffix in (".png", ".svg") and p.stem not in keep)
    for p in orphans:
        if a.apply:
            p.unlink()
    verb = "消した" if a.apply else "消す対象"
    print(f"{d.parent.parent.name}: 使用中 {len(keep)} 式、{verb} {len(orphans)} ファイル")


if __name__ == "__main__":
    main()
