"""４つの差し替え教材の Marp 原稿から PowerPoint を組み立てる。

python scripts/build_rs_inserts.py [GNSS GIS洪水 電磁波 衛星観測]
"""
from __future__ import annotations

import argparse
import re
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches

from build_ai_2026 import box, shape_text

ROOT = Path(__file__).resolve().parents[1] / "materials/slides"
NAMES = {"GNSS": "GNSSの測位方式", "GIS洪水": "GISと洪水ハザードマップ",
         "電磁波": "電磁波と放射", "衛星観測": "衛星観測と農業"}
INK, TEAL, MUTED, LINE, PALE, PAPER, WHITE = [
    RGBColor.from_string(c) for c in
    ("172E38", "11675F", "46616C", "B8CAC6", "E5EFEB", "FAF9F5", "FFFFFF")
]


def parse(path):
    source = re.sub(r"\A---\n.*?\n---\s*\n", "", path.read_text(encoding="utf-8-sig"), flags=re.S)
    for page in re.split(r"^---\s*$", source, flags=re.M):
        if not page.strip():
            continue
        comments = re.findall(r"<!--(.*?)-->", page, re.S)
        layout = next((c.split(":", 1)[1].strip() for c in comments if c.strip().startswith("_layout:")), "")
        content = re.sub(r"<!--.*?-->", "", page, flags=re.S).replace("**", "")
        lines = [line.strip() for line in content.splitlines() if line.strip()]
        def value(prefix):
            return next((s[len(prefix):].strip() for s in lines if s.startswith(prefix)), "")
        pictures = re.findall(r"!\[([^\]]*)\]\(([^)]+)\)", content)
        table = [[t.strip() for t in line.strip("|").split("|")] for line in lines
                 if line.startswith("|") and not re.fullmatch(r"[|\s:\-]+", line)]
        yield dict(title=value("# "), tag=value("## "), key=value("> "), table=table,
                   lines=[s[2:] for s in lines if s.startswith("- ")], images=pictures,
                   notes="\n\n".join(c.strip() for c in comments if not c.strip().startswith("_")),
                   layout=layout)


def label(sl, s, x, y, w, h, pt, color=INK, bold=False, center=False):
    return shape_text(sl, s, x, y, w, h, pt, color, bold, PP_ALIGN.CENTER if center else PP_ALIGN.LEFT)


def picture(sl, folder, entry, x, y, w, h):
    alt, relative = entry
    path = folder / relative
    with Image.open(path) as img:
        iw, ih = img.size
    scale = min(w / iw, h / ih)
    pw, ph = iw * scale, ih * scale
    pic = sl.shapes.add_picture(str(path), Inches(x + (w-pw)/2), Inches(y + (h-ph)/2), width=Inches(pw))
    pic._element.nvPicPr.cNvPr.set("descr", alt)


def table_view(sl, rows, extra):
    cols = len(rows[0])
    if cols == 2:
        widths = [6.2,5.75] if max(len(r[0]) for r in rows)>17 else [4.0,7.95]
    elif cols == 3 and all(len(r[-1]) < 8 for r in rows):
        widths = [6.3,2.8,2.85]
    else:
        widths = {3: [2.63, 4.21, 5.11], 4: [2.25, 2.55, 3.30, 3.85]}[cols]
    left, top = .69, 1.66
    box(sl, left, top, sum(widths), .61, TEAL)
    gap = min(1.15, (2.55 if extra else 3.8)/(len(rows)-1))
    for i, row in enumerate(rows):
        x = left
        for j, (cell, width) in enumerate(zip(row, widths)):
            y = top if i == 0 else top+.66+(i-1)*gap
            height = .61 if i == 0 else gap-.06
            label(sl, cell.replace("<br>", "\n"), x+.12, y, width-.22, height,
                  (15 if i == 0 else 20 if len(cell)<25 else 17),
                  WHITE if i == 0 else (TEAL if j == 0 else INK), i == 0 or j == 0)
            x += width
        if i:
            box(sl, left, y+height+.01, sum(widths), .013, LINE)
    for n, line in enumerate(extra):
        label(sl,line,left+.10,5.03+.55*n,11.7,.51,18)


def hierarchy(sl, rows):
    # 原稿の各列が一段の分岐。連続する同じ親は一つのラベルにまとめる。
    heads, data = rows[0], rows[1:]
    cols = len(heads)
    colw, rowh, x0, y0 = 12.0 / cols, .78, .68, 2.5
    for j, head in enumerate(heads):
        x = x0 + colw*j
        label(sl, head, x, 1.62, colw-.27, .51, 17, TEAL, True)
        box(sl, x, 2.21, colw-.35, .02, LINE)
    positions = {}
    for col in range(cols):
        start = 0
        while start < len(data):
            end = start+1
            while end < len(data) and data[end][:col+1] == data[start][:col+1]:
                end += 1
            node = data[start][col]
            if node and node != "—":
                x = x0+colw*col
                y = y0+((start+end-1)/2)*rowh
                positions[tuple(data[start][:col+1])] = (x, y)
            start = end
    for key, (x, y) in positions.items():
        if key[:-1] in positions:
            px, py = positions[key[:-1]]
            mid = x-.18
            for left, top, width, height in [(px+colw-.48,py+.28,mid-(px+colw-.48),.018),
                      (mid,min(y,py)+.28,.018,max(abs(y-py),.018)),(mid,y+.28,x-mid,.018)]:
                box(sl,left,top,width,height,LINE)
    for key, (x,y) in positions.items():
        box(sl,x,y,colw-.47,.58,PALE)
        label(sl,key[-1],x+.04,y,colw-.55,.58,19,TEAL,True,True)


def make(folder, tag):
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(13.333333), Inches(7.5)
    prs.core_properties.title = NAMES[tag]
    prs.core_properties.author = "講義教材"
    pages = list(parse(folder/"slides.md"))
    for n, p in enumerate(pages, 1):
        sl = prs.slides.add_slide(prs.slide_layouts[6])
        sl.background.fill.solid()
        sl.background.fill.fore_color.rgb = PAPER
        label(sl,p["tag"] or NAMES[tag],.65,.20,11,.32,13,TEAL,True)
        label(sl,f"{n} / {len(pages)}",11.77,.20,.87,.32,12,MUTED,False,True)
        label(sl,p["title"],.63,.62,12.1,.76,32 if len(p["title"])<27 else 28,INK,True)
        box(sl,.66,1.48,12.0,.02,LINE)
        if p["layout"] == "tree":
            hierarchy(sl,p["table"])
        elif p["table"]:
            table_view(sl,p["table"],p["lines"])
        elif p["images"]:
            wide = p["layout"] == "wide"
            if wide:
                picture(sl,folder,p["images"][0],.65,1.57,12.03,4.65)
            else:
                picture(sl,folder,p["images"][0],.65,1.77,7.15,4.34)
                lines = p["lines"]
                block = min(1.18, 4.0/max(len(lines),1))
                top = 3.88 - block*len(lines)/2
                for i,line in enumerate(lines):
                    y=top+i*block
                    box(sl,8.06,y+.17,.055,.32,TEAL)
                    label(sl,line,8.28,y,4.36,block-.07,19 if len(line)<=39 else 17)
        else:
            raise ValueError(f"図または表が必要です: {p['title']}")
        if p["key"]:
            box(sl,.66,6.41,12.0,.72,PALE)
            label(sl,p["key"],.91,6.45,11.48,.60,
                  19 if len(p["key"])<45 else 16,TEAL,True)
        sl.notes_slide.notes_text_frame.text = p["notes"]
    dest=folder/(NAMES[tag]+".pptx")
    prs.save(dest)
    print(f"{dest.name}  {len(pages)}枚")


if __name__ == "__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("sets", nargs="*", help="教材名。省略時は全４教材")
    for name in cli.parse_args().sets or NAMES:
        make(ROOT/("2026_"+name),name)
