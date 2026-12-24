"""元の pptm の部品を保持し、仕様の順に講義を組み立てる。"""
from copy import deepcopy
import math
from pathlib import Path
import sys
from uuid import uuid4
from zipfile import ZipFile

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import MSO_AUTO_SIZE, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.oxml.xmlchemy import OxmlElement
from pptx.util import Cm, Pt

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.dont_write_bytecode = True
from check_specs import (ROOT, MARK, Checker, arguments, count, groups, lead_end,
                         lines, replacement_path, slot, table_size)

BLUE, PURPLE, RED, YELLOW = "339CDE", "533594", "EA5548", "FFF9A8"
BASIC, LARGE, SECTION = "1_basic", "3_basic", "セクション見出し"


def drop(el):
    el.getparent().remove(el)


def position(sh, box):
    sh.left, sh.top, sh.width, sh.height = map(Cm, box)


def clone(slide, template):
    xml = deepcopy(template)
    xml.xpath(".//p:cNvPr")[0].set("id", str(slide.shapes._next_shape_id))
    for node in xml.iter():
        if node.tag.endswith("}creationId"):
            node.set("id", "{" + str(uuid4()).upper() + "}")
    slide.shapes._spTree.insert_element_before(xml, "p:extLst")
    return slide.shapes[-1]


def run_style(run, fmt=None, pt=None, color=None, bold=None, fonts=False, underline=False):
    if fmt is not None:
        run._r.insert(0, deepcopy(fmt))
    prop = run._r.get_or_add_rPr()
    if not prop.get("lang"):
        prop.set("lang", "ja-JP")
    if pt:
        run.font.size = Pt(pt)
    if color:
        run.font.color.rgb = RGBColor.from_string(color)
    if bold is not None:
        run.font.bold = bold
    if underline:
        run.font.underline = True
    if fonts:
        run.font.name = "Segoe UI"
        ea = prop.find(qn("a:ea"))
        if ea is None:
            ea = OxmlElement("a:ea")
            prop.find(qn("a:latin")).addnext(ea)
        ea.set("typeface", "メイリオ")


def rich(p, text, accent, fmt=None, pt=None, color=None, bold=None, fonts=False):
    def emit(t, mark=None):
        if not t:
            return
        r = p.add_run()
        r.text = t
        ink = (RED if mark=="!!" else accent) if mark else color
        run_style(r, fmt, pt, ink, True if mark else bold, fonts, mark=="__")

    for i, line in enumerate(text.split("\n")):
        if i:
            p.add_line_break()
        last = 0
        for match in MARK.finditer(line):
            emit(line[last:match.start()])
            emit(match[2], match[1])
            last = match.end()
        emit(line[last:])


def paragraphs(frame, items, accent, *, inherit=False, default=None, fonts=False):
    styles = {}
    if inherit:
        for p in frame.paragraphs:
            if p.level not in styles and p.runs:
                styles[p.level] = (deepcopy(p._p.pPr), deepcopy(p.runs[0]._r.rPr))
    frame.clear()
    for i, item in enumerate(items):
        lv = item.get("lv", 0)
        p = frame.add_paragraph() if i else frame.paragraphs[0]
        # clear() が残す先頭段落の設定も、対象の段の設定で置き換える。
        for child in list(p._p):
            drop(child)
        pp, fmt = styles.get(lv, (None, None))
        if pp is not None:
            p._p.append(deepcopy(pp))
        p.level = lv
        if item.get("bullet") is False:
            pr = p._p.get_or_add_pPr()
            for child in list(pr):
                if child.tag.split("}")[-1].startswith("bu"):
                    drop(child)
            pr.insert_element_before(OxmlElement("a:buNone"), "a:tabLst", "a:defRPr", "a:extLst")
        pt = item.get("pt", default)
        if pt is None and lv == 1 and accent == BLUE and (fmt is None or not fmt.get("sz")):
            pt = 20
        rich(p, item["t"], accent, fmt, pt, "292929" if fonts else None, fonts=fonts)


def replace(sh, find, to):
    """PowerPoint が和文・欧文で区切った run をまたいでも、前後の書式を残す。"""
    changed = False
    for runs in groups(sh):
        t = "".join(r.text for r in runs)
        start = t.rfind(find)
        while start >= 0:
            end = start + len(find)
            pos = 0
            for r in runs:
                txt = r.text
                stop = pos + len(txt)
                if stop > start and pos < end:
                    r.text = (txt[:max(0,start-pos)] + (to if pos <= start < stop else "")
                              + txt[max(0,end-pos):])
                pos = stop
            changed = True
            start = t.rfind(find, 0, start)
    # 自動調整付きの単行ラベルだけは、元の左上と字の大きさを保ち右に伸ばす。
    if (changed and sh.has_text_frame and not sh.is_placeholder
            and sh.text_frame.auto_size == MSO_AUTO_SIZE.SHAPE_TO_FIT_TEXT
            and len(sh.text_frame.paragraphs)==1 and sh.height.cm < 1.5
            and sh._element.xpath("./p:nvSpPr/p:cNvSpPr[@txBox='1']")):
        runs = sh.text_frame.paragraphs[0].runs
        if all(r.font.size for r in runs):
            width = sum(count(r.text)*r.font.size.pt for r in runs)*2.54/72 + .75
            sh.width = max(sh.width, min(Cm(width), Cm(33.86)-sh.left))
    return changed


def textbox(slide, box, fill=None):
    sh = slide.shapes.add_textbox(*map(Cm, box))
    sh.text_frame.auto_size = MSO_AUTO_SIZE.NONE
    sh.text_frame.word_wrap = True
    if fill:
        sh.fill.solid()
        sh.fill.fore_color.rgb = RGBColor.from_string(fill.lstrip("#"))
    return sh


def picture(slide, file, box, strict):
    path = ROOT / file
    if path.is_file():
        with Image.open(path) as im:
            w, h = im.size
        x, y, width, height = box
        scale = min(width/w, height/h)
        pos = (x+(width-w*scale)/2, y+(height-h*scale)/2, w*scale, h*scale)
        slide.shapes.add_picture(str(path), *map(Cm, pos))
    elif strict:
        raise ValueError(f"図なし {file}")
    else:
        sh = textbox(slide, box)
        sh.line.color.rgb = RGBColor.from_string("A5A5A5")
        rich(sh.text_frame.paragraphs[0], "図："+file, BLUE, pt=20, color="777777", fonts=True)


def replace_image(sh, file, strict):
    """写真の参照だけを変更する。共有されている元画像は上書きしない。"""
    try:
        path = replacement_path(sh, file)
    except (OSError, ValueError, SyntaxError):
        if strict:
            raise
        return  # 検査時に警告した写真はそのまま残す。
    _, rid = sh.part.get_or_add_image_part(str(path))
    sh._element.xpath("./p:blipFill/a:blip")[0].set(qn("r:embed"), rid)


def source(slide, t, accent):
    try:
        sh = slide.placeholders[15]
    except KeyError:
        layout_ph = slide.slide_layout.placeholders.get(15)
        if layout_ph is not None:
            slide.shapes.clone_placeholder(layout_ph)
            sh = slide.placeholders[15]
        else:
            sh = textbox(slide, (25.41, 1.24, 8.28, 1.13))
    # 長い機関名は右端を保って左に広げる。
    width = Cm(count(t)*16*2.54/72 + .65)
    if width > sh.width:
        sh.left, sh.width = sh.left+sh.width-width, width
    paragraphs(sh.text_frame, [{"t":t, "pt":16, "bullet":False}], accent, fonts=True)
    sh.text_frame.paragraphs[0].alignment = PP_ALIGN.RIGHT


def table(slide, spec, style):
    obj = spec["table"]
    widths, heights, _ = table_size(obj)
    rows = [obj["header"], *obj["rows"]]
    shape = slide.shapes.add_table(len(rows), len(widths), Cm(1.27), Cm(lead_end(spec)),
                                   Cm(30.9), Cm(sum(heights)))
    tbl = shape.table
    # 行・列は作り直し、テーマ参照と帯の設定を手本から引き継ぐ。
    tbl._tbl.replace(tbl._tbl.tblPr, deepcopy(style))
    for j, w in enumerate(widths):
        tbl.columns[j].width = Cm(w)
    if len(rows[0]) == 1 and len(widths)>1:
        tbl.cell(0,0).merge(tbl.cell(0,len(widths)-1))
    for i, row in enumerate(rows):
        tbl.rows[i].height = Cm(heights[i])
        for j, text in enumerate(row):
            cell = tbl.cell(i,j)
            p = cell.text_frame.paragraphs[0]
            if i == 0:
                cell.fill.solid()
                cell.fill.fore_color.rgb = RGBColor.from_string("000000")
                p.alignment = PP_ALIGN.CENTER
            rich(p, text, YELLOW, pt=obj.get("pt",24), color="FFFFFF", bold=(i==0), fonts=True)


def notes(slide, s):
    replacement = s.get("notes", s.get("notes_replace"))
    extra = s.get("notes_append")
    if replacement is None and not extra:
        return
    frame = slide.notes_slide.notes_text_frame
    if replacement is not None:
        frame.text = replacement
    if extra:
        if not frame.text.strip():
            frame.text = extra
        else:
            while len(frame.paragraphs)>1 and not frame.paragraphs[-1].text.strip():
                drop(frame.paragraphs[-1]._p)
            frame.add_paragraph()
            for line in extra.strip().splitlines():
                frame.add_paragraph().text = line


def edit(slide, s, strict):
    shapes = list(slide.shapes)
    accent = BLUE if slide.slide_layout.name==BASIC else PURPLE
    if s.get("title") is not None:
        sh = slide.shapes.title
        if sh is None:
            ph = slide.slide_layout.placeholders.get(0)
            if ph is None:
                raise ValueError(f"{s['id']} title 題プレースホルダーなし")
            slide.shapes.clone_placeholder(ph)
            sh = slide.placeholders[0]
        paragraphs(sh.text_frame, [{"t":s["title"]}], accent, inherit=True)
    for i, op in enumerate(s["ops"]):
        name = op["op"]
        if "shape" in op:
            sh = shapes[op["shape"]]
        if name=="set_paragraphs":
            paragraphs(sh.text_frame, op["paragraphs"], accent, inherit=True)
        elif name=="replace_text":
            if not replace(sh, op["find"], op["to"]):
                raise ValueError(f"{s['id']} ops[{i}].find 置換対象なし {op['find']}")
        elif name=="replace_image":
            replace_image(sh, op["file"], strict)
        elif name=="set_cell":
            cell = sh.table.cell(op["row"],op["col"])
            paragraphs(cell.text_frame, op["paragraphs"], YELLOW, inherit=True)
        elif name=="delete_shape":
            drop(sh._element)
        elif name=="set_source":
            source(slide, op["text"], accent)
        elif name=="add_textbox":
            sh = textbox(slide, op["box"], op.get("fill"))
            paragraphs(sh.text_frame, op["paragraphs"], accent, default=20, fonts=True)
        elif name=="add_picture":
            picture(slide, op["file"], op["box"], strict)
    notes(slide, s)


def body(sh, box, items, accent):
    position(sh, box)
    frame = sh.text_frame
    frame.auto_size = MSO_AUTO_SIZE.NONE
    paragraphs(frame, items, accent)
    # 字数上限と字下げの組合せで数 mm 足りない行だけ字間を詰める。
    for p, item in zip(frame.paragraphs, items):
        lv = item["lv"]
        margin = ((.736425, 2.23132) if accent==BLUE else (.635, 2.00202))[lv]
        width = (box[2] - .508 - margin)*72/2.54
        pt = item["pt"]
        for_line = count(item["t"])
        if box[2]==16.6 and for_line > (19,22)[lv]:
            for_line = math.ceil(for_line/2)
        if for_line and width/for_line < pt:
            spacing = math.floor(100*(width/for_line - pt - .07))
            if spacing >= -150:
                for run in p.runs:
                    run._r.get_or_add_rPr().set("spc", str(spacing))


def new(prs, s, templates, strict):
    k = s["type"]
    layout = SECTION if k=="section" else BASIC if k.startswith("bullets") else LARGE
    slide = prs.slides.add_slide(prs.slide_layouts.get_by_name(layout))
    accent = BLUE if layout==BASIC else PURPLE
    use = {0}
    if layout==SECTION:
        use.add(1)
    elif k!="figure_full":
        use.add(13)
    if s.get("source"):
        use.add(15)
    for sh in list(slide.placeholders):
        if sh.placeholder_format.idx not in use:
            drop(sh._element)
    if layout!=BASIC:
        clone(slide, templates["section_num" if layout==SECTION else "num"])
    paragraphs(slide.placeholders[0].text_frame, [{"t":s["title"]}], accent)
    if s.get("source"):
        source(slide, s["source"], accent)
    if layout==SECTION:
        frame = slide.placeholders[1].text_frame
        rich(frame.paragraphs[0], s["subtitle"], BLUE, templates["subtitle"], pt=24)
    elif layout==BASIC:
        items = [dict(p, lv=p.get("lv",0), pt=p.get("pt",20 if p.get("lv") else 24))
                 for p in s["body"]]
        body(slide.placeholders[13], (1.35,3.4,16.6 if k=="bullets_fig" else 30.75,14.5),
             items, accent)
    elif k!="figure_full":
        lead = [dict(p, lv=0, pt=p.get("pt",32)) for p in s["lead"]]
        items = [dict(p, lv=1, pt=p.get("pt",24)) for p in s.get("body") or []]
        if k=="lead_bullets":
            body(slide.placeholders[13], (1.11,2.9,32.31,14.7), lead+items, accent)
        elif k=="formula":
            # 式を挟むため、本文を idx 13、導入文を手本22の独立した本文枠に置く。
            body(clone(slide, templates["second"]), (1.11,2.9,32.31,lead_end(s)-2.9), lead, accent)
            body(slide.placeholders[13], (1.11,9.8,32.31,7.6), items, accent)
        else:
            body(slide.placeholders[13], (1.11,2.9,32.31,lead_end(s)-2.9), lead, accent)
        if k=="table":
            table(slide, s, templates["table"])
    if k in ("bullets_fig","lead_fig","figure_full","formula"):
        picture(slide, s["formula" if k=="formula" else "figure"]["file"], slot(s), strict)
    if s.get("callout"):
        sh = clone(slide, templates["callout"])
        position(sh, s["callout"]["box"])
        paragraphs(sh.text_frame, [s["callout"]], accent, inherit=True)
    notes(slide, s)
    return slide


def assemble(prs, jobs, strict):
    originals = list(prs.slides)
    def shape(n, i):
        return deepcopy(originals[n-1].shapes[i]._element)

    templates = dict(num=shape(22,1), section_num=shape(18,2), second=shape(22,5),
                     subtitle=shape(18,1).xpath(".//a:rPr")[0], callout=shape(19,5),
                     table=shape(60,4).xpath(".//a:tblPr")[0])
    order = []
    for index, (item, s) in enumerate(jobs, 1):
        if "src" in item:
            slide = originals[item["src"]-1]
            if s:
                edit(slide, s, strict)
        else:
            slide = new(prs, s, templates, strict)
        if "hidden" in item:
            slide._element.set("show", "0" if item["hidden"] else "1")
        for el in slide._element.xpath(".//a:fld[@type='slidenum']/a:t"):
            el.text = str(index)  # フィールドの表示キャッシュのみ更新
        order.append(slide.slide_id)

    # 追加がすべて終わってから外す。途中で外すと部品名が衝突する。
    ids = prs.slides._sldIdLst
    by_id = {node.id:node for node in ids}
    for key, node in by_id.items():
        ids.remove(node)
        if key not in order:
            prs.part.drop_rel(node.rId)
    for key in order:
        ids.append(by_id[key])
    prs.part.rename_slide_parts([node.rId for node in ids])


def estimate(frame, w, h, default, indents=(0,0)):
    used = 0
    height = 0
    for p in frame.paragraphs:
        sizes = [r.font.size.pt if r.font.size else default[min(1,p.level)] for r in p.runs]
        size = max(sizes, default=default[min(1,p.level)])
        pp = p._p.pPr
        indent = indents[min(1,p.level)]
        if pp is not None:
            indent = int(pp.get("marL", round(indent*360000)))/360000
        spacing = min((int(r._r.rPr.get("spc","0"))/100 for r in p.runs if r._r.rPr is not None), default=0)
        n = lines(p.text, w-.508-indent, size+spacing)
        used += n
        height += n*size*1.2 + 6
    # 最終段落の後の空きは次の文字を押し出さない。
    available = (h-.254)*72/2.54 + 6
    capacity = max(0, math.floor(available*used/height))
    return f"{used}／{capacity}" + (" OVERFLOW?" if used>capacity else "")


def boxes(slide):
    layout = slide.slide_layout.name
    basic = layout==BASIC
    for i, sh in enumerate(slide.shapes):
        if sh.has_table:
            tbl = sh.table
            for r, row in enumerate(tbl.rows):
                for c, cell in enumerate(row.cells):
                    if not cell.is_spanned:
                        width = sum(tbl.columns[j].width.cm for j in range(c,c+cell.span_width))
                        yield f"#{i} r{r}c{c}", estimate(cell.text_frame, width, row.height.cm, (24,24))
        if not sh.has_text_frame or not sh.text.strip():
            continue
        idx = sh.placeholder_format.idx if sh.is_placeholder else None
        indent = (0,0)
        size = (24,24)
        if idx==0:
            size = (60 if layout==SECTION else 36 if basic else 42,)*2
        elif idx==13:
            size = (24,20) if basic else (32,24)
            indent = (.736425,2.23132) if basic else (.635,2.00202)
        elif idx in (12,15):
            size = (16,16)
        elif "プレースホルダー 3" in sh.name and not basic:
            indent = (.635,2.00202)
        yield f"#{i} {sh.name}", estimate(sh.text_frame, sh.width.cm, sh.height.cm, size, indent)


def report(path, jobs):
    prs = Presentation(path)
    if len(prs.slides)!=len(jobs):
        raise ValueError("出力枚数の不一致")
    table = [f"# 組み立て結果（{len(jobs)} 枚）", "",
             "| 順 | ID | レイアウト | 非表示 | 題 |", "|---:|---|---|---|---|"]
    detail = ["", "## 文字枠の見積もり", "", "| ID | 図形 | 見積もり行数／入る行数 |", "|---|---|---|"]
    for i, (slide, (item, s)) in enumerate(zip(prs.slides, jobs), 1):
        title = slide.shapes.title
        t = " ".join(title.text.splitlines()).replace("|",r"\|") if title is not None else ""
        hidden = "はい" if slide._element.get("show") in ("0","false") else "いいえ"
        table.append(f"| {i} | {item['id']} | {slide.slide_layout.name} | {hidden} | {t} |")
        if s:
            for name, result in boxes(slide):
                detail.append(f"| {item['id']} | {name} | {result} |")
    dest = ROOT/"build/build_report.md"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text("\n".join(table+detail)+"\n", encoding="utf8")
    print(f"出力 {path}（{len(jobs)} 枚）")
    for line in detail:
        if "OVERFLOW?" in line:
            print(line)


def main():
    args = arguments(True)
    result = Checker(args.strict).load(args.deck.resolve())
    if not result:
        return 1
    d, prs, jobs = result
    path = (args.out or ROOT/d["out"]).resolve()
    base = (ROOT/d["base"]).resolve()
    if path.suffix.lower()!=".pptm" or any(
            path==p or path.exists() and p.exists() and path.samefile(p)
            for p in (base, ROOT/"261224_ミティゲーション.pptm")):
        raise ValueError("out 元のファイルと異なる .pptm を指定してください")
    assemble(prs, jobs, args.strict)
    path.parent.mkdir(parents=True, exist_ok=True)
    prs.save(path)
    with ZipFile(path) as z, ZipFile(base) as original:
        if (z.read("ppt/vbaProject.bin") != original.read("ppt/vbaProject.bin")
                or b"application/vnd.ms-powerpoint.presentation.macroEnabled.main+xml" not in z.read("[Content_Types].xml")
                or len([f for f in z.namelist() if f.startswith("ppt/slides/slide") and f.endswith(".xml")])!=len(jobs)):
            raise ValueError("マクロ・型・枚数の照合に失敗")
    report(path, jobs)
    return 0


if __name__=="__main__":
    sys.stdout.reconfigure(encoding="utf8")
    try:
        sys.exit(main())
    except (OSError, ValueError, KeyError) as e:
        sys.exit(f"ERROR {e}")
