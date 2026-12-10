"""投影画像（png/slide-NN.png）を 4 枚ずつ並べた確認用の画像を作る。

使い方: python scripts/montage_rs_inserts.py 電磁波 GNSS
出力: materials/slides/2026_<教材>/build/montage/<教材>_NN.png（build/ は commit しない）
全枚を 1 枚ずつ開く前に、あふれ・重なり・図の入れ違いを手早く見つけるために使う。
"""
import pathlib
import sys

from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[1] / "materials" / "slides"
W, H = 1000, 562


def main(decks):
    for deck in decks:
        src = ROOT / f"2026_{deck}" / "png"
        out = ROOT / f"2026_{deck}" / "build" / "montage"
        out.mkdir(parents=True, exist_ok=True)
        pages = sorted(src.glob("slide-*.png"))
        for k in range(0, len(pages), 4):
            sheet = Image.new("RGB", (W * 2, H * 2), "white")
            for i, page in enumerate(pages[k:k + 4]):
                im = Image.open(page).convert("RGB").resize((W, H), Image.LANCZOS)
                sheet.paste(im, ((i % 2) * W, (i // 2) * H))
            name = out / f"{deck}_{k // 4 + 1:02d}.png"
            sheet.save(name)
            print(name.relative_to(ROOT.parents[1]))


if __name__ == "__main__":
    main(sys.argv[1:] or ["GNSS", "GIS洪水", "電磁波", "衛星観測"])
