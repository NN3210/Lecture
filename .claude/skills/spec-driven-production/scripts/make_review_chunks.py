#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""出来上がりの点検（templates/workflow_render_review.js）に渡す「組」の一覧を JSON で作る。

    python make_review_chunks.py --order spec/deck.json --spec-dir spec/slides \
        --image "preview/slide_{n:03d}.png" --size 4 --out chunks.json

- 並び順は --order（JSON の中の --key の配列。既定 order）から取る。無ければ --spec-dir のファイル名の順。
- --image は画像の経路の型。{n} は 1 始まりの通し番号、{id} は単位の ID（例 "pages/{id}.png"）。
- 各組に、前後の単位（ID・題・仕様の経路）を付ける。題は仕様の --title-field（既定 title）から取る。
- 経路は渡したとおり（相対のまま）出す。絶対経路を渡すと利用者名が入るので、作業ディレクトリからの相対で渡す。
- 画像や仕様が無い単位は標準エラーに出し、終了コード 1。
"""
import argparse
import json
import sys
from pathlib import Path


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass
    ap = argparse.ArgumentParser(description="出来上がりの点検に渡す組の一覧を作る")
    ap.add_argument("--order", help="並び順の JSON ファイル")
    ap.add_argument("--key", default="order")
    ap.add_argument("--spec-dir", required=True)
    ap.add_argument("--spec-ext", default="json")
    ap.add_argument("--image", required=True, help='画像の経路の型。例 "preview/slide_{n:03d}.png"')
    ap.add_argument("--size", type=int, default=4, help="1 組の単位の数")
    ap.add_argument("--title-field", default="title")
    ap.add_argument("--prefix", default="", help="出力する経路の頭に付ける文字列（作業ディレクトリが別のとき）")
    ap.add_argument("--out", help="書き出す先。省くと標準出力")
    a = ap.parse_args()

    spec_dir = Path(a.spec_dir)
    if a.order:
        listed = json.loads(Path(a.order).read_text(encoding="utf-8"))[a.key]
        ids = [x if isinstance(x, str) else x["id"] for x in listed]
    else:
        ids = [f.stem for f in sorted(spec_dir.glob(f"*.{a.spec_ext}"))]
    if not ids:
        print("単位が 1 つも無い", file=sys.stderr)
        return 1

    def rel(p):
        return a.prefix + Path(p).as_posix()

    missing, units = [], []
    for n, uid in enumerate(ids, start=1):
        spec = spec_dir / f"{uid}.{a.spec_ext}"
        image = Path(a.image.format(n=n, id=uid))
        title = ""
        if spec.exists():
            if a.spec_ext == "json":
                try:
                    title = str(json.loads(spec.read_text(encoding="utf-8")).get(a.title_field, ""))
                except Exception as e:
                    missing.append(f"{uid}: 仕様を読めない（{e}）")
        else:
            missing.append(f"{uid}: 仕様が無い（{spec.as_posix()}）")
        if not image.exists():
            missing.append(f"{uid}: 画像が無い（{image.as_posix()}）")
        units.append({"id": uid, "page": n, "image": rel(image), "spec": rel(spec), "title": title})

    def side(u):
        return {"id": u["id"], "page": u["page"], "title": u["title"], "spec": u["spec"]}

    chunks = []
    for k in range(0, len(units), a.size):
        part = units[k:k + a.size]
        c = {"label": f"{part[0]['id']}〜{part[-1]['id']}",
             "units": [{x: u[x] for x in ("id", "page", "image", "spec")} for u in part]}
        if k > 0:
            c["prev"] = side(units[k - 1])
        if k + a.size < len(units):
            c["next"] = side(units[k + a.size])
        chunks.append(c)

    text = json.dumps(chunks, ensure_ascii=False, indent=1)
    if a.out:
        Path(a.out).write_text(text + "\n", encoding="utf-8")
        print(f"{a.out}: {len(chunks)} 組（{len(units)} 単位、1 組 {a.size}）")
    else:
        print(text)
    for m in missing:
        print("MISSING " + m, file=sys.stderr)
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
