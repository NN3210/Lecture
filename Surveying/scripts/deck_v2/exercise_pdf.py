"""演習用 Markdown を A4 縦に組む。使用例（入力・出力は任意のパス）。
python exercise_pdf.py --md exercise.md --out print.pdf --title 演習 --pages 2 --name-field

見出しは原稿の # を優先し、--title は文書情報にも使う。____ は単独なら
自由記述、同じ行に二つなら途中式と数値。空のフェンスは作図欄。
依存: PyMuPDF、fontTools、Node.js と render_formulas.mjs と同じ mathjax-full。
"""
import argparse
from dataclasses import dataclass
from io import BytesIO
import json
import os
from pathlib import Path
import re
import subprocess
import xml.etree.ElementTree as ET

import fitz
from fontTools.ttLib import TTCollection, TTFont
from fontTools.pens.svgPathPen import SVGPathPen

MM = 72 / 25.4
W, H = 210 * MM, 297 * MM
LEFT = 16 * MM
WIDTH = W - 2 * LEFT
TOP, BOTTOM = 16 * MM, H - 24 * MM
BODY = 10.5
BLANK = re.compile(r"_{4,}")
TOKEN = re.compile(r"\$([^$]+)\$|`([^`]+)`|(_{4,})|([A-Za-z0-9]+(?:[.,][0-9]+)*(?: (?:mm|cm|m|%|画素|分))?)|(.)")


def load_font(weight):
    # kanpe_pdf.py の既存キャッシュがない場合も、ディスクには書かない。
    path = Path(__file__).parent / "_fontcache" / f"BIZ-UDPGothic{weight}.ttf"
    if path.exists():
        return path.read_bytes()
    folder = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts"
    with TTCollection(folder / f"BIZ-UDGothic{weight}.ttc") as faces:
        for face in faces.fonts:
            if face["name"].getDebugName(1) == "BIZ UDPGothic":
                buf = BytesIO()
                face.save(buf)
                return buf.getvalue()
    raise ValueError("BIZ UDPGothic が見つかりません")


# TeX 一覧を一度だけ渡す。SVG の座標は 1000 単位が 1 em、y=0 がベースライン。
NODE = r"""
const path = require('node:path');
const root = process.env.DECK_V2_NODE_MODULES_MATHJAX ||
  path.join(require('node:os').homedir(), 'AppData/Local/npm-cache/_npx/2f4ce326162343e3/node_modules');
const req = require('node:module').createRequire(path.resolve(root, '../package.json'));
const math = file => req(path.resolve(root, 'mathjax-full/js', file));
const {mathjax} = math('mathjax.js');
const {TeX} = math('input/tex.js');
const {SVG} = math('output/svg.js');
const adaptor = math('adaptors/liteAdaptor.js').liteAdaptor();
math('handlers/html.js').RegisterHTMLHandler(adaptor);
math('input/tex/ams/AmsConfiguration.js');
const doc = mathjax.document('', {
  InputJax: new TeX({packages:['base','ams']}),
  OutputJax: new SVG({fontCache:'none'})
});
for (const [tex,display] of JSON.parse(require('node:fs').readFileSync(0,'utf8'))) {
  const svg = adaptor.firstChild(doc.convert(tex,{display}));
  if (adaptor.tags(svg,'g').some(g=>adaptor.getAttribute(g,'data-mml-node')==='merror'))
    throw Error('TeX: '+tex);
  console.log(JSON.stringify(adaptor.outerHTML(svg)));
}
"""


@dataclass
class Formula:
    pdf: fitz.Document
    width: float
    up: float
    down: float

    def put(self, page, x, y, size):
        # 斜体・和文の張り出し用の余白を含む。送り幅には含めない。
        scale = size / 1000
        origin = fitz.Point(x - 300 * scale, y - (self.up + 300) * scale)
        rect = self.pdf[0].rect * fitz.Matrix(scale, scale) + (origin.x, origin.y) * 2
        page.show_pdf_page(rect, self.pdf, 0)


def vector(svg, face):
    root = ET.fromstring(svg)
    x, y, w, h = map(float, root.get("viewBox").split())
    # MathJax が字形を持たない和文の <text> を、同じ座標の輪郭に置換。
    for node in root.findall(".//{*}text"):
        glyphs = face.getGlyphSet()
        pen = SVGPathPen(glyphs)
        glyphs[face.getBestCmap()[ord(node.text)]].draw(pen)
        s = float(node.get("font-size").removesuffix("px")) / face["head"].unitsPerEm
        transform = node.get("transform", "")
        node.clear()
        node.tag = "path"
        node.set("transform", f"{transform} scale({s},{-s})")
        node.set("d", pen.getCommands())
    root.set("viewBox", f"{x-300} {y-300} {w+600} {h+600}")
    root.set("width", str(w + 600))
    root.set("height", str(h + 600))
    ET.register_namespace("", "http://www.w3.org/2000/svg")
    with fitz.open(stream=ET.tostring(root), filetype="svg") as drawing:
        pdf = fitz.open(stream=drawing.convert_to_pdf(), filetype="pdf")
    return Formula(pdf, w, -y, h + y)


def formulas(blocks, font):
    keys = {}
    for kind, line in blocks:
        if kind == "display":
            keys[line, True] = None
        else:
            for m in TOKEN.finditer(line):
                if m[1]:
                    keys[m[1], False] = None
    if not keys:
        return {}
    result = subprocess.run(["node", "-e", NODE], input=json.dumps(list(keys)),
                            capture_output=True, encoding="utf-8")
    if result.returncode:
        raise ValueError(result.stderr)
    with TTFont(BytesIO(font)) as face:
        return {key: vector(json.loads(line), face)
                for key, line in zip(keys, result.stdout.splitlines(), strict=True)}


def parse(source):
    lines = iter(source.splitlines())
    for raw in lines:
        line = raw.strip()
        if not line:
            continue
        if line.startswith(("```", "$$")):
            end = line[:3] if line.startswith("`") else "$$"
            body = line[len(end):]
            while not body.endswith(end):
                more = next(lines, None)
                if more is None:
                    raise ValueError(f"{end} が閉じていません")
                body += "\n" + more.rstrip()
            body = body[:-len(end)].strip()
            if end == "```" and body:
                raise ValueError("作図欄には空のコードブロックを使ってください")
            yield ("box" if end == "```" else "display"), body
            continue
        if line.count("$") % 2:
            raise ValueError(f"行内式が閉じていません: {line}")
        for prefix, kind in [("# ", "title"), ("## ", "section"), ("### ", "question"), ("- ", "item")]:
            if line.startswith(prefix):
                yield kind, line[len(prefix):]
                break
        else:
            if BLANK.search(line):
                kind = "field"
            elif re.match(r"^\(\d+\)", line):
                kind = "question"
            elif line.startswith("答："):
                kind = "answer"
            elif line.startswith("判定："):
                kind = "choice"
            elif line in ("記号", "図を描く欄"):
                kind = "label"
            else:
                kind = "text"
            yield kind, line


@dataclass
class Row:
    kind: str
    height: float
    draw: object


class Layout:
    def __init__(self, blocks, name_field):
        regular = load_font("R")
        self.fonts = [fitz.Font(fontbuffer=b) for b in (regular, load_font("B"))]
        self.math = formulas(blocks, regular)
        self.name_field = name_field

    def write(self, x, y, label, size=BODY, bold=False):
        font = self.fonts[bold]
        if any(not font.has_glyph(ord(c)) for c in label):
            raise ValueError(f"字体にない文字: {label}")
        self.writer.append((x, y), label, font=font, fontsize=size)

    def line(self, a, b, gray=.52, width=.55):
        self.page.draw_line(a, b, color=(gray,), width=width)

    def measure(self, line, size=BODY, bold=False):
        tokens = []
        for m in TOKEN.finditer(line):
            value = self.math[m[1], False] if m[1] else m[2] or m[0]
            width = (value.width * size * .0011 + 1 if m[1] else
                     self.fonts[bold].text_length(value, size))
            tokens.append((value, width))
        return tokens

    def wrap(self, line, size, bold, limit):
        """数値・単位、行内式を分割せず、行頭・行末の約物を避ける。"""
        tokens = self.measure(line, size, bold)
        while tokens:
            used = 0
            cut = 0
            natural = 0
            for i, (value, width) in enumerate(tokens, 1):
                used += width
                if used > limit:
                    break
                if i == len(tokens) or (str(value) not in "（「『【(" and
                        str(tokens[i][0]) not in "、。）」』】・：)%"):
                    cut = i
                    if used > limit*.5 and value in ("。", "、"):
                        natural = i
            if cut < len(tokens) and natural:
                cut = natural
            if not cut:
                raise ValueError(f"行幅を超えました: {line}")
            yield tokens[:cut]
            tokens = tokens[cut:]
            while tokens and tokens[0][0] == " ":
                tokens.pop(0)

    def field(self, line):
        parts = [self.measure(s.strip()) for s in BLANK.split(line)]
        widths = [sum(w for _, w in part) for part in parts]
        start = 12
        if len(parts) == 2:
            a, b = widths
            positions = [start, WIDTH-b]
            rules = [(start+a+3, WIDTH-b-3)]
        elif len(parts) == 3:
            a, b, c = widths
            x1 = max(start+a+6, 54)
            x4 = WIDTH - max(34, c+8)
            x3 = x4 - 36*MM
            x2 = x3 - b - 14
            positions = [x1-a-6, x2+7, x4+5]
            rules = [(x1, x2), (x3, x4)]
        else:
            raise ValueError(f"記入欄は一行に二つまでです: {line}")
        if rules[0][1] - rules[0][0] < 60*MM:
            raise ValueError(f"記入欄が狭すぎます: {line}")

        def draw(y, height):
            base = y+height-6
            for x, part in zip(positions, parts):
                self.runs(LEFT+x, base, part, BODY, False)
            for left, right in rules:
                self.line((LEFT+left,base+2), (LEFT+right,base+2))
        return Row("field", 9.2*MM, draw)

    def runs(self, x, y, tokens, size, bold):
        for value, width in tokens:
            if isinstance(value, Formula):
                value.put(self.page, x+.5, y, size*1.1)
            else:
                self.write(x, y, value, size, bold)
            x += width

    def paragraph(self, kind, line, width=WIDTH, offset=0):
        size = {"title": 16, "section": 13, "question": 11}.get(kind, BODY)
        bold = kind in ("title","section","question","label","answer")
        indent = {"item": 12, "section": 10, "answer": 9, "choice": 12}.get(kind, 0)
        names = kind == "title" and self.name_field
        limit = width-indent-(250 if names else 0)
        if names:
            size = min(size, max(13, limit*size/sum(w for _, w in self.measure(line, size, bold))-.1))
        rows = []
        h = {"title": 31, "section": 28, "question": 20,
             "answer": 23, "choice": 9.2*MM}.get(kind, 17)
        for tokens in self.wrap(line, size, bold, limit):
            math = [v for v, _ in tokens if isinstance(v, Formula)]
            up = max([.88*size] + [m.up*size*.0011 for m in math])
            down = max([.12*size] + [m.down*size*.0011 for m in math])
            advance = max(h, up+down+5)
            rows.append((tokens, (advance+up-down)/2, advance))

        def draw(y, height):
            x = LEFT+offset
            end = x+width
            if kind == "title":
                self.line((x,y+height), (end,y+height), .08, 1.2)
                if names:
                    base = y+19
                    self.write(end-243, base, "学籍番号", 9.5)
                    self.write(end-125, base, "氏名", 9.5)
                    for a,b in [(-202,-130),(-101,0)]:
                        self.line((end+a,base+3),(end+b,base+3))
            if kind == "section":
                self.line((x+2,y+6),(x+2,y+height-6),.08,3.5)
                self.line((x,y+height-1),(end,y+height-1),.55)
            if kind == "answer":
                self.page.draw_rect((x,y,end,y+height),color=None,fill=(.94,))
            if kind == "item":
                self.page.draw_circle((x+4,y+rows[0][1]-4),1.55,color=None,fill=(.18,))
            for tokens, base, advance in rows:
                self.runs(x+indent, y+base, tokens, size, bold)
                y += advance
        return Row(kind, sum(r[2] for r in rows), draw)

    def display(self, tex):
        m = self.math[tex, True]
        size = min(12.5, (WIDTH-34)*1000/m.width)
        if size < 9:
            raise ValueError(f"別行式を分割してください: {tex}")
        def draw(y, height):
            m.put(self.page, LEFT+24, y+5+m.up*size/1000, size)
        return Row("display", (m.up+m.down)*size/1000+10, draw)

    def symbols(self, items):
        # 左から右へ列単位で読む。長い説明があれば一列に戻す。
        mid = (len(items)+1)//2
        cols = [items[:mid], items[mid:]]
        widths = [max(sum(w for _,w in self.measure(s))
                      for _,s in col)+14 for col in cols]
        if sum(widths)+8 > WIDTH:
            return [self.paragraph(k,s) for k,s in items]
        right = widths[0]+(WIDTH-sum(widths))/2
        cells = [self.paragraph(k,s,widths[i],right*i)
                 for i,col in enumerate(cols) for k,s in col]
        height = max(r.height for r in cells)
        def draw(y, total):
            for i,cell in enumerate(cells):
                cell.draw(y+(i%mid)*height, height)
        return [Row("symbols", mid*height, draw)]

    def compose(self, blocks):
        rows = []
        i = 0
        while i < len(blocks):
            k,s = blocks[i]
            i += 1
            if k == "field":
                row = self.field(s)
            elif k == "display":
                row = self.display(s)
            elif k == "box":
                row = Row(k, 46*MM, lambda y,h: self.page.draw_rect(
                    (LEFT,y,LEFT+WIDTH,y+h), color=(.46,), width=.6))
            else:
                row = self.paragraph(k,s)
            rows.append(row)
            if s == "記号":
                j = i
                while i < len(blocks) and blocks[i][0] == "item":
                    i += 1
                if i-j > 1:
                    rows.extend(self.symbols(blocks[j:i]))
                else:
                    i = j
        return rows

    def save(self, pages, title, path):
        with fitz.open() as doc:
            doc.set_metadata({"title":title})
            for number, rows in enumerate(pages,1):
                self.page = doc.new_page(width=W, height=H)
                self.writer = fitz.TextWriter(self.page.rect)
                y = TOP
                space = BOTTOM-TOP-sum(row.height for row in rows)
                # 余白を段落間・手書き欄に優先配分し、短いページは上詰め。
                weights = [0 if i == 0 else {"section":2.5,"question":2,"item":.5,
                           "field":.7,"symbols":.4}.get(r.kind,1) for i,r in enumerate(rows)]
                stretch = min(11,space/max(1,sum(weights)))
                for row,weight in zip(rows, weights):
                    extra = weight*stretch
                    if row.kind in ("field","box"):
                        row.draw(y,row.height+extra)
                    else:
                        row.draw(y+extra,row.height)
                    y += row.height+extra
                foot = f"{number}  /  {len(pages)}"
                self.line((LEFT,H-20*MM),(W-LEFT,H-20*MM),.69,.45)
                self.write(W-LEFT-self.fonts[0].text_length(foot,9), H-16*MM, foot,9)
                self.writer.write_text(self.page)
            doc.subset_fonts()
            doc.save(path, garbage=4, deflate=True)


def paginate(rows, count):
    """各切れ目までの最小コストを保持し、同じ枚数なら節の境界で切る。"""
    best = [{0:(0,[])}]
    for end in range(1,len(rows)+1):
        options = {}
        best.append(options)
        if end < len(rows) and (rows[end-1].kind in ("title","section","question","label")
                                or rows[end].kind in ("answer","box")):
            continue
        remaining = BOTTOM-TOP
        for start in range(end-1,-1,-1):
            remaining -= rows[start].height
            if remaining < 0:
                break
            penalty = {"section":0,"question":3}.get(rows[start].kind,10) if start else 0
            for n,(cost,parts) in best[start].items():
                score = cost+penalty+(remaining/(BOTTOM-TOP))**2
                if n+1 not in options or score < options[n+1][0]:
                    options[n+1] = (score,parts+[rows[start:end]])
    if not best[-1] or not rows:
        raise ValueError("組めない原稿です。長い段落・式を確認してください")
    if count is None:
        count = min(best[-1])
    if count not in best[-1]:
        raise ValueError(f"{count} ページに組めません（最少 {min(best[-1])} ページ）")
    return best[-1][count][1]


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--md",type=Path,required=True)
    ap.add_argument("--out",type=Path,required=True)
    ap.add_argument("--title",required=True)
    ap.add_argument("--pages",type=int,help="指定ページ数に収まらなければ停止")
    ap.add_argument("--name-field",action="store_true",help="右上に学籍番号・氏名欄")
    args = ap.parse_args()
    blocks = list(parse(args.md.read_text(encoding="utf-8-sig")))
    if not blocks or blocks[0][0] != "title":
        blocks.insert(0,("title",args.title))
    layout = Layout(blocks, args.name_field)
    pages = paginate(layout.compose(blocks), args.pages)
    layout.save(pages, args.title, args.out)
    print(f"{args.out.name}: {len(pages)} ページ")


if __name__ == "__main__":
    main()
