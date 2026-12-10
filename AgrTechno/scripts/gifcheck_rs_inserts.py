"""動く枚の途中の状態を確かめるためのコマを書き出す（build/gifcheck/。commit しない）。

使い方: python scripts/gifcheck_rs_inserts.py
1. 各教材の GIF から、代表のコマを PNG にする（<GIF名>_fNN.png）。
2. check_rs_inserts.py --movie が作った 再生点検.mp4 から、数秒おきのコマを取り出し、
   1 枚に並べる（mp4_sheet.png）。PowerPoint の中で GIF が動いているかを見るため。
"""
import pathlib
import subprocess

from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[1] / "materials" / "slides"
GIFS = {
    "GIS洪水": {"flood_layers.gif": [1, 2, 3, 4, 5]},
    "電磁波": {"em_wave.gif": [1, 7, 13, 19]},
    "衛星観測": {"ndvi_series.gif": [1, 6, 10, 14, 18, 23, 24], "radiation_series.gif": [1, 4, 7, 10, 12]},
}
# 再生点検.mp4 から取り出す時刻（秒）。1 枚の長さは「最長の GIF の 1 周＋3 秒」
MP4_TIMES = {
    "GIS洪水": [1.5, 5, 9, 14, 25],
    "電磁波": [0.5, 1.2, 2.0, 4.0],
    "衛星観測": [1, 6, 12, 20, 27, 31, 36, 45],
}


def main():
    for deck, gifs in GIFS.items():
        out = ROOT / f"2026_{deck}" / "build" / "gifcheck"
        out.mkdir(parents=True, exist_ok=True)
        for old in out.glob("*.png"):
            old.unlink()
        for name, frames in gifs.items():
            im = Image.open(ROOT / f"2026_{deck}" / "assets" / name)
            for k in frames:
                im.seek(k - 1)
                im.convert("RGB").save(out / f"{pathlib.Path(name).stem}_f{k:02d}.png")
        mp4 = ROOT / f"2026_{deck}" / "build" / "再生点検.mp4"
        cells = []
        for t in MP4_TIMES[deck]:
            png = out / f"mp4_{t:g}.png"
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(t), "-i", str(mp4),
                            "-frames:v", "1", str(png)], check=True)
            cells.append(Image.open(png).convert("RGB").resize((800, 450), Image.LANCZOS))
        rows = (len(cells) + 1) // 2
        sheet = Image.new("RGB", (1600, 450 * rows), "white")
        for i, c in enumerate(cells):
            sheet.paste(c, ((i % 2) * 800, (i // 2) * 450))
        sheet.save(out / "mp4_sheet.png")
        print(deck, len(list(out.glob("*.png"))), "files")


if __name__ == "__main__":
    main()
