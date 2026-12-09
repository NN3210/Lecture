# -*- coding: utf-8 -*-
"""09-16-fig: 農業地域類型（平地・中間・山間）が耕地率と林野率で決まることを示す領域図。"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "deck_v2"))
import figlib as F  # noqa: E402
from matplotlib.patches import Polygon  # noqa: E402

DECK = Path(__file__).resolve().parents[2] / "9th_HillyMountain_中山間地域の現状と課題"

MTN_POLY = [(0, 80), (10, 80), (10, 90), (0, 100)]
FLAT_POLY = [(20, 0), (60, 0), (60, 40), (50, 50), (20, 50)]
SLOPE_POLY = [(20, 50), (50, 50), (20, 80)]
MID_POLY = [(0, 0), (20, 0), (20, 80), (10, 90), (10, 80), (0, 80)]


def region(ax, pts, fc, ec, z=2):
    p = Polygon(pts, closed=True, fc=fc, ec=ec, lw=F.AUX, zorder=z, joinstyle="miter")
    ax.add_patch(p)
    return p


def stripes(ax, pts, width=3.0):
    """斜めのしま（青と橙の交互）を領域で切り抜いて描く。"""
    clip = Polygon(pts, closed=True, fc="none", ec="none", transform=ax.transData)
    ax.add_patch(clip)
    k = 0
    for c in np.arange(-120, 200, width):
        band = Polygon([(c, -10), (c + width, -10), (c + width - 110, 100), (c - 110, 100)],
                       closed=True, fc=F.FLAT_T if k % 2 == 0 else F.MID_T, ec="none", zorder=2)
        ax.add_patch(band)
        band.set_clip_path(clip)
        k += 1
    edge = Polygon(pts, closed=True, fc="none", ec=F.INK, lw=F.AUX, zorder=3)
    ax.add_patch(edge)


def main():
    w_in = 8.6
    fig, ax = F.new_chart("wide", left=0.12, right=0.12 + w_in / 12.1, bottom=0.2, top=0.93)
    ax.set_xlim(0, 60)
    ax.set_ylim(0, 100)

    # 補助の破線（軸から領域の境界まで）
    dash = dict(color=F.SUB, lw=1.0, ls=(0, (4, 4)), zorder=4)
    ax.plot([10, 10], [0, 26], **dash)
    ax.plot([10, 10], [40, 80], **dash)
    ax.plot([0, 20], [50, 50], **dash)

    region(ax, MID_POLY, F.MID_T, F.MID)
    region(ax, FLAT_POLY, F.FLAT_T, F.FLAT)
    stripes(ax, SLOPE_POLY)
    region(ax, MTN_POLY, F.MTN_T, F.MTN, z=3)

    # あり得ない領域との境界（耕地率＋林野率＝100）
    ax.plot([0, 60], [100, 40], color=F.SUB, lw=1.0, zorder=5)

    F.label(ax, 48, 90, "合計が 100% を超える\n（ありえない）", color=F.SUB, size=20, halo=0, zorder=6)

    # ラベル
    F.label(ax, 10, 33, "中間農業地域", color=F.MID, size=24, weight="bold", halo=0, zorder=6)
    F.label(ax, 39, 22, "平地農業地域", color=F.FLAT, size=24, weight="bold", halo=0, zorder=6)
    ax.plot([6, 15.4], [90, 95.5], color=F.MTN, lw=F.AUX, zorder=6)
    F.label(ax, 16, 96, "山間農業地域", color=F.MTN, size=24, weight="bold", ha="left", halo=0, zorder=6)
    ax.plot([27, 36.2], [60, 70.5], color=F.INK, lw=F.AUX, zorder=6)
    F.label(ax, 37, 71.5, "傾斜で分かれる", color=F.INK, size=22, weight="bold", ha="left", halo=0, zorder=6)

    # 軸
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    for sp in ("left", "bottom"):
        ax.spines[sp].set_color(F.INK)
        ax.spines[sp].set_linewidth(F.AUX)
        ax.spines[sp].set_zorder(7)
    ax.set_xticks([0, 10, 20, 40, 60])
    ax.set_yticks([0, 50, 80, 100])
    ax.tick_params(length=5, width=F.AUX, labelsize=20)
    ax.set_xlabel("耕地率（%）", fontsize=22, labelpad=6)
    ax.set_ylabel("林野率（%）", fontsize=22, labelpad=10)
    ax.yaxis.set_label_coords(-0.085, 0.5)
    ax.xaxis.set_label_coords(0.5, -0.14)
    F.save(fig, DECK, "09-16-fig")


if __name__ == "__main__":
    main()
