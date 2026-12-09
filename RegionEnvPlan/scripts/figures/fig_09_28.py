# -*- coding: utf-8 -*-
"""09-28-fig: 中山間の集落は通勤・買い物・通院・通学を地方中心都市に頼る。その中心都市も元気を失っている。"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "deck_v2"))
import figlib as F  # noqa: E402
from matplotlib.patches import Polygon  # noqa: E402

DECK = Path(__file__).resolve().parents[2] / "9th_HillyMountain_中山間地域の現状と課題"

CX = 6.05          # 中心都市の中央
CITY_Y = 1.55      # 中心都市の地面


def village(ax, x, y, mirror=False):
    """山あいの集落。(x, y) は山形の底辺の中央。淡い緑の山形の上に家 3 軒。"""
    w, h = 2.1, 0.62
    xs = np.linspace(-w / 2, w / 2, 60)
    ys = h * np.cos(xs / (w / 2) * np.pi / 2) ** 1.5
    pts = [(x + a, y + b) for a, b in zip(xs, ys)]
    ax.add_patch(Polygon(pts, closed=True, fc=F.MTN_T, ec=F.MTN, lw=F.AUX, zorder=2))
    offs = (-0.48, 0.0, 0.48)
    for dx in offs:
        hy = y + h * np.cos(dx / (w / 2) * np.pi / 2) ** 1.5 - 0.04
        F.house(ax, x + dx, hy, 0.34)


def city(ax):
    for bx, bw, bh in ((5.15, 0.46, 1.15), (5.68, 0.44, 1.6), (6.2, 0.42, 1.0), (6.7, 0.46, 1.35)):
        F.building(ax, bx, CITY_Y, bw, bh, rows=max(2, int(bh / 0.34)), cols=2)
    F.house(ax, 4.62, CITY_Y, 0.36, roof=F.ROOF_GRAY, wall=F.WALL_GRAY)
    F.house(ax, 7.2, CITY_Y, 0.36, roof=F.ROOF_GRAY, wall=F.WALL_GRAY)
    ax.plot([4.25, 7.55], [CITY_Y, CITY_Y], color=F.URBAN, lw=F.AUX, zorder=5)


def main():
    fig, ax = F.new_figure("wide", margins=(0.0, 0.0, 1.0, 1.0))
    ax.set_xlim(0, 12.1)
    ax.set_ylim(0, 4.9)

    city(ax)
    F.tag(ax, CX, 1.0, "地方中心都市", color=F.URBAN, size=24, zorder=11)

    # 課題の札と下向きの矢印
    F.tag(ax, CX, 4.4, "人口減少・商店街の衰退", color=F.ISSUE, size=24, zorder=11)
    F.arrow(ax, (CX, 4.0), (CX, 3.3), color=F.ISSUE)

    # 集落（左 2・右 2）
    vil = {"ul": (1.35, 2.75), "ll": (1.35, 0.45), "ur": (10.75, 2.75), "lr": (10.75, 0.45)}
    for x, y in vil.values():
        village(ax, x, y)
    F.label(ax, 1.35, 4.05, "集落", color=F.SUB, size=22)

    # 集落から中心都市への矢印とことば
    links = [
        ((2.55, 3.05), (4.3, 2.45), "通勤", (3.25, 3.25)),
        ((2.55, 0.75), (4.3, 1.45), "買い物", (3.65, 0.62)),
        ((9.55, 3.05), (7.8, 2.45), "通院", (8.85, 3.25)),
        ((9.55, 0.75), (7.8, 1.45), "通学", (8.45, 0.62)),
    ]
    for p0, p1, word, lp in links:
        F.arrow(ax, p0, p1, color=F.INK, lw=F.MAIN)
        F.label(ax, lp[0], lp[1], word, size=24, weight="bold")

    F.save(fig, DECK, "09-28-fig")


if __name__ == "__main__":
    main()
