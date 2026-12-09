# -*- coding: utf-8 -*-
"""09-04-fig: 平野から山あいまでの断面。都市的・平地・中間・山間の 4 区分と「中山間地域」の範囲。"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "deck_v2"))
import figlib as F  # noqa: E402
from matplotlib.patches import Polygon, Rectangle  # noqa: E402

DECK = Path(__file__).resolve().parents[2] / "9th_HillyMountain_中山間地域の現状と課題"


def ground(x):
    """地表の高さ。x = 0〜12。左が平野、右が山。"""
    x = np.asarray(x, dtype=float)
    y = np.full_like(x, 1.55)
    m = (x > 6.0) & (x <= 9.0)
    y[m] = 1.55 + 0.42 * (x[m] - 6.0)
    m = x > 9.0
    y[m] = 2.81 + 0.55 * (x[m] - 9.0) - 0.085 * (x[m] - 9.0) ** 2
    return y


def main():
    fig, ax = F.new_figure("wide", margins=(0.0, 0.0, 1.0, 1.0))
    ax.set_xlim(0, 12.1)
    ax.set_ylim(0, 4.9)

    xs = np.linspace(0, 12.1, 400)
    ys = ground(xs)
    ax.add_patch(Polygon(list(zip(xs, ys)) + [(12.1, 0.95), (0, 0.95)], closed=True,
                         fc=F.SOIL, ec="none", zorder=1))
    ax.plot(xs, ys, color=F.SOIL_LINE, lw=F.MAIN, zorder=3)

    # 区分の帯（下）
    zones = [("都市的地域", 0.0, 3.0), ("平地農業地域", 3.0, 6.0),
             ("中間農業地域", 6.0, 9.0), ("山間農業地域", 9.0, 12.1)]
    for name, x0, x1 in zones:
        ax.add_patch(Rectangle((x0 + 0.04, 0.12), x1 - x0 - 0.08, 0.74, fc=F.TYPE_TINTS[name],
                               ec=F.TYPE_COLORS[name], lw=F.AUX, zorder=2))
        F.label(ax, (x0 + x1) / 2, 0.49, name, color=F.TYPE_COLORS[name], size=24, weight="bold", halo=0)
        if x0 > 0:
            ax.plot([x0, x0], [0.95, 3.4 if x0 != 6.0 else 4.5], color=F.SUB, lw=1.0, ls=(0, (4, 4)), zorder=2)

    # 都市: ビルと家
    for bx, bw, bh in ((0.55, 0.42, 1.15), (1.05, 0.36, 0.8), (1.52, 0.46, 1.45), (2.08, 0.36, 0.95)):
        F.building(ax, bx, 1.55, bw, bh, rows=max(2, int(bh / 0.32)), cols=2)
    F.house(ax, 2.62, 1.55, 0.34, roof=F.ROOF_GRAY, wall=F.WALL_GRAY)

    # 平地: 広い田と家
    for x0 in (3.25, 4.25, 5.1):
        ax.add_patch(Rectangle((x0, 1.47), 0.78 if x0 < 5 else 0.7, 0.10, fc=F.PADDY, ec=F.PADDY_LINE, lw=1.2, zorder=4))
    F.house(ax, 4.14, 1.55, 0.34)
    F.tree(ax, 4.62, 1.55, 0.42)

    # 中間: 段々の田（棚田）と家、ところどころに木
    for x0 in (6.35, 7.05, 7.75, 8.45):
        y0 = float(ground([x0])[0])
        ax.add_patch(Polygon([(x0, y0), (x0 + 0.5, y0), (x0 + 0.5, float(ground([x0 + 0.5])[0])),
                              ], closed=True, fc=F.SOIL, ec="none", zorder=3.5))
        ax.add_patch(Rectangle((x0, y0 - 0.02), 0.5, 0.09, fc=F.PADDY, ec=F.PADDY_LINE, lw=1.2, zorder=4))
    for hx in (6.98, 8.38):
        F.house(ax, hx - 0.12, float(ground([hx - 0.12])[0]) + 0.07, 0.28)
    for tx in (7.62, 8.86):
        F.tree(ax, tx, float(ground([tx])[0]), 0.5)

    # 山間: 森と小さな田、家が 1 軒
    for tx in np.arange(9.25, 11.75, 0.34):
        if 10.28 < tx < 10.95:
            continue
        F.tree(ax, tx, float(ground([tx])[0]) - 0.02, 0.52, kind="conifer")
    gx = 10.42
    gy = float(ground([gx])[0])
    ax.add_patch(Polygon([(gx, gy), (gx + 0.46, gy), (gx + 0.46, float(ground([gx + 0.46])[0]))],
                         closed=True, fc=F.SOIL, ec="none", zorder=3.5))
    ax.add_patch(Rectangle((gx, gy - 0.02), 0.46, 0.09, fc=F.PADDY, ec=F.PADDY_LINE, lw=1.2, zorder=4))
    F.house(ax, gx + 0.3, gy + 0.07, 0.26)

    # 「中山間地域」の範囲
    ax.annotate("", xy=(6.02, 4.5), xytext=(12.05, 4.5), zorder=10,
                arrowprops=dict(arrowstyle="<|-|>", color=F.ISSUE, lw=F.MAIN, mutation_scale=22))
    F.tag(ax, 9.03, 4.5, "中山間地域", color=F.ISSUE, size=26, zorder=11)
    F.label(ax, 4.5, 2.55, "平野", color=F.SUB, size=22)
    F.label(ax, 7.3, 3.45, "平野の外縁", color=F.SUB, size=22)
    F.label(ax, 10.6, 2.2, "山あい", color=F.SUB, size=22, halo=0)
    F.save(fig, DECK, "09-04-fig")


if __name__ == "__main__":
    main()
