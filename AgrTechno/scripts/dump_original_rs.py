"""原本 pptm の指定スライドについて、本文・図中の文字・発表者ノート・画像を取り出す（照合用）。

python scripts/dump_original_rs.py 6 11 16 17 18 19 20 21 22 28

出力は materials/slides/2026_電磁波/build/原本/（.gitignore 済み。原本の画像は commit しない）。
"""
from __future__ import annotations

import sys
from pathlib import Path

from pptx import Presentation
from pptx.util import Emu

BASE = Path(__file__).resolve().parents[1]
SRC = BASE / "261022_農業とテクノロジ_RS.pptm"
OUT = BASE / "materials/slides/2026_電磁波/build/原本"


def walk(shapes, depth=0):
    for sh in shapes:
        yield sh, depth
        if sh.shape_type == 6:  # group
            yield from walk(sh.shapes, depth + 1)


def main():
    wanted = [int(a) for a in sys.argv[1:]] or [6, 11, 16, 17, 18, 19, 20, 21, 22, 28]
    OUT.mkdir(parents=True, exist_ok=True)
    prs = Presentation(str(SRC))
    lines = []
    for n, slide in enumerate(prs.slides, 1):
        if n not in wanted:
            continue
        lines.append(f"\n===== 原本 {n} 枚目 =====")
        k = 0
        for sh, depth in walk(slide.shapes):
            pos = f"x={Emu(sh.left or 0).inches:.1f} y={Emu(sh.top or 0).inches:.1f} w={Emu(sh.width or 0).inches:.1f} h={Emu(sh.height or 0).inches:.1f}"
            kind = str(sh.shape_type)
            text = ""
            if sh.has_text_frame:
                text = "\n".join("".join(r.text for r in p.runs) for p in sh.text_frame.paragraphs).strip()
            if getattr(sh, "has_table", False) and sh.has_table:
                text = "\n".join(" | ".join(c.text for c in r.cells) for r in sh.table.rows)
            extra = ""
            if sh.shape_type == 13:
                k += 1
                img = sh.image
                name = OUT / f"s{n:02}_img{k}.{img.ext}"
                name.write_bytes(img.blob)
                extra = f" -> {name.name} ({img.size[0]}x{img.size[1]})"
            try:
                link = sh.click_action.hyperlink.address
            except Exception:
                link = None
            lines.append(f"{'  '*depth}[{kind}] {sh.name} {pos}{extra}{' link=' + link if link else ''}")
            if text:
                for t in text.splitlines():
                    lines.append(f"{'  '*depth}    | {t}")
                for p in sh.text_frame.paragraphs if sh.has_text_frame else []:
                    for r in p.runs:
                        if r.hyperlink is not None and r.hyperlink.address:
                            lines.append(f"{'  '*depth}    link: {r.hyperlink.address}")
                        if r.font.name and "ymbol" in r.font.name:
                            lines.append(f"{'  '*depth}    (Symbol font run: {r.text!r})")
        if slide.has_notes_slide:
            lines.append("  --- ノート ---")
            for t in slide.notes_slide.notes_text_frame.text.splitlines():
                lines.append("    " + t)
    (OUT / "原本抽出.txt").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
