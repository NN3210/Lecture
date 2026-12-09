# -*- coding: utf-8 -*-
"""09-05a/b/c-fig: 「中山間地域の特徴は 3 つ」のカード用の小さな絵（文字なし）。
a = 地形（急な斜面と森、わずかな棚田）、b = 距離（山あいの家から遠い市街地へ曲がりくねった道）、
c = 仕事と人口（空き家と残る人、市街地へ出ていく人）。
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "deck_v2"))
import figlib as F  # noqa: E402
from matplotlib.patches import Polygon, Rectangle  # noqa: E402

DECK = Path(__file__).resolve().parents[2] / "9th_HillyMountain_中山間地域の現状と課題"
W, H = F.BOXES["col3"]


def frame():
    fig, ax = F.new_figure("col3", margins=(0.0, 0.0, 1.0, 1.0))
    ax.set_xlim(0, W)
    ax.set_ylim(0, H)
    return fig, ax


# ------------------------------------------------------------------ a: 地形
def fig_a():
    fig, ax = frame()
    x0, y0, x1, y1 = 0.40, 0.20, 3.15, 1.72     # 斜面の下端と上端
    k = (y1 - y0) / (x1 - x0)

    def g(x):
        return y0 + k * (x - x0)

    pts = [(0, y0), (x0, y0), (x1, y1), (W, y1), (W, 0), (0, 0)]
    ax.add_patch(Polygon(pts, closed=True, fc=F.SOIL, ec="none", zorder=1))
    ax.plot([0, x0, x1, W], [y0, y0, y1, y1], color=F.SOIL_LINE, lw=F.MAIN, zorder=3)

    # 棚田 3 段（斜面の下のほう）
    terr = [(0.66, 0.34), (1.06, 0.34), (1.46, 0.34)]
    for tx, tw in terr:
        ty = g(tx + tw)
        ax.add_patch(Polygon([(tx, g(tx)), (tx, ty), (tx + tw, ty)], closed=True,
                             fc=F.SOIL, ec="none", zorder=3.5))
        ax.add_patch(Rectangle((tx, ty - 0.02), tw, 0.08, fc=F.PADDY, ec=F.PADDY_LINE,
                               lw=F.AUX, zorder=4))
        ax.plot([tx, tx], [g(tx), ty], color=F.SOIL_LINE, lw=F.AUX, zorder=4)

    # 針葉樹（斜面の大部分と上の平ら）
    for tx in np.arange(1.98, 3.52, 0.27):
        F.tree(ax, tx, (g(tx) if tx < x1 else y1) - 0.02, 0.52, kind="conifer", lw=F.AUX)
    F.save(fig, DECK, "09-05a-fig")


# ------------------------------------------------------------------ b: 距離
def mountain(ax, cx, base, w, h):
    ax.add_patch(Polygon([(cx - w / 2, base), (cx, base + h), (cx + w / 2, base)], closed=True,
                         fc=F.FOREST, ec=F.FOREST_DARK, lw=F.AUX, zorder=2))


def smooth(pts, n=5):
    """折れ線を Chaikin 法でなめらかにする（端点は固定）。"""
    p = np.asarray(pts, dtype=float)
    for _ in range(n):
        q = [p[0]]
        for i in range(len(p) - 1):
            q.append(0.75 * p[i] + 0.25 * p[i + 1])
            q.append(0.25 * p[i] + 0.75 * p[i + 1])
        q.append(p[-1])
        p = np.array(q)
    return p


def fig_b():
    fig, ax = frame()
    # 道の途中の山 2 つ（道はこれを避けて曲がる）
    mountain(ax, 1.62, 0.52, 0.78, 0.38)
    mountain(ax, 2.02, 1.12, 0.74, 0.34)

    # 曲がりくねった長い道（左下の家 から 右上のビル）
    road = smooth([(0.75, 0.36), (2.45, 0.36), (2.55, 1.00), (1.15, 1.00),
                   (1.15, 1.60), (2.80, 1.60), (3.05, 1.80)])
    ax.plot(road[:, 0], road[:, 1], color=F.ROAD, lw=6.0, solid_capstyle="round", zorder=3)

    # 左下の家、右上のビル
    F.house(ax, 0.48, 0.16, 0.55, lw=F.AUX, z=6)
    for bx, bw, bh in ((2.98, 0.22, 0.40), (3.24, 0.24, 0.56), (3.49, 0.20, 0.34)):
        F.building(ax, bx, 1.78, bw, bh, rows=2, cols=1, lw=F.AUX)
    F.save(fig, DECK, "09-05b-fig")


# ------------------------------------------------------------------ c: 仕事と人口
def fig_c():
    fig, ax = frame()
    base = 0.25
    ax.plot([0.08, W - 0.08], [base, base], color=F.SOIL_LINE, lw=F.MAIN, zorder=2)
    # 家 3 軒（左は住まい、右の 2 軒は空き家 = 灰）と、家の前に残る人
    F.house(ax, 0.36, base, 0.46, lw=F.AUX)
    F.person(ax, 0.80, base, 0.46, color=F.INK)
    F.house(ax, 1.24, base, 0.46, roof=F.ROOF_GRAY, wall=F.WALL_GRAY, lw=F.AUX)
    F.house(ax, 1.80, base, 0.46, roof=F.ROOF_GRAY, wall=F.WALL_GRAY, lw=F.AUX)

    # 右へ出ていく矢印と、その上を歩いて出ていく人、先にビル
    ay = 1.15
    F.arrow(ax, (0.55, ay), (2.85, ay), color=F.ISSUE, lw=3.2, scale=32)
    F.person(ax, 1.75, ay + 0.12, 0.62, color=F.ISSUE)
    F.building(ax, 3.30, base, 0.55, 1.45, rows=3, cols=2, lw=F.AUX)
    F.save(fig, DECK, "09-05c-fig")


def main():
    fig_a()
    fig_b()
    fig_c()


if __name__ == "__main__":
    main()
