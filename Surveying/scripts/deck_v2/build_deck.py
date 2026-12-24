# -*- coding: utf-8 -*-
"""
1 枚 1 ファイルの仕様 JSON（spec/slides/*.json）から、python-pptx で講義スライドを組み立てる。

使い方:
  python scripts/deck_v2/build_deck.py --deck "<デッキのディレクトリ>" [--out <pptx>] [--no-bridge] [--strict]

- 並び順は <デッキ>/spec/deck.json の order。出力の既定は <デッキ>/slides.pptx。
- 数式画像: <デッキ>/assets/formulas/manifest.json を tex の SHA-1 先頭 16 桁で引く。
- 図: <デッキ>/assets/figures/<図ID>.png。無ければ破線の枠（図 ID と brief の先頭）を描く。
- deck.json の rules.notes_kanpe が true の回は、notes（文字列の配列）を 1 行 1 段落のカンペとして
  発表者ノートに書き、ノートのページを A4 縦（上にスライド、下にカンペ）にする。
- PowerPoint（COM）は使わない。書き出しは pptx_export_safe.ps1 で別に行う。
- 終わりに、欠けている図・数式と、文字があふれるおそれのある枚を標準出力に出す。
  --strict のときは欠けがあれば終了コード 1。
"""
import argparse
import hashlib
import json
import os
import re
import sys

from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.dml import MSO_LINE_DASH_STYLE
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE, PP_PLACEHOLDER
from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from deck_text import (COLOR_TAGS, chars_w, line_runs, parse_tags,  # noqa: E402
                       strip_tags, wrap)
from deck_tex import estimate_ex  # noqa: E402

try:
    from PIL import Image
except ImportError:
    Image = None

# ---------------------------------------------------------------- 色・書体・寸法
BLUE, ORANGE, GREEN, MAGENTA = "0B5FA5", "D9480F", "2B8A3E", "C2255C"
TEXT, MUTED, RULE, FACE = "1F2933", "6B7280", "D0D5DB", "F3F5F7"
WHITE = "FFFFFF"
HEAD_FILL = "E3EAF2"     # 表の見出し行（淡い青灰）
HILITE = "FFF4D6"        # 表の強調（淡い黄）
DONE_FILL = "E5E7EB"     # 済んだ節のチップ
LINE_MID = "9AA5B1"      # 表の上下の線など
ARROW_FILL = "B8C2CC"
CARD_COLORS = {"k": BLUE, "t": ORANGE, "l": GREEN, "e": MAGENTA, "g": "6B7280"}

FONT = "BIZ UDPゴシック"
MATH_FONT = "Cambria Math"
MONO_FONT = "Consolas"

SW, SH = 13.333, 7.5
X0, X1 = 0.6, 12.73
BW = X1 - X0
TITLE_Y, TITLE_H = 0.46, 0.96
RULE_Y = 1.48
BODY_Y0 = 1.64
BODY_Y1_BRIDGE = 6.48
BODY_Y1_NOBRIDGE = 6.88
BRIDGE_Y, BRIDGE_H = 6.6, 0.44
FOOT_Y = 7.1

TITLE_PT, BODY_PT, MIN_PT = 34, 28, 20
LS = 1.2          # 行送り（文字の大きさに対する倍率。固定値で指定する）
SAFE = 0.04       # 折り返し幅の余裕（インチ）

# 数式の大きさ（pt 換算）
FPT = {"L": 38, "M": 30, "S": 24}
# 図の枠（幅, 高さ）インチ
BOX = {"wide": (12.1, 4.9), "side": (7.4, 4.9), "half": (5.6, 4.9), "col2": (5.7, 2.8),
       "col3": (3.7, 2.4), "cover": (6.4, 7.5), "door": (5.0, 5.0)}

SCALES = (1.0, 0.94, 0.88, 0.82, 0.76, 0.7)


# ---------------------------------------------------------------- 低水準の描画
def _in(v):
    return Emu(int(round(v * 914400)))


def _rgb(hexs):
    return RGBColor.from_string(hexs)


def _drop_style(shape):
    st = shape._element.find(qn("p:style"))
    if st is not None:
        shape._element.remove(st)


def add_rect(sl, x, y, w, h, fill=None, line=None, lw=0.75, dash=False, kind="rect", radius=0.1):
    shp_type = {"rect": MSO_SHAPE.RECTANGLE, "round": MSO_SHAPE.ROUNDED_RECTANGLE,
                "oval": MSO_SHAPE.OVAL, "arrow": MSO_SHAPE.RIGHT_ARROW}[kind]
    shp = sl.shapes.add_shape(shp_type, _in(x), _in(y), _in(w), _in(h))
    _drop_style(shp)
    if kind == "round":
        shp.adjustments[0] = radius
    if fill:
        shp.fill.solid()
        shp.fill.fore_color.rgb = _rgb(fill)
    else:
        shp.fill.background()
    if line:
        shp.line.color.rgb = _rgb(line)
        shp.line.width = Pt(lw)
        if dash:
            shp.line.dash_style = MSO_LINE_DASH_STYLE.DASH
    else:
        shp.line.fill.background()
    return shp


def add_line(sl, x1, y1, x2, y2, color=RULE, lw=0.75):
    c = sl.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, _in(x1), _in(y1), _in(x2), _in(y2))
    _drop_style(c)
    c.line.color.rgb = _rgb(color)
    c.line.width = Pt(lw)
    return c


def set_run(run, text, st, pt, base_color=TEXT):
    """run に書式を付ける。a:latin と a:ea の両方に書体を入れる。"""
    run.text = text
    rPr = run._r.get_or_add_rPr()
    for ch in list(rPr):
        rPr.remove(ch)
    rPr.set("lang", "ja-JP")
    rPr.set("altLang", "en-US")
    rPr.set("sz", str(int(round(pt * 100))))
    rPr.set("b", "1" if st.bold else "0")
    rPr.set("i", "1" if st.italic else "0")
    if st.script == "sub":
        rPr.set("baseline", "-25000")
    elif st.script == "sup":
        rPr.set("baseline", "30000")
    sf = etree.SubElement(rPr, qn("a:solidFill"))
    etree.SubElement(sf, qn("a:srgbClr")).set("val", st.color or base_color)
    face = MATH_FONT if (st.italic or st.face == "math") else FONT
    etree.SubElement(rPr, qn("a:latin")).set("typeface", face)
    etree.SubElement(rPr, qn("a:ea")).set("typeface", face)


def _frame(tb, anchor="t"):
    tf = tb.text_frame
    tf.word_wrap = True
    tf.auto_size = MSO_AUTO_SIZE.NONE
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = {"t": MSO_ANCHOR.TOP, "m": MSO_ANCHOR.MIDDLE, "b": MSO_ANCHOR.BOTTOM}[anchor]
    return tf


ALIGN = {"l": PP_ALIGN.LEFT, "c": PP_ALIGN.CENTER, "r": PP_ALIGN.RIGHT}


def add_lines_box(sl, x, y, w, h, lines, pt, align="l", ls=LS, anchor="t"):
    """折り返し済みの行を 1 段落（行の間は a:br）で置く。"""
    tb = sl.shapes.add_textbox(_in(x), _in(y), _in(w), _in(h))
    tf = _frame(tb, anchor)
    p = tf.paragraphs[0]
    p.alignment = ALIGN[align]
    p.line_spacing = Pt(pt * ls)
    p.space_before = Pt(0)
    p.space_after = Pt(0)
    for i, line in enumerate(lines):
        if i:
            p.add_line_break()
        for text, st in line_runs(line):
            set_run(p.add_run(), text, st, pt)
    return tb


# ---------------------------------------------------------------- 部品（幅 w・高さ h・ok を持つ）
class Text:
    """タグ付き文字列。幅 w に折り返し、収まらなければ min_pt まで小さくする。"""

    def __init__(self, text, w, pt, bold=False, color=None, align="l", ls=LS, min_pt=None,
                 max_lines=None, max_h=None):
        self.segs = parse_tags(text, bold, color or TEXT)
        self.align, self.ls, self.maxw = align, ls, w
        pt = int(round(pt))
        min_pt = pt if min_pt is None else min(pt, int(round(min_pt)))
        sizes = list(range(pt, min_pt - 1, -1 if pt - min_pt <= 4 else -2))
        if sizes[-1] != min_pt:
            sizes.append(min_pt)
        res = None
        for p in sizes:
            lines = wrap(self.segs, w - SAFE, p)
            lw = max([chars_w(l, p) for l in lines] + [0.0])
            h = len(lines) * p * ls / 72.0
            ok = (lw <= w - SAFE + 1e-6 and (max_lines is None or len(lines) <= max_lines)
                  and (max_h is None or h <= max_h + 1e-6))
            res = (p, lines, lw, h, ok)
            if ok:
                break
        self.pt, self.lines, self.w, self.h, self.ok = res
        self.line_h = self.pt * ls / 72.0

    def draw(self, sl, x, y):
        # 枠は文字幅より 0.1 in 広くとり、揃えの側に余りを出す（文字の位置は x〜x+w のまま）
        dx = {"l": 0.0, "c": 0.05, "r": 0.1}[self.align]
        add_lines_box(sl, x - dx, y, self.w + 0.1, self.h, self.lines, self.pt, self.align, self.ls)


def text_pref(text, w, pt, min_pt, max_lines=1, **kw):
    """まず max_lines 行に収まる大きさを探し、だめなら pt のまま折り返す。"""
    t = Text(text, w, pt, min_pt=min_pt, max_lines=max_lines, **kw)
    if t.ok:
        return t
    return Text(text, w, pt, min_pt=min_pt, **kw)


class Formula:
    """数式画像（無ければ仮の枠）。pt は本文の大きさ換算。"""

    def __init__(self, ctx, tex, pt, max_w=None, max_h=None, min_scale=0.0):
        self.ctx, self.tex = ctx, tex
        self.path, wex, hex_ = ctx.formula_info(tex)
        w, h = wex * 0.5 * pt / 72.0, hex_ * 0.5 * pt / 72.0
        s = 1.0
        if max_w and w > max_w:
            s = max_w / w
        if max_h and h * s > max_h:
            s = max_h / h
        self.scale = s
        self.w, self.h = w * s, h * s
        self.ok = s >= min_scale - 1e-6

    def draw(self, sl, x, y):
        if self.path:
            sl.shapes.add_picture(self.path, _in(x), _in(y), _in(self.w), _in(self.h))
            return
        add_rect(sl, x, y, self.w, self.h, line=LINE_MID, lw=0.75, dash=True)
        n = max(1, len(self.tex))
        pt = 14.0
        while pt > 6 and (n * 0.55 * pt / 72.0 / max(self.w - 0.1, 0.1) + 1) * pt * 1.2 / 72.0 > self.h:
            pt -= 1
        tb = sl.shapes.add_textbox(_in(x), _in(y), _in(self.w), _in(self.h))
        tf = _frame(tb, "m")
        p = tf.paragraphs[0]
        r = p.add_run()
        r.text = self.tex
        r.font.size = Pt(pt)
        r.font.name = MONO_FONT
        r.font.color.rgb = _rgb(MUTED)


class FigureBlock:
    """図。画像があれば枠に収まる大きさ（縦横比を保つ）、無ければ枠そのもの。"""

    def __init__(self, ctx, fig, w, h, halign="c", valign="c"):
        self.ctx, self.fig = ctx, fig
        self.path = ctx.figure_path(fig)
        self.box_w, self.box_h = w, h
        self.halign, self.valign = halign, valign
        if self.path and Image is not None:
            with Image.open(self.path) as im:
                pw, ph = im.size
            s = min(w / pw, h / ph)
            self.w, self.h = pw * s, ph * s
        else:
            self.w, self.h = w, h
        self.ok = True

    def draw(self, sl, x, y):
        if self.path:
            sl.shapes.add_picture(self.path, _in(x), _in(y), _in(self.w), _in(self.h))
            return
        add_rect(sl, x, y, self.w, self.h, fill="FAFBFC", line=LINE_MID, lw=1.0, dash=True)
        fid = self.fig.get("id", "?")
        brief = strip_tags(self.fig.get("brief", ""))[:40]
        t = Text("図 " + fid, max(self.w - 0.4, 0.5), 14, bold=True, color=MUTED, align="c")
        b = Text(brief, max(self.w - 0.4, 0.5), 14, color=MUTED, align="c") if brief else None
        hh = t.h + (0.08 + b.h if b else 0)
        yy = y + (self.h - hh) / 2
        t.draw(sl, x + (self.w - t.w) / 2, yy)
        if b:
            b.draw(sl, x + (self.w - b.w) / 2, yy + t.h + 0.08)


def fig_block(ctx, fig, max_w=None, max_h=None, halign="c"):
    """枠名の寸法を基準に、max_w・max_h に収まるよう等比で縮めた図。"""
    bw, bh = BOX.get(fig.get("box", "wide"), BOX["wide"])
    s = 1.0
    if max_w:
        s = min(s, max_w / bw)
    if max_h:
        s = min(s, max_h / bh)
    return FigureBlock(ctx, fig, bw * s, bh * s, halign=halign)


MARK_RE = re.compile(r"^((?:<[^>]+>)*)([①-⑳]|\(\d+\)|（\d+）)\s*")


def split_marker(s):
    """「① 本文」「(1) 本文」を (番号, 本文) に分ける。番号が無ければ None。"""
    m = MARK_RE.match(s or "")
    if not m:
        return None
    return m.group(1) + m.group(2), s[m.end():]


class Bullets:
    """箇条書き。行頭に色の点。①や (1) で始まる文は番号をぶら下げ、2 行目以降を本文の頭にそろえる。"""

    def __init__(self, items, w, pt, gap=0.16, color=None, marker=BLUE, min_pt=None):
        self.rows = []
        self.gap = gap
        self.marker = marker
        for s in items:
            sp = split_marker(s)
            if sp:
                mk = Text(sp[0], 1.5, pt, color=color)
                ind = mk.w + 0.14 * pt / 24.0
                t = Text(sp[1], w - ind, pt, color=color, min_pt=min_pt)
                if t.pt != mk.pt:
                    mk = Text(sp[0], 1.5, t.pt, color=color)
            else:
                mk = None
                ind = 0.42 * pt / 28.0
                t = Text(s, w - ind, pt, color=color, min_pt=min_pt)
            self.rows.append((t, ind, mk))
        self.h = sum(t.h for t, _, _ in self.rows) + gap * max(0, len(self.rows) - 1)
        self.w = max([ind + t.w for t, ind, _ in self.rows] + [0.0])
        self.ok = all(t.ok for t, _, _ in self.rows)

    def draw(self, sl, x, y):
        for t, ind, mk in self.rows:
            if mk is not None:
                mk.draw(sl, x, y)
            else:
                d = 0.13 * t.pt / 28.0
                cy = y + t.line_h * 0.55
                add_rect(sl, x + 0.04, cy - d / 2, d, d, fill=self.marker, kind="oval")
            t.draw(sl, x + ind, y)
            y += t.h + self.gap


class Legend:
    """記号の凡例: 左に記号の数式画像、右に説明。淡い面に載せる。"""
    PAD, COLGAP, ROWGAP = 0.22, 0.35, 0.12

    def __init__(self, ctx, items, w, sym_pt=24, txt_pt=24, min_txt=22):
        forms = [Formula(ctx, it.get("tex", ""), sym_pt) for it in items]
        symw = max([f.w for f in forms] + [0.3])
        cap = w * 0.58
        if symw > cap:
            forms = [Formula(ctx, it.get("tex", ""), sym_pt * cap / symw) for it in items]
            symw = max(f.w for f in forms)
        tw = w - 2 * self.PAD - symw - self.COLGAP
        texts = [text_pref(it.get("text", ""), tw, txt_pt, min_txt) for it in items]
        self.rows = list(zip(forms, texts))
        self.symw = symw
        self.row_h = [max(f.h, t.h) for f, t in self.rows]
        self.h = 2 * self.PAD + sum(self.row_h) + self.ROWGAP * max(0, len(self.rows) - 1)
        self.w = 2 * self.PAD + symw + self.COLGAP + max([t.w for t in texts] + [0.0])
        self.ok = all(t.ok for t in texts) and tw > 1.0

    def draw(self, sl, x, y):
        add_rect(sl, x, y, self.w, self.h, fill=FACE)
        yy = y + self.PAD
        for (f, t), rh in zip(self.rows, self.row_h):
            f.draw(sl, x + self.PAD, yy + (rh - f.h) / 2)
            t.draw(sl, x + self.PAD + self.symw + self.COLGAP, yy + (rh - t.h) / 2)
            yy += rh + self.ROWGAP


def tight(s, big, small, rate):
    """縮尺 s が下がるほど余白を詰める（big → small）。"""
    return max(small, big - (1.0 - s) * rate)


class Given:
    """演習の与条件: ラベル | 値（文字または数式）の 2 列。"""
    COLGAP = 0.4

    def __init__(self, ctx, items, w, pt=24, s=1.0):
        self.PAD = tight(s, 0.24, 0.12, 0.4)
        self.ROWGAP = tight(s, 0.12, 0.04, 0.3)
        labels = [Text(it.get("label", ""), w * 0.45, max(MIN_PT, pt - 2), bold=True, color=MUTED,
                       min_pt=MIN_PT) for it in items]
        lw = max([t.w for t in labels] + [0.5])
        vw = w - 2 * self.PAD - lw - self.COLGAP
        vals = []
        for it in items:
            if it.get("tex"):
                vals.append(Formula(ctx, it["tex"], pt, max_w=vw))
            else:
                vals.append(text_pref(it.get("value", ""), vw, pt, 20))
        self.rows = list(zip(labels, vals))
        self.lw = lw
        self.row_h = [max(a.h, b.h) for a, b in self.rows]
        self.h = 2 * self.PAD + sum(self.row_h) + self.ROWGAP * max(0, len(self.rows) - 1)
        self.w = 2 * self.PAD + lw + self.COLGAP + max([v.w for v in vals] + [0.0])
        self.ok = all(getattr(v, "ok", True) for v in vals) and all(t.ok for t in labels)

    def draw(self, sl, x, y):
        add_rect(sl, x, y, self.w, self.h, fill=FACE)
        yy = y + self.PAD
        for (a, b), rh in zip(self.rows, self.row_h):
            a.draw(sl, x + self.PAD, yy + (rh - a.h) / 2)
            b.draw(sl, x + self.PAD + self.lw + self.COLGAP, yy + (rh - b.h) / 2)
            yy += rh + self.ROWGAP


class Table:
    """図形で描く表（セルに数式画像を置ける）。"""
    HPAD = 0.2

    def __init__(self, ctx, tbl, max_w, max_h=None, pt=24, min_pt=20):
        self.ctx = ctx
        self.cols = tbl.get("columns", [])
        self.rows = tbl.get("rows", [])
        nc = len(self.cols)
        al = list(tbl.get("align") or [])
        self.align = (al + ["l"] * nc)[:nc]
        self.hl_rows = set(tbl.get("highlight_rows") or [])
        self.hl_cells = set(tuple(c) for c in (tbl.get("highlight_cells") or []))
        self.total = bool(tbl.get("total_row"))
        pt = int(round(pt))
        min_pt = min(pt, int(round(min_pt)))
        res = None
        for p in range(pt, min_pt - 1, -1):
            for vpad in (0.1, 0.07, 0.045, 0.025):
                r = self._measure(p, vpad, None)
                fits_w = sum(r[0]) <= max_w + 1e-6
                fits_h = max_h is None or r[3] <= max_h + 1e-6
                res = r + (p, vpad)
                if fits_w and fits_h:
                    break
            if fits_w and fits_h:
                break
        colw, row_h, cells, total_h, p, vpad = res
        self.ok = True
        self.wrapped = False   # 幅が足りず、セルの中で折り返したか
        if sum(colw) > max_w + 1e-6:
            # 最小の大きさでも幅が足りない: 列幅を比で縮め、セル内で折り返す
            k = max_w / sum(colw)
            colw = [c * k for c in colw]
            colw, row_h, cells, total_h = self._measure(p, vpad, colw)
            self.wrapped = True
            self.ok = all(getattr(c, "ok", True) for row in cells for c in row if c is not None)
        else:
            extra = max_w - sum(colw)
            add = min(extra, sum(colw) * 0.3, 0.5 * nc)
            colw = [c + add / nc for c in colw]
        if max_h is not None and total_h > max_h + 1e-6:
            self.ok = False
        self.pt, self.vpad = p, vpad
        self.colw, self.row_h, self.cells = colw, row_h, cells
        self.w, self.h = sum(colw), total_h

    def _cell(self, c, p, bold, w):
        width = w - 2 * self.HPAD if w else 30.0
        if isinstance(c, dict) and c.get("tex"):
            return Formula(self.ctx, c["tex"], p, max_w=width if w else None)
        if isinstance(c, dict):
            col = c.get("color")
            col = COLOR_TAGS.get(col, CARD_COLORS.get(col, col)) if col else None
            text = c.get("text", "")
        else:
            col, text = None, str(c)
        if not text:
            return None
        return Text(text, width, p, bold=bold, color=col, min_pt=p)

    def _measure(self, p, vpad, colw):
        nc = len(self.cols)
        grid = []
        head = [self._cell(c, p, True, colw[i] if colw else None) for i, c in enumerate(self.cols)]
        grid.append(head)
        for ri, row in enumerate(self.rows):
            row = (list(row) + [""] * nc)[:nc]
            grid.append([self._cell(c, p, (ri, ci) in self.hl_cells, colw[ci] if colw else None)
                         for ci, c in enumerate(row)])
        if colw is None:
            colw = []
            for ci in range(nc):
                m = max([g[ci].w for g in grid if g[ci] is not None] + [0.3])
                colw.append(m + 2 * self.HPAD)
        line_h = p * LS / 72.0
        row_h = [max([g.h for g in r if g is not None] + [line_h]) + 2 * vpad for r in grid]
        return colw, row_h, grid, sum(row_h)

    def draw(self, sl, x, y):
        W = self.w
        ys = [y]
        for h in self.row_h:
            ys.append(ys[-1] + h)
        xs = [x]
        for w in self.colw:
            xs.append(xs[-1] + w)
        add_rect(sl, x, y, W, self.row_h[0], fill=HEAD_FILL)
        for r in self.hl_rows:
            if 0 <= r < len(self.rows):
                add_rect(sl, x, ys[r + 1], W, self.row_h[r + 1], fill=HILITE)
        for r, c in self.hl_cells:
            if 0 <= r < len(self.rows) and 0 <= c < len(self.cols):
                add_rect(sl, xs[c], ys[r + 1], self.colw[c], self.row_h[r + 1], fill=HILITE)
        add_line(sl, x, y, x + W, y, LINE_MID, 1.0)
        add_line(sl, x, ys[1], x + W, ys[1], MUTED, 1.25)
        for i in range(2, len(ys) - 1):
            if self.total and i == len(ys) - 2:
                add_line(sl, x, ys[i], x + W, ys[i], TEXT, 2.0)
            else:
                add_line(sl, x, ys[i], x + W, ys[i], RULE, 0.75)
        add_line(sl, x, ys[-1], x + W, ys[-1], LINE_MID, 1.0)
        for ri, row in enumerate(self.cells):
            for ci, c in enumerate(row):
                if c is None:
                    continue
                a = self.align[ci]
                if a == "c":
                    cx = xs[ci] + (self.colw[ci] - c.w) / 2
                elif a == "r":
                    cx = xs[ci + 1] - self.HPAD - c.w
                else:
                    cx = xs[ci] + self.HPAD
                c.draw(sl, cx, ys[ri] + (self.row_h[ri] - c.h) / 2)


class Custom:
    """幅・高さ・描画関数だけの部品。"""

    def __init__(self, w, h, fn, ok=True):
        self.w, self.h, self.fn, self.ok = w, h, fn, ok

    def draw(self, sl, x, y):
        self.fn(sl, x, y)


class Stack:
    """縦に積む部品の列。gap は直前の部品との間隔。"""

    def __init__(self):
        self.e = []

    def add(self, blk, gap=0.0, align="l"):
        if blk is not None:
            self.e.append((blk, gap if self.e else 0.0, align))
        return blk

    @property
    def h(self):
        return sum(g + b.h for b, g, _ in self.e)

    @property
    def w(self):
        return max([b.w for b, _, _ in self.e] + [0.0])

    @property
    def ok(self):
        return all(getattr(b, "ok", True) for b, _, _ in self.e)

    def draw(self, sl, x, y, w=None):
        w = self.w if w is None else w
        for b, g, a in self.e:
            y += g
            bx = x if a == "l" else (x + (w - b.w) / 2 if a == "c" else x + w - b.w)
            b.draw(sl, bx, y)
            y += b.h
        return y


def fit(build, avail, scales=SCALES):
    """build(s) が返す Stack が avail に収まる最大の s を探す。"""
    st = None
    for s in scales:
        st = build(s)
        if st.h <= avail + 1e-6 and st.ok:
            return st, True
    return st, False


def fpt(f, s=1.0):
    return FPT.get(f.get("size", "M"), FPT["M"]) * s


# ---------------------------------------------------------------- デッキ全体の文脈
class Ctx:
    def __init__(self, deck_dir, bridge=True):
        self.deck_dir = deck_dir
        self.bridge = bridge
        with open(os.path.join(deck_dir, "spec", "deck.json"), encoding="utf-8-sig") as f:
            self.deck = json.load(f)
        self.sections = self.deck.get("sections", [])
        self.fdir = os.path.join(deck_dir, "assets", "formulas")
        self.gdir = os.path.join(deck_dir, "assets", "figures")
        self.manifest = {}
        mp = os.path.join(self.fdir, "manifest.json")
        if os.path.exists(mp):
            with open(mp, encoding="utf-8-sig") as f:
                self.manifest = json.load(f)
        self.missing_tex = {}
        self.missing_fig = {}
        self.risks = []
        self.sid = ""

    def risk(self, msg):
        self.risks.append((self.sid, msg))

    def formula_info(self, tex):
        h = hashlib.sha1(tex.encode("utf-8")).hexdigest()[:16]
        ent = self.manifest.get(h)
        if ent:
            path = os.path.join(self.fdir, ent.get("file") or h + ".png")
            if os.path.exists(path) and ent.get("width_ex") and ent.get("height_ex"):
                return path, float(ent["width_ex"]), float(ent["height_ex"])
        path = os.path.join(self.fdir, h + ".png")
        if os.path.exists(path) and Image is not None:
            with Image.open(path) as im:
                pw, ph = im.size
            return path, pw / 60.0, ph / 60.0
        self.missing_tex.setdefault(h, (self.sid, tex))
        we, he = estimate_ex(tex)
        return None, we, he

    def figure_path(self, fig):
        fid = fig.get("id", "")
        path = os.path.join(self.gdir, fid + ".png")
        if fid and os.path.exists(path):
            return path
        self.missing_fig.setdefault(fid, (self.sid, strip_tags(fig.get("brief", ""))[:40]))
        return None

    def section(self, no):
        for s in self.sections:
            if s.get("no") == no:
                return s
        return {"no": no, "name": "", "chip": None}

    def section_tag(self, no):
        s = self.section(no)
        name = s.get("name", "")
        return f"{no}　{name}" if isinstance(no, int) and 1 <= no <= 9 else name


# ---------------------------------------------------------------- 共通の骨組み
def is_question(text):
    """問いの形（「〜か」「？」で終わる）かどうか。"""
    t = strip_tags(text or "").strip().rstrip("。")
    return t.endswith(("か", "？", "?"))


def bridge_shown(ctx, spec):
    """「次の問い」の帯を出すのは、bridge_out が問いの形のときだけ。

    「問 2 は標尺補正」「第8回へ」のような進行の合図は、帯にすると意味のない一言になるので
    画面には出さず、発表者ノートにだけ残す。
    """
    return bool(ctx.bridge and is_question(spec.get("bridge_out")))


def body_bottom(ctx, spec):
    return BODY_Y1_BRIDGE if bridge_shown(ctx, spec) else BODY_Y1_NOBRIDGE


def draw_title(ctx, sl, title):
    tx = X0 + 0.27
    tw = X1 - tx
    t = None
    for p in (34, 32, 30):
        t = Text(title, tw, p, bold=True, ls=1.12, max_lines=1)
        if t.ok:
            break
    if not t.ok:
        for p in (30, 28, 26):
            t = Text(title, tw, p, bold=True, ls=1.1, max_lines=2, max_h=TITLE_H)
            if t.ok:
                break
    if not t.ok:
        ctx.risk("タイトルが 2 行に収まらない")
    ty = TITLE_Y + (TITLE_H - t.h) / 2
    add_rect(sl, X0, ty + 0.04, 0.1, t.h - 0.08, fill=BLUE)
    t.draw(sl, tx, ty)


def draw_footer(ctx, sl, page, footer=True):
    if footer:
        Text(ctx.deck.get("footer", ""), 8.0, 12, color=MUTED).draw(sl, X0, FOOT_Y)
    t = Text(str(page), 1.0, 12, color=MUTED, align="r")
    t.draw(sl, X1 - t.w, FOOT_Y)


def draw_bridge(ctx, sl, spec):
    b = spec.get("bridge_out")
    if not bridge_shown(ctx, spec):
        return
    add_rect(sl, X0, BRIDGE_Y, BW, BRIDGE_H, fill=FACE)
    s = "<k><b>次の問い</b> ▶</k>  " + b
    t = Text(s, BW - 0.5, 20, color=MUTED, max_lines=1, min_pt=16)
    if not t.ok:
        ctx.risk("次の問いが 1 行に収まらない")
    t.draw(sl, X0 + 0.25, BRIDGE_Y + (BRIDGE_H - t.h) / 2)


def skeleton(ctx, sl, spec, page):
    Text(ctx.section_tag(spec.get("section_no")), 8.0, 13, color=MUTED).draw(sl, X0, 0.17)
    draw_title(ctx, sl, spec.get("title", ""))
    add_line(sl, X0, RULE_Y, X1, RULE_Y, RULE, 0.75)
    draw_bridge(ctx, sl, spec)
    draw_footer(ctx, sl, page)


def place(ctx, sl, st, ok, x, w, y0, y1, bias=0.45, what="本文"):
    """Stack を y0〜y1 の中に置く（余りは bias の比で上に）。"""
    if not ok:
        ctx.risk(f"{what}が領域に収まらない（高さ {st.h:.2f} / {y1 - y0:.2f} in）")
    y = y0 + max(0.0, (y1 - y0 - st.h)) * bias
    st.draw(sl, x, y, w)


def lead_text(spec, w, pt=24):
    lead = spec.get("lead")
    if not lead:
        return None
    return text_pref(lead, w, pt, 22, max_lines=1)


# ---------------------------------------------------------------- レイアウト
def lay_cover(ctx, sl, spec, page):
    fig = spec.get("figure")
    fx = SW - BOX["cover"][0]
    if fig:
        fb = FigureBlock(ctx, fig, *BOX["cover"])
        fb.draw(sl, SW - fb.w, (SH - fb.h) / 2)
    else:
        add_rect(sl, fx, 0, BOX["cover"][0], SH, fill=BLUE)
    lw = fx - 0.8 - 0.45
    title = Text(spec.get("title", ""), lw, 44, bold=True, ls=1.12, min_pt=34, max_lines=3)
    sub = Text(spec.get("subtitle", ""), lw, 24, color=MUTED, min_pt=20, max_lines=2)
    if not (title.ok and sub.ok):
        ctx.risk("表紙の題が収まらない")
    total = title.h + 0.32 + 0.06 + 0.3 + sub.h
    y = (SH - total) / 2 - 0.15
    title.draw(sl, 0.8, y)
    y += title.h + 0.32
    add_rect(sl, 0.8, y, 1.8, 0.06, fill=BLUE)
    sub.draw(sl, 0.8, y + 0.06 + 0.3)


def draw_chips(ctx, sl, cur_no, y):
    chips = [(s.get("no"), s["chip"] if isinstance(s.get("chip"), str) else s.get("name", ""))
             for s in ctx.sections if s.get("chip") is not None]
    if not chips:
        return
    order = [s.get("no") for s in ctx.sections]
    cur_i = order.index(cur_no) if cur_no in order else -1
    h = 0.56
    for pad, gap in ((0.28, 0.34), (0.22, 0.24), (0.16, 0.16)):
        texts = [Text(name, 6.0, 20, bold=(no == cur_no), color=MUTED) for no, name in chips]
        widths = [t.w + 2 * pad for t in texts]
        total = sum(widths) + gap * (len(chips) - 1)
        if total <= BW - 0.2:
            break
    else:
        ctx.risk("節のチップが 1 列に収まらない")
    x = 0.8
    add_line(sl, x + widths[0] / 2, y + h / 2, x + total - widths[-1] / 2, y + h / 2, RULE, 2.0)
    for (no, name), t, w in zip(chips, texts, widths):
        i = order.index(no)
        if no == cur_no:
            add_rect(sl, x, y, w, h, fill=BLUE, kind="round", radius=0.5)
            col = WHITE
        elif cur_i >= 0 and i < cur_i:
            add_rect(sl, x, y, w, h, fill=DONE_FILL, kind="round", radius=0.5)
            col = "4B5563"
        else:
            add_rect(sl, x, y, w, h, fill=WHITE, line=ARROW_FILL, lw=1.25, kind="round", radius=0.5)
            col = MUTED
        tt = Text(name, 6.0, 20, bold=(no == cur_no), color=col)
        tt.draw(sl, x + (w - tt.w) / 2, y + (h - tt.h) / 2)
        x += w + gap


def lay_section(ctx, sl, spec, page):
    no = spec.get("section_no")
    fig = spec.get("figure")
    tx = 1.1
    tw = (X1 - BOX["door"][0] - 0.45 - tx) if fig else (X1 - tx)
    tag = Text(ctx.section_tag(no), tw, 22, bold=True, color=BLUE)
    title = Text(spec.get("title", ""), tw, 40, bold=True, ls=1.15, min_pt=32, max_lines=3)
    lead = Text(spec["lead"], tw, 26, min_pt=22, max_lines=3) if spec.get("lead") else None
    if not (title.ok and (lead is None or lead.ok)):
        ctx.risk("節の扉の文字が収まらない")
    total = tag.h + 0.22 + title.h + (0.34 + lead.h if lead else 0)
    y = 0.75 + max(0.0, (5.6 - 0.75 - total)) * 0.5
    add_rect(sl, 0.8, y + 0.02, 0.1, total - 0.04, fill=BLUE)
    tag.draw(sl, tx, y)
    y += tag.h + 0.22
    title.draw(sl, tx, y)
    if lead:
        lead.draw(sl, tx, y + title.h + 0.34)
    if fig:
        fb = fig_block(ctx, fig)
        fb.draw(sl, X1 - fb.w, 0.7 + (5.0 - fb.h) / 2)
    draw_chips(ctx, sl, no, 6.25)
    draw_footer(ctx, sl, page)


def lay_statement(ctx, sl, spec, page):
    y0, y1 = BODY_Y0, body_bottom(ctx, spec)

    def build(s):
        st = Stack()
        tw = BW - 0.55 - 0.35
        lead = Text(spec["lead"], tw, max(32, 40 * s), bold=True, ls=1.15, min_pt=30)
        bh = lead.h + 0.56

        def band(sl_, x, y, lead=lead, bh=bh):
            add_rect(sl_, X0, y, BW, bh, fill=FACE)
            add_rect(sl_, X0, y, 0.16, bh, fill=BLUE)
            lead.draw(sl_, X0 + 0.55, y + 0.28)
        st.add(Custom(BW, bh, band, lead.ok))
        if spec.get("bullets"):
            st.add(Indent(Bullets(spec["bullets"], BW - 0.9, max(MIN_PT, 28 * s)), 0.55), 0.45 * s)
        for f in spec.get("formulas") or []:
            st.add(Formula(ctx, f["tex"], fpt(f, s), max_w=BW), 0.4 * s, "c")
        return st
    st, ok = fit(build, y1 - y0)
    place(ctx, sl, st, ok, X0, BW, y0, y1, bias=0.4)
    skeleton(ctx, sl, spec, page)


class Indent:
    """部品を右へずらして置く。"""

    def __init__(self, blk, dx):
        self.blk, self.dx = blk, dx
        self.w, self.h, self.ok = blk.w + dx, blk.h, getattr(blk, "ok", True)

    def draw(self, sl, x, y):
        self.blk.draw(sl, x + self.dx, y)


def lay_figure(ctx, sl, spec, page):
    y0, y1 = BODY_Y0, body_bottom(ctx, spec)
    lead = lead_text(spec, BW)
    y = y0
    if lead:
        if not lead.ok:
            ctx.risk("lead が収まらない")
        lead.draw(sl, X0, y + 0.02)
        y += lead.h + 0.2
    fb = fig_block(ctx, spec["figure"], BW, y1 - y)
    fb.draw(sl, X0 + (BW - fb.w) / 2, y + (y1 - y - fb.h) / 2)
    skeleton(ctx, sl, spec, page)


def right_column(ctx, spec, cw, s, bullet_pt=26, legend_txt=24):
    """図の横の欄: bullets → legend → formulas。"""
    st = Stack()
    if spec.get("bullets"):
        st.add(Bullets(spec["bullets"], cw, max(MIN_PT, bullet_pt * s)))
    if spec.get("legend"):
        st.add(Legend(ctx, spec["legend"], cw, 24 * max(s, 0.85), max(22, legend_txt * s), 20), 0.4 * s)
    for f in spec.get("formulas") or []:
        st.add(Formula(ctx, f["tex"], fpt(f, s), max_w=cw, min_scale=0.6), 0.35 * s)
    return st


def lay_figure_side(ctx, sl, spec, page):
    y0, y1 = BODY_Y0, body_bottom(ctx, spec)
    bw, bh = BOX["side"]
    fb = fig_block(ctx, spec["figure"], bw, y1 - y0)
    fb.draw(sl, X0 + (bw - fb.w) / 2, y0 + (y1 - y0 - fb.h) / 2)
    cx = X0 + bw + 0.4
    cw = X1 - cx
    st, ok = fit(lambda s: right_column(ctx, spec, cw, s), y1 - y0)
    if st.e:
        place(ctx, sl, st, ok, cx, cw, y0, y1, bias=0.5)
    skeleton(ctx, sl, spec, page)


def lay_formula(ctx, sl, spec, page):
    y0, y1 = BODY_Y0, body_bottom(ctx, spec)
    fig = spec.get("figure")
    if fig:
        fb = fig_block(ctx, fig, BOX["half"][0], y1 - y0)
        fb.draw(sl, X1 - BOX["half"][0] + (BOX["half"][0] - fb.w) / 2, y0 + (y1 - y0 - fb.h) / 2)
        cw = X1 - BOX["half"][0] - 0.35 - X0
        al = "l"
    else:
        cw = BW
        al = "c"
    lead = lead_text(spec, cw)
    ys = y0
    if lead:
        if not lead.ok:
            ctx.risk("lead が収まらない")
        lead.draw(sl, X0, ys + 0.02)
        ys += lead.h + 0.25

    def build(s):
        st = Stack()
        for i, f in enumerate(spec.get("formulas") or []):
            st.add(Formula(ctx, f["tex"], fpt(f, s), max_w=cw, min_scale=0.8 if fig else 0.6),
                   0.32 * s, al)
        if spec.get("legend"):
            st.add(Legend(ctx, spec["legend"], cw if fig else min(cw, 10.5), 24 * max(s, 0.85),
                          max(22, 24 * s), 20), 0.5 * s, al)
        if spec.get("bullets"):
            st.add(Bullets(spec["bullets"], cw if fig else min(cw, 10.5), max(MIN_PT, 24 * s)),
                   0.4 * s, al)
        return st
    st, ok = fit(build, y1 - ys)
    place(ctx, sl, st, ok, X0, cw, ys, y1, bias=0.45)
    skeleton(ctx, sl, spec, page)


def lay_table(ctx, sl, spec, page):
    y0, y1 = BODY_Y0, body_bottom(ctx, spec)
    lead = lead_text(spec, BW)
    ys = y0
    if lead:
        if not lead.ok:
            ctx.risk("lead が収まらない")
        lead.draw(sl, X0, ys + 0.02)
        ys += lead.h + 0.3

    def build(s):
        below = Stack()
        for f in spec.get("formulas") or []:
            below.add(Formula(ctx, f["tex"], fpt(f, s), max_w=BW), 0.25 * s, "c")
        if spec.get("bullets"):
            below.add(Bullets(spec["bullets"], BW - 1.0, max(MIN_PT, 24 * s)), 0.3 * s, "c")
        gap = 0.4 * s if below.e else 0.0
        tb = Table(ctx, spec["table"], min(BW, 12.1), max_h=y1 - ys - below.h - gap,
                   pt=max(MIN_PT, 24 * s))
        st = Stack()
        st.add(tb, 0, "c")
        for i, (b, g, a) in enumerate(below.e):
            st.add(b, gap if i == 0 else g, a)
        return st
    st, ok = fit(build, y1 - ys)
    place(ctx, sl, st, ok, X0, BW, ys, y1, bias=0.4)
    skeleton(ctx, sl, spec, page)


def lay_steps(ctx, sl, spec, page):
    y0, y1 = BODY_Y0, body_bottom(ctx, spec)
    lead = lead_text(spec, BW)
    ys = y0
    if lead:
        if not lead.ok:
            ctx.risk("lead が収まらない")
        lead.draw(sl, X0, ys + 0.02)
        ys += lead.h + 0.3
    steps = spec.get("steps") or []
    n = max(1, len(steps))
    ag = 0.55
    bw = (BW - ag * (n - 1)) / n
    inner = bw - 0.36

    def build(s):
        heads = [text_pref(x.get("head", ""), inner, 26 * max(s, 0.85), 22, max_lines=1, bold=True,
                           align="c") for x in steps]
        # 見出しの大きさは、いちばん小さく収まったものにそろえる（箱ごとに大きさが違うと、重みが違って見える）
        hp = min(t.pt for t in heads)
        if any(t.pt > hp + 0.01 for t in heads):
            heads = [text_pref(x.get("head", ""), inner, hp, 22, max_lines=1, bold=True,
                               align="c") for x in steps]
        bodies = [Text(x.get("body", ""), inner, max(22, 24 * s), min_pt=20, align="c")
                  if x.get("body") else None for x in steps]
        texs = [Formula(ctx, x["tex"], 26 * s, max_w=inner) if x.get("tex") else None for x in steps]
        d = 0.6
        hh = max(t.h for t in heads)
        bh = max([b.h for b in bodies if b] + [0.0])
        th = max([t.h for t in texs if t] + [0.0])
        box_h = 0.28 + d + 0.2 + hh + (0.14 + bh if bh else 0) + (0.22 + th if th else 0) + 0.32

        def draw(sl_, x, y):
            for i in range(n):
                bx = x + i * (bw + ag)
                add_rect(sl_, bx, y, bw, box_h, fill=FACE, kind="round", radius=0.06)
                cy = y + 0.28
                add_rect(sl_, bx + (bw - d) / 2, cy, d, d, fill=BLUE, kind="oval")
                num = Text(str(i + 1), 1.0, 24, bold=True, color=WHITE, align="c")
                num.draw(sl_, bx + (bw - num.w) / 2, cy + (d - num.h) / 2)
                yy = cy + d + 0.2
                heads[i].draw(sl_, bx + (bw - heads[i].w) / 2, yy + (hh - heads[i].h) / 2)
                yy += hh
                if bh:
                    yy += 0.14
                    if bodies[i]:
                        bodies[i].draw(sl_, bx + (bw - bodies[i].w) / 2, yy)
                    yy += bh
                if th and texs[i]:
                    texs[i].draw(sl_, bx + (bw - texs[i].w) / 2, yy + 0.22 + (th - texs[i].h) / 2)
                if i < n - 1:
                    aw, ah = 0.34, 0.42
                    add_rect(sl_, bx + bw + (ag - aw) / 2, y + box_h / 2 - ah / 2, aw, ah,
                             fill=ARROW_FILL, kind="arrow")
        ok = all(t.ok for t in heads) and all(b.ok for b in bodies if b) and all(t.ok for t in texs if t)
        st = Stack()
        st.add(Custom(BW, box_h, draw, ok))
        return st
    st, ok = fit(build, y1 - ys)
    place(ctx, sl, st, ok, X0, BW, ys, y1, bias=0.4)
    skeleton(ctx, sl, spec, page)


def lay_compare(ctx, sl, spec, page):
    y0, y1 = BODY_Y0, body_bottom(ctx, spec)
    lead = lead_text(spec, BW)
    ys = y0
    if lead:
        if not lead.ok:
            ctx.risk("lead が収まらない")
        lead.draw(sl, X0, ys + 0.02)
        ys += lead.h + 0.3
    cards = spec.get("compare") or []
    n = max(1, len(cards))
    gap = 0.4
    cw = (BW - gap * (n - 1)) / n
    figs = {f.get("id"): f for f in (spec.get("figures") or [])}
    avail = y1 - ys

    def build(s):
        heads = [text_pref(c.get("head", ""), cw - 0.4, 26 * max(s, 0.85), 22, max_lines=1,
                           bold=True, color=WHITE, align="c") for c in cards]
        band_h = max(t.h for t in heads) + 0.28
        fblocks = []
        for c in cards:
            f = figs.get(c.get("figure_id")) if c.get("figure_id") else None
            if f:
                bwid, bhgt = BOX.get(f.get("box", "col2" if n == 2 else "col3"))
                fblocks.append(fig_block(ctx, f, min(bwid, cw - 0.3), bhgt * s))
            else:
                fblocks.append(None)
        items = [Bullets(c.get("items") or [], cw - 0.5, max(MIN_PT, 24 * s), gap=0.12,
                         marker=CARD_COLORS.get(c.get("color", "g"), MUTED)) if c.get("items") else None
                 for c in cards]
        texs = [Formula(ctx, c["tex"], 30 * s, max_w=cw - 0.4) if c.get("tex") else None for c in cards]
        fh = max([b.h for b in fblocks if b] + [0.0])
        ih = max([b.h for b in items if b] + [0.0])
        th = max([b.h for b in texs if b] + [0.0])
        body_h = 0.26 + (fh + 0.22 if fh else 0) + ih + (0.3 + th if th else 0) + 0.3
        card_h = band_h + body_h

        def draw(sl_, x, y):
            for i, c in enumerate(cards):
                cx = x + i * (cw + gap)
                col = CARD_COLORS.get(c.get("color", "g"), MUTED)
                add_rect(sl_, cx, y, cw, card_h, fill="F7F8FA", line=RULE, lw=0.75)
                add_rect(sl_, cx, y, cw, band_h, fill=col)
                heads[i].draw(sl_, cx + (cw - heads[i].w) / 2, y + (band_h - heads[i].h) / 2)
                yy = y + band_h + 0.26
                if fh:
                    if fblocks[i]:
                        fblocks[i].draw(sl_, cx + (cw - fblocks[i].w) / 2, yy + (fh - fblocks[i].h) / 2)
                    yy += fh + 0.22
                if items[i]:
                    items[i].draw(sl_, cx + 0.25, yy)
                yy += ih
                if th and texs[i]:
                    texs[i].draw(sl_, cx + (cw - texs[i].w) / 2, yy + 0.3 + (th - texs[i].h) / 2)
        ok = all(t.ok for t in heads) and all(b.ok for b in items if b)
        st = Stack()
        st.add(Custom(BW, card_h, draw, ok))
        return st
    st, ok = fit(build, avail, scales=SCALES + (0.64, 0.58))
    place(ctx, sl, st, ok, X0, BW, ys, y1, bias=0.4)
    skeleton(ctx, sl, spec, page)


def big_number(big, w, vp_max=130, vp_min=72):
    """大きな数（値は太字、単位は 44 pt）。1 段落に 2 つの run を並べて基線をそろえる。

    値の色は big.color で決める（k 青 = 既知の側、t 橙 = 求める側、l 緑、e 赤紫）。
    指定がなければ文字色。色は量の意味に合わせ、飾りには使わない。
    """
    value, unit = str(big.get("value", "")), str(big.get("unit", ""))
    vcol = CARD_COLORS.get(big.get("color"), TEXT) if big.get("color") in ("k", "t", "l", "e") else TEXT
    unit_pt = 44
    vp = vp_max
    while True:
        segs_v = parse_tags(value, True, vcol)
        segs_u = parse_tags(" " + unit, True, TEXT) if unit else []
        wv = chars_w([(c, s) for t, s in segs_v for c in t], vp)
        wu = chars_w([(c, s) for t, s in segs_u for c in t], unit_pt)
        if wv + wu <= w - 0.1 or vp <= vp_min:
            break
        vp -= 4
    h = vp * 1.02 / 72.0

    def draw(sl, x, y):
        tb = sl.shapes.add_textbox(_in(x), _in(y), _in(wv + wu + 0.2), _in(h))
        tf = _frame(tb, "t")
        p = tf.paragraphs[0]
        p.line_spacing = Pt(vp * 1.02)
        for t, st in segs_v:
            set_run(p.add_run(), t, st, vp)
        for t, st in segs_u:
            set_run(p.add_run(), t, st, unit_pt)
    return Custom(wv + wu, h, draw, wv + wu <= w)


def lay_number(ctx, sl, spec, page):
    y0, y1 = BODY_Y0, body_bottom(ctx, spec)
    fig = spec.get("figure")
    if fig:
        fb = fig_block(ctx, fig, BOX["half"][0], y1 - y0)
        fb.draw(sl, X1 - BOX["half"][0] + (BOX["half"][0] - fb.w) / 2, y0 + (y1 - y0 - fb.h) / 2)
        cw = X1 - BOX["half"][0] - 0.4 - X0
        al = "l"
    else:
        cw = BW
        al = "c"
    big = spec.get("big") or {}

    def build(s):
        st = Stack()
        st.add(big_number(big, cw, vp_max=int(130 * s)), 0, al)
        if big.get("caption"):
            st.add(Text(big["caption"], cw, max(22, 26 * s), min_pt=22, align="c" if al == "c" else "l"),
                   0.12, al)
        if spec.get("bullets"):
            st.add(Bullets(spec["bullets"], cw if fig else min(cw, 10.0), max(MIN_PT, 26 * s)), 0.55 * s, al)
        return st
    st, ok = fit(build, y1 - y0)
    place(ctx, sl, st, ok, X0, cw, y0, y1, bias=0.42)
    skeleton(ctx, sl, spec, page)


class Questions:
    """演習の問い: 枠の中に (1)(2)(3)。"""

    def __init__(self, items, w, pt, s=1.0):
        self.PAD = tight(s, 0.24, 0.14, 0.4)
        items = [q if split_marker(q) else f"({i + 1}) " + q for i, q in enumerate(items)]
        self.body = Bullets(items, w - 2 * self.PAD - 0.1, pt, gap=0.12, min_pt=MIN_PT)
        self.w = w
        self.h = 2 * self.PAD + self.body.h
        self.ok = self.body.ok

    def draw(self, sl, x, y):
        add_rect(sl, x, y, self.w, self.h, fill=WHITE, line=BLUE, lw=1.5, kind="round", radius=0.08)
        self.body.draw(sl, x + self.PAD + 0.1, y + self.PAD)


class Row:
    """部品を横に並べる（上端そろえ・間隔 gap）。"""

    def __init__(self, blocks, gap):
        self.blocks = [b for b in blocks if b is not None]
        self.gap = gap
        self.w = sum(b.w for b in self.blocks) + gap * max(0, len(self.blocks) - 1)
        self.h = max([b.h for b in self.blocks] + [0.0])
        self.ok = all(getattr(b, "ok", True) for b in self.blocks)

    def draw(self, sl, x, y):
        for b in self.blocks:
            b.draw(sl, x, y + (self.h - b.h) / 2)
            x += b.w + self.gap


def lay_exercise(ctx, sl, spec, page):
    y0, y1 = BODY_Y0, body_bottom(ctx, spec)
    fig = spec.get("figure")

    def build(s):
        pt = max(MIN_PT, 24 * s)
        g = 0.3 * s
        lead = Text(spec["lead"], BW, max(22, 24 * s), min_pt=20) if spec.get("lead") else None
        ques = Questions(spec["questions"], BW, pt, s=s) if spec.get("questions") else None
        # 中段（与条件・表・図・式）に使える高さ
        mid_h = (y1 - y0) - (lead.h + g if lead else 0) - (ques.h + g if ques else 0)
        # 右のまとまり（式・図）。図は式の残りの高さに収める
        forms = [Formula(ctx, f["tex"], fpt(f, s), max_w=BW * 0.5) for f in (spec.get("formulas") or [])]
        right = Stack()
        fh = sum(f.h for f in forms) + 0.25 * len(forms)
        if fig:
            right.add(fig_block(ctx, fig, BOX["half"][0], max(1.0, min(BOX["half"][1], mid_h - fh))))
        for f in forms:
            right.add(f, 0.25, "c")
        lw = BW - (right.w + 0.6 if right.e else 0)
        # 左のまとまり（与条件・表）
        left = Stack()
        if spec.get("given"):
            left.add(Given(ctx, spec["given"], min(lw, 8.5), pt=pt, s=s))
        if spec.get("table"):
            gap_t = 0.25 if left.e else 0.0
            left.add(Table(ctx, spec["table"], lw, max_h=max(0.5, mid_h - left.h - gap_t), pt=pt), gap_t)
        mid = None
        if left.e and right.e:
            mid = Row([left, right], 0.6)
        elif left.e or right.e:
            mid = left if left.e else right
        st = Stack()
        st.lead, st.mid, st.ques = lead, mid, ques
        st.add(lead)
        st.add(mid, g, "c")
        st.add(ques, g)
        return st
    st, ok = fit(build, y1 - y0)
    if not ok:
        ctx.risk(f"演習の本文が収まらない（高さ {st.h:.2f} / {y1 - y0:.2f} in）")
    # lead は上、問いは下に寄せ、その間に中段を置く
    top = y0
    if st.lead:
        st.lead.draw(sl, X0, y0 + 0.02)
        top = y0 + 0.02 + st.lead.h
    qy = y1
    if st.ques:
        qy = y1 - st.ques.h
        st.ques.draw(sl, X0, qy)
    if st.mid is not None:
        my = top + max(0.2, (qy - top - st.mid.h) / 2)
        st.mid.draw(sl, X0 + (BW - st.mid.w) / 2, my)
    skeleton(ctx, sl, spec, page)


def lay_answer(ctx, sl, spec, page):
    y0, y1 = BODY_Y0, body_bottom(ctx, spec)
    res = spec.get("result") or {}

    def build(s):
        st = Stack()
        label = Text("答え", 2.0, 24, bold=True, color=TEXT)
        cw = BW - 0.5 - label.w - 0.5
        if res.get("tex"):
            content = Formula(ctx, res["tex"], 34 * max(s, 0.88), max_w=cw)
        else:
            content = text_pref(res.get("text", ""), cw, max(26, 30 * s), 24, max_lines=1, bold=True)
        bh = max(content.h, label.h) + tight(s, 0.4, 0.22, 0.6)
        g = tight(s, 0.4, 0.2, 0.6)

        def band(sl_, x, y, content=content, label=label, bh=bh):
            # 帯は強調の淡い黄と文字色。緑は「水平な基準」の色なので、飾りには使わない
            add_rect(sl_, X0, y, BW, bh, fill=HILITE)
            add_rect(sl_, X0, y, 0.14, bh, fill=TEXT)
            label.draw(sl_, X0 + 0.42, y + (bh - label.h) / 2)
            content.draw(sl_, X0 + 0.42 + label.w + 0.5, y + (bh - content.h) / 2)
        st.add(Custom(BW, bh, band, getattr(content, "ok", True)))
        avail_below = y1 - y0 - bh - g
        tpt = max(MIN_PT, 24 * s)
        if spec.get("table") and spec.get("formulas"):
            # 表と式があるとき: 表を先に詰め（20 pt・行の余白）、式は 0.8 倍より小さくしない
            forms = [Formula(ctx, f["tex"], fpt(f, max(s, 0.8)), max_w=BW) for f in spec["formulas"]]
            fw = max(f.w for f in forms)
            tb = Table(ctx, spec["table"], BW - fw - 0.6, max_h=avail_below, pt=tpt)
            # 横に並べるのは、表のセルを折り返さずに置けるときだけ（狭い表に押し込まない）
            if tb.ok and not tb.wrapped and tb.w + 0.6 + fw <= BW + 1e-6:
                fs = Stack()
                for f in forms:
                    fs.add(f, 0.3)
                st.add(Row([tb, fs], 0.6), g, "c")
                return st
            row = Row(forms, 0.8) if sum(f.w for f in forms) + 0.8 * (len(forms) - 1) <= BW else None
            fs = row
            if fs is None:
                fs = Stack()
                for f in forms:
                    fs.add(f, 0.2, "c")
            gf = tight(s, 0.3, 0.18, 0.4)
            tb = Table(ctx, spec["table"], BW, max_h=max(0.5, avail_below - fs.h - gf), pt=tpt)
            st.add(tb, g, "c")
            st.add(fs, gf, "c")
            return st
        forms = [Formula(ctx, f["tex"], fpt(f, s), max_w=BW) for f in (spec.get("formulas") or [])]
        if spec.get("table"):
            st.add(Table(ctx, spec["table"], BW, max_h=avail_below, pt=tpt), g, "c")
        for i, f in enumerate(forms):
            st.add(f, g if i == 0 else 0.25 * max(s, 0.8), "c")
        return st
    st, ok = fit(build, y1 - y0, scales=SCALES + (0.64, 0.58, 0.52))
    place(ctx, sl, st, ok, X0, BW, y0, y1, bias=0.0)
    skeleton(ctx, sl, spec, page)


def lay_summary(ctx, sl, spec, page):
    y0, y1 = BODY_Y0, body_bottom(ctx, spec)
    pts = (spec.get("points") or [])[:4]
    if len(spec.get("points") or []) > 4:
        ctx.risk("points が 4 つを超えている（5 つ目以降は省略）")
    d = 0.6
    tx = X0 + d + 0.35

    def build(s):
        forms = [Formula(ctx, p["tex"], 26 * s, max_w=5.0) if p.get("tex") else None for p in pts]
        fw = max([f.w for f in forms if f] + [0.0])
        tw = (X1 - tx) - (fw + 0.5 if fw else 0)
        rows = []
        for p, f in zip(pts, forms):
            hd = Text(p.get("head", ""), tw, max(24, 28 * s), bold=True, min_pt=24)
            bd = Text(p.get("body", ""), tw, max(MIN_PT, 24 * s), color="374151") if p.get("body") else None
            th = hd.h + (0.08 + bd.h if bd else 0)
            rows.append((hd, bd, f, max(th, d, f.h if f else 0)))
        sum_h = sum(r[3] for r in rows)
        gap = min(0.55, max(0.25, (y1 - y0 - sum_h) / max(1, len(rows)) * 0.6))

        def draw(sl_, x, y):
            for i, (hd, bd, f, rh) in enumerate(rows):
                if i:
                    add_line(sl_, tx, y - gap / 2, X1, y - gap / 2, RULE, 0.75)
                th = hd.h + (0.08 + bd.h if bd else 0)
                add_rect(sl_, X0, y + (rh - d) / 2, d, d, fill=BLUE, kind="oval")
                num = Text(str(i + 1), 1.0, 24, bold=True, color=WHITE, align="c")
                num.draw(sl_, X0 + (d - num.w) / 2, y + (rh - d) / 2 + (d - num.h) / 2)
                ty = y + (rh - th) / 2
                hd.draw(sl_, tx, ty)
                if bd:
                    bd.draw(sl_, tx, ty + hd.h + 0.08)
                if f:
                    f.draw(sl_, X1 - fw + (fw - f.w) / 2, y + (rh - f.h) / 2)
                y += rh + gap
        total = sum_h + gap * max(0, len(rows) - 1)
        ok = all(r[0].ok and (r[1] is None or r[1].ok) for r in rows)
        st = Stack()
        st.add(Custom(BW, total, draw, ok))
        return st
    st, ok = fit(build, y1 - y0)
    place(ctx, sl, st, ok, X0, BW, y0, y1, bias=0.45)
    skeleton(ctx, sl, spec, page)


LAYOUTS = {
    "cover": lay_cover, "section": lay_section, "statement": lay_statement, "figure": lay_figure,
    "figure_side": lay_figure_side, "formula": lay_formula, "table": lay_table, "steps": lay_steps,
    "compare": lay_compare, "number": lay_number, "exercise": lay_exercise, "answer": lay_answer,
    "summary": lay_summary,
}


# ---------------------------------------------------------------- 発表者ノート
NOTES_W, NOTES_H = 7560000, 10692000     # カンペのノートのページ（A4 縦、EMU）
KANPE_PT, KANPE_LABEL_PT = 16, 13


def place_notes_frames(page):
    """ノートのページ（またはノートマスター）の枠を、上にスライド・下にカンペで置く。"""
    mx, my = _in(0.45), _in(0.40)
    w = NOTES_W - 2 * mx
    img_h = w * 9 // 16
    body_y = my + img_h + _in(0.15)
    strip_h, half = _in(0.30), w // 2
    foot_y = NOTES_H - _in(0.35)
    boxes = {
        PP_PLACEHOLDER.SLIDE_IMAGE: (mx, my, w, img_h),
        PP_PLACEHOLDER.BODY: (mx, body_y, w, NOTES_H - my - body_y),
        # ヘッダー・日付・フッター・ページ番号は、上下の余白の中に収めて本文と重ねない
        PP_PLACEHOLDER.HEADER: (mx, _in(0.05), half, strip_h),
        PP_PLACEHOLDER.DATE: (mx + half, _in(0.05), half, strip_h),
        PP_PLACEHOLDER.FOOTER: (mx, foot_y, half, strip_h),
        PP_PLACEHOLDER.SLIDE_NUMBER: (mx + half, foot_y, half, strip_h),
    }
    for ph in page.placeholders:
        box = boxes.get(ph.placeholder_format.type)
        if box:
            ph.left, ph.top, ph.width, ph.height = (Emu(v) for v in box)


def setup_kanpe_pages(prs):
    """ノートのページを A4 縦にし、ノートマスターの枠を合わせる。"""
    sz = prs.element.find(qn("p:notesSz"))
    sz.set("cx", str(NOTES_W))
    sz.set("cy", str(NOTES_H))
    place_notes_frames(prs.notes_master)


def write_kanpe(sl, lines):
    """カンペ（文字列の配列）を 1 行 1 段落で書く。【】の行は小さい灰色、▶ の行は太字、<b> は太字。"""
    page = sl.notes_slide
    place_notes_frames(page)
    tf = page.notes_text_frame
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_before = p.space_after = Pt(0)
        label = line.startswith("【")
        pt = KANPE_LABEL_PT if label else KANPE_PT
        for text, st in parse_tags(line.strip(), line.startswith("▶")):
            set_run(p.add_run(), text, st, pt, MUTED if label else TEXT)
        if not line.strip():
            etree.SubElement(p._p, qn("a:endParaRPr")).set("sz", str(pt * 100))


def write_notes(sl, spec, bridge_lines=True):
    notes = spec.get("notes", "")
    if isinstance(notes, list):  # notes_kanpe でない回に配列があっても落ちないように
        notes = "\n".join(notes)
    parts = [strip_tags(notes).strip()]
    extra = []
    if not bridge_lines:
        spec = {}
    if spec.get("bridge_in"):
        head = "前の問い: " if is_question(spec["bridge_in"]) else "前から: "
        extra.append(head + strip_tags(spec["bridge_in"]))
    if spec.get("bridge_out"):
        head = "次の問い: " if is_question(spec["bridge_out"]) else "次へ: "
        extra.append(head + strip_tags(spec["bridge_out"]))
    if extra:
        parts.append("\n".join(extra))
    text = "\n\n".join(p for p in parts if p)
    if text:
        sl.notes_slide.notes_text_frame.text = text


# ---------------------------------------------------------------- 本体
def build(deck_dir, out, bridge=True):
    ctx = Ctx(deck_dir, bridge)
    prs = Presentation()
    prs.slide_width = Emu(12192000)
    prs.slide_height = Emu(6858000)
    blank = prs.slide_layouts[6]
    order = ctx.deck.get("order", [])
    rules = ctx.deck.get("rules") or {}
    kanpe = bool(rules.get("notes_kanpe"))
    if kanpe:
        setup_kanpe_pages(prs)
    for page, sid in enumerate(order, start=1):
        path = os.path.join(deck_dir, "spec", "slides", sid + ".json")
        with open(path, encoding="utf-8-sig") as f:
            spec = json.load(f)
        ctx.sid = sid
        sl = prs.slides.add_slide(blank)
        fn = LAYOUTS.get(spec.get("layout"))
        if fn is None:
            ctx.risk(f"未知の layout: {spec.get('layout')}")
            skeleton(ctx, sl, spec, page)
        else:
            fn(ctx, sl, spec, page)
        # deck.json の rules.notes_bridge_lines が false なら、原稿の後ろに問いの控えを付けない（そのまま読める原稿にする）
        if kanpe and isinstance(spec.get("notes"), list):
            write_kanpe(sl, spec["notes"])
        else:
            write_notes(sl, spec, rules.get("notes_bridge_lines", True))
    # python-pptx の既定テンプレートに入っている更新者名を残さない
    prs.core_properties.last_modified_by = ""
    prs.save(out)
    return ctx, len(order)


def main():
    ap = argparse.ArgumentParser(description="仕様 JSON から講義スライド（pptx）を組み立てる")
    ap.add_argument("--deck", required=True, help="デッキのディレクトリ（spec/deck.json がある所）")
    ap.add_argument("--out", help="出力 pptx（既定: <deck>/slides.pptx）")
    ap.add_argument("--no-bridge", action="store_true", help="「次の問い」の帯を全枚で出さない")
    ap.add_argument("--strict", action="store_true", help="図・数式の欠けがあれば終了コード 1")
    a = ap.parse_args()
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    deck = os.path.normpath(a.deck)
    out = a.out or os.path.join(deck, "slides.pptx")
    ctx, n = build(deck, out, bridge=not a.no_bridge)
    print(f"書き出し: {out}（{n} 枚）")
    print(f"欠けている図: {len(ctx.missing_fig)}")
    for fid, (sid, brief) in sorted(ctx.missing_fig.items()):
        print(f"  {fid}\t({sid})\t{brief}")
    print(f"欠けている数式: {len(ctx.missing_tex)}")
    for h, (sid, tex) in sorted(ctx.missing_tex.items(), key=lambda kv: kv[1][0]):
        print(f"  {h}\t({sid})\t{tex[:70]}")
    print(f"文字あふれ・はみ出しのおそれ: {len(ctx.risks)}")
    for sid, msg in ctx.risks:
        print(f"  {sid}\t{msg}")
    if a.strict and (ctx.missing_fig or ctx.missing_tex):
        sys.exit(1)


if __name__ == "__main__":
    main()
