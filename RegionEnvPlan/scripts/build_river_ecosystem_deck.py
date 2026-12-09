# -*- coding: utf-8 -*-
"""地域環境計画学 第7・8回 補足資料「河川生態系と考え方・いくつかの概念」を
4:3 の旧スライドから 16:9 に作り直す。

使い方:
  1) 元の .ppt を LibreOffice で .pptx に変換する
       soffice --headless --convert-to pptx 元ファイル.ppt
  2) python3 build_river_ecosystem_deck.py 変換後.pptx 出力.pptx [ノート出力.md]

- 文字中心の元スライドは図・カードに描き直す（PowerPoint の図形なので後から編集できる）
- スキャン図の元スライドは、図と赤丸などの重ね書きをそのまま縮小して左に置き、右に短い説明を付ける
- 全スライドに発表者ノートを付ける（NOTES）
"""
import sys
import copy
from io import BytesIO

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn
from lxml import etree

FONT = "BIZ UDPゴシック"
NAVY = "1F3A5F"
BLUE = "2A7AB0"
LBLUE = "E3EFF8"
GREEN = "3C8D5A"
LGREEN = "E4F2E8"
ORANGE = "E07B39"
LORANGE = "FCEBDD"
RED = "D64545"
GRAY = "6B7280"
LGRAY = "F2F4F7"
TEXT = "222222"
WHITE = "FFFFFF"
YELLOW = "FFF4B8"

FOOTER = "地域環境計画学｜河川生態系と考え方"


def rgb(h):
    return RGBColor.from_string(h)


# ---------------------------------------------------------------- 文字
def _set_font(run, size=None, color=None, bold=None, font=FONT):
    f = run.font
    f.name = font
    rPr = run._r.get_or_add_rPr()
    for tag in ("a:ea", "a:cs"):
        el = rPr.find(qn(tag))
        if el is None:
            el = etree.SubElement(rPr, qn(tag))
        el.set("typeface", font)
    if size:
        f.size = Pt(size)
    if color:
        f.color.rgb = rgb(color)
    if bold is not None:
        f.bold = bold


def fill_text(tf, paras, size=18, color=TEXT, bold=False, align="l",
              anchor="t", spacing=1.15, space_after=0):
    """paras: str | list。各段落は str か [(文字, {size,color,bold}), ...]"""
    if isinstance(paras, str):
        paras = paras.split("\n")
    tf.word_wrap = True
    tf.auto_size = None
    tf.vertical_anchor = {"t": MSO_ANCHOR.TOP, "m": MSO_ANCHOR.MIDDLE,
                          "b": MSO_ANCHOR.BOTTOM}[anchor]
    for i, p in enumerate(paras):
        para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        para.alignment = {"l": PP_ALIGN.LEFT, "c": PP_ALIGN.CENTER,
                          "r": PP_ALIGN.RIGHT}[align]
        para.line_spacing = spacing
        if space_after:
            para.space_after = Pt(space_after)
        runs = [(p, {})] if isinstance(p, str) else p
        for txt, st in runs:
            r = para.add_run()
            r.text = txt
            _set_font(r, st.get("size", size), st.get("color", color),
                      st.get("bold", bold))


def tb(s, x, y, w, h, paras, size=18, color=TEXT, bold=False, align="l",
       anchor="t", spacing=1.15, space_after=0, margin=0.05):
    box = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    for side in ("left", "right", "top", "bottom"):
        setattr(tf, "margin_" + side, Inches(margin))
    fill_text(tf, paras, size, color, bold, align, anchor, spacing, space_after)
    return box


def shape(s, x, y, w, h, fill=None, line=None, lw=1.5, kind="rrect",
          text=None, size=18, color=TEXT, bold=False, align="c", anchor="m",
          radius=0.12, dash=False, margin=0.08, alpha=None):
    prst = {"rrect": MSO_SHAPE.ROUNDED_RECTANGLE, "rect": MSO_SHAPE.RECTANGLE,
            "oval": MSO_SHAPE.OVAL, "rarrow": MSO_SHAPE.RIGHT_ARROW,
            "darrow": MSO_SHAPE.DOWN_ARROW, "uarrow": MSO_SHAPE.UP_ARROW,
            "chevron": MSO_SHAPE.CHEVRON, "pent": MSO_SHAPE.PENTAGON}[kind]
    sp = s.shapes.add_shape(prst, Inches(x), Inches(y), Inches(w), Inches(h))
    sp.shadow.inherit = False
    if kind == "rrect":
        sp.adjustments[0] = radius
    if fill:
        sp.fill.solid()
        sp.fill.fore_color.rgb = rgb(fill)
        if alpha is not None:
            clr = sp.fill._xPr.find(qn("a:solidFill"))[0]
            a = etree.SubElement(clr, qn("a:alpha"))
            a.set("val", str(int(alpha * 100000)))
    else:
        sp.fill.background()
    if line:
        sp.line.color.rgb = rgb(line)
        sp.line.width = Pt(lw)
        if dash:
            from pptx.enum.dml import MSO_LINE
            sp.line.dash_style = MSO_LINE.DASH
    else:
        sp.line.fill.background()
    tf = sp.text_frame
    for side in ("left", "right", "top", "bottom"):
        setattr(tf, "margin_" + side, Inches(margin))
    if text is not None:
        fill_text(tf, text, size, color, bold, align, anchor)
    return sp


def _arrowhead(line_el, end="tail", kind="triangle"):
    ln = line_el
    he = etree.SubElement(ln, qn("a:%sEnd" % end))
    he.set("type", kind)
    he.set("w", "med")
    he.set("len", "med")


def arrow(s, x1, y1, x2, y2, color=GRAY, width=2.25, both=False):
    c = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1),
                               Inches(x2), Inches(y2))
    c.line.color.rgb = rgb(color)
    c.line.width = Pt(width)
    ln = c.line._get_or_add_ln()
    if both:
        _arrowhead(ln, "head")
    _arrowhead(ln, "tail")
    return c


def line(s, x1, y1, x2, y2, color=GRAY, width=1.5):
    c = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1),
                               Inches(x2), Inches(y2))
    c.line.color.rgb = rgb(color)
    c.line.width = Pt(width)
    return c


def poly(s, pts, color=None, width=2.5, fill=None, close=False, arrow_end=False,
         text=None, size=18, tcolor=TEXT, bold=False):
    """pts: インチ座標の点列"""
    S = 914400
    fb = s.shapes.build_freeform(int(pts[0][0] * S), int(pts[0][1] * S), scale=1.0)
    fb.add_line_segments([(int(x * S), int(y * S)) for x, y in pts[1:]], close=close)
    sp = fb.convert_to_shape()
    sp.shadow.inherit = False
    if fill:
        sp.fill.solid()
        sp.fill.fore_color.rgb = rgb(fill)
    else:
        sp.fill.background()
    if color:
        sp.line.color.rgb = rgb(color)
        sp.line.width = Pt(width)
        if arrow_end:
            _arrowhead(sp.line._get_or_add_ln(), "tail")
    else:
        sp.line.fill.background()
    if text is not None:
        fill_text(sp.text_frame, text, size, tcolor, bold, "c", "m")
    return sp


# ---------------------------------------------------------------- 枠
def new_slide(prs):
    return prs.slides.add_slide(prs.slide_layouts[6])


def header(s, title, sub=None):
    shape(s, 0.45, 0.42, 0.1, 0.62, fill=BLUE, kind="rect")
    tb(s, 0.7, 0.3, 12.2, 0.85, title, size=30, color=NAVY, bold=True,
       anchor="m")
    if sub:
        tb(s, 0.72, 1.05, 12.0, 0.45, sub, size=16, color=GRAY)


def footer(s, n):
    line(s, 0.45, 7.0, 12.88, 7.0, color="D5DAE1", width=0.75)
    tb(s, 0.45, 7.04, 8, 0.35, FOOTER, size=11, color=GRAY)
    tb(s, 11.4, 7.04, 1.5, 0.35, str(n), size=11, color=GRAY, align="r")


def notes(s, text):
    s.notes_slide.notes_text_frame.text = text


def panel(s, x, y, w, h, paras, size=19, title=None):
    shape(s, x, y, w, h, fill=LGRAY, kind="rrect", radius=0.06)
    yy = y + 0.25
    if title:
        tb(s, x + 0.3, yy, w - 0.6, 0.5, title, size=size + 2, color=NAVY,
           bold=True)
        yy += 0.7
    body = []
    for p in paras:
        if isinstance(p, str):
            body.append([("● ", {"color": BLUE, "size": size - 4}), (p, {})])
        else:
            body.append([("● ", {"color": BLUE, "size": size - 4})] + p)
    tb(s, x + 0.3, yy, w - 0.6, h - (yy - y) - 0.2, body, size=size,
       spacing=1.25, space_after=12)


def caption(s, text, y=6.55, x=0.6, w=12.1, align="l"):
    tb(s, x, y, w, 0.4, text, size=12, color=GRAY, align=align)


# ---------------------------------------------------------------- スキャン図の写し
CANVAS_W, CANVAS_H = 9144000, 6858000
_ID = [5000]


def copy_scan(prs, s, orig_slide, x, y, h, skip=()):
    """元スライド(4:3)の全図形を、左上(x,y)・高さ h インチの枠に縮小して写す"""
    w = h * 4 / 3
    scale = h / 7.5
    grp = s.shapes.add_group_shape()
    g = grp._element
    for shp in orig_slide.shapes:
        if shp.name in skip:
            continue
        el = copy.deepcopy(shp._element)
        if shp.shape_type == 13:  # picture
            blip = el.find(".//" + qn("a:blip"))
            rid = blip.get(qn("r:embed"))
            blob = orig_slide.part.related_part(rid).blob
            _, new_rid = s.part.get_or_add_image_part(BytesIO(blob))
            blip.set(qn("r:embed"), new_rid)
            _crop_to_canvas(el)
        for tag in ("a:rPr", "a:defRPr", "a:endParaRPr"):
            for r in el.iter(qn(tag)):
                sz = r.get("sz")
                r.set("sz", str(int(int(sz or 1800) * scale)))
        for nv in el.iter(qn("p:cNvPr")):
            _ID[0] += 1
            nv.set("id", str(_ID[0]))
        g.append(el)
    xfrm = g.find(qn("p:grpSpPr")).find(qn("a:xfrm"))
    if xfrm is None:
        xfrm = etree.SubElement(g.find(qn("p:grpSpPr")), qn("a:xfrm"))
    for child in list(xfrm):
        xfrm.remove(child)
    for tag, a, b in (("a:off", Inches(x), Inches(y)),
                      ("a:ext", Inches(w), Inches(h)),
                      ("a:chOff", 0, 0),
                      ("a:chExt", CANVAS_W, CANVAS_H)):
        e = etree.SubElement(xfrm, qn(tag))
        if tag.endswith("Off") or tag == "a:off":
            e.set("x", str(int(a)))
            e.set("y", str(int(b)))
        else:
            e.set("cx", str(int(a)))
            e.set("cy", str(int(b)))
    # 枠線（写した図の外周）
    return grp


def _crop_to_canvas(pic):
    xfrm = pic.find(".//" + qn("a:xfrm"))
    off, ext = xfrm.find(qn("a:off")), xfrm.find(qn("a:ext"))
    x, y = int(off.get("x")), int(off.get("y"))
    cx, cy = int(ext.get("cx")), int(ext.get("cy"))
    nx0, ny0 = max(x, 0), max(y, 0)
    nx1, ny1 = min(x + cx, CANVAS_W), min(y + cy, CANVAS_H)
    if (nx0, ny0, nx1, ny1) == (x, y, x + cx, y + cy):
        return
    bf = pic.find(qn("p:blipFill"))
    src = bf.find(qn("a:srcRect"))
    if src is None:
        src = etree.Element(qn("a:srcRect"))
        bf.insert(1, src)
    old = {k: int(src.get(k, "0")) / 100000 for k in ("l", "t", "r", "b")}
    vis_w = 1 - old["l"] - old["r"]
    vis_h = 1 - old["t"] - old["b"]
    add_l = (nx0 - x) / cx * vis_w
    add_r = (x + cx - nx1) / cx * vis_w
    add_t = (ny0 - y) / cy * vis_h
    add_b = (y + cy - ny1) / cy * vis_h
    src.set("l", str(int((old["l"] + add_l) * 100000)))
    src.set("r", str(int((old["r"] + add_r) * 100000)))
    src.set("t", str(int((old["t"] + add_t) * 100000)))
    src.set("b", str(int((old["b"] + add_b) * 100000)))
    off.set("x", str(nx0))
    off.set("y", str(ny0))
    ext.set("cx", str(nx1 - nx0))
    ext.set("cy", str(ny1 - ny0))


def scan_slide(prs, orig, n_orig, title, paras, note, sub=None, skip=(),
               ptitle=None):
    s = new_slide(prs)
    header(s, title, sub)
    top = 1.35 if not sub else 1.55
    h = 6.85 - top
    copy_scan(prs, s, orig.slides[n_orig - 1], 0.45, top, h, skip=skip)
    w = h * 4 / 3
    shape(s, 0.45, top, w, h, line="D5DAE1", lw=0.75, kind="rect")
    px = 0.45 + w + 0.3
    panel(s, px, top, 12.88 - px, h, paras, size=18, title=ptitle)
    notes(s, note)
    return s


# ---------------------------------------------------------------- 定型スライド
def section_slide(prs, title, sub=None, note=""):
    s = new_slide(prs)
    shape(s, 0, 0, 13.333, 7.5, fill=NAVY, kind="rect")
    shape(s, 0.9, 3.55, 1.2, 0.08, fill="7FB8DE", kind="rect")
    tb(s, 0.9, 2.1, 11.5, 1.3, title, size=48, color=WHITE, bold=True,
       anchor="b")
    if sub:
        tb(s, 0.9, 3.85, 11.5, 1.6, sub, size=26, color="CFE3F2")
    notes(s, note)
    return s


AGENDA = ["健全な水循環　ー地球上の水ー",
          "水環境問題の考え方　ーEcology と Economyー",
          "農業・農村の水環境保全　ー地域環境と地球環境ー",
          "水質環境を保全する３つの策"]


def agenda_slide(prs, cur, note):
    s = new_slide(prs)
    header(s, "いくつかの概念　ー水環境を保全するためにー")
    for i, t in enumerate(AGENDA):
        y = 1.75 + i * 1.18
        on = i == cur
        shape(s, 1.4, y, 10.5, 0.95, fill=BLUE if on else LGRAY,
              kind="rrect", radius=0.15)
        shape(s, 1.6, y + 0.15, 0.65, 0.65, fill=WHITE if on else "C9D1DB",
              kind="oval", text=str(i + 1), size=22, bold=True,
              color=BLUE if on else WHITE)
        tb(s, 2.5, y, 9.2, 0.95, t, size=26 if on else 22,
           color=WHITE if on else GRAY, bold=on, anchor="m")
    notes(s, note)
    return s


# ================================================================ 本体
def build(src, out, notes_md=None):
    orig = Presentation(src)
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    allnotes = []

    def done(s, title):
        n = len(prs.slides)
        if n > 1:
            footer(s, n)
        allnotes.append((n, title, s.notes_slide.notes_text_frame.text))

    # 1 表紙 ------------------------------------------------------------
    s = new_slide(prs)
    shape(s, 0, 0, 13.333, 7.5, fill=NAVY, kind="rect")
    # 川を表す3本の帯
    poly(s, [(0, 6.2), (3.5, 5.6), (7, 6.3), (10.5, 5.7), (13.333, 6.1),
             (13.333, 7.5), (0, 7.5)], fill="2E6A9B", close=True)
    poly(s, [(0, 6.7), (3.5, 6.2), (7, 6.85), (10.5, 6.3), (13.333, 6.65),
             (13.333, 7.5), (0, 7.5)], fill="3F85BD", close=True)
    tb(s, 0.9, 1.6, 11.5, 0.6, "地域環境計画学　第７・８回　補足資料", size=22,
       color="CFE3F2")
    tb(s, 0.9, 2.3, 11.5, 1.2, "河川生態系と考え方", size=54, color=WHITE,
       bold=True)
    tb(s, 0.9, 3.55, 11.5, 0.8, "いくつかの概念　ー水環境を保全するためにー",
       size=28, color=WHITE)
    notes(s, "今日は、川とそのまわりを「生態系」というひとつのまとまりとして見る考え方を学びます。"
             "前半は、生態系とは何か、農業と水の汚れの関係、窒素とリンの循環、川の生き物のすみ場、川の役割を見ます。"
             "後半は「いくつかの概念」として、地球上の水の量、エコロジーとエコノミーの関係、"
             "農業・農村の水環境、水をきれいに保つための３つの方法を順に考えます。")
    done(s, "表紙")

    # 2 生態系の概念 ------------------------------------------------------
    s = new_slide(prs)
    header(s, "生態系（Eco-system）の概念")
    tb(s, 0.7, 1.55, 6.6, 0.5, "タンスレー（1935）", size=20, color=NAVY, bold=True)
    tb(s, 0.9, 2.05, 6.4, 0.6, [[("生物群集と環境から構成される１つの物質循環系",
                                  {"color": RED, "bold": True})]], size=20)
    tb(s, 0.7, 2.9, 6.6, 0.5, "オダム（1934）", size=20, color=NAVY, bold=True)
    tb(s, 0.9, 3.4, 6.4, 3.4, [[
        ("生物と非生物的環境は不可分に結びつき，相互に作用している", {"bold": True}),
        ("。いかなる全体像も自然単位も，相互に作用する生物，非生物部分から構成され，"
         "安定したシステムを形成している。そこにおける，", {}),
        ("生物と非生物部分の物質交換の循環経路", {"bold": True}),
        ("がエコロジカル・システムあるいは", {}),
        ("エコシステム", {"color": RED, "bold": True}),
        ("と呼ばれるものである。エコシステムは，生態学における最も機能的な単位である。", {})]],
       size=16, spacing=1.35)
    # 概念図
    shape(s, 7.7, 1.6, 5.15, 5.1, fill=None, line=BLUE, lw=2, dash=True,
          radius=0.08)
    tb(s, 7.7, 1.7, 5.15, 0.5, "生態系（エコシステム）", size=20, color=BLUE,
       bold=True, align="c")
    shape(s, 8.0, 2.55, 2.1, 2.1, fill=LGREEN, line=GREEN, lw=2.5, kind="oval",
          text=[[("生物群集", {"bold": True, "size": 20, "color": GREEN})],
                "植物・動物", "微生物"], size=15)
    shape(s, 10.45, 2.55, 2.1, 2.1, fill=LBLUE, line=BLUE, lw=2.5, kind="oval",
          text=[[("非生物的", {"bold": True, "size": 19, "color": BLUE})],
                [("環境", {"bold": True, "size": 19, "color": BLUE})],
                "水・空気・土・光"], size=14)
    arrow(s, 9.9, 3.05, 10.65, 3.05, color=ORANGE, width=3)
    arrow(s, 10.65, 4.15, 9.9, 4.15, color=ORANGE, width=3)
    shape(s, 8.3, 5.1, 4.0, 1.2, fill=LORANGE, kind="rrect",
          text=[[("物質がぐるぐる循環する", {"bold": True, "color": ORANGE})],
                "＝ひとつのまとまり"], size=18)
    notes(s, "生態系（エコシステム）とは、生き物の集まり（生物群集）と、それを取り巻く水・空気・土・光などの環境を、"
             "ひとまとまりとして見る考え方です。\n"
             "タンスレーは「生物群集と環境から構成される１つの物質循環系」と表しました。"
             "オダムは、生物と非生物的環境は切り離せず、互いに作用し合って安定したしくみをつくっている、と説明しています。\n"
             "大事なのは、生き物だけ、環境だけを見るのではなく、その間で物質がやりとりされる「つながり」を見ることです。"
             "たとえば植物は土から窒素やリンを吸い、動物がその植物を食べ、ふんや死がいは微生物に分解されて、また土に戻ります。")
    done(s, "生態系の概念")

    # 3 生態系のとらえ方 --------------------------------------------------
    s = new_slide(prs)
    header(s, "生態系のとらえ方")
    shape(s, 0.6, 1.5, 7.3, 5.3, fill=LBLUE, kind="rrect", radius=0.06)
    tb(s, 0.85, 1.6, 6.8, 0.55, "地球を１個の生態系と表現する → 地球生態系",
       size=19, color=NAVY, bold=True)
    tb(s, 0.85, 2.2, 6.8, 0.5, "気候・環境条件にもとづいて区分すると…", size=17,
       color=TEXT)
    chips = ["森林", "湿原", "海洋", "砂漠", "都市", "農地"]
    for i, c in enumerate(chips):
        on = c == "農地"
        shape(s, 0.95 + i * 1.12, 2.8, 0.98, 0.7, fill=RED if on else WHITE,
              line=None if on else "B8C4D0", lw=1, kind="rrect", text=c,
              size=18, bold=on, color=WHITE if on else TEXT)
    arrow(s, 6.94, 3.55, 6.2, 4.15, color=RED, width=2.5)
    shape(s, 1.0, 4.2, 6.6, 2.35, fill=WHITE, line=RED, lw=2, kind="rrect",
          radius=0.08)
    tb(s, 1.25, 4.3, 6.2, 0.55, [[("農地生態系", {"color": RED, "bold": True,
                                               "size": 22})]], size=22)
    tb(s, 1.25, 4.9, 6.2, 1.6, ["水田，畑地・草地（畜産・酪農を含む）",
                               [("（地域生態系，", {}),
                                ("流域生態系", {"color": RED, "bold": True}),
                                ("）", {})]], size=18, spacing=1.4)
    tb(s, 8.3, 1.55, 4.6, 0.55, "生態系を見る３つの視点", size=20, color=NAVY,
       bold=True)
    for i, (t, on) in enumerate([("食物連鎖", False), ("エネルギー循環", False),
                                 ("物質循環", True)]):
        shape(s, 8.3, 2.25 + i * 1.5, 4.55, 1.2, fill=RED if on else LGRAY,
              kind="rrect", text=t, size=24, bold=True,
              color=WHITE if on else NAVY)
    notes(s, "生態系は、どの大きさで切り取るかで見え方が変わります。"
             "いちばん大きく見ると、地球全体を１つの生態系（地球生態系）と考えられます。"
             "気候や環境の条件で分けると、森林・湿原・海洋・砂漠・都市・農地などに区分できます。\n"
             "この授業で大事なのは「農地生態系」で、水田や畑地・草地（畜産・酪農を含む）が入ります。"
             "さらに、地域や流域（川に水が集まる範囲）をひとまとまりにした生態系として見ることもできます。\n"
             "生態系を見る視点には、食べる・食べられるの関係（食物連鎖）、エネルギーの流れ、物質循環があります。"
             "この授業では、とくに物質循環に注目します。")
    done(s, "生態系のとらえ方")

    # 4 流域 --------------------------------------------------------------
    s = scan_slide(prs, orig, 3, "流域（集水域）と河川水質調査の考え方",
                   ["流域：雨が降ったとき，同じ川に水が集まってくる範囲",
                    "採水地点の水には，そこより上流の流域全体の影響が混ざっている",
                    "川の水質は，流域の土地の使われ方とセットで考える"],
                   "流域（集水域）とは、雨が降ったときに、その水が同じ川に集まってくる範囲のことです。"
                   "境目の線を流域界といい、山の尾根にあたります。\n"
                   "川の水質を調べるとき、ある地点（採水地点）でくんだ水には、そこより上流の流域全体からの影響が混ざっています。"
                   "だから川の水質を考えるときは、川そのものだけでなく、流域の土地が森林なのか、農地なのか、町なのかをセットで考える必要があります。")
    done(s, "流域と河川水質調査")

    # 5 セクション ---------------------------------------------------------
    s = section_slide(prs, "農業と水質汚濁", "家畜ふん尿　／　化学肥料",
                      "ここからは、農業が川や湖の水質にどう関わるかを見ます。"
                      "キーワードは家畜のふん尿と化学肥料です。"
                      "どちらも作物を育てる窒素やリンを多く含んでいて、使い方によっては水に流れ出します。")
    done(s, "セクション：農業と水質汚濁")

    # 6 富栄養化 ------------------------------------------------------------
    s = new_slide(prs)
    header(s, "富栄養化（eutrophication）")
    tb(s, 0.7, 1.45, 12.0, 1.0, [[
        ("沿岸海域・湖沼に", {}), ("窒素", {"color": RED, "bold": True}), ("，", {}),
        ("リン", {"color": RED, "bold": True}),
        ("などの栄養塩類が流入して，栄養価が増加すること", {})]], size=21)
    steps = [("窒素・リンが\n流れ込む", LBLUE, BLUE),
             ("プランクトン・藻類\nが異常に増える", LGREEN, GREEN),
             ("赤潮・アオコ\nが発生", LORANGE, ORANGE),
             ("魚介類（漁業）\nへの被害", "FBE3E3", RED)]
    for i, (t, f, c) in enumerate(steps):
        x = 0.7 + i * 3.15
        shape(s, x, 2.55, 2.6, 1.75, fill=f, line=c, lw=2.5, kind="rrect",
              text=t.split("\n"), size=17, bold=True, color=c)
        if i < 3:
            shape(s, x + 2.67, 3.15, 0.42, 0.55, fill="B8C4D0", kind="rarrow")
    shape(s, 0.7, 4.75, 5.9, 1.95, fill=LGRAY, kind="rrect", radius=0.08)
    tb(s, 0.95, 4.85, 5.5, 0.5, "原因", size=19, color=NAVY, bold=True)
    tb(s, 0.95, 5.35, 5.5, 1.3, ["生活排水，工場排水などからの排水",
                                [("（農業流域からの流出水も一因!?）",
                                  {"color": RED, "bold": True})]], size=18,
       spacing=1.35)
    shape(s, 6.95, 4.75, 5.9, 1.95, fill=LGRAY, kind="rrect", radius=0.08)
    tb(s, 7.2, 4.85, 5.5, 0.5, "起きやすい場所", size=19, color=NAVY, bold=True)
    tb(s, 7.2, 5.35, 5.5, 1.3, [[("閉鎖性水域", {"color": RED, "bold": True})],
                               "湖沼・湾など，水が入れ替わりにくい水域"], size=18,
       spacing=1.35)
    notes(s, "富栄養化とは、湖や沼、湾のように水が入れ替わりにくい水域（閉鎖性水域）に、"
             "窒素やリンなどの栄養（栄養塩類）が流れ込みすぎることです。\n"
             "栄養が多すぎると植物プランクトンや藻類が大量に増え、海では赤潮、湖ではアオコと呼ばれる状態になります。"
             "増えたプランクトンが死んで分解されるときに水中の酸素が使われ、魚や貝が死ぬなど、漁業に大きな被害が出ます。\n"
             "原因は生活排水や工場排水が中心ですが、農地から流れ出る水も一因ではないか、と考えられるようになりました。")
    done(s, "富栄養化")

    # 7 経緯 ----------------------------------------------------------------
    s = new_slide(prs)
    header(s, "農業と水質汚濁の経緯")
    arrow(s, 0.7, 2.6, 12.7, 2.6, color="9AA7B5", width=4)
    items = [("もともと", "農業は水質汚濁の\n被害者", BLUE),
             ("1970年頃", "農業加害者説\n（霞ケ浦にて）", ORANGE),
             ("1980年代後半以降", "北海道：大規模酪農\n地域に集中！", RED),
             ("現在", "水質基準の強化，\n新法律制定などの対策", GREEN)]
    for i, (when, what, c) in enumerate(items):
        x = 0.85 + i * 3.05
        shape(s, x + 1.18, 2.42, 0.36, 0.36, fill=c, kind="oval")
        tb(s, x, 1.65, 2.75, 0.6, when, size=20, color=c, bold=True, align="c")
        shape(s, x, 3.15, 2.75, 1.9, fill=WHITE, line=c, lw=2.5, kind="rrect",
              text=what.split("\n"), size=19, bold=True, color=TEXT)
    tb(s, 0.85, 5.45, 11.9, 1.2,
       [[("被害者 → 加害者？ → 対策へ", {"bold": True, "color": NAVY})],
        "農業と水の関係は，時代とともに見方が変わってきた"], size=20,
       align="c", spacing=1.4)
    notes(s, "もともと農業は、工場や鉱山などの排水で田畑が被害を受ける「被害者」の立場でした。\n"
             "ところが1970年頃、茨城県の霞ケ浦の水質悪化をめぐって、農業も汚れの原因ではないかという「農業加害者説」が出てきます。\n"
             "北海道でも、農業地域の河川水質調査から、1980年代後半以降、水質の問題が大規模な酪農地域に集中していることが分かってきました。\n"
             "現在は、水質基準の強化や新しい法律づくりなどの対策が進められています。次のスライドで、その法律を見ます。")
    done(s, "農業と水質汚濁の経緯")

    # 8 三法 ------------------------------------------------------------------
    s = new_slide(prs)
    header(s, "農業環境三法", "1999（平成11）年に整えられた，農業と環境に関わる３つの法律")
    shape(s, 0.6, 1.75, 6.3, 4.95, fill=WHITE, line=RED, lw=2.5, kind="rrect",
          radius=0.05)
    shape(s, 0.6, 1.75, 6.3, 1.25, fill=RED, kind="rrect", radius=0.2,
          text=["家畜排せつ物の管理の適正化及び", "利用の促進に関する法律"],
          size=18, bold=True, color=WHITE)
    tb(s, 0.9, 3.1, 5.8, 0.45, "1999年11月施行", size=16, color=GRAY)
    tb(s, 0.9, 3.6, 5.8, 3.0, [
        "ふん尿の野外での野積み，素掘り貯留の禁止",
        [("2004年11月以降，", {}), ("罰金刑の適用！", {"color": RED, "bold": True})],
        "牛10頭，豚100頭，鶏2000羽以上の農家が対象"], size=19, spacing=1.3,
       space_after=10)
    for i, t in enumerate([["肥料取締法の一部を", "改正する法律"],
                           ["持続性の高い農業生産方式の", "導入の促進に関する法律"]]):
        y = 1.75 + i * 2.55
        shape(s, 7.3, y, 5.55, 2.4, fill=LGRAY, kind="rrect", radius=0.07)
        tb(s, 7.55, y + 0.3, 5.1, 1.3, t, size=20, color=NAVY, bold=True,
           spacing=1.3)
        tb(s, 7.55, y + 1.65, 5.1, 0.5, "1999年10月施行", size=16, color=GRAY)
    notes(s, "1999年に、農業と環境に関わる３つの法律が整えられ、まとめて「農業環境三法」と呼ばれます。\n"
             "１つ目の家畜排せつ物法は、家畜のふん尿を野外に積んだままにしたり、素掘りの穴にためたりすることを禁止しました。"
             "雨でふん尿が流れ出したり、地下にしみ込んだりするのを防ぐためです。"
             "2004年11月からは、違反すると罰金刑が適用されます。対象は牛10頭、豚100頭、鶏2000羽以上を飼う農家です。\n"
             "２つ目は肥料取締法の改正、３つ目は持続農業法で、堆肥による土づくりと、化学肥料・農薬を減らす農業を進めるための法律です。")
    done(s, "農業環境三法")

    # 9 セクション -----------------------------------------------------------
    s = section_slide(prs, "物質循環", "〜 とくに窒素・リンの循環 〜",
                      "生態系をつなぐ物質のうち、水質で特に問題になるのが窒素とリンです。"
                      "どちらも作物を育てる大切な栄養（肥料の三要素は窒素・リン酸・カリ）ですが、"
                      "水に出すぎると富栄養化の原因になります。窒素とリンでは、動き方がかなり違います。")
    done(s, "セクション：物質循環")

    # 10 リン ----------------------------------------------------------------
    s = scan_slide(prs, orig, 9, "リンの循環メカニズム",
                   [[("供給源は", {}), ("岩石の風化", {"color": RED, "bold": True})],
                    "土の粒子にくっつき，土と一緒に移動する",
                    "雨で地表が削られると，川へ流れ出る",
                    "ガスになって大気へ出ることは，ほとんどない"],
                   "リンの循環の図です。リンのもとになるのは岩石の風化です。\n"
                   "リンは土の粒子にくっつきやすい性質があるので、主に土と一緒に動きます。"
                   "雨で地表の土が削られて流れると、土にくっついたリンも川へ流れ出します。\n"
                   "一方で、窒素のように気体になって大気に出ていくことはほとんどありません。"
                   "図で「脱窒・揮散」「窒素固定」に線が引いてあるのは、リンにはそうした経路がない、という意味です。")
    done(s, "リンの循環")

    # 11 窒素 ----------------------------------------------------------------
    s = scan_slide(prs, orig, 10, "窒素の循環メカニズム",
                   [[("供給源は", {}), ("大気", {"color": RED, "bold": True})],
                    "微生物が出入りを担う（窒素固定・脱窒）",
                    "アンモニウムイオン（＋）は土にくっつく",
                    [("硝酸イオン（−）は土にくっつかず，", {}),
                     ("地下水・川へ流れ出る", {"color": RED, "bold": True})]],
                   "窒素の循環の図です。窒素のもとは大気で、空気の約８割は窒素ガスです。\n"
                   "マメ科植物の根につく根粒菌などの微生物が、空気中の窒素を取り込みます（窒素固定）。"
                   "逆に、脱窒という働きで、窒素ガスや一酸化二窒素として大気に戻ります。\n"
                   "土の粒子の表面はマイナスの電気を帯びています。"
                   "そのため、プラスのアンモニウムイオンはくっつきますが、マイナスの硝酸イオンはくっつかず、水と一緒に地下へしみ込み、地下水や川へ流れ出します。"
                   "これが、畑や牧草地から硝酸態窒素が流れ出しやすい理由です。")
    done(s, "窒素の循環")

    # 12 窒素とリン -----------------------------------------------------------
    s = new_slide(prs)
    header(s, "窒素とリン　循環のちがい")
    cols = [(3.55, "窒素（N）", BLUE, LBLUE), (8.35, "リン（P）", ORANGE, LORANGE)]
    rows = [("主な供給源", "大気", "岩石の風化"),
            ("動き方", "ガス（気体）として\n開放的に循環する", "水を介して，\nまたは固体として移動する"),
            ("生物の\nかかわり", "生物的・非生物的作用の両方の経路\n特定の微生物が関与する",
             "生物的作用の\nかかわりが少ない")]
    for x, t, c, f in cols:
        shape(s, x, 1.5, 4.55, 0.8, fill=c, kind="rrect", text=t, size=24,
              bold=True, color=WHITE)
    for j, (head, a, b) in enumerate(rows):
        y = 2.5 + j * 1.45
        shape(s, 0.6, y, 2.75, 1.3, fill=LGRAY, kind="rrect",
              text=head.split("\n"), size=19, bold=True, color=NAVY)
        shape(s, 3.55, y, 4.55, 1.3, fill=LBLUE, kind="rrect",
              text=a.split("\n"), size=18 if j == 2 else 19)
        shape(s, 8.35, y, 4.55, 1.3, fill=LORANGE, kind="rrect",
              text=b.split("\n"), size=19)
    notes(s, "窒素とリンを並べると、違いがはっきりします。\n"
             "窒素は大気から供給され、気体としても出入りし、形を変えるのに微生物が大きく関わります。"
             "リンは岩石から供給され、水に溶けて、または土の粒と一緒に移動し、生物の働きの関わりは小さいです。\n"
             "動き方が違うので、守り方も変わります。窒素は肥料のやりすぎを防いで地下へのしみ込みを減らすこと、"
             "リンは土が流れ出さないようにすることが大切になります。")
    done(s, "窒素とリンのちがい")

    # 13 セクション -----------------------------------------------------------
    s = section_slide(prs, "河川生態系", None,
                      "ここからは、川そのものを生態系として見ていきます。"
                      "川の形、生き物のすみ場所、川沿いの林の働きを順に見ます。")
    done(s, "セクション：河川生態系")

    # 14 河川形態 -------------------------------------------------------------
    s = scan_slide(prs, orig, 13, "河川生態学からみた河川形態の分類",
                   [[("川の基本は", {}), ("蛇行", {"color": RED, "bold": True}),
                     ("と", {}), ("瀬・淵", {"color": RED, "bold": True})],
                    "瀬：浅くて流れが速い\n淵：深くて流れがゆるい",
                    "上流 Aa型 → 中流 Bb型 → 下流 Bc型"],
                   "川の形を、生き物の視点から分ける方法です。川の基本は「蛇行」と「瀬と淵」です。"
                   "瀬は浅くて流れが速いところ、淵は深くて流れがゆるいところで、生き物によって好む場所が違います。\n"
                   "可児藤吉は、１つの蛇行の区間に瀬と淵がいくつあるかでＡ型とＢ型に分けました。"
                   "Ａ型は１つの蛇行に瀬と淵が何組もあり、Ｂ型は１組です。"
                   "さらに、瀬から淵への水の落ち込み方で、滝のように落ちるａ型、波立ちながら流れ込むｂ型、ほとんど波立たないｃ型に分けました。\n"
                   "組み合わせると、一般に上流はAa型、中流はBb型、下流はBc型になります。",
                   sub="（小野，1997 より引用）")
    done(s, "河川形態の分類")

    # 15 河川の自然環境の構成 ------------------------------------------------
    s = new_slide(prs)
    header(s, "河川の自然環境の構成", "（島谷，1996 より）")
    shape(s, 0.7, 1.55, 2.6, 2.1, fill=LBLUE, line=BLUE, lw=2.5, kind="oval",
          text=[[("水", {"size": 30, "bold": True, "color": BLUE})],
                "水質・水量"], size=18)
    shape(s, 0.7, 3.95, 2.6, 2.75, fill="F1EBDD", line="9C7A3C", lw=2.5,
          kind="oval", text=[[("空間", {"size": 28, "bold": True,
                                         "color": "9C7A3C"})],
                             "河床・河岸", "高水敷・構造物", "植生"], size=17)
    for y0 in (2.6, 5.3):
        for y1 in (2.9, 4.1, 5.3):
            arrow(s, 3.35, y0, 4.35, y1, color="9AA7B5", width=1.75)
    shape(s, 4.4, 1.55, 3.9, 5.15, fill=LGREEN, line=GREEN, lw=2.5,
          kind="rrect", radius=0.08)
    tb(s, 4.4, 1.7, 3.9, 0.5, "様々な", size=17, color=GREEN, align="c")
    tb(s, 4.4, 2.1, 3.9, 0.6, "ハビタット", size=28, color=GREEN, bold=True,
       align="c")
    tb(s, 4.4, 2.75, 3.9, 0.45, "（生き物のすみ場所）", size=15, color=GRAY,
       align="c")
    tb(s, 4.7, 3.25, 3.3, 3.4, ["浮き石・沈み石", "瀬・淵", "淀み", "ワンド",
                               [("河畔林", {"color": RED, "bold": True})],
                               "河岸植物帯"], size=19, align="c", spacing=1.25)
    shape(s, 8.5, 3.55, 0.75, 0.9, fill="B8C4D0", kind="rarrow")
    shape(s, 9.45, 1.55, 3.4, 5.15, fill=LORANGE, line=ORANGE, lw=2.5,
          kind="rrect", radius=0.08)
    tb(s, 9.45, 1.7, 3.4, 0.5, "様々な", size=17, color=ORANGE, align="c")
    tb(s, 9.45, 2.1, 3.4, 0.6, "生物", size=28, color=ORANGE, bold=True,
       align="c")
    tb(s, 9.6, 3.0, 3.1, 3.6, ["藻類", "植物類", "昆虫類", "魚類", "鳥類",
                              "爬虫類", "ほ乳類"], size=19, align="c",
       spacing=1.15)
    notes(s, "川の自然環境は「水」と「空間」からできています。"
             "水は水質と水量、空間は川底（河床）、岸（河岸）、高水敷、構造物、植生などです。\n"
             "この２つが組み合わさって、浮き石・沈み石、瀬・淵、淀み、ワンド、河畔林、河岸植物帯といった、"
             "さまざまなハビタット（生き物のすみ場所）ができます。"
             "浮き石は川底で下にすき間がある石、ワンドは川岸にできた入り江のような、流れのゆるい水たまりです。\n"
             "すみ場所の種類が多いほど、藻類から魚、鳥、ほ乳類まで、いろいろな生き物がすめるようになります。")
    done(s, "河川の自然環境の構成")

    # 16 河畔林 ---------------------------------------------------------------
    s = new_slide(prs)
    header(s, "河畔林のいろいろなはたらき", "（桜井，1998 より）")
    fn = ["野生生物に多様なすみ場を提供する",
          "野生生物の分散したすみ場をつなぐ安全な移動路となる",
          "魚や水生昆虫など水中の生物に食物を供給する",
          "魚や両生類などにかくれ場を提供する",
          "高水による河岸の侵食を防ぐ",
          "面源的な汚染物質の河川への流入を軽減する",
          "人間にとっての水辺の快適性を高める"]
    for i, t in enumerate(fn):
        on = i == 5
        y = 1.65 + i * 0.75
        shape(s, 0.9, y, 11.6, 0.64, fill=LGREEN if on else LGRAY,
              line=GREEN if on else None, lw=2.5, kind="rrect", radius=0.3)
        shape(s, 1.05, y + 0.07, 0.5, 0.5, fill=GREEN if on else "9AA7B5",
              kind="oval", text=str(i + 1), size=18, bold=True, color=WHITE,
              margin=0)
        tb(s, 1.8, y, 10.5, 0.64, t, size=21 if on else 20, anchor="m",
           bold=on, color=GREEN if on else TEXT)
    notes(s, "河畔林とは、川沿いの林のことです。桜井（1998）は、河畔林の働きを７つ挙げています。\n"
             "生き物のすみ場になる、すみ場どうしをつなぐ移動路になる、水中の生き物に食べ物（落ち葉や落ちてくる虫など）を届ける、"
             "かくれ場になる、洪水のときに岸が削られるのを防ぐ、そして人にとって水辺を気持ちのよい場所にする、といった働きです。\n"
             "この授業で特に注目したいのは⑥です。「面源」とは、工場の排水口のような１点ではなく、農地のように広い面から少しずつ出てくる汚れのことです。"
             "河畔林は、農地と川の間で、そうした汚れが川に入るのを減らしてくれます。")
    done(s, "河畔林のはたらき")

    # 17 緩衝帯 ---------------------------------------------------------------
    s = scan_slide(prs, orig, 16, "河畔の植生緩衝帯による窒素の除去",
                   ["川沿いに植物の帯（緩衝帯）を残す",
                    "横軸：緩衝帯の幅（m）\n縦軸：全窒素（T-N）の濃度",
                    [("幅が数mでも，", {}),
                     ("窒素濃度が大きく下がる", {"color": RED, "bold": True})]],
                   "川沿いに植物の帯（緩衝帯）を残すと、農地から流れてくる水の中の窒素がどれだけ減るかを調べた結果です。\n"
                   "横軸は緩衝帯の幅、縦軸は全窒素（T-N）の濃度です。"
                   "縦軸は１目盛りごとに10倍になる目盛り（対数目盛り）なので、見た目以上に大きく下がっています。\n"
                   "幅がわずか数メートルでも、濃度が大きく下がっていることが分かります。前のスライドの⑥の働きを、データで確かめた例です。")
    done(s, "緩衝帯の効果")

    # 18-20 すみ場 ------------------------------------------------------------
    blobs = [(0.55, 0.5, 0.55, 0.45), (2.4, 0.35, 0.45, 0.4), (1.5, 1.05, 0.75, 0.6),
             (0.35, 1.75, 0.45, 0.5), (2.55, 1.55, 0.6, 0.55), (1.2, 2.3, 0.55, 0.5),
             (2.35, 2.55, 0.6, 0.55), (0.45, 2.85, 0.4, 0.35)]
    links = [(0, 2), (1, 2), (0, 3), (2, 3), (2, 4), (1, 4), (3, 5), (2, 5),
             (4, 6), (5, 6), (3, 7), (5, 7)]
    labels = ["手付かずの“すみ場”", "分散した“すみ場”", "コリドーで結ばれた“すみ場”"]
    steps_t = ["もともと，すみ場は広くひと続きだった",
               "開発で，すみ場が小さく分断される",
               "コリドー（河畔林など）でつなぐと，生き物が行き来できる"]
    snotes = [
        "生き物のすみ場の変化を３段階で見ます。\n"
        "もともとの自然では、生き物のすみ場は広くひと続きになっていました。これが「手付かずのすみ場」です。",
        "開発で土地が使われると、すみ場は小さく分けられて、ばらばらになります。\n"
        "小さなすみ場ではすめる生き物の数が少なく、ほかのすみ場との行き来もできないので、生き物がいなくなりやすくなります。",
        "分散したすみ場どうしを、河畔林や水路沿いの緑のような帯でつなぐと、生き物が移動できるようになります。"
        "この帯を「コリドー（回廊）」と呼びます。\n"
        "河畔林の働きの②「すみ場をつなぐ安全な移動路」が、まさにこれにあたります。"]
    for k in range(3):
        s = new_slide(prs)
        header(s, "すみ場の分断とコリドー", "（桜井，1998a を改変）")
        for i in range(3):
            x0, y0 = 0.75 + i * 4.25, 1.75
            show = i <= k
            shape(s, x0, y0, 3.5, 3.5, fill=WHITE,
                  line="9AA7B5" if show else "E1E5EA", lw=1.5, kind="rect")
            if show:
                if i == 0:
                    shape(s, x0 + 0.2, y0 + 0.2, 3.1, 3.1, fill="7DBB8A",
                          kind="rrect", radius=0.1)
                else:
                    if i == 2:
                        for a, b in links:
                            ax, ay, aw, ah = blobs[a]
                            bx, by, bw, bh = blobs[b]
                            line(s, x0 + ax + aw / 2, y0 + ay + ah / 2,
                                 x0 + bx + bw / 2, y0 + by + bh / 2,
                                 color="7DBB8A", width=5)
                    for bx, by, bw, bh in blobs:
                        shape(s, x0 + bx, y0 + by, bw, bh, fill="3C8D5A",
                              kind="oval")
            tb(s, x0 - 0.2, y0 + 3.6, 3.9, 0.55, labels[i], size=19,
               color=NAVY if show else "C9D1DB", bold=True, align="c")
            if i < 2:
                on = i < k
                shape(s, x0 + 3.55, y0 + 1.45, 0.65, 0.6,
                      fill=ORANGE if on else "E1E5EA", kind="rarrow")
        tb(s, 0.75, 6.0, 11.85, 0.6, steps_t[k], size=21, color=NAVY,
           bold=True, align="c")
        notes(s, snotes[k])
        done(s, "すみ場（%d/3）" % (k + 1))

    # 21 セクション -----------------------------------------------------------
    s = section_slide(prs, "河川の機能", "治水　／　利水",
                      "川にはどんな役割があるでしょうか。"
                      "昔から大事にされてきたのは、洪水を防ぐ「治水」と、川の水を飲み水や農業・工業に使う「利水」です。\n"
                      "1997年の河川法の改正で、これに「河川環境の整備と保全」が加わりました。"
                      "ここからは、治水と環境の関係を考えます。")
    done(s, "セクション：河川の機能")

    # 22-24 治水と環境 --------------------------------------------------------
    def axes(s):
        ox, oy, W, H = 1.6, 6.0, 6.2, 4.4
        arrow(s, ox, oy, ox + W, oy, color=TEXT, width=2)
        arrow(s, ox, oy, ox, oy - H, color=TEXT, width=2)
        tb(s, ox, oy + 0.1, W, 0.5, "治水のレベル", size=19, bold=True,
           align="c")
        tb(s, 0.75, oy - H, 0.6, H, list("環境のレベル"), size=19, bold=True,
           align="c", anchor="m", spacing=1.0)
        return ox, oy, W, H

    def P(ox, oy, W, H, pts):
        return [(ox + a * W, oy - b * H) for a, b in pts]

    charts = [
        ("環境のレベルが高く，治水のレベルが低い場合の河川整備",
         [("環境に十分考慮", GREEN, [(0.04, 0.95), (0.25, 0.85), (0.3, 0.65),
                                    (0.55, 0.6), (0.65, 0.45), (0.95, 0.38)], (0.5, 0.75)),
          ("環境への考慮無し", RED, [(0.06, 0.95), (0.1, 0.55), (0.16, 0.25),
                                   (0.3, 0.13), (0.95, 0.08)], (0.45, 0.22))],
         ["もともと自然が豊かな川",
          [("考慮無し：", {"color": RED, "bold": True}), ("治水を上げると環境が大きく下がる", {})],
          [("十分考慮：", {"color": GREEN, "bold": True}), ("下がり方をおさえられる", {})]],
         "グラフの横軸は治水のレベル（洪水に対する安全さ）、縦軸は環境のレベルです。\n"
         "もともと自然が豊かで、治水のレベルが低い川を整備する場合です。"
         "環境への考慮がないと、治水のレベルを上げるにつれて、環境は大きく下がってしまいます。"
         "環境に十分考慮すれば、下がり方をおさえることができます。"),
        ("環境のレベルが低く，治水のレベルも低い場合の河川整備",
         [("環境に十分考慮", GREEN, [(0.06, 0.1), (0.95, 0.9)], (0.18, 0.6)),
          ("環境への考慮無し", RED, [(0.06, 0.1), (0.95, 0.1)], (0.55, 0.22))],
         ["もともと環境も治水も低い川",
          [("考慮無し：", {"color": RED, "bold": True}), ("環境は低いまま", {})],
          [("十分考慮：", {"color": GREEN, "bold": True}), ("治水と一緒に環境も良くできる", {})]],
         "次は、もともと環境のレベルも治水のレベルも低い川を整備する場合です。\n"
         "環境に配慮しない整備では、環境は低いままです。"
         "十分に配慮すれば、治水のレベルを上げながら、環境も良くしていくことができます。"),
        ("自然復元などの例",
         [("自然復元など", BLUE, [(0.75, 0.1), (0.75, 0.92)], (0.78, 0.55))],
         ["治水のレベルはそのまま", [("環境のレベルだけを上げる", {"color": BLUE, "bold": True})]],
         "最後は、治水のレベルは変えずに、環境のレベルだけを上げる整備です。"
         "自然復元（川を昔の自然に近い姿に戻す取り組み）などがその例です。\n"
         "３つのグラフを比べると、同じ「川の整備」でも、環境をどれだけ考えるかで結果が大きく変わることが分かります。"),
    ]
    for cap, curves, ps, nt in charts:
        s = new_slide(prs)
        header(s, "治水と環境の関係", "（島谷，2001 より）")
        ox, oy, W, H = axes(s)
        for lab, c, pts, (lx, ly) in curves:
            poly(s, P(ox, oy, W, H, pts), color=c, width=4.5, arrow_end=True)
            tb(s, ox + lx * W, oy - ly * H - 0.25, 2.8, 0.5, lab, size=18,
               color=c, bold=True)
        tb(s, 0.6, 6.45, 8.0, 0.5, cap, size=16, color=NAVY, bold=True,
           align="c")
        panel(s, 8.6, 1.7, 4.28, 4.95, ps, size=19)
        notes(s, nt)
        done(s, "治水と環境：" + cap)

    # 25 水辺の価値 -----------------------------------------------------------
    s = new_slide(prs)
    header(s, "望ましい河川環境（水辺空間）とは!?")
    cx, cy, r = 5.0, 4.15, 1.55
    shape(s, cx - r, cy - 2.05 - r + 0.8, 2 * r, 2 * r, fill="F5B98C", alpha=0.6,
          kind="oval")
    shape(s, cx - 1.15 - r, cy + 0.35 - r + 0.3, 2 * r, 2 * r, fill="8CC7EA",
          alpha=0.6, kind="oval")
    shape(s, cx + 1.15 - r, cy + 0.35 - r + 0.3, 2 * r, 2 * r, fill="9FD3AE",
          alpha=0.6, kind="oval")
    tb(s, cx - 1.5, 1.75, 3.0, 0.6, "人とのかかわり", size=21, bold=True,
       color="A2521C", align="c")
    tb(s, cx - 3.1, 5.15, 2.0, 0.6, "水", size=26, bold=True, color=BLUE,
       align="c")
    tb(s, cx + 1.1, 5.15, 2.0, 0.6, "空間", size=26, bold=True, color=GREEN,
       align="c")
    shape(s, cx - 0.13, cy + 0.25, 0.26, 0.26, fill=RED, kind="oval")
    arrow(s, 8.4, 2.6, cx + 0.15, cy + 0.3, color=RED, width=2.5)
    shape(s, 8.45, 2.05, 3.0, 0.9, fill=WHITE, line=RED, lw=2.5, kind="rrect",
          text="水辺の価値", size=26, bold=True, color=RED)
    tb(s, 8.45, 3.3, 4.3, 2.5, ["３つが重なるところに", "水辺の価値がある"],
       size=21, color=NAVY, spacing=1.4)
    notes(s, "望ましい河川環境（水辺空間）とは何でしょうか。\n"
             "「水」（きれいで量のある水）、「空間」（生き物のすみ場になる川の形や植物）、"
             "そして「人とのかかわり」（人が近づき、親しめること）の３つが重なるところに、水辺の価値があると考えます。\n"
             "どれか１つだけがそろっていても、良い水辺とはいえません。みなさんの身近な川は、３つのうちどれが足りないか考えてみてください。")
    done(s, "水辺の価値")

    # 26 後半の目次 -----------------------------------------------------------
    s = agenda_slide(prs, 0, "後半は「いくつかの概念　ー水環境を保全するためにー」として、４つの話をします。"
                          "まずは健全な水循環、地球上にどれだけ水があるのかから見ていきます。")
    done(s, "目次1")

    # 27 地球上の水 -----------------------------------------------------------
    s = new_slide(prs)
    header(s, "健全な水循環　ー地球上の水ー")
    tb(s, 0.7, 1.45, 12, 0.7, [[("地球上の水量　およそ ", {}),
                                ("14億 km³", {"color": RED, "bold": True, "size": 30})]],
       size=24, anchor="m")
    # 全体バー
    X0, BW = 0.9, 11.6
    shape(s, X0, 2.45, BW * 0.975, 0.95, fill=BLUE, kind="rect",
          text="海水　約97.5％（40分の39）", size=22, bold=True, color=WHITE)
    shape(s, X0 + BW * 0.975, 2.45, BW * 0.025, 0.95, fill="8CC7EA", kind="rect")
    tb(s, X0 + BW - 2.2, 3.45, 2.3, 0.5, "淡水　約2.5％", size=18, bold=True,
       color=BLUE, align="r")
    # ズーム
    poly(s, [(X0 + BW * 0.975, 3.4), (X0 + BW, 3.4), (X0 + BW, 4.15), (X0, 4.15)],
         fill="E8F3FA", close=True)
    shape(s, X0, 4.15, BW * 0.76, 0.95, fill="BFE0F3", kind="rect",
          text="氷河　76％", size=22, bold=True, color=NAVY)
    shape(s, X0 + BW * 0.76, 4.15, BW * 0.23, 0.95, fill="8CC7EA", kind="rect",
          text="地下水　23％", size=20, bold=True, color=NAVY)
    shape(s, X0 + BW * 0.99, 4.15, BW * 0.01, 0.95, fill=ORANGE, kind="rect")
    # 残り
    shape(s, 0.9, 5.45, 5.6, 1.3, fill=LGRAY, kind="rrect", radius=0.1,
          text=[[("淡水湖・土壌水・天水など", {"bold": True})],
                [("全体の 0.022％", {"color": ORANGE, "bold": True, "size": 24})]],
          size=19)
    shape(s, 6.9, 5.45, 5.6, 1.3, fill="FBE3E3", line=RED, lw=2.5,
          kind="rrect", radius=0.1,
          text=[[("河川水は!?", {"bold": True})],
                [("全体の 0.0001％", {"color": RED, "bold": True, "size": 26})]],
          size=19)
    notes(s, "地球上の水は全部でおよそ14億km³あります。そのうち約97.5％、40分の39は海水です。\n"
             "残りの約2.5％が淡水ですが、その76％は氷河、23％は地下水です。"
             "湖の水、土の中の水、雨などをすべて合わせても、全体の0.022％にすぎません。\n"
             "では川の水は？　なんと全体の0.0001％しかありません。")
    done(s, "地球上の水")

    # 28 河川水の割合 ---------------------------------------------------------
    s = new_slide(prs)
    header(s, "私たちが使える水は，ほんのわずか")
    shape(s, 0.9, 1.75, 11.5, 2.3, fill=LBLUE, kind="rrect", radius=0.08)
    tb(s, 1.2, 1.9, 10.9, 0.7, "地球上の水全体に占める河川水の割合は", size=24,
       color=NAVY, align="c")
    tb(s, 1.2, 2.65, 10.9, 1.2, "100万分の1程度", size=48, color=BLUE,
       bold=True, align="c")
    shape(s, 0.9, 4.35, 11.5, 2.3, fill="FBE3E3", kind="rrect", radius=0.08)
    tb(s, 1.2, 4.5, 10.9, 0.7, "地球上の水全体のなかで人間が利用可能な水は",
       size=24, color=NAVY, align="c")
    tb(s, 1.2, 5.25, 10.9, 1.2, "１％にも満たない", size=48, color=RED,
       bold=True, align="c")
    notes(s, "地球上の水全体に対して、川の水は100万分の１程度です。"
             "そして、人間が利用できる水は、全体の１％にも満たないのです。\n"
             "私たちが毎日使っている水は、地球の水のうちの、ほんのわずかな、とても貴重な一部分だということが分かります。")
    done(s, "河川水の割合")

    # 29 水は有限 -------------------------------------------------------------
    s = new_slide(prs)
    header(s, "水は有限な存在")
    shape(s, 3.4, 1.6, 6.5, 1.1, fill=BLUE, kind="rrect", text="水は有限な存在",
          size=30, bold=True, color=WHITE)
    shape(s, 6.3, 2.8, 0.7, 0.6, fill="B8C4D0", kind="darrow")
    shape(s, 3.4, 3.5, 6.5, 1.1, fill=LBLUE, line=BLUE, lw=2.5, kind="rrect",
          text="希少価値", size=30, bold=True, color=BLUE)
    shape(s, 6.3, 4.7, 0.7, 0.6, fill="B8C4D0", kind="darrow")
    shape(s, 1.6, 5.4, 4.8, 1.1, fill=LGREEN, line=GREEN, lw=2.5, kind="rrect",
          text=[[("環境：", {"size": 22}), ("資源", {"bold": True, "size": 32,
                                                  "color": GREEN})]], size=22)
    shape(s, 6.9, 5.4, 4.8, 1.1, fill=LORANGE, line=ORANGE, lw=2.5,
          kind="rrect",
          text=[[("経済：", {"size": 22}), ("資本", {"bold": True, "size": 32,
                                                  "color": ORANGE})]], size=22)
    tb(s, 7.5, 6.55, 5.4, 0.4, "cf：宇沢弘文（2000）「社会的共通資本」",
       size=13, color=GRAY, align="r")
    notes(s, "水は限りあるものです。限りがあるから、希少価値があります。\n"
             "環境の言葉で言えば水は「資源」、経済の言葉で言えば「資本」です。"
             "経済学者の宇沢弘文は、水や大気、森林などの自然環境を、社会全体で大切に管理すべき「社会的共通資本」の一つと考えました。\n"
             "ここから、環境（エコロジー）と経済（エコノミー）の両方の目で水を見る、という次の話につながります。")
    done(s, "水は有限な存在")

    # 30 目次 ----------------------------------------------------------------
    s = agenda_slide(prs, 1, "２つ目は、水環境問題の考え方です。エコロジーとエコノミー、２つの「エコ」の関係を考えます。")
    done(s, "目次2")

    # 31-32 eco -------------------------------------------------------------
    for k in range(2):
        s = new_slide(prs)
        header(s, "eco は eco でも・・・")
        rows2 = [("logy", GREEN, LGREEN, ("環（つらなり）", "学問"), ("生態学", "環境")),
                 ("nomy", ORANGE, LORANGE, ("家（house）", "法則（law）"), ("経済学", "便益"))]
        for j, (suf, c, f, a, b) in enumerate(rows2):
            y = 1.75 + j * 2.6
            shape(s, 0.8, y, 1.9, 1.3, fill=LGRAY, kind="rrect", text="eco",
                  size=40, bold=True, color=NAVY)
            tb(s, 2.75, y, 0.5, 1.3, "-", size=40, color=GRAY, align="c",
               anchor="m")
            shape(s, 3.3, y, 2.3, 1.3, fill=f, line=c, lw=2.5, kind="rrect",
                  text=suf, size=40, bold=True, color=c)
            if k == 0:
                shape(s, 6.1, y + 0.4, 0.8, 0.55, fill="B8C4D0", kind="rarrow")
                tb(s, 7.2, y, 5.6, 1.3, [[(a[0], {"color": c, "bold": True}),
                                          ("　の　", {}),
                                          (a[1], {"color": c, "bold": True})]],
                   size=23, anchor="m")
            else:
                shape(s, 6.1, y + 0.4, 0.8, 0.55, fill="B8C4D0", kind="rarrow")
                shape(s, 7.2, y, 2.4, 1.3, fill=c, kind="rrect", text=b[0],
                      size=30, bold=True, color=WHITE)
                tb(s, 9.65, y, 0.8, 1.3, "⇒", size=34, color=GRAY, align="c",
                   anchor="m")
                shape(s, 10.5, y, 2.3, 1.3, fill=WHITE, line=c, lw=3,
                      kind="rrect", text=b[1], size=32, bold=True, color=c)
        if k == 0:
            notes(s, "エコロジーとエコノミー、どちらも「エコ」で始まります。\n"
                     "スライドでは、エコロジーを「環（つらなり）の学問」、エコノミーを「家（house）の法則（law）」と表しています。"
                     "語源をたどると、どちらもギリシャ語のオイコス（家）から来ていて、もともとは同じ根っこをもつ言葉です。")
        else:
            notes(s, "エコロジー（生態学）は「環境」を大切にする見方、エコノミー（経済学）は「便益」、つまり得になることを大切にする見方です。\n"
                     "この２つはぶつかることが多いのですが、水環境の問題では、どちらか一方ではなく両方を同時に考える必要があります。"
                     "次の図で、その関係を整理します。")
        done(s, "eco は eco でも（%d/2）" % (k + 1))

    # 33-37 中西図 ------------------------------------------------------------
    nk = [
        (32, ["縦軸：上が便益，下が費用", "横軸：右が環境保全，左が環境破壊",
              "行動をこの平面の上に置いて考える"],
         "中西準子の図です。縦軸は、上が便益（得になる）、下が費用（お金や手間がかかる）。"
         "横軸は、右が環境保全、左が環境破壊です。\n"
         "人の行動や事業は、この平面のどこかに位置づけることができます。"
         "斜線や網目の入った部分と、Ⅰ〜Ⅳの番号に注目してください。"),
        (33, [[("Ⅰ：", {"color": RED, "bold": True}), ("便益があり，環境も守られる", {})],
              "Ⅰ と Ⅱ₁：途上国フェーズ", "Ⅰ と Ⅳ₁：先進国フェーズ"],
         "右上のⅠは、得もして、環境も守られる、いちばん望ましい領域です。\n"
         "図の下に、ⅠとⅡ₁は途上国フェーズ、ⅠとⅣ₁は先進国フェーズ、と書かれています。"
         "社会の段階によって、受け入れられる行動の範囲が違う、ということを表しています。"),
        (34, [[("Ⅲ：", {"color": RED, "bold": True}), ("費用がかかり，環境も壊す", {})],
              "誰にとっても選ぶ理由がない領域"],
         "左下のⅢは、お金がかかるうえに環境も壊してしまう領域です。"
         "これはどの段階の社会でも選ぶ理由がありません。"),
        (35, [[("途上国フェーズ：", {"color": RED, "bold": True}), ("Ⅰ と Ⅱ₁", {})],
              "便益が大きければ，ある程度の環境破壊も受け入れる"],
         "途上国フェーズは、ⅠとⅡ₁です。Ⅱ₁は、環境を少し壊しても、それを上回る便益がある領域です。\n"
         "まずは生活を豊かにすることが優先される段階では、こうした行動も受け入れられる、という読み方ができます。"),
        (36, [[("先進国フェーズ：", {"color": RED, "bold": True}), ("Ⅰ と Ⅳ₁", {})],
              "費用をかけてでも，環境保全を選ぶ"],
         "先進国フェーズは、ⅠとⅣ₁です。Ⅳ₁は、お金がかかっても、それに見合う環境保全ができる領域です。\n"
         "ある程度豊かになった社会では、環境のためにお金を払う行動が選ばれるようになります。"),
    ]
    for n, ps, nt in nk:
        s = scan_slide(prs, orig, n, "Ecology と Economy", ps, nt)
        done(s, "Ecology と Economy（元%d）" % n)

    # 38 目次 ----------------------------------------------------------------
    s = agenda_slide(prs, 2, "３つ目は、農業・農村の水環境保全です。いま見た図を、農業・農村に当てはめて考えます。")
    done(s, "目次3")

    # 39-43 農業版 -------------------------------------------------------------
    ak = [
        (38, ["縦軸：地域環境（上が便益，下が費用）", "横軸：地球環境（右が保全，左が破壊）",
              "中西の図を農業・農村に当てはめたもの"],
         "前の図を、農業・農村に当てはめて書きかえたものです。"
         "縦軸は地域環境で、上が地域にとっての便益、下が費用です。横軸は地球環境で、右が保全、左が破壊です。"),
        (39, ["Ⅰ と Ⅱ₁：農業生産フェーズ", "Ⅰ と Ⅳ₁：農村環境フェーズ"],
         "途上国・先進国のかわりに、ⅠとⅡ₁を「農業生産フェーズ」、ⅠとⅣ₁を「農村環境フェーズ」と呼んでいます。"),
        (40, [[("農業生産フェーズ", {"color": BLUE, "bold": True})],
              "食料をつくる便益を優先する段階"],
         "農業生産フェーズは、食料をたくさんつくるという便益を優先する段階です。"
         "多少の環境への負担があっても、それを上回る便益があれば受け入れられてきた、という読み方ができます。"),
        (41, [[("農村環境フェーズ", {"color": BLUE, "bold": True})],
              "費用をかけてでも，水や生き物などの環境を守る段階"],
         "農村環境フェーズは、費用をかけてでも、水質や生き物などの環境を守ることを重視する段階です。"
         "いまの日本の農業・農村は、こちらに向かっているといえます。"),
        (42, [[("Ⅳ₁", {"color": BLUE, "bold": True}), ("：費用はかかるが環境を良くする", {})],
              [("需要がある!!", {"color": BLUE, "bold": True})],
              "研究の対象，そして仕事になる!?"],
         "色をつけたⅣ₁、つまりお金はかかるけれど環境を良くする取り組みには、これから社会の需要があります。\n"
         "ここが研究のテーマになり、みなさんの将来の仕事になるかもしれません。"),
    ]
    for n, ps, nt in ak:
        s = scan_slide(prs, orig, n, "農業・農村の水環境保全", ps, nt)
        done(s, "農業・農村の水環境保全（元%d）" % n)

    # 44 目次 ----------------------------------------------------------------
    s = agenda_slide(prs, 3, "最後は、水質環境を保全するための３つの策です。")
    done(s, "目次4")

    # 45-49 ピラミッド ---------------------------------------------------------
    def pyramid(s, red=False, hl=False, circle=(), fill_top=False):
        L, R, T, B = 3.3, 10.0, 1.55, 6.0
        cxp = (L + R) / 2
        hh = (B - T) / 3

        def xat(y, side):
            f = (y - T) / (B - T)
            return cxp + side * f * (R - L) / 2

        lc = RED if red else NAVY
        for i in range(3):
            y0, y1 = T + i * hh, T + (i + 1) * hh
            if i == 0:
                pts = [(cxp, y0), (xat(y1, 1), y1), (xat(y1, -1), y1)]
            else:
                pts = [(xat(y0, -1), y0), (xat(y0, 1), y0), (xat(y1, 1), y1),
                       (xat(y1, -1), y1)]
            fc = RED if (i == 0 and fill_top) else WHITE
            poly(s, pts, color=lc, width=2.5, fill=fc, close=True)
        words = [("規制", "をかける"), ("技術", "を開発する"), ("意識", "を変える")]
        left = ["行政", "企業・専門家", "一般市民"]
        right = ["規範的手法", "経済・技術的手法", "教育的手法"]
        for i in range(3):
            y = T + i * hh
            cy = y + hh * (0.66 if i == 0 else 0.5)
            kc = RED if hl else NAVY
            sc = TEXT
            if i == 0 and fill_top:
                kc = sc = WHITE
            tb(s, cxp - 1.4, cy - 0.5, 2.8, 0.95,
               [[(words[i][0], {"size": 26, "bold": True, "color": kc})],
                [(words[i][1], {"size": 14, "color": sc})]],
               align="c", anchor="m", spacing=1.0)
            tb(s, 0.4, cy - 0.3, xat(cy, -1) - 0.65, 0.6, left[i], size=21,
               align="r", anchor="m", bold=True)
            tb(s, xat(cy, 1) + 0.25, cy - 0.3, 3.0, 0.6, right[i], size=19,
               anchor="m", color=GRAY, bold=True)
            if i in circle:
                shape(s, cxp - 0.65, cy - 0.47, 1.3, 0.62, line=RED if not (i == 0 and fill_top) else WHITE,
                      lw=2.5, kind="oval")
        tb(s, 9.2, 1.45, 3.7, 0.5, "（丸山（2005）を改変）", size=13, color=GRAY,
           align="r")
        return L, R, T, B

    # 45
    s = new_slide(prs)
    header(s, "水質環境を保全する３つの策")
    pyramid(s)
    notes(s, "水質環境を守るための３つの策を、ピラミッドで表しています。\n"
             "いちばん上は、行政が「規制をかける」こと（規範的手法）。ルールで決めて守らせる方法です。\n"
             "まん中は、企業や専門家が「技術を開発する」こと（経済・技術的手法）。汚れを減らす技術や、お金の仕組みで解決する方法です。\n"
             "いちばん下は、一般市民が「意識を変える」こと（教育的手法）。一人ひとりの行動を変える方法です。")
    done(s, "３つの策（1/5）")
    # 46
    s = new_slide(prs)
    header(s, "水質環境を保全する３つの策")
    L, R, T, B = pyramid(s)
    shape(s, 0.5, 6.15, 12.4, 0.75, fill=YELLOW, kind="rrect", radius=0.3,
          text=[[("ルール・システムの異なる", {}), ("各階各層", {"color": RED, "bold": True}),
                 ("が，それぞれの", {}), ("得意な点・分野", {"color": RED, "bold": True}),
                 ("を生かして，互いに", {}), ("尊重", {"color": RED, "bold": True}),
                 ("しあいながら", {}), ("推進", {"color": RED, "bold": True}),
                 ("：重要", {"bold": True})]], size=17)
    notes(s, "大切なのは、どれか１つの方法だけに頼るのではないということです。\n"
             "ルールや仕組みの違う各階層が、それぞれ得意な分野を生かして、互いに尊重し合いながら進めることが重要です。"
             "規制だけ、技術だけ、意識だけでは、水環境は守れません。")
    done(s, "３つの策（2/5）")
    # 47
    s = new_slide(prs)
    header(s, "農業と水質の問題を考える")
    pyramid(s, hl=True, circle=(2,))
    shape(s, 4.55, 6.2, 4.2, 0.6, fill=WHITE, line=RED, lw=2, kind="rect",
          text="環境教育・生涯学習", size=20, bold=True, color=RED)
    notes(s, "これを農業と水質の問題に当てはめます。３つの策はどれも必要ですが、ピラミッドの土台にあたるのは一般市民の意識です。\n"
             "その意識を変えていくのが、学校での環境教育や、大人になってからも学び続ける生涯学習です。")
    done(s, "３つの策（3/5）")
    # 48
    s = new_slide(prs)
    header(s, "農業と水質の問題を考える")
    pyramid(s, hl=True)
    shape(s, 0.5, 6.2, 6.1, 0.6, fill=WHITE, line=RED, lw=2, kind="rect",
          text=[[("NN整備事業：", {"bold": True}),
                 ("アウトリーチ活動が不足!?", {"color": RED, "bold": True})]], size=17)
    shape(s, 6.75, 6.2, 6.1, 0.6, fill=RED, kind="rect",
          text=[[("説明責任の重要性 ⇒ 一般市民を味方に！", {"bold": True})]],
          size=17, color=WHITE)
    notes(s, "事業を進める側が、何のために何をしているのかを市民に届ける活動を「アウトリーチ」といいます。"
             "スライドでは、ある整備事業について、この活動が足りないのではないか、と問いかけています。\n"
             "きちんと説明する責任（説明責任）を果たして、一般市民に味方になってもらうことが大切です。")
    done(s, "３つの策（4/5）")
    # 49
    s = new_slide(prs)
    header(s, "農業と水質の問題を考える")
    pyramid(s, red=True, hl=True, circle=(0, 1, 2), fill_top=True)
    shape(s, 4.55, 6.2, 4.2, 0.6, fill=WHITE, line=RED, lw=2, kind="rect",
          text="環境教育・生涯学習", size=20, bold=True, color=RED)
    shape(s, 0.75, 2.4, 0.75, 3.9, fill="F4B6B6", kind="uarrow")
    shape(s, 0.35, 3.55, 1.55, 1.2, fill="F4B6B6", line=RED, lw=2, kind="oval",
          text=["“学”の", "領域"], size=17, bold=True, color=RED)
    tb(s, 0.45, 1.5, 5.0, 0.55, "“官学”連携の重要性", size=21, color=RED,
       bold=True)
    notes(s, "最後に、大学や研究者、つまり「学」の役割です。\n"
             "学は、ピラミッドの下の環境教育から、技術開発、そして行政の規制づくりまで、すべての段にかかわることができます。"
             "とくに行政と大学が協力する「官学連携」が重要です。\n"
             "前半で見た「需要がある」領域と合わせて、みなさん自身がこのピラミッドのどこで役に立てるか、考えてみてください。")
    done(s, "３つの策（5/5）")

    prs.save(out)
    if notes_md:
        with open(notes_md, "w", encoding="utf-8") as f:
            f.write("# 河川生態系と考え方　発表者ノート一覧\n\n")
            f.write("pptx の各スライドのノート欄と同じ文面です（build_river_ecosystem_deck.py が出力）。\n\n")
            for n, t, body in allnotes:
                f.write("## %d. %s\n\n%s\n\n" % (n, t, body.replace("\n", "\n\n")))
    print("slides:", len(prs.slides))


if __name__ == "__main__":
    build(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
