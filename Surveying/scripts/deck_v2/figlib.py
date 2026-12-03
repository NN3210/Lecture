"""水準測量の断面図で共用する部品。座標と高さは各図のデータ座標で指定する。"""

import os
from pathlib import Path

import matplotlib as mpl
import matplotlib.patheffects as effects
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager
from matplotlib.patches import Arc, FancyArrowPatch, Polygon, Rectangle

KN, TG, LV, ER = "#0B5FA5", "#D9480F", "#2B8A3E", "#C2255C"
INK, SUB = "#1F2933", "#6B7280"
GROUND_LINE, GROUND_FILL = "#8D6E63", "#EFE7DD"
MAIN, AUX = 2.2, 1.4
BOXES = {
    "wide": (12.1, 4.9), "side": (7.4, 4.9), "half": (5.6, 4.9),
    "col2": (5.7, 2.8), "col3": (3.7, 2.4),
    "cover": (6.4, 7.5), "door": (5.0, 5.0),
}
FONT_DIR = Path("C:/Windows/Fonts")
FONT_CACHE = Path(__file__).resolve().parent / "_fontcache"


def _proportional_face(weight):
    """BIZ-UDGothic{R,B}.ttc から BIZ UDPGothic（字幅が文字ごとに違う書体）を取り出して登録する。

    matplotlib は TTC の先頭の書体（等幅の BIZ UDGothic）しか読めない。等幅だと
    「1.582」の小数点の後ろが空いて見えるので、同じ TTC に入っている BIZ UDPGothic を
    TTF にして使う。スライド本文の BIZ UDPゴシックとも字形がそろう。
    取り出した TTF は _fontcache/ に置く（git には入れない。無ければ作り直す）。
    """
    out = FONT_CACHE / f"BIZ-UDPGothic{weight}.ttf"
    if not out.exists():
        from fontTools.ttLib import TTCollection
        FONT_CACHE.mkdir(exist_ok=True)
        for face in TTCollection(FONT_DIR / f"BIZ-UDGothic{weight}.ttc").fonts:
            if face["name"].getDebugName(1) == "BIZ UDPGothic":
                tmp = out.with_suffix(f".{os.getpid()}.tmp")
                face.save(tmp)
                os.replace(tmp, out)
                break
        else:
            raise RuntimeError(f"BIZ-UDGothic{weight}.ttc に BIZ UDPGothic がありません")
    font_manager.fontManager.addfont(out)
    return out


JP_FONT = font_manager.FontProperties(fname=_proportional_face("R")).get_name()
_proportional_face("B")


mpl.rcParams.update({"font.family": JP_FONT, "font.size": 20, "text.color": INK,
                     "mathtext.fontset": "cm"})


def new_figure(box, *, aspect="auto"):
    """図枠をインチで固定する。データ範囲は各図が指定する。"""
    with mpl.rc_context({"figure.autolayout": False, "figure.constrained_layout.use": False}):
        fig = plt.figure(figsize=BOXES[box], facecolor="white")
        ax = fig.add_axes((0.025, 0.035, 0.95, 0.93), facecolor="white")
    ax.set_axis_off()
    ax.set_aspect(aspect)
    return fig, ax


def save(fig, deck_dir, fig_id):
    """スライドの貼付枠に合わせ、固定寸法・白背景の PNG を作る。"""
    out = Path(deck_dir) / "assets" / "figures" / f"{fig_id}.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    with mpl.rc_context({"savefig.bbox": None}):
        fig.savefig(out, dpi=200, facecolor="white", transparent=False)
    return out


def label(ax, x, y, text, *, color=INK, size=20, ha="center", va="center",
          offset=(0, 0), weight="normal", halo=2.8, **kwargs):
    """位置はデータ座標、文字の微調整 offset はポイント単位。記号は $…$ で囲む。"""
    if size < 18:
        raise ValueError("図中文字は 18 pt 以上にしてください")
    with mpl.rc_context({"mathtext.fontset": "cm"}):
        return ax.annotate(text, (x, y), xytext=offset, textcoords="offset points",
                           color=color, fontsize=size, fontfamily=JP_FONT,
                           math_fontfamily="cm", weight=weight, ha=ha, va=va,
                           path_effects=[effects.withStroke(linewidth=halo, foreground="white")],
                           zorder=8, **kwargs)


def draw_ground(ax, xs, ys, *, bottom=None):
    """地面を下端まで塗る。通常は呼び出し側で先に ylim を決める。"""
    if bottom is None:
        bottom = min(ax.get_ylim()[0], np.min(ys))
    ax.fill_between(xs, bottom, ys, color=GROUND_FILL, linewidth=0, zorder=0)
    return ax.plot(xs, ys, color=GROUND_LINE, lw=MAIN, zorder=2)[0]


def draw_point(ax, x, y, kind, *, size=11):
    color = {"known": KN, "target": TG, "tp": SUB}[kind]
    return ax.plot(x, y, "o", ms=size, mec="white", mew=AUX, mfc=color, zorder=7)[0]


def draw_staff(ax, x, y_base, height, *, width=0.12, divisions=16):
    """目盛の左右を交互にする。幅は図の横座標に合わせて変更できる。"""
    if divisions < 1 or height <= 0 or width <= 0:
        raise ValueError("標尺の高さ・幅・目盛数は正にしてください")
    left = x - width / 2
    ax.add_patch(Rectangle((left, y_base), width, height, facecolor="white",
                           edgecolor=INK, lw=AUX, zorder=4))
    step = height / divisions
    for i in range(divisions):
        ax.add_patch(Rectangle((left + (i % 2) * width * 0.4, y_base + i * step),
                               width * 0.6, step * 0.5, facecolor=INK, lw=0, zorder=4))


def _tripod(ax, x, floor, joint, width, terrain=None):
    for dx in (-width / 2, 0, width / 2):
        foot = floor if terrain is None else terrain(x + dx)
        ax.plot([x, x + dx], [joint, foot],
                color=INK, lw=MAIN + 0.5, solid_capstyle="round", zorder=3)


def draw_level(ax, x, y_ground, y_sight, *, width=0.65, terrain=None):
    """望遠鏡の中心を視準線に合わせる。terrain(x) を渡すと各脚が斜面に接する。"""
    h = y_sight - y_ground
    _tripod(ax, x, y_ground, y_sight - h * 0.16, width, terrain)
    ax.add_patch(Rectangle((x - width * 0.16, y_sight - h * 0.19),
                           width * 0.32, h * 0.20, fc=SUB, lw=0, zorder=4))
    ax.add_patch(Rectangle((x - width * 0.45, y_sight - h * 0.06),
                           width * 0.9, h * 0.12, fc=INK, lw=0, zorder=5))
    ax.add_patch(Rectangle((x + width * 0.30, y_sight - h * 0.082),
                           width * 0.15, h * 0.164, fc=SUB, lw=0, zorder=5))


def draw_total_station(ax, x, y_ground, height, *, width=0.7):
    """高さは地面から測距・測角の中心まで。"""
    center = y_ground + height
    joint = center - height * 0.20
    _tripod(ax, x, y_ground, joint, width)
    ax.add_patch(Rectangle((x - width * 0.28, joint), width * 0.56, height * 0.35,
                           fc=INK, lw=0, zorder=4))
    ax.plot(x, center, "o", ms=7, mfc="white", mec=SUB, mew=AUX, zorder=5)


def draw_target(ax, x, y_ground, height, *, width=0.28):
    """プリズムの中心をポールの目標高に置く。"""
    y = y_ground + height
    ax.plot([x, x], [y_ground, y], color=INK, lw=MAIN, zorder=3)
    points = [(x - width / 2, y), (x, y + height * 0.07),
              (x + width / 2, y), (x, y - height * 0.07)]
    ax.add_patch(Polygon(points, facecolor="white", edgecolor=INK, lw=MAIN, zorder=4))


def sight_line(ax, x0, x1, y, *, y1=None, color=None):
    """終点の高さを変えると、誤差を表す赤紫の実線になる。"""
    tilted = y1 is not None and y1 != y
    return ax.plot([x0, x1], [y, y1 if tilted else y],
                   color=color or (ER if tilted else LV), lw=MAIN,
                   linestyle="-" if tilted else (0, (5, 3)), zorder=3)[0]


def dim_arrow(ax, p0, p1, text, color=INK, *, offset=(0, 0), style="<->",
              size=20, ha="center", va="center"):
    """両端の座標は読み位置に一致させ、文字だけをポイント単位でずらす。"""
    arrow = FancyArrowPatch(p0, p1, arrowstyle=style, mutation_scale=16, color=color,
                            lw=MAIN, shrinkA=0, shrinkB=0, zorder=6)
    ax.add_patch(arrow)
    if text:
        label(ax, (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, text,
              color=color, offset=offset, size=size, ha=ha, va=va)
    return arrow


def angle_arc(ax, center, r, theta0, theta1, text, *, color=INK, label_radius=1.25):
    """角度は度、反時計回り。真円を使う図は aspect='equal' で作る。"""
    arc = Arc(center, 2 * r, 2 * r, theta1=theta0, theta2=theta1,
              lw=MAIN, color=color, zorder=5)
    ax.add_patch(arc)
    mid = np.deg2rad(theta0 + ((theta1 - theta0) % 360) / 2)
    if text:
        label(ax, center[0] + label_radius * r * np.cos(mid),
              center[1] + label_radius * r * np.sin(mid), text, color=color)
    return arc


def right_angle(ax, corner, d1, d2, size):
    """角をはさむ二方向のベクトルから直角記号を描く。"""
    corner = np.asarray(corner)
    u = size * np.asarray(d1) / np.linalg.norm(d1)
    v = size * np.asarray(d2) / np.linalg.norm(d2)
    pts = np.array([corner + u, corner + u + v, corner + v])
    return ax.plot(*pts.T, color=SUB, lw=AUX, zorder=5)[0]
