# -*- coding: utf-8 -*-
"""09-19-fig: 農地の傾斜 1/100 と 1/20 を、横から見た 2 つの坂で比べる（高さは約 4.5 倍に強調）。"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "deck_v2"))
import figlib as F  # noqa: E402
from matplotlib.patches import Polygon  # noqa: E402

DECK = Path(__file__).resolve().parents[2] / "9th_HillyMountain_中山間地域の現状と課題"

X0, X1 = 0.55, 6.15            # 水平 100 m の両端（インチ）
SX = (X1 - X0) / 100.0         # 水平の倍率（インチ / m）
SY = SX * 4.5                  # 高さの倍率（4.5 倍に強調）
TICK = 0.09                    # 寸法線の端線の半分の長さ


def dim_h(ax, x0, x1, y, text):
    """水平の寸法線（両端に端線）と、その下の数字。"""
    ax.plot([x0, x1], [y, y], color=F.INK, lw=F.AUX, zorder=5)
    for x in (x0, x1):
        ax.plot([x, x], [y - TICK, y + TICK], color=F.INK, lw=F.AUX, zorder=5)
    F.label(ax, (x0 + x1) / 2, y - 0.27, text, size=22)


def dim_v(ax, x, y0, y1, text):
    """鉛直の寸法線（両端に端線）と、その右の数字。"""
    ax.plot([x, x], [y0, y1], color=F.INK, lw=F.AUX, zorder=5)
    for y in (y0, y1):
        ax.plot([x - TICK, x + TICK], [y, y], color=F.INK, lw=F.AUX, zorder=5)
    F.label(ax, x + 0.18, (y0 + y1) / 2, text, size=22, ha="left")


def slope(ax, base_y, rise_m, name, color, text_h, tag_dy):
    top = base_y + rise_m * SY
    ax.add_patch(Polygon([(X0, base_y), (X1, base_y), (X1, top)], closed=True,
                         fc=F.SOIL, ec=F.SOIL_LINE, lw=F.MAIN, joinstyle="round", zorder=3))
    dim_h(ax, X0, X1, base_y - 0.28, "100 m")
    dim_v(ax, X1 + 0.25, base_y, top, text_h)
    F.tag(ax, X0 + 0.78, base_y + tag_dy, name, color=color, size=22, zorder=8)


def main():
    fig, ax = F.new_figure("side", margins=(0.0, 0.0, 1.0, 1.0))
    ax.set_xlim(0, 7.4)
    ax.set_ylim(0, 4.9)

    slope(ax, 3.62, 1, "傾斜 1/100", F.FLAT, "1 m", 0.82)
    slope(ax, 0.86, 5, "傾斜 1/20", F.MID, "5 m", 1.36)

    F.label(ax, 7.3, 0.22, "高さは強調", color=F.SUB, size=18, ha="right", halo=0)
    F.save(fig, DECK, "09-19-fig")


if __name__ == "__main__":
    main()
