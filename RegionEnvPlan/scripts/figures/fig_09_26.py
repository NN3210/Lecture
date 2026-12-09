# -*- coding: utf-8 -*-
"""09-26-fig: 過疎化の悪循環。4 つの箱を時計回りの輪にし、外から「働き口が少ない」がきっかけとして入る。"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "deck_v2"))
import figlib as F  # noqa: E402
from matplotlib.patches import FancyBboxPatch  # noqa: E402

DECK = Path(__file__).resolve().parents[2] / "9th_HillyMountain_中山間地域の現状と課題"

BW, BH = 3.55, 1.0          # 箱の大きさ（すべて同じ）
SIZE = 24                   # 箱の文字
ALW, ASC = 5.0, 34          # 太い矢印


def box(ax, cx, cy, text, *, fc=F.WHITE, ec=F.INK, color=F.INK):
    ax.add_patch(FancyBboxPatch((cx - BW / 2, cy - BH / 2), BW, BH,
                                boxstyle="round,pad=0,rounding_size=0.2",
                                fc=fc, ec=ec, lw=F.MAIN, zorder=4))
    F.label(ax, cx, cy, text, color=color, size=SIZE, weight="bold", halo=0, zorder=5)


def main():
    fig, ax = F.new_figure("wide", margins=(0.0, 0.0, 1.0, 1.0))
    ax.set_xlim(0, 12.1)
    ax.set_ylim(0, 4.9)

    xl, xr = 5.05, 9.95          # 輪の左右の列
    yt, yb = 3.7, 1.2            # 輪の上下の段
    g = 0.12                     # 矢印と箱のすき間

    box(ax, xl, yt, "若い人が出ていく")
    box(ax, xr, yt, "人口が減り高齢化")
    box(ax, xr, yb, "店・学校・病院が減る")
    box(ax, xl, yb, "暮らしにくくなる")

    # 輪の矢印（時計回り）
    F.arrow(ax, (xl + BW / 2 + g, yt), (xr - BW / 2 - g, yt), color=F.ISSUE, lw=ALW, scale=ASC)
    F.arrow(ax, (xr, yt - BH / 2 - g), (xr, yb + BH / 2 + g), color=F.ISSUE, lw=ALW, scale=ASC)
    F.arrow(ax, (xr - BW / 2 - g, yb), (xl + BW / 2 + g, yb), color=F.ISSUE, lw=ALW, scale=ASC)
    F.arrow(ax, (xl, yb + BH / 2 + g), (xl, yt - BH / 2 - g), color=F.ISSUE, lw=ALW, scale=ASC)

    # 中央の札
    F.label(ax, (xl + xr) / 2, (yt + yb) / 2, "悪循環", color=F.ISSUE, size=26, weight="bold", halo=0)

    # きっかけ（輪の左外）
    tw = 2.7
    tx, ty = 0.2 + tw / 2, (yt + yb) / 2
    ax.add_patch(FancyBboxPatch((tx - tw / 2, ty - BH / 2), tw, BH,
                                boxstyle="round,pad=0,rounding_size=0.2",
                                fc=F.ISSUE_T, ec=F.ISSUE, lw=F.MAIN, zorder=4))
    F.label(ax, tx, ty, "働き口が少ない", color=F.INK, size=SIZE, weight="bold", halo=0, zorder=5)
    F.arrow(ax, (tx + 0.35, ty + BH / 2 + g), (xl - BW / 2 - g, yt), color=F.ISSUE,
            lw=ALW, scale=ASC, curve=-0.35)

    F.save(fig, DECK, "09-26-fig")


if __name__ == "__main__":
    main()
