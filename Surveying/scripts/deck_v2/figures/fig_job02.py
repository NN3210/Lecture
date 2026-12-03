"""第7回・水準測量の図10枚を描く。引数に図IDを指定すると個別に描画する。"""

import argparse
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Circle, Ellipse, Polygon, Rectangle

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from figlib import (AUX, INK, KN, LV, MAIN, SUB, TG,
                    dim_arrow, draw_ground, draw_point, label, new_figure, save,
                    sight_line)
from parts_job02 import pedestal, staff_pair

DECK = Path(__file__).resolve().parents[3] / "materials" / "slides" / "第07回_水準測量I"
WATER, TIDE = "#E6F3F8", "#CEE7F1"


def traverse():
    fig, ax = new_figure("wide")
    ax.set(xlim=(0, 12), ylim=(0, 4.8))
    plane = [(0.24, 0.18), (8.83, 0.18), (11.74, 3.13), (3.15, 3.13)]
    ax.add_patch(Polygon(plane, facecolor="#F7F7F7", edgecolor=SUB, lw=AUX))
    points = [(2.12, 1.02), (7.52, 0.80), (9.34, 2.29), (4.36, 2.50)]
    ax.add_patch(Polygon(points, fill=False, edgecolor=SUB, lw=MAIN))
    offsets = [(0, -19), (0, -19), (9, 8), (0, 19)]
    for i, ((x, y), offset) in enumerate(zip(points, offsets), start=1):
        draw_point(ax, x, y, "tp")
        label(ax, x, y, f"($X_{i}$, $Y_{i}$)", color=SUB, offset=offset,
              ha="left" if i == 3 else "center", size=24)
    x, y = points[2]
    dim_arrow(ax, (x, y + 0.06), (x, 4.13), "", TG, style="-|>")
    label(ax, x, 4.13, "$H$", color=TG, offset=(0, 17), size=24)
    return fig


def canal():
    fig, ax = new_figure("half")
    ax.set(xlim=(0, 5.6), ylim=(0, 4.9))
    left, right, drop_x = 0.26, 4.08, 4.36
    top, bottom, run_y = 2.96, 1.56, 4.04
    ax.fill_between([left, right], [top, bottom], [top + 0.42, bottom + 0.42],
                    color=TIDE, linewidth=0)
    draw_ground(ax, [left, right], [top, bottom], bottom=0.54)
    ax.plot([left, right], [top + 0.42, bottom + 0.42], color=SUB, lw=AUX)
    for x, y in [(left, top + 0.42), (right, bottom + 0.42)]:
        ax.plot([x, x], [y + 0.05, run_y + 0.09], color=SUB, lw=AUX, ls=(0, (2, 2)))
    dim_arrow(ax, (left, run_y), (right, run_y), "100 m", offset=(0, 18), size=24)
    sight_line(ax, left, drop_x + 0.10, top)
    ax.plot([right, drop_x + 0.10], [bottom, bottom], color=SUB, lw=AUX)
    dim_arrow(ax, (drop_x, bottom), (drop_x, top), "10 cm",
              offset=(7, 0), ha="left", size=24)
    label(ax, 1.95, 1.99, "1/1000", va="top", size=24)
    return fig


def mean_sea_level():
    fig, ax = new_figure("wide")
    ax.set(xlim=(0, 12), ylim=(0, 4.8))
    zero, left, right = 1.68, 0.15, 11.85
    seabed_x = [3.75, 4.35, 4.80, 5.35, 5.85, 6.65, 7.55, 8.32, 9.45, 10.38, right]
    seabed_y = [0.26, 0.53, 0.87, 1.42, 2.04, 2.36, 2.47, 2.96, 3.48, 3.53, 3.74]
    ax.fill_between([left, 5.90], 0.26, zero, color=WATER, lw=0, zorder=-3)
    ax.fill_between([left, 5.90], zero - 0.24, zero + 0.24, color=TIDE, lw=0, zorder=-2)
    x = np.linspace(left, 5.90, 500)
    ax.plot(x, zero + 0.19 * np.sin(4.7 * x), color=SUB, lw=AUX, zorder=-1)
    draw_ground(ax, seabed_x, seabed_y, bottom=0.26)
    ax.plot([left, right], [zero, zero], color=LV, lw=MAIN, zorder=3)
    label(ax, 0.50, zero + 0.77, "海面の上下", ha="left", size=28)
    ax.plot([1.38, 1.55], [zero + 0.51, zero + 0.20], color=SUB, lw=AUX)
    label(ax, 0.42, zero - 0.27, "東京湾平均海面\n= 標高 0 m",
          color=LV, ha="left", va="top", size=28)
    label(ax, 3.93, 0.85, "海", size=28)
    label(ax, 7.35, 0.90, "陸", size=28)
    point_x, point_y = 9.45, 3.48
    draw_point(ax, point_x, point_y, "target")
    dim_arrow(ax, (point_x, zero), (point_x, point_y - 0.065), "標高 $H$", TG,
              offset=(9, 0), ha="left", size=28)
    return fig


def origin_elevation():
    fig, ax = new_figure("half")
    ax.set(xlim=(0, 5.6), ylim=(0, 4.9))
    zero, x, floor, height = 0.95, 3.94, 2.93, 0.63
    draw_ground(ax, [3.05, 3.15, 3.26, 3.39, 3.46, 4.52, 5.43],
                [zero, 1.23, 1.85, 2.56, floor, floor, 2.99], bottom=zero)
    pedestal(ax, x, floor, 0.92, height)
    label(ax, x, floor + height, "日本水準原点", color=KN, offset=(0, 25), size=24)
    ax.plot([0.17, 5.43], [zero, zero], color=LV, lw=MAIN, zorder=3)
    label(ax, 0.20, zero, "東京湾平均海面\n標高 0 m", color=LV,
          ha="left", va="bottom", offset=(0, 4), size=24)
    arrow_x = 2.74
    ax.plot([arrow_x - 0.09, x], [floor + height] * 2, color=SUB, lw=AUX, ls=(0, (2, 2)))
    dim_arrow(ax, (arrow_x, zero), (arrow_x, floor + height), "24.3900 m",
              offset=(-8, 14), ha="right", size=24)
    return fig


def benchmark_route():
    fig, ax = new_figure("wide")
    ax.set(xlim=(0, 12), ylim=(0, 4.8))
    station_x = np.linspace(1.14, 9.34, 6)
    station_y = 1.76 + 0.095 * (station_x - station_x[0])
    ax.plot([0.65, 10.04, 10.65, 11.53], [1.33, 2.22, 2.04, 2.04],
            color=SUB, alpha=0.48, lw=11, solid_capstyle="round")
    label(ax, 2.64, 1.52, "道路", color=SUB, va="top", offset=(0, -9), size=24)
    pedestal(ax, station_x[0], station_y[0] - 0.35, 0.68, 0.35)
    label(ax, station_x[0], station_y[0], "日本水準原点", color=KN, offset=(2, 24), size=24)
    for x, y in zip(station_x[1:-1], station_y[1:-1]):
        draw_point(ax, x, y, "known", size=10.5)
    label(ax, station_x[2], station_y[2], "水準点", color=KN, offset=(0, 21), size=24)
    dim_y = 0.98
    for x, y in zip(station_x[2:4], station_y[2:4]):
        ax.plot([x, x], [y - 0.11, dim_y - 0.09], color=SUB, lw=AUX, ls=(0, (2, 2)))
    dim_arrow(ax, (station_x[2], dim_y), (station_x[3], dim_y),
              "約 2 km", offset=(0, -19), size=24)
    x, y = station_x[-1], station_y[-1]
    draw_point(ax, x, y, "known", size=15)
    label(ax, x, y, "現場の近くの\n水準点", color=KN, va="bottom", offset=(0, 12), size=24)
    pole = 10.83
    ax.plot([pole, pole], [2.06, 3.38], color=TG, lw=MAIN)
    ax.add_patch(Polygon([(pole, 3.38), (pole + 0.58, 3.21), (pole, 3.02)],
                         color=TG))
    label(ax, pole + 0.23, 3.38, "現場", color=TG, offset=(0, 20), size=24)
    return fig


def point_elevations():
    fig, ax = new_figure("half")
    ax.set(xlim=(0, 5.6), ylim=(0, 4.9))
    a, b, delta_x = 1.00, 3.80, 4.63
    zero, low, high = 0.77, 2.05, 3.48
    draw_ground(ax, [0.13, a, 1.59, 2.17, 2.98, b, 4.27, 4.93, 5.46],
                [1.98, low, 2.12, 2.37, 3.01, high, 3.53, 3.49, 3.62], bottom=0.25)
    ax.plot([0.13, 5.46], [zero, zero], lw=MAIN, color=LV)
    label(ax, 0.20, zero, "標高 0 m", color=LV, ha="left", offset=(0, -20), size=24)
    for x, y, kind, name, symbol, color in [
        (a, low, "known", "既知点 A", "$H_A$", KN),
        (b, high, "target", "求点 B", "$H_B$", TG),
    ]:
        dim_arrow(ax, (x, zero), (x, y - 0.05), symbol, color, style="-|>",
                  offset=(-8, -23 if kind == "target" else 0), ha="right", size=24)
        draw_point(ax, x, y, kind)
        label(ax, x, y, name, color=color, offset=(0, 22), size=24)
    for x, h in [(a, low), (b, high)]:
        ax.plot([x + 0.08, delta_x + 0.10], [h, h], lw=AUX, ls=(0, (2, 2)), color=SUB)
    dim_arrow(ax, (delta_x, low), (delta_x, high), r"$\Delta H$", offset=(8, 0), ha="left", size=24)
    return fig


def backsight_foresight():
    return staff_pair("half", 1.582, 0.947)


def ascending():
    return staff_pair("col2", 1.582, 0.947)


def descending():
    return staff_pair("col2", 0.854, 1.492)


def level_detail():
    fig, ax = new_figure("wide", aspect="equal")
    ax.set(xlim=(0, 12), ylim=(0, 4.75))

    def body(x, y, w, h, fill="white"):
        ax.add_patch(Rectangle((x, y), w, h, facecolor=fill, edgecolor=INK,
                               lw=MAIN, joinstyle="round", zorder=4))

    def leader(points):
        ax.plot(*zip(*points), color=SUB, lw=AUX, zorder=5)

    # 三脚頭部・脚の上端。手前の二脚と奥の脚を描き分ける。
    for points in [
        [(5.86, 1.15), (6.13, 1.15), (6.13, 0.27), (5.86, 0.27)],
        [(5.33, 1.15), (5.59, 1.15), (5.12, 0.27), (4.85, 0.27)],
        [(6.36, 1.15), (6.64, 1.15), (7.11, 0.27), (6.84, 0.27)],
    ]:
        ax.add_patch(Polygon(points, facecolor="white", edgecolor=INK, lw=MAIN))
    body(5.11, 1.08, 1.76, 0.23)
    # 整準ねじは奥を高く、左右の二本を同じ高さに投影する。
    for x, lift in [(5.99, 0.16), (5.41, 0), (6.57, 0)]:
        body(x - 0.044, 1.31 + lift, 0.088, 0.45 - lift)
        body(x - 0.15, 1.43 + lift, 0.30, 0.12, SUB)
    body(5.17, 1.77, 1.64, 0.16)
    body(5.64, 1.94, 0.72, 0.66)
    # 円形気泡管を前方に張り出した受け部の上に示す。
    ax.add_patch(Ellipse((5.50, 2.09), 0.49, 0.21, fc="white", ec=INK, lw=AUX, zorder=5))
    ax.add_patch(Ellipse((5.50, 2.09), 0.10, 0.075, fc="white", ec=INK, lw=AUX, zorder=6))
    sight = 2.88
    body(4.36, sight - 0.10, 0.40, 0.20, SUB)
    body(4.76, sight - 0.18, 0.59, 0.36)
    body(5.35, sight - 0.27, 1.62, 0.54)
    body(6.97, sight - 0.34, 0.27, 0.68, SUB)
    sight_line(ax, 7.24, 11.56, sight)
    label(ax, 9.65, sight, "視準線", color=LV, offset=(0, 20), size=24)

    # 接眼側から見た視野。円を保つため、この図は等縮尺にする。
    cx, cy, r = 3.76, 3.91, 0.49
    ax.add_patch(Circle((cx, cy), r, ec=INK, fc="white", lw=MAIN))
    ax.plot([cx - r, cx + r], [cy, cy], color=INK, lw=AUX)
    ax.plot([cx, cx], [cy - r, cy + r], color=INK, lw=AUX)
    leader([(4.06, 3.52), (4.43, 3.02)])
    leader([(3.44, 3.91), (2.76, 4.20), (2.38, 4.20)])
    label(ax, 2.26, 4.20, "十字線", ha="right", size=24)
    leader([(6.42, 3.16), (6.94, 3.96), (7.36, 3.96)])
    label(ax, 7.49, 3.96, "望遠鏡", ha="left", size=24)
    leader([(5.28, 2.08), (4.59, 2.20), (3.86, 2.20)])
    label(ax, 3.72, 2.20, "円形気泡管", ha="right", size=24)
    leader([(6.73, 1.49), (7.36, 1.86), (7.93, 1.86)])
    label(ax, 8.06, 1.86, "整準ねじ", ha="left", size=24)
    leader([(6.88, 0.66), (7.39, 0.70), (7.93, 0.70)])
    label(ax, 8.06, 0.70, "三脚", ha="left", size=24)
    return fig


FIGURES = {
    "07-02-fig": traverse, "07-03-fig": canal, "07-07-fig": mean_sea_level,
    "07-08-fig": origin_elevation, "07-09-fig": benchmark_route,
    "07-11-fig": point_elevations, "07-14-fig": backsight_foresight,
    "07-15a-fig": ascending, "07-15b-fig": descending, "07-16-fig": level_detail,
}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("figure_id", nargs="?", choices=FIGURES)
    selected = parser.parse_args().figure_id
    for fig_id in ([selected] if selected else FIGURES):
        figure = FIGURES[fig_id]()
        try:
            save(figure, DECK, fig_id)
        finally:
            plt.close(figure)
