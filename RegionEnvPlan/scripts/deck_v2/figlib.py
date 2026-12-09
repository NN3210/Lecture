# -*- coding: utf-8 -*-
"""地域環境計画学のスライド用の図で共用する部品（色・書体・図枠・家や木などの小さな絵・グラフ）。

- 図枠はスライドに置く大きさ（インチ）で作り、200 dpi の PNG にする。
  したがって matplotlib の文字の大きさ（pt）が、そのままスライド上の大きさになる。
- 図の中の文字は 20 pt 以上を基本にする（最小 18 pt）。題・出典・文章は入れない。
- 色の意味（全図で共通）:
    都市的地域 = 灰、平地農業地域 = 青、中間農業地域 = 橙、山間農業地域 = 緑、課題・強調 = 赤紫
"""
import os
from pathlib import Path

import matplotlib as mpl

mpl.use("Agg")
import matplotlib.patheffects as effects  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib import font_manager  # noqa: E402
from matplotlib.patches import (Circle, Ellipse, FancyArrowPatch,  # noqa: E402,F401
                                FancyBboxPatch, Polygon, Rectangle)

# ------------------------------------------------------------------ 色
URBAN, FLAT, MID, MTN, ISSUE = "#6B7280", "#0B5FA5", "#D9480F", "#2B8A3E", "#C2255C"
URBAN_T, FLAT_T, MID_T, MTN_T, ISSUE_T = "#E3E5E8", "#D3E3F3", "#FBDCCB", "#D2EAD7", "#F8D5E1"
INK, SUB, RULE, FACE = "#1F2933", "#6B7280", "#D0D5DB", "#F3F5F7"
WHITE = "#FFFFFF"
# 風景の部品
FIELD, FIELD_LINE = "#DCEBC2", "#9DB86B"      # 田畑
PADDY, PADDY_LINE = "#CDE6F2", "#7FB3CC"      # 水を張った田
FOREST, FOREST_DARK = "#7DB98A", "#2B8A3E"    # 森林
SOIL, SOIL_LINE = "#EFE7DD", "#8D6E63"        # 地面の断面
ROAD = "#9AA5B1"
WATER = "#8EC5E8"
ROOF, WALL = "#B5651D", "#FFF8EE"             # 家（農家）
ROOF_GRAY, WALL_GRAY = "#6B7280", "#F3F5F7"   # 家（非農家・市街地）

TYPE_COLORS = {"都市的地域": URBAN, "平地農業地域": FLAT, "中間農業地域": MID, "山間農業地域": MTN}
TYPE_TINTS = {"都市的地域": URBAN_T, "平地農業地域": FLAT_T, "中間農業地域": MID_T, "山間農業地域": MTN_T}

MAIN, AUX = 2.2, 1.4          # 線の太さ（主・補助）
BOXES = {
    "wide": (12.1, 4.9), "side": (7.4, 4.9), "half": (5.6, 4.9),
    "col2": (5.7, 2.8), "col3": (3.7, 2.4),
    "cover": (6.4, 7.5), "door": (5.0, 5.0),
}


# ------------------------------------------------------------------ 書体
def _find_fonts():
    """BIZ UDPGothic（標準・太字）を探して登録する。無ければ IPA P ゴシックで代用する。"""
    here = Path(__file__).resolve().parent
    cands = [
        (here / "_fontcache" / "BIZUDPGothic-Regular.ttf", here / "_fontcache" / "BIZUDPGothic-Bold.ttf"),
        (Path.home() / ".fonts" / "BIZUDPGothic-Regular.ttf", Path.home() / ".fonts" / "BIZUDPGothic-Bold.ttf"),
    ]
    for reg, bold in cands:
        if reg.exists():
            font_manager.fontManager.addfont(str(reg))
            if bold.exists():
                font_manager.fontManager.addfont(str(bold))
            return font_manager.FontProperties(fname=str(reg)).get_name()
    win = Path("C:/Windows/Fonts")
    if (win / "BIZ-UDGothicR.ttc").exists():
        from fontTools.ttLib import TTCollection
        cache = here / "_fontcache"
        cache.mkdir(exist_ok=True)
        name = None
        for w, fn in (("R", "Regular"), ("B", "Bold")):
            out = cache / f"BIZUDPGothic-{fn}.ttf"
            if not out.exists():
                for face in TTCollection(win / f"BIZ-UDGothic{w}.ttc").fonts:
                    if face["name"].getDebugName(1) == "BIZ UDPGothic":
                        tmp = out.with_suffix(f".{os.getpid()}.tmp")
                        face.save(tmp)
                        os.replace(tmp, out)
                        break
            if out.exists():
                font_manager.fontManager.addfont(str(out))
                if w == "R":
                    name = font_manager.FontProperties(fname=str(out)).get_name()
        if name:
            return name
    for fam in ("IPAPGothic", "Noto Sans CJK JP", "Yu Gothic", "Meiryo"):
        try:
            font_manager.findfont(fam, fallback_to_default=False)
            return fam
        except Exception:
            continue
    return "sans-serif"


JP_FONT = _find_fonts()
mpl.rcParams.update({"font.family": JP_FONT, "font.size": 20, "text.color": INK,
                     "axes.edgecolor": INK, "axes.labelcolor": INK,
                     "xtick.color": INK, "ytick.color": INK,
                     "mathtext.fontset": "cm", "axes.unicode_minus": False})


# ------------------------------------------------------------------ 図枠と保存
def new_figure(box, *, aspect="auto", margins=(0.02, 0.03, 0.96, 0.94)):
    """box（BOXES の名前、または (幅, 高さ) インチ）の図枠を作る。軸は消してある。"""
    size = BOXES[box] if isinstance(box, str) else box
    fig = plt.figure(figsize=size, facecolor="white")
    ax = fig.add_axes(margins, facecolor="white")
    ax.set_axis_off()
    ax.set_aspect(aspect)
    return fig, ax


def new_chart(box, *, left=0.22, right=0.97, bottom=0.14, top=0.95):
    """グラフ用の図枠。軸を残す。"""
    size = BOXES[box] if isinstance(box, str) else box
    fig = plt.figure(figsize=size, facecolor="white")
    ax = fig.add_axes((left, bottom, right - left, top - bottom), facecolor="white")
    return fig, ax


def save(fig, deck_dir, fig_id):
    """<deck>/assets/figures/<図ID>.png に、図枠どおりの寸法・白背景・200 dpi で書き出す。"""
    out = Path(deck_dir) / "assets" / "figures" / f"{fig_id}.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    with mpl.rc_context({"savefig.bbox": None}):
        fig.savefig(out, dpi=200, facecolor="white", transparent=False)
    plt.close(fig)
    return out


# ------------------------------------------------------------------ 文字と矢印
def label(ax, x, y, text, *, color=INK, size=20, ha="center", va="center",
          weight="normal", halo=2.8, **kw):
    """文字を置く。背景と重なっても読めるよう白い縁を付ける（halo=0 で縁なし）。"""
    if size < 18:
        raise ValueError("図の中の文字は 18 pt 以上にする")
    t = ax.text(x, y, text, color=color, fontsize=size, ha=ha, va=va, fontweight=weight, **kw)
    if halo:
        t.set_path_effects([effects.withStroke(linewidth=halo, foreground="white")])
    return t


def tag(ax, x, y, text, *, color=INK, fill=WHITE, size=20, weight="bold", pad=0.35, text_color=None, **kw):
    """角の丸い札に入れた文字（区分の名前など）。"""
    if size < 18:
        raise ValueError("図の中の文字は 18 pt 以上にする")
    return ax.text(x, y, text, color=text_color or color, fontsize=size, ha="center", va="center",
                   fontweight=weight,
                   bbox=dict(boxstyle=f"round,pad={pad}", fc=fill, ec=color, lw=AUX), **kw)


def arrow(ax, p0, p1, *, color=INK, lw=MAIN, style="-|>", scale=22, curve=0.0, ls="-", z=5):
    """p0 → p1 の矢印。curve で弧にする。"""
    a = FancyArrowPatch(p0, p1, arrowstyle=style, mutation_scale=scale, color=color, lw=lw,
                        linestyle=ls, connectionstyle=f"arc3,rad={curve}", zorder=z,
                        shrinkA=0, shrinkB=0)
    ax.add_patch(a)
    return a


# ------------------------------------------------------------------ 風景の小さな部品
def house(ax, x, y, s=1.0, *, roof=ROOF, wall=WALL, z=6, lw=1.2):
    """正面から見た家。(x, y) は底辺の中央、s は幅。"""
    w, h = s, s * 0.62
    ax.add_patch(Rectangle((x - w / 2, y), w, h, fc=wall, ec=INK, lw=lw, zorder=z))
    ax.add_patch(Polygon([(x - w * 0.62, y + h), (x, y + h + s * 0.48), (x + w * 0.62, y + h)],
                         closed=True, fc=roof, ec=INK, lw=lw, zorder=z + 0.1))
    ax.add_patch(Rectangle((x - w * 0.12, y), w * 0.24, h * 0.55, fc=roof, ec=INK, lw=lw * 0.7, zorder=z + 0.2))


def building(ax, x, y, w, h, *, fc=URBAN_T, ec=URBAN, z=6, rows=3, cols=2, lw=1.2):
    """正面から見たビル。(x, y) は底辺の中央。"""
    ax.add_patch(Rectangle((x - w / 2, y), w, h, fc=fc, ec=ec, lw=lw, zorder=z))
    for r in range(rows):
        for c in range(cols):
            wx = x - w / 2 + w * (c + 0.5) / cols
            wy = y + h * (r + 0.5) / rows
            ax.add_patch(Rectangle((wx - w * 0.12, wy - h * 0.07), w * 0.24, h * 0.14,
                                   fc=WHITE, ec=ec, lw=lw * 0.6, zorder=z + 0.1))


def tree(ax, x, y, s=1.0, *, kind="round", z=6, lw=1.0):
    """木。(x, y) は根元、s は高さ。kind は round（広葉樹）か conifer（針葉樹）。"""
    ax.add_patch(Rectangle((x - s * 0.05, y), s * 0.10, s * 0.35, fc=SOIL_LINE, ec="none", zorder=z))
    if kind == "conifer":
        ax.add_patch(Polygon([(x - s * 0.30, y + s * 0.22), (x, y + s), (x + s * 0.30, y + s * 0.22)],
                             closed=True, fc=FOREST, ec=FOREST_DARK, lw=lw, zorder=z + 0.1))
    else:
        ax.add_patch(Circle((x, y + s * 0.62), s * 0.36, fc=FOREST, ec=FOREST_DARK, lw=lw, zorder=z + 0.1))


def house_plan(ax, x, y, s=1.0, *, fc=ROOF, ec=INK, z=6, angle=0.0, lw=1.0):
    """上から見た家（四角）。(x, y) は中心、s は辺の長さ。"""
    r = Rectangle((x - s / 2, y - s / 2), s, s, fc=fc, ec=ec, lw=lw, zorder=z)
    if angle:
        r.set_transform(mpl.transforms.Affine2D().rotate_deg_around(x, y, angle) + ax.transData)
    ax.add_patch(r)
    return r


def person(ax, x, y, s=1.0, *, color=INK, z=7):
    """人（丸い頭と台形の体）。(x, y) は足元の中央、s は身長。"""
    ax.add_patch(Circle((x, y + s * 0.82), s * 0.16, fc=color, ec="none", zorder=z))
    ax.add_patch(Polygon([(x - s * 0.24, y), (x - s * 0.15, y + s * 0.6), (x + s * 0.15, y + s * 0.6),
                          (x + s * 0.24, y)], closed=True, fc=color, ec="none", zorder=z))


# ------------------------------------------------------------------ グラフ
def _clean_axes(ax):
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    for sp in ("left", "bottom"):
        ax.spines[sp].set_color(SUB)
        ax.spines[sp].set_linewidth(1.0)
    ax.tick_params(length=0)


def hbar(ax, names, values, *, colors=None, unit="%", xmax=None, size=22, fmt="{:.0f}",
         highlight=None, bar_h=0.62, value_pad=None, grid=True):
    """横棒グラフ。names は上から順。値を棒の右に書く。highlight は強調する行番号の一覧。"""
    n = len(names)
    ys = np.arange(n)[::-1]
    if colors is None:
        colors = [FLAT] * n
    if highlight:
        colors = [ISSUE if i in highlight else c for i, c in enumerate(colors)]
    xmax = xmax or max(values) * 1.18
    ax.barh(ys, values, height=bar_h, color=colors, zorder=3)
    pad = value_pad if value_pad is not None else xmax * 0.012
    for y, v, c in zip(ys, values, colors):
        ax.text(v + pad, y, fmt.format(v) + (" " + unit.strip() if unit and unit.strip() else ""),
                va="center", ha="left", fontsize=size, color=INK, fontweight="bold")
    ax.set_yticks(ys)
    ax.set_yticklabels(names, fontsize=size)
    ax.set_xlim(0, xmax)
    ax.set_ylim(-0.6, n - 0.4)
    _clean_axes(ax)
    ax.spines["bottom"].set_visible(False)
    ax.set_xticks([])
    if grid:
        ax.axvline(0, color=SUB, lw=1.0, zorder=4)
    return ys


def stacked100(ax, names, parts, part_names, colors, *, size=22, min_label=6.0, bar_h=0.62,
               legend=True, text_colors=None, fmt="{:.0f}", legend_cols=None, legend_y=1.02):
    """100 % 積み上げ横棒。parts は行ごとの割合の一覧（names と同じ順、上から）。"""
    n = len(names)
    ys = np.arange(n)[::-1]
    text_colors = text_colors or [WHITE] * len(part_names)
    left = np.zeros(n)
    arr = np.array(parts, dtype=float)
    for j, (pn, col) in enumerate(zip(part_names, colors)):
        ax.barh(ys, arr[:, j], left=left, height=bar_h, color=col, edgecolor=WHITE, linewidth=1.5,
                zorder=3, label=pn)
        for y, l, v in zip(ys, left, arr[:, j]):
            if v >= min_label:
                ax.text(l + v / 2, y, fmt.format(v), ha="center", va="center", fontsize=size,
                        color=text_colors[j], fontweight="bold", zorder=4)
        left += arr[:, j]
    ax.set_yticks(ys)
    ax.set_yticklabels(names, fontsize=size)
    ax.set_xlim(0, 100)
    ax.set_ylim(-0.6, n - 0.4)
    _clean_axes(ax)
    ax.spines["bottom"].set_visible(False)
    ax.spines["left"].set_visible(False)
    ax.set_xticks([])
    if legend:
        ax.legend(loc="lower left", bbox_to_anchor=(0.0, legend_y), ncol=legend_cols or len(part_names),
                  frameon=False, fontsize=20, handlelength=1.0, handleheight=1.0, columnspacing=1.4,
                  borderaxespad=0.0, handletextpad=0.4)
    return ys
