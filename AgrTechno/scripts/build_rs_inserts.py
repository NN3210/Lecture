"""４つの差し替え教材の Marp 原稿から PowerPoint を組み立てる。

python scripts/build_rs_inserts.py [GNSS GIS洪水 電磁波 衛星観測]

原稿（各フォルダの slides.md）の書き方
- `# 題`、`## 小見出し（原本番号など）`、`![代替テキスト](図のパス)`、`- 箇条書き`、`> まとめの1文`、`<!-- 発表者ノート -->`
- 箇条書き・まとめ・表のセルの中の `<br>` は改行。文節の切れ目で折るために使う。
- `<!-- _layout: wide -->`  図だけを横いっぱいに置く（GIF など）。
- `<!-- _legend: 濃い箱の意味｜薄い箱の意味｜枠だけの箱の意味 -->`  分岐図の右上に、箱の見本と説明を並べる。
- `<!-- _shade: 1-3 -->`  表の本文の 1〜3 行目に薄い色を敷く。
- `<!-- _layout: tree -->`  表を分岐図として描く。セルは「答え→用語」。用語の末尾の `*` は強調する道筋、
  `（補）` は補助の箱（元の7語に含まれない語）。同じ親が続く行は1つの箱にまとめる。
"""
from __future__ import annotations

import argparse
import re
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_AUTO_SHAPE_TYPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[1] / "materials/slides"
NAMES = {"GNSS": "GNSSの測位方式", "GIS洪水": "GISと洪水ハザードマップ",
         "電磁波": "電磁波と放射", "衛星観測": "衛星観測と農業"}
INK, TEAL, MUTED, LINE, PALE, PAPER, WHITE = [
    RGBColor.from_string(c) for c in
    ("172E38", "11675F", "46616C", "B8CAC6", "E5EFEB", "FAF9F5", "FFFFFF")
]
FONT, FONT_BOLD = "Yu Gothic Medium", "Yu Gothic"
BODY_PT, KEY_PT = 22, 22


def parse(path):
    source = re.sub(r"\A---\n.*?\n---\s*\n", "", path.read_text(encoding="utf-8-sig"), flags=re.S)
    for page in re.split(r"^---\s*$", source, flags=re.M):
        if not page.strip():
            continue
        comments = re.findall(r"<!--(.*?)-->", page, re.S)
        def option(name):
            return next((c.split(":", 1)[1].strip() for c in comments if c.strip().startswith(f"_{name}:")), "")
        layout = option("layout")
        content = re.sub(r"<!--.*?-->", "", page, flags=re.S)
        lines = [line.strip() for line in content.splitlines() if line.strip()]

        def value(prefix):
            return next((s[len(prefix):].strip() for s in lines if s.startswith(prefix)), "")
        pictures = re.findall(r"!\[([^\]]*)\]\(([^)]+)\)", content)
        table = [[t.strip() for t in line.strip("|").split("|")] for line in lines
                 if line.startswith("|") and not re.fullmatch(r"[|\s:\-]+", line)]
        yield dict(title=value("# "), tag=value("## "), key=value("> "), table=table,
                   lines=[s[2:] for s in lines if s.startswith("- ")], images=pictures,
                   notes="\n\n".join(c.strip() for c in comments if not c.strip().startswith("_")),
                   layout=layout, legend=option("legend"), shade=option("shade"))


def width_units(s):
    """全角を1として数えた文字幅。半角の英数字は Yu Gothic で約0.6、空白は約0.3。"""
    return round(sum((.3 if ch == " " else .6) if ord(ch) < 0x2000 else 1 for ch in s.replace("**", "")), 1)


def label(sl, s, x, y, w, h, pt, color=INK, bold=False, center=False, anchor=MSO_ANCHOR.MIDDLE, spacing=None):
    tb = sl.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(.02)
    tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER if center else PP_ALIGN.LEFT
    if spacing:
        p.line_spacing = spacing
    for i, part in enumerate(re.split(r"<br\s*/?>|\n", s)):
        if i:
            p.add_line_break()
        # **語** は、その語だけ太字（本文の中の覚える語に使う）
        for piece in re.split(r"(\*\*.+?\*\*)", part):
            if not piece:
                continue
            strong = piece.startswith("**") and piece.endswith("**") and len(piece) > 4
            r = p.add_run()
            r.text = piece[2:-2] if strong else piece
            r.font.size = Pt(pt)
            r.font.bold = bold or strong
            r.font.color.rgb = TEAL if strong and not bold else color
            name = FONT_BOLD if (bold or strong) else FONT
            r.font.name = name
            rpr = r._r.get_or_add_rPr()
            rpr.set("lang", "ja-JP")
            for tag in ("a:ea", "a:cs"):
                el = rpr.find(qn(tag))
                if el is None:
                    el = rpr.makeelement(qn(tag), {})
                    rpr.append(el)
                el.set("typeface", name)
    return tb


def box(sl, x, y, w, h, fill=PALE, line=None, line_pt=1.5):
    shape = sl.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    if fill is None:
        shape.fill.background()
    else:
        shape.fill.solid()
        shape.fill.fore_color.rgb = fill
    if line is None:
        shape.line.fill.background()
    else:
        shape.line.color.rgb = line
        shape.line.width = Pt(line_pt)
    shape.shadow.inherit = False
    return shape


def picture(sl, folder, entry, x, y, w, h):
    alt, relative = entry
    path = folder / relative
    with Image.open(path) as img:
        iw, ih = img.size
    scale = min(w / iw, h / ih)
    pw, ph = iw * scale, ih * scale
    pic = sl.shapes.add_picture(str(path), Inches(x + (w-pw)/2), Inches(y + (h-ph)/2), width=Inches(pw))
    pic._element.nvPicPr.cNvPr.set("descr", alt)


def table_view(sl, rows, extra, shade=""):
    # shade="1-3" のように書くと、本文のその行に薄い色を敷く（「上の3行が○○」を目で追えるようにする）
    first, _, last = shade.partition("-")
    shaded = range(int(first), int(last or first)+1) if first else ()
    cols = len(rows[0])
    total = 12.0
    # 列幅は、各列でいちばん長いセル（改行後の最長行）に比例させる。
    longest = [max(max(width_units(part) for part in re.split(r"<br\s*/?>", r[j])) for r in rows) for j in range(cols)]
    weights = [max(4.5, min(n, 20)) + 1.5 for n in longest]
    widths = [total * wgt / sum(weights) for wgt in weights]
    left, top = .66, 1.66
    head_h = .62
    box(sl, left, top, total, head_h, TEAL)
    room = (2.75 if extra else 4.05)
    gap = min(1.2, room/(len(rows)-1))
    # 本文の文字の大きさは表ごとに1つ。すべてのセルが1行に収まる最大の大きさ（22・20・18 pt）にそろえる。
    def fits(pt):
        return all(width_units(part) * pt/72 <= width-.34 and len(re.split(r"<br\s*/?>", cell)) * pt * 1.25/72 <= gap-.06
                   for row in rows[1:] for cell, width in zip(row, widths) for part in re.split(r"<br\s*/?>", cell))
    body_pt = next((pt for pt in (22, 20, 18) if fits(pt)), 18)
    for i, row in enumerate(rows):
        x = left
        if i in shaded:
            box(sl, left, top+head_h+.05+(i-1)*gap-.02, total, gap-.02, PALE)
        for j, (cell, width) in enumerate(zip(row, widths)):
            y = top if i == 0 else top+head_h+.05+(i-1)*gap
            height = head_h if i == 0 else gap-.06
            pt = 17 if i == 0 else body_pt
            label(sl, cell, x+.14, y, width-.24, height, pt,
                  WHITE if i == 0 else (TEAL if j == 0 else INK), i == 0 or j == 0)
            x += width
        if i:
            box(sl, left, y+height+.01, total, .014, LINE)
    for n, line in enumerate(extra):
        # 表の下の補足の行は、最後の行のすぐ下から並べる
        label(sl, line, left+.12, top+head_h+.05+(len(rows)-1)*gap+.12+.6*n, 11.7, .56, BODY_PT)


def hierarchy(sl, rows, legend=""):
    """分岐図。列＝問い、箱の上段＝問いへの答え、下段＝用語。
    legend は「濃い箱の意味｜薄い箱の意味｜枠だけの箱の意味」。図の右上の空いた所に、箱の見本と並べて書く。"""
    heads, data = rows[0], rows[1:]
    cols = len(heads)
    colw, rowh, boxh, x0, y0 = 12.0 / cols, .81, .75, .66, 2.30
    boxw = colw - .62

    def split(cell):
        answer, _, term = cell.partition("→")
        term = term.strip()
        strong = term.endswith("*")
        aux = term.endswith("（補）")
        return answer.strip(), term.rstrip("*").replace("（補）", ""), strong, aux

    for j, head in enumerate(heads):
        x = x0 + colw*j
        label(sl, head, x, 1.60, colw-.2, .52, 19, TEAL, True)
        box(sl, x, 2.16, boxw, .022, LINE)
    positions = {}
    for col in range(cols):
        start = 0
        while start < len(data):
            end = start+1
            while end < len(data) and data[end][:col+1] == data[start][:col+1]:
                end += 1
            node = data[start][col]
            if node and node != "—":
                positions[tuple(data[start][:col+1])] = (x0+colw*col, y0+((start+end-1)/2)*rowh)
            start = end
    for key, (x, y) in positions.items():
        if key[:-1] in positions:
            px, py = positions[key[:-1]]
            strong = split(key[-1])[2] and split(key[-2])[2]
            color, t = (TEAL, .034) if strong else (LINE, .022)
            mid = x-.31
            cy, cpy = y+boxh/2, py+boxh/2
            for left, top, width, height in [(px+boxw, cpy-t/2, mid-(px+boxw)+t, t),
                                             (mid, min(cy, cpy)-t/2, t, abs(cy-cpy)+t),
                                             (mid, cy-t/2, x-mid, t)]:
                box(sl, left, top, width, height, color)
    for key, (x, y) in positions.items():
        answer, term, strong, aux = split(key[-1])
        if aux:
            box(sl, x, y, boxw, boxh, PAPER, LINE, 1.5)
        else:
            box(sl, x, y, boxw, boxh, TEAL if strong else PALE)
        label(sl, answer, x+.05, y+.05, boxw-.1, .27, 16, WHITE if strong else INK, False, True)
        label(sl, term, x+.05, y+.32, boxw-.1, .40, 21 if width_units(term) <= 7 else 18,
              WHITE if strong else (MUTED if aux else TEAL), True, True)
    # 凡例は、最後の列のいちばん上（分岐が右下へ下がっていくので空いている所）に縦に並べる
    x, y = x0 + colw*(cols-1), y0
    for text, style in zip([t.strip() for t in legend.split("｜") if t.strip()], ("strong", "plain", "aux")):
        if style == "aux":
            box(sl, x, y+.05, .42, .24, PAPER, LINE, 1.5)
        else:
            box(sl, x, y+.05, .42, .24, TEAL if style == "strong" else PALE,
                None if style == "strong" else LINE, .75)
        label(sl, text, x+.54, y, boxw-.5, .34, 16, INK)
        y += .42


def lint(n, p):
    """投影したときに行があふれる・語の途中で折れる原稿を、組み立ての前に知らせる。"""
    def parts(s):
        return re.split(r"<br\s*/?>", s)
    notes = []
    if not p["table"] and p["layout"] != "wide":
        for line in p["lines"]:
            for part in parts(line):
                if width_units(part) > 14:
                    notes.append(f"箇条書きの1行が長い（{width_units(part)}字）: {part}")
        if len(p["lines"]) > 3:
            notes.append(f"箇条書きが {len(p['lines'])} 個（3個まで）")
        if sum(len(parts(s)) for s in p["lines"]) > 8:
            notes.append("箇条書きの行数が多い（合計8行まで）")
    if p["layout"] == "tree":
        # 分岐図の箱：上の小さい字（答え）は 1 行に収める。2 行になると箱からはみ出して切れる
        for row in p["table"][1:]:
            for cell in row:
                answer = cell.partition("→")[0].strip()
                if "→" in cell and width_units(answer) > 8:
                    notes.append(f"分岐図の答えが長い（{width_units(answer)}字、8字まで）: {answer}")
    if width_units(p["key"]) > 43:
        notes.append(f"下の帯が長い（{width_units(p['key'])}字）: {p['key']}")
    if width_units(p["title"]) > 30:
        notes.append(f"題が長い（{width_units(p['title'])}字）")
    if re.search(r"^[、。）」]", p["key"]) or any(re.match(r"[、。）」]", part) for s in p["lines"] for part in parts(s)):
        notes.append("行頭に句読点・閉じ括弧がある")
    for note in notes:
        print(f"  [注意] {n}枚目 {note}")
    return notes


def make(folder, tag):
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(13.333333), Inches(7.5)
    prs.core_properties.title = NAMES[tag]
    prs.core_properties.author = "講義教材"
    pages = list(parse(folder/"slides.md"))
    for n, p in enumerate(pages, 1):
        lint(n, p)
        sl = prs.slides.add_slide(prs.slide_layouts[6])
        sl.background.fill.solid()
        sl.background.fill.fore_color.rgb = PAPER
        head, _, origin = (p["tag"] or NAMES[tag]).rpartition("｜原本")
        if not head:
            head, origin = origin, ""
        else:
            origin = "原本" + origin
        label(sl, head, .65, .20, 7.2, .34, 14, TEAL, True)
        if origin:   # 昨年度の何枚目に当たるか。講師が照合に使う印なので、小さく薄く右に置く
            ref = label(sl, re.sub(r"^原本([\d・〜]+)", r"昨年度の \1 枚目", origin), 7.9, .20, 3.6, .34, 12, MUTED)
            ref.text_frame.paragraphs[0].alignment = PP_ALIGN.RIGHT
        label(sl, f"{n} / {len(pages)}", 11.60, .20, 1.06, .34, 13, MUTED, False, True)
        label(sl, p["title"], .63, .62, 12.1, .78, 32 if width_units(p["title"]) <= 24 else 28, INK, True)
        box(sl, .66, 1.48, 12.0, .02, LINE)
        if p["layout"] == "tree":
            hierarchy(sl, p["table"], p["legend"])
        elif p["table"]:
            table_view(sl, p["table"], p["lines"], p["shade"])
        elif p["images"]:
            if p["layout"] == "wide":
                picture(sl, folder, p["images"][0], .65, 1.58, 12.03, 4.70)
            else:
                picture(sl, folder, p["images"][0], .50, 1.62, 7.45, 4.64)
                lines = p["lines"]
                heights = [len(re.split(r"<br\s*/?>", s)) * BODY_PT * 1.22 / 72 + .30 for s in lines]
                top = 3.94 - sum(heights)/2
                for line, hgt in zip(lines, heights):
                    box(sl, 8.17, top+.10, .06, hgt-.42, TEAL)
                    label(sl, line, 8.34, top, 4.42, hgt-.22, BODY_PT, anchor=MSO_ANCHOR.TOP, spacing=1.1)
                    top += hgt
        else:
            raise ValueError(f"図または表が必要です: {p['title']}")
        if p["key"]:
            box(sl, .66, 6.41, 12.0, .74, PALE)
            label(sl, p["key"], .91, 6.45, 11.5, .64,
                  KEY_PT if width_units(p["key"]) <= 36 else 19, TEAL, True)
        sl.notes_slide.notes_text_frame.text = p["notes"]
    dest = folder/(NAMES[tag]+".pptx")
    prs.save(dest)
    print(f"{dest.name}  {len(pages)}枚")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("sets", nargs="*", help="教材名。省略時は全４教材")
    for name in cli.parse_args().sets or NAMES:
        make(ROOT/("2026_"+name), name)
