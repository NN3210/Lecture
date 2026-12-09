# -*- coding: utf-8 -*-
"""09-14-fig: 人口集中地区（DID）の決め方。人口密度の高い調査区が隣り合ってかたまりになり、合計人口が基準以上の区域。"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "deck_v2"))
import figlib as F  # noqa: E402
from matplotlib.patches import Polygon, Rectangle  # noqa: E402

DECK = Path(__file__).resolve().parents[2] / "9th_HillyMountain_中山間地域の現状と課題"

COLS, ROWS = 7, 5
X0, Y0 = 0.2, 1.05          # 左下のますの左下（インチ）
PITCH, GAP = 0.66, 0.10     # ますの間隔とすき間
SIZE = PITCH - GAP
MARGIN = 0.07               # 囲み線とますの間

# 人口密度が基準以上のます（列, 行）。行 0 が下。
CLUSTER = {(3, 1), (4, 1), (5, 1), (2, 2), (3, 2), (4, 2), (5, 2), (6, 2), (4, 3), (5, 3)}
ISOLATED = (0, 4)
# かたまりの外周（格子の線の番号、反時計回り）
OUTLINE = [(3, 1), (6, 1), (6, 2), (7, 2), (7, 3), (6, 3), (6, 4), (4, 4), (4, 3), (2, 3), (2, 2), (3, 2)]


def edge_value(u, normal_sign, base):
    """格子の線 u を、外向きの向き normal_sign に応じて、ますの縁から MARGIN だけ外の座標にする。"""
    if normal_sign > 0:
        return base + u * PITCH - GAP + MARGIN
    return base + u * PITCH - MARGIN


def outline_points():
    n = len(OUTLINE)
    lines = []          # 各辺: ("v", x) または ("h", y)
    for i in range(n):
        (ax_, ay_), (bx_, by_) = OUTLINE[i], OUTLINE[(i + 1) % n]
        dx, dy = bx_ - ax_, by_ - ay_
        nx, ny = dy, -dx  # 反時計回りなので外向きの法線
        if dx == 0:
            lines.append(("v", edge_value(ax_, nx, X0)))
        else:
            lines.append(("h", edge_value(ay_, ny, Y0)))
    pts = []
    for i in range(n):
        prev, cur = lines[i - 1], lines[i]
        x = prev[1] if prev[0] == "v" else cur[1]
        y = prev[1] if prev[0] == "h" else cur[1]
        pts.append((x, y))
    return pts


def main():
    fig, ax = F.new_figure("side", margins=(0.0, 0.0, 1.0, 1.0))
    ax.set_xlim(0, 7.4)
    ax.set_ylim(0, 4.9)

    for c in range(COLS):
        for r in range(ROWS):
            dense = (c, r) in CLUSTER or (c, r) == ISOLATED
            ax.add_patch(Rectangle((X0 + c * PITCH, Y0 + r * PITCH), SIZE, SIZE,
                                   fc=F.URBAN if dense else F.FIELD,
                                   ec=F.URBAN if dense else F.FIELD_LINE, lw=F.AUX, zorder=2))

    pts = outline_points()
    ax.add_patch(Polygon(pts, closed=True, fc="none", ec=F.ISSUE, lw=F.MAIN * 1.8,
                         joinstyle="miter", zorder=4))

    # 右側: DID の札と合計人口
    right_x = max(p[0] for p in pts)
    tag_x, tag_y = 6.25, 3.55
    F.arrow(ax, (tag_x - 0.35, tag_y - 0.33), (right_x + 0.06, Y0 + 2.6 * PITCH),
            color=F.ISSUE, lw=F.MAIN)
    F.tag(ax, tag_x, tag_y, "DID", color=F.ISSUE, size=28, zorder=6)
    F.label(ax, 6.15, 2.25, "合計\n5,000 人以上", color=F.ISSUE, size=22, weight="bold",
            linespacing=1.3)

    # 凡例（下）
    unit = r"人/$\mathsf{km}^2$"
    ly, sq = 0.45, 0.36
    ax.add_patch(Rectangle((0.35, ly - sq / 2), sq, sq, fc=F.URBAN, ec=F.URBAN, lw=F.AUX))
    F.label(ax, 0.35 + sq + 0.15, ly, f"4,000 {unit} 以上", ha="left", size=20)
    lx2 = 4.35
    ax.add_patch(Rectangle((lx2, ly - sq / 2), sq, sq, fc=F.FIELD, ec=F.FIELD_LINE, lw=F.AUX))
    F.label(ax, lx2 + sq + 0.15, ly, "それ未満", ha="left", size=20)

    F.save(fig, DECK, "09-14-fig")


if __name__ == "__main__":
    main()
