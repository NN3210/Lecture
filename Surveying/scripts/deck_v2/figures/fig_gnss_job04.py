"""第9回 GNSS 測量の環閉合差・高さ・活用図。引数で図 ID を指定できる。"""

import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Rectangle

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from figlib import (AUX, BOXES, ER, GROUND_FILL, INK, KN, LV, MAIN, SUB, TG,
                    dim_arrow, draw_ground, label, new_figure, save)
from parts_gnss import draw_bulldozer, draw_receiver, draw_tractor

DECK = Path(__file__).resolve().parents[3] / "materials/slides/第09回_GNSS測量"


def canvas(box):
    fig, ax = new_figure(box, aspect="equal")
    width, height = BOXES[box]
    pad = 0.24
    ax.set_position((pad / width, pad / height, 1 - 2 * pad / width, 1 - 2 * pad / height))
    ax.set(xlim=(pad, width - pad), ylim=(pad, height - pad))
    return fig, ax


def caption(ax, x, y, text, color=INK, **kwargs):
    return label(ax, x, y, text, color=color, size=24, halo=0, **kwargs)


def station_dot(ax, point):
    ax.plot(*point, "o", ms=9, mfc=INK, mec="white", mew=AUX, zorder=7)


def closure():
    fig, ax = canvas("half")
    a, b, c = (0.97, 1.34), (2.66, 4.12), (4.66, 1.42)
    observed_end = (1.20, 0.94)
    for start, end in [(a, b), (b, c), (c, observed_end)]:
        arrow = dim_arrow(ax, start, end, "", LV, style="-|>")
        if end != observed_end:
            arrow.shrinkB = 5.5
    ax.plot(*zip(observed_end, a), color=ER, lw=2 * MAIN, solid_capstyle="butt")
    for point, name, offset in [(a, "A", (-17, 3)), (b, "B", (0, 21)),
                                (c, "C", (20, 0))]:
        station_dot(ax, point)
        caption(ax, *point, name, offset=offset)
    caption(ax, 2.83, 1.51, "基線ベクトル", LV, rotation=8)
    ax.plot([1.06, 0.91], [1.10, 0.79], color=SUB, lw=AUX)
    caption(ax, 1.32, 0.56, "環閉合差 $w$", ER)
    return fig


def height_section(box, *, split):
    fig, ax = canvas(box)
    # 原点は両図とも点 P の真下。横の表示範囲だけを枠に合わせる。
    half_span = BOXES[box][0] / 2 - 0.24
    ax.set_xlim(-half_span, half_span)
    x = np.linspace(-half_span, half_span, 801)
    base, top = 0.74, 3.57
    mid = base + (top - base) * 32.195 / 48.352
    # 山頂は三脚を置ける平場。基準面も測点付近ではほぼ水平になる。
    flank = np.maximum(np.abs(x) - 0.32, 0)
    ground = (top - 0.66 * (1 - np.exp(-(flank / 0.98) ** 2))
              + 0.21 * np.exp(-((x + 2.09) / 0.41) ** 2)
              - 0.19 * np.exp(-((x - 1.72) / 0.42) ** 2))
    geoid = mid + 0.085 * np.sin(1.65 * x) ** 3 - 0.033 * x**2
    ellipsoid = base - 0.017 * x**2
    draw_ground(ax, x, ground)
    ax.plot(x, geoid, color=TG, lw=MAIN + 0.4)
    ax.plot(x, ellipsoid, color=KN, lw=MAIN + 0.4)
    # 基準面の名前は近傍の線の下／上に置き、量の名前は矢印に添える。
    caption(ax, -half_span + 0.14, mid - 0.57, "ジオイド", TG, ha="left")
    caption(ax, -half_span + 0.14, base + 0.25, "楕円体", KN, ha="left")
    if not split:
        draw_receiver(ax, 0, top, 0.76, color=SUB)
    station_dot(ax, (0, top))
    caption(ax, 0.34, top + 0.29, "点 P", ha="left")
    left, right = -0.31, 0.31
    dim_arrow(ax, (left, base), (left, top), "", KN, style="-|>")
    caption(ax, left - 0.20, (base + top) / 2, "$h$", KN)
    if split:
        for lower, upper, symbol, color in [(base, mid, "$N$", TG), (mid, top, "$H$", LV)]:
            dim_arrow(ax, (right, lower), (right, upper), "", color, style="-|>")
            caption(ax, right + 0.20, (lower + upper) / 2, symbol, color)
    return fig


def ellipsoid_height():
    return height_section("side", split=False)


def height_components():
    return height_section("half", split=True)


def tractor_guidance():
    fig, ax = canvas("wide")
    ax.add_patch(Rectangle((2.05, 1.15), 9.77, 3.27, fc=GROUND_FILL, lw=0))
    rows = np.linspace(1.51, 4.07, 5)
    for y in rows:
        ax.plot([2.34, 9.32], [y, y], color=KN, lw=AUX, ls=(0, (5, 3)))
    reference = rows[2]
    track_y = reference - 0.30
    tractor_y = reference - 0.12
    ax.plot([2.34, 5.15, 6.70], [track_y, track_y, tractor_y],
            color=TG, lw=AUX, solid_capstyle="butt")
    draw_tractor(ax, 7.12, tractor_y, 1.10)
    dim_arrow(ax, (7.76, tractor_y), (8.51, tractor_y), "", TG, style="-|>")
    caption(ax, 6.45, reference + 0.32, "トラクタ", TG, ha="right")
    caption(ax, 9.56, rows[-1], "目標の線", KN, ha="left")

    # 同じ横位置で、目標の線と実際の走行跡に寸法線の両端を合わせる。
    measure_x = 3.47
    span = dim_arrow(ax, (measure_x, track_y), (measure_x, reference), "", ER)
    span.set_mutation_scale(10)
    span.set_linewidth(AUX)
    caption(ax, measure_x, reference + 0.32, "ずれ 数 cm", ER)

    antenna = draw_receiver(ax, 1.09, 0.85, 0.61, KN, point=True)
    arrow = dim_arrow(ax, (antenna[0] + 0.21, antenna[1] - 0.04),
                      (6.58, tractor_y - 0.18), "", SUB, style="-|>")
    arrow.set_linestyle((0, (4, 3)))
    caption(ax, 1.09, 0.50, "基準局", KN)
    ax.plot([1.54, 1.73], [1.89, 1.59], color=SUB, lw=AUX)
    caption(ax, 0.32, 2.11, "補正データ", SUB, ha="left")

    return fig


def blade_guidance():
    fig, ax = canvas("side")
    floor = 1.77
    x = np.array([0.24, 0.58, 0.88, 1.17, 1.43, 1.72, 1.96, 2.24,
                  4.02, 4.32, 4.65, 4.98, 5.27, 5.61, 5.94, 6.28, 6.67, 7.16])
    ground = [1.61, 1.73, 1.70, 1.85, 1.81, 1.68, 1.71, floor,
              floor, 1.84, 1.79, 1.69, 1.82, 1.78, 1.93, 1.87, 2.00, 1.97]
    draw_ground(ax, x, ground)
    design = 0.97 + 0.055 * x
    ax.plot(x, design, color=KN, lw=MAIN, ls=(0, (5, 3)))
    antenna, tip = draw_bulldozer(ax, 2.24, floor, 1.02)
    caption(ax, antenna[0], antenna[1] + 0.38, "GNSS アンテナ")
    target = np.interp(tip[0], x, design)
    dim_arrow(ax, (tip[0], target), tip, "", ER)
    ax.plot([tip[0] + 0.06, 4.83], [tip[1] + 0.08, 2.43], color=SUB, lw=AUX)
    caption(ax, 4.93, 2.66, "刃先", TG)
    caption(ax, 6.19, 2.29, "今の地面")
    caption(ax, 1.48, 0.71, "設計の面", KN)
    return fig


FIGURES = {
    "09-36-fig": closure,
    "09-41-fig": ellipsoid_height,
    "09-42-fig": height_components,
    "09-45-fig": tractor_guidance,
    "09-46-fig": blade_guidance,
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
