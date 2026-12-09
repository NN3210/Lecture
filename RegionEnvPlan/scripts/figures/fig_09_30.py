# -*- coding: utf-8 -*-
"""09-30a/b/c-fig: 「対策の柱は 3 つ」のカード用の小さな絵（文字なし）。
a = 定住環境の形成（家・道・診療所・水道）、b = 就業機会の拡大（田畑→加工場→直売所）、
c = 都市農村交流（都市と農村の間を行き来する 2 本の矢印）。"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "deck_v2"))
import figlib as F  # noqa: E402
from matplotlib.patches import Circle, Polygon, Rectangle  # noqa: E402

DECK = Path(__file__).resolve().parents[2] / "9th_HillyMountain_中山間地域の現状と課題"
W, H = F.BOXES["col3"]
LW = F.AUX          # 部品の輪郭（3 点共通）
GROUND = 0.6       # 地面の高さ（3 点共通）


def frame():
    fig, ax = F.new_figure("col3", margins=(0.0, 0.0, 1.0, 1.0))
    ax.set_xlim(0, W)
    ax.set_ylim(0, H)
    return fig, ax


def ground_line(ax, x0=0.1, x1=W - 0.1):
    ax.plot([x0, x1], [GROUND, GROUND], color=F.SOIL_LINE, lw=F.MAIN, zorder=3,
            solid_capstyle="round")


def block_arrow(ax, x0, x1, y, color, *, t=0.13, head=0.30, hw=0.27):
    """太い矢印（塗りの多角形）。x0 から x1 の向き。"""
    d = 1 if x1 > x0 else -1
    xb = x1 - d * head
    pts = [(x0, y - t), (xb, y - t), (xb, y - hw), (x1, y), (xb, y + hw), (xb, y + t), (x0, y + t)]
    ax.add_patch(Polygon(pts, closed=True, fc=color, ec="none", zorder=6))


# ------------------------------------------------------------------ a 定住環境の形成
def fig_a():
    fig, ax = frame()
    # 道（家の前を通り、診療所へ続く）
    ax.add_patch(Rectangle((0.1, 0.22), W - 0.2, GROUND - 0.22, fc=F.ROAD, ec="none", zorder=2))
    for x in (0.3, 0.85, 1.4, 1.95, 2.5, 3.05):
        ax.plot([x, x + 0.3], [0.41, 0.41], color=F.WHITE, lw=F.MAIN, zorder=3,
                solid_capstyle="butt")
    ground_line(ax)
    # 家 2 軒
    F.house(ax, 0.5, GROUND, 0.7, lw=LW)
    F.house(ax, 1.38, GROUND, 0.7, lw=LW)
    # 水滴（水道）
    cx, cy, r = 2.03, 1.2, 0.19
    ax.add_patch(Circle((cx, cy), r, fc=F.WATER, ec=F.FLAT, lw=LW, zorder=6))
    ax.add_patch(Polygon([(cx - r * 0.93, cy + r * 0.37), (cx, cy + r * 2.5), (cx + r * 0.93, cy + r * 0.37)],
                         closed=True, fc=F.WATER, ec="none", zorder=6.1))
    ax.plot([cx - r * 0.93, cx, cx + r * 0.93], [cy + r * 0.37, cy + r * 2.5, cy + r * 0.37],
            color=F.FLAT, lw=LW, zorder=6.2, solid_joinstyle="round")
    # 診療所（白い建物に赤紫の十字）
    bx, bw, bh = 3.0, 1.0, 1.25
    ax.add_patch(Rectangle((bx - bw / 2, GROUND), bw, bh, fc=F.WHITE, ec=F.INK, lw=LW, zorder=6))
    ax.add_patch(Rectangle((bx - bw / 2 - 0.05, GROUND + bh), bw + 0.1, 0.1, fc=F.FACE, ec=F.INK,
                           lw=LW, zorder=6.1))
    ccx, ccy, a, b = bx, GROUND + bh * 0.55, 0.3, 0.1
    ax.add_patch(Rectangle((ccx - b, ccy - a), 2 * b, 2 * a, fc=F.ISSUE, ec="none", zorder=7))
    ax.add_patch(Rectangle((ccx - a, ccy - b), 2 * a, 2 * b, fc=F.ISSUE, ec="none", zorder=7))
    F.save(fig, DECK, "09-30a-fig")


# ------------------------------------------------------------------ b 就業機会の拡大
def fig_b():
    fig, ax = frame()
    ground_line(ax)
    # 田畑（区画）
    x0, x1, y1 = 0.12, 1.02, 1.5
    ax.add_patch(Rectangle((x0, GROUND), x1 - x0, y1 - GROUND, fc=F.FIELD, ec=F.FIELD_LINE, lw=LW, zorder=4))
    ax.plot([(x0 + x1) / 2] * 2, [GROUND, y1], color=F.FIELD_LINE, lw=LW, zorder=4.1)
    ax.plot([x0, x1], [(GROUND + y1) / 2] * 2, color=F.FIELD_LINE, lw=LW, zorder=4.1)
    # 加工場（三角屋根、箱を 1 つ）
    hx, hw, hh = 1.78, 0.62, 0.62
    ax.add_patch(Rectangle((hx - hw / 2, GROUND), hw, hh, fc=F.WALL, ec=F.INK, lw=LW, zorder=6))
    ax.add_patch(Polygon([(hx - hw / 2 - 0.08, GROUND + hh), (hx, GROUND + hh + 0.42),
                          (hx + hw / 2 + 0.08, GROUND + hh)], closed=True, fc=F.ROOF, ec=F.INK, lw=LW, zorder=6.1))
    ax.add_patch(Rectangle((hx - 0.17, GROUND + 0.16), 0.34, 0.26, fc=F.SOIL, ec=F.SOIL_LINE, lw=LW, zorder=6.2))
    ax.plot([hx - 0.17, hx + 0.17], [GROUND + 0.35, GROUND + 0.35], color=F.SOIL_LINE, lw=LW, zorder=6.3)
    # 直売所（ひさしのある店、棚に丸い野菜）
    sx, sw, sh = 3.05, 0.95, 0.95
    ax.add_patch(Rectangle((sx - sw / 2, GROUND), sw, sh, fc=F.WALL, ec=F.INK, lw=LW, zorder=6))
    ax.add_patch(Polygon([(sx - sw / 2 - 0.1, GROUND + sh - 0.02), (sx - sw / 2 + 0.02, GROUND + sh + 0.24),
                          (sx + sw / 2 - 0.02, GROUND + sh + 0.24), (sx + sw / 2 + 0.1, GROUND + sh - 0.02)],
                         closed=True, fc=F.ROOF, ec=F.INK, lw=LW, zorder=6.2))
    shelf = GROUND + 0.35
    ax.plot([sx - sw / 2 + 0.08, sx + sw / 2 - 0.08], [shelf, shelf], color=F.INK, lw=LW, zorder=6.3)
    for vx in (sx - 0.24, sx, sx + 0.24):
        ax.add_patch(Circle((vx, shelf + 0.1), 0.1, fc=F.FOREST, ec=F.FOREST_DARK, lw=LW, zorder=6.4))
    # 細い矢印 2 本（左から右へ）
    ay = 1.0
    F.arrow(ax, (x1 + 0.06, ay), (hx - hw / 2 - 0.1, ay), lw=F.MAIN, scale=16)
    F.arrow(ax, (hx + hw / 2 + 0.1, ay), (sx - sw / 2 - 0.12, ay), lw=F.MAIN, scale=16)
    F.save(fig, DECK, "09-30b-fig")


# ------------------------------------------------------------------ c 都市農村交流
def fig_c():
    fig, ax = frame()
    ground_line(ax)
    # 都市（ビル 2 棟）
    F.building(ax, 0.42, GROUND, 0.46, 1.6, rows=5, cols=2, lw=LW)
    F.building(ax, 0.95, GROUND, 0.44, 1.1, rows=3, cols=2, lw=LW)
    # 農村（山と家）
    ax.add_patch(Polygon([(2.5, GROUND), (3.1, GROUND + 1.55), (3.65, GROUND)], closed=True,
                         fc=F.FOREST, ec=F.FOREST_DARK, lw=LW, zorder=4))
    F.house(ax, 2.95, GROUND, 0.55, lw=LW)
    # 行き来する 2 本の矢印
    block_arrow(ax, 1.3, 2.4, 1.7, F.URBAN)
    block_arrow(ax, 2.4, 1.3, 1.08, F.MTN)
    F.save(fig, DECK, "09-30c-fig")


def main():
    fig_a()
    fig_b()
    fig_c()


if __name__ == "__main__":
    main()
