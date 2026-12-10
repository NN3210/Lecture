"""原本 pptm の指定スライドを PNG に書き出す（照合用。出力先は .gitignore 済みの build/原本）。"""
import sys
from pathlib import Path
import win32com.client

BASE = Path(__file__).resolve().parents[1]
SRC = BASE / "261022_農業とテクノロジ_RS.pptm"
OUT = BASE / "materials/slides/2026_電磁波/build/原本"
OUT.mkdir(parents=True, exist_ok=True)
wanted = [int(a) for a in sys.argv[1:]]
app = win32com.client.Dispatch("PowerPoint.Application")
pres = app.Presentations.Open(str(SRC), True, False, False)
try:
    for n in wanted:
        pres.Slides(n).Export(str(OUT / f"orig-{n:02}.png"), "PNG", 1600, 900)
        print(n)
finally:
    pres.Saved = True
    pres.Close()
