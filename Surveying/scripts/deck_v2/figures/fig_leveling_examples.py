"""第7・8回の見本3図を再生成する。どの作業ディレクトリからでも実行できる。"""

import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from figlib import (AUX, GROUND_LINE, INK, KN, LV, MAIN, SUB, TG, dim_arrow,
                    draw_ground, draw_level, draw_point, draw_staff, label,
                    new_figure, save, sight_line)

SLIDES = Path(__file__).resolve().parents[3] / "materials" / "slides"
DECK7 = SLIDES / "第07回_水準測量I"
DECK8 = SLIDES / "第08回_水準測量IIと間接水準測量"


def one_setup():
    fig, ax = new_figure("wide")
    ax.set(xlim=(0, 12), ylim=(-0.48, 2.18))
    a, b, center = 2.0, 10.0, 6.0
    floor_a, floor_b, sight = 0, 0.635, 1.582
    xs = [0.15, 1.0, a, 3.4, 4.4, center, 7.3, 8.8, b, 11.15, 11.85]
    ys = [-0.04, 0, floor_a, 0.035, 0.14, 0.22, 0.28, 0.55, floor_b, 0.66, 0.70]
    draw_ground(ax, xs, ys)
    sight_line(ax, a, b, sight)
    draw_level(ax, center, 0.22, sight, width=0.92,
               terrain=lambda x: np.interp(x, xs, ys))
    label(ax, center, sight, "レベル", size=24, offset=(0, 30))
    label(ax, 7.95, sight, "水平な視準線", color=LV, size=24, offset=(0, 20))
    for x, y, side, kind, name, value, color in [
        (a, floor_a, -1, "known", "既知点 A", "1.582 m", KN),
        (b, floor_b, 1, "target", "求点 B", "0.947 m", TG),
    ]:
        draw_staff(ax, x, y, 1.98 - y, width=0.12, divisions=round((1.98 - y) * 10))
        draw_point(ax, x, y, kind)
        label(ax, x, y, name, color=color, size=24, offset=(0, -23))
        arrow_x = x + side * 0.40
        for end in (y, sight):
            ax.plot([x, arrow_x + side * 0.1], [end, end], color=color, lw=AUX, zorder=5)
        dim_arrow(ax, (arrow_x, y), (arrow_x, sight), value, color,
                  size=24, offset=(side * 7, 0), ha="right" if side < 0 else "left")
    return fig


def three_setups():
    fig, ax = new_figure("wide")
    ax.set(xlim=(0, 12), ylim=(8.85, 13.8))
    xs = np.array([1.20, 4.28, 7.60, 10.80])
    elevations = np.array([10.000, 10.635, 11.770, 11.132])
    centers = (xs[:-1] + xs[1:]) / 2
    # 野帳の後視を左の点の標高に足し、それぞれの水平線を実高に置く。
    sights = elevations[:-1] + [1.582, 1.763, 0.854]
    floors = (elevations[:-1] + elevations[1:]) / 2 - 0.10
    terrain_x = np.r_[0.1, np.column_stack([xs[:-1], centers]).ravel(), xs[-1], 11.9]
    terrain_y = np.r_[9.96, np.column_stack([elevations[:-1], floors]).ravel(),
                      elevations[-1], 11.06]
    draw_ground(ax, terrain_x, terrain_y)
    for x, y, kind, name, color in zip(xs, elevations, ["known", "tp", "tp", "target"],
                                       ["A", "TP1", "TP2", "B"], [KN, INK, INK, TG]):
        draw_staff(ax, x, y, 2.0, width=0.095, divisions=20)
        draw_point(ax, x, y, kind)
        # TP2 の左右は下り斜面なので、点名の両端にも地面線との余白を取る。
        name_offset = -27 if name == "TP2" else -21
        label(ax, x, y, name, color=color, size=24, offset=(0, name_offset))
        label(ax, x, y, f"{y:.3f} m", color=color, size=24, offset=(0, name_offset - 27))
    for i, (x, floor, sight) in enumerate(zip(centers, floors, sights)):
        sight_line(ax, xs[i], xs[i + 1], sight)
        draw_level(ax, x, floor, sight, width=0.65,
                   terrain=lambda t: np.interp(t, terrain_x, terrain_y))
        label(ax, x, sight, f"据付 {i + 1}", size=24, offset=(0, 26))
        # 矢印の先端が標尺の読み位置に触れる。緑の線は各据付で同じ高さを保つ。
        for target, sign, color in [(xs[i], 1, KN), (xs[i + 1], -1, TG)]:
            dim_arrow(ax, (target + sign * 0.55, sight),
                      (target + sign * 0.055, sight), "", color, style="-|>")
    for x, color, sign, name in [(8.68, KN, -1, "後視"), (10.48, TG, 1, "前視")]:
        y = 13.54
        dim_arrow(ax, (x - 0.22 * sign, y), (x + 0.22 * sign, y), "",
                  color, style="-|>")
        label(ax, x + 0.33, y, name, size=24, color=color, ha="left")
    return fig


def height_surfaces():
    fig, ax = new_figure("half")
    ax.set(xlim=(0, 5.6), ylim=(0.15, 4.58))
    x = np.linspace(0.08, 5.52, 401)
    p = 2.68
    # 測点の両側では基準面の高さをほぼ一定にし、二列の矢印を比較できるようにする。
    def ellipsoid(t):
        return 0.77 - 0.021 * (t - p) ** 2

    def geoid(t):
        return 1.96 + 0.09 * np.sin(1.48 * (t - p)) ** 3 - 0.018 * (t - p) ** 2

    def ground(t):
        return (3.25 + 0.63 * np.exp(-((t - p) / 0.94) ** 2)
                + 0.27 * np.exp(-((t - 0.62) / 0.46) ** 2)
                - 0.20 * np.exp(-((t - 4.23) / 0.51) ** 2))
    draw_ground(ax, x, ground(x))
    ax.plot(x, geoid(x), color=TG, lw=MAIN + 0.4, zorder=2)
    ax.plot(x, ellipsoid(x), color=KN, lw=MAIN + 0.4, zorder=2)
    col_h, col_parts = p - 0.34, p + 0.34
    top, mid, base = ground(p), geoid(p), ellipsoid(p)
    for y in (top, mid, base):
        ax.plot([col_h - 0.10, col_parts + 0.1], [y, y], color=SUB, lw=AUX,
                ls=(0, (2, 2)), zorder=3)
    for xc, low, high, symbol, color, shift in [
        (col_h, base, top, "$h$", KN, -11),
        (col_parts, base, mid, "$N$", TG, 14),
        (col_parts, mid, top, "$H$", LV, 14),
    ]:
        dim_arrow(ax, (xc, low), (xc, high), symbol, color,
                  style="-|>", offset=(shift, 0), size=24)
    ax.plot(p, top, "o", ms=9, mfc=INK, mec="white", mew=AUX, zorder=7)
    label(ax, p, top, "点 P", size=24, offset=(0, 23))
    for curve, name, color in [(ground, "地表", GROUND_LINE),
                               (geoid, "ジオイド", TG), (ellipsoid, "楕円体", KN)]:
        label(ax, 0.23, curve(0.58), name, color=color, size=24, ha="left", offset=(0, 21))
    return fig


FIGURES = {
    "07-13-fig": (DECK7, one_setup),
    "07-23-fig": (DECK7, three_setups),
    "08-43-fig": (DECK8, height_surfaces),
}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("figure_id", nargs="?", choices=FIGURES)
    selected = parser.parse_args().figure_id
    for fig_id in ([selected] if selected else FIGURES):
        deck, draw = FIGURES[fig_id]
        fig = draw()
        try:
            save(fig, deck, fig_id)
        finally:
            plt.close(fig)
