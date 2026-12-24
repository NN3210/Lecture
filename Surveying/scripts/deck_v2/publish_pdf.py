# -*- coding: utf-8 -*-
"""
PowerPoint が書き出した slides.pdf の文書情報を整え（作成者を消し、題だけにする）、
学生に配る版（最後の「演習の答え」の枚を除いた PDF）を切り出す。

使い方（Surveying/ で）:
  python scripts/deck_v2/publish_pdf.py --deck <デッキ> --title "測量学 第11回 写真測量・UAV・点群" --student-pages 56

  --student-pages N   先頭から N ページを「配布用_解答なし.pdf」にする（省くと配布用は作らない）
"""
import argparse
import io
import sys
from pathlib import Path

import fitz


def main():
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--deck", required=True)
    ap.add_argument("--title", required=True)
    ap.add_argument("--student-pages", type=int, default=0)
    a = ap.parse_args()
    root = Path(a.deck)
    source = root / "slides.pdf"
    with fitz.open(source) as doc:
        n = len(doc)
        for i, page in enumerate(doc, 1):
            if not (page.get_text().strip() or page.get_images()):
                print("注意: %d ページ目が空に見える" % i)
        doc.del_xml_metadata()
        doc.set_metadata({"title": a.title})
        full = doc.tobytes(garbage=4, deflate=True)
        if a.student_pages:
            if not 0 < a.student_pages <= n:
                raise SystemExit("--student-pages が範囲の外: %d（全 %d ページ）" % (a.student_pages, n))
            with fitz.open() as st:
                st.insert_pdf(doc, from_page=0, to_page=a.student_pages - 1, links=False, annots=False)
                st.set_metadata({"title": a.title + "（配布用）"})
                (root / "配布用_解答なし.pdf").write_bytes(st.tobytes(garbage=4, deflate=True))
    source.write_bytes(full)
    for p in sorted(root.glob("*.pdf")):
        with fitz.open(p) as doc:
            md = doc.metadata or {}
            bad = [k for k in ("author", "creator", "producer", "subject", "keywords") if md.get(k)]
            print("%s  %d ページ  %.1f MB  題「%s」%s" % (
                p.name, len(doc), p.stat().st_size / 1e6, md.get("title", ""),
                "  残っている文書情報: " + ", ".join(bad) if bad else ""))


if __name__ == "__main__":
    main()
