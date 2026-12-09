# -*- coding: utf-8 -*-
"""09-32-fig: 都市農村交流。都市と農村の間を人・物・お金が行き来し、互いに得をする関係。"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "deck_v2"))
import figlib as F  # noqa: E402
from matplotlib.patches import FancyArrow, Polygon, Rectangle  # noqa: E402

DECK = Path(__file__).resolve().parents[2] / "9th_HillyMountain_中山間地域の現状と課題"
GY = 1.35  # 地面の高さ


def band_arrow(ax, x0, x1, y, color):
    """太い帯の形の横向き矢印（x0 から x1 へ）。"""
    dx = x1 - x0
    ax.add_patch(FancyArrow(x0, y, dx, 0, width=0.46, head_width=0.9, head_length=0.62,
                            length_includes_head=True, fc=color, ec="none", zorder=5))


def main():
    fig, ax = F.new_figure("wide", margins=(0.0, 0.0, 1.0, 1.0))
    ax.set_xlim(0, 12.1)
    ax.set_ylim(0, 4.9)

    # ---- 都市（左）
    ax.plot([0.15, 2.95], [GY, GY], color=F.SOIL_LINE, lw=F.MAIN, zorder=3)
    for bx, bw, bh in ((0.5, 0.44, 1.6), (1.02, 0.38, 1.05), (1.54, 0.48, 2.0), (2.08, 0.4, 1.3)):
        F.building(ax, bx, GY, bw, bh, rows=max(2, int(bh / 0.32)), cols=2)
    for px in (2.5, 2.85):
        F.person(ax, px, GY - 0.02, 0.5, color=F.URBAN, z=8)
    F.tag(ax, 1.55, 0.62, "都市", color=F.URBAN, fill=F.URBAN_T, size=26)

    # ---- 農村（右）
    xs = np.linspace(9.15, 12.0, 200)
    ys = GY + 1.75 * np.exp(-((xs - 11.0) / 1.0) ** 2)
    ax.add_patch(Polygon(list(zip(xs, ys)) + [(12.0, GY), (9.15, GY)], closed=True, fc=F.MTN_T, ec=F.MTN, lw=F.AUX, zorder=1))
    ax.plot([9.15, 12.0], [GY, GY], color=F.SOIL_LINE, lw=F.MAIN, zorder=3)
    # 棚田の帯（斜面に 3 段）
    for i, (tx, tw) in enumerate(((9.95, 0.7), (10.12, 0.6), (10.3, 0.5))):
        ty = GY + 0.3 + i * 0.36
        ax.add_patch(Rectangle((tx, ty), tw, 0.1, fc=F.PADDY, ec=F.PADDY_LINE, lw=1.2, zorder=4))
    F.house(ax, 9.5, GY, 0.42)
    F.house(ax, 11.45, GY, 0.42)
    F.house(ax, 11.05, GY + 1.05, 0.32)
    F.tree(ax, 11.85, GY, 0.6)
    F.tree(ax, 11.55, GY + 0.9, 0.5, kind="conifer")
    F.tag(ax, 10.6, 0.62, "農村", color=F.MTN, fill=F.MTN_T, size=26)

    # ---- 中央の 2 本の矢印
    band_arrow(ax, 3.4, 8.7, 3.05, F.URBAN)
    F.label(ax, 6.05, 3.88, "訪れる・泊まる・買う", color=F.URBAN, size=24, weight="bold")
    band_arrow(ax, 8.7, 3.4, 1.95, F.MTN)
    F.label(ax, 6.05, 1.1, "農産物・体験・やすらぎ", color=F.MTN, size=24, weight="bold")

    F.save(fig, DECK, "09-32-fig")


if __name__ == "__main__":
    main()
