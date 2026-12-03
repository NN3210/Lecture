"""第8回の水準測量図10枚を再生成する。引数に図IDを指定すると個別に描画する。"""

import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from figlib import (AUX, ER, INK, KN, LV, MAIN, SUB, TG, dim_arrow, draw_ground,
                    draw_level, draw_point, label,
                    new_figure, save, sight_line)
from parts_job06 import aimed_level, height_scene, signed_sight, triangle_scene, vertical_dimension

DECK = Path(__file__).resolve().parents[3] / "materials/slides/第08回_水準測量IIと間接水準測量"
LEVEL_HEIGHT, LEVEL_WIDTH = 1.00, 0.94  # 08-33 の左右で器械の実寸をそろえる。


def slope_components():
    return triangle_scene("wide", heights=False)


def slope_heights():
    return triangle_scene("wide", heights=True)


def instrument_height():
    fig, ax = new_figure("col2")
    ax.set(xlim=(0, 5.7), ylim=(0, 2.8))
    a, floor = 2.15, 0.90
    center = floor + LEVEL_HEIGHT
    draw_ground(ax, [0.07, 1.10, a - 0.55, a + 0.80, 4.35, 5.63],
                [0.78, 0.84, floor, floor, 0.92, 0.96])
    draw_level(ax, a, floor, center, width=LEVEL_WIDTH)
    ax.plot(a, center, "o", ms=4, mfc=INK, mec="white", mew=0.8, zorder=7)
    draw_point(ax, a, floor, "known")
    label(ax, a, floor, "A", color=KN, size=34, offset=(0, -24))
    dim_x = a + 0.69
    vertical_dimension(ax, a, dim_x, floor, center, "", KN)
    value = label(ax, dim_x + 0.12, (floor + center) / 2,
                  "$i$ = 1.50 m", size=34, color=KN, ha="left")
    value.set_math_fontfamily("dejavusans")
    return fig


def sight_elevation():
    fig, ax = new_figure("col2")
    ax.set(xlim=(0, 5.7), ylim=(0, 2.8))
    level, datum, floor = 0.86, 0.07, 1.15
    sight = floor + LEVEL_HEIGHT
    draw_ground(ax, [0.07, level - 0.54, level + 0.54, 4.35, 5.63],
                [1.10, floor, floor, 1.19, 1.21], bottom=datum)
    draw_level(ax, level, floor, sight, width=LEVEL_WIDTH)
    ax.plot([0.07, 5.63], [datum, datum], color=LV, lw=MAIN)
    left, right = ax.transData.inverted().transform([(0, 0), (fig.bbox.xmax, 0)])[:, 0]
    sight_line(ax, left, right, sight).set_clip_on(False)
    label(ax, 0.11, datum, "標高 0 m", size=34, color=LV,
          offset=(0, 3), ha="left", va="bottom")
    label(ax, 2.85, sight, "視準線", size=34, color=LV,
          offset=(0, 9), va="bottom")
    dim_x = 5.43
    dim_arrow(ax, (dim_x, datum), (dim_x, sight), "", LV)
    label(ax, dim_x - 0.13, (floor + sight) / 2, "HI = 11.582 m",
          color=LV, size=34, ha="right")
    # 地層と寸法線を同じ波形の白い帯で切る。
    x = np.linspace(0.07, 5.63, 400)
    wave = 0.80 + 0.024 * np.sin(2 * np.pi * x / 1.18)
    ax.fill_between(x, wave - 0.05, wave + 0.05, color="white", lw=0, zorder=7)
    for edge in (wave - 0.05, wave + 0.05):
        ax.plot(x, edge, color=SUB, lw=AUX * 0.65, zorder=7)
    return fig


def height_difference():
    return triangle_scene("half", heights=True)


def elevation_angle():
    return signed_sight(1)


def depression_angle():
    return signed_sight(-1)


def reciprocal_observations():
    fig, ax = new_figure("half", aspect="equal")
    ax.set(xlim=(0, 5.6), ylim=(0, 4.8))
    a, b = 0.87, 4.72
    floor_a, floor_b = 1.20, 2.70
    xs = [0.06, 0.36, 0.58, 1.18, 1.48, 2.08, 2.58, 2.93,
          3.35, 3.91, 4.41, 5.02, 5.32, 5.54]
    ys = [0.82, 1.07, floor_a, floor_a, 0.98, 0.52, 0.38, 0.35,
          0.63, 1.63, floor_b, floor_b, 2.52, 2.28]
    draw_ground(ax, xs, ys)
    center_a, center_b = floor_a + 1.04, floor_b + 1.04
    correction = 0.50
    for x, floor, center, kind, name, color in [
            (a, floor_a, center_a, "known", "A", KN),
            (b, floor_b, center_b, "target", "B", TG)]:
        other_x, other_center = (b, center_b) if x == a else (a, center_a)
        angle = np.degrees(np.arctan2(other_center - correction - center, other_x - x))
        aimed_level(ax, x, floor, center, 0.65, angle, terrain=lambda t: np.interp(t, xs, ys))
        draw_point(ax, x, floor, kind)
        label(ax, x, floor, name, size=24, color=color, offset=(0, -22))

    for start, end, y0, opposite, color, text, side, label_offset in [
            (a, b, center_a, center_b, KN, "A → B", 1, 25),
            (b, a, center_b, center_a, TG, "B → A", -1, 36)]:
        y1 = opposite - correction
        ax.plot([start, end], [y0, y1], color=color, lw=MAIN, zorder=6)
        # 矢頭を途中に置くと、到達点と鉛直補正の先端が別々に読める。
        def along(t):
            return (start + t * (end - start), y0 + t * (y1 - y0))

        dim_arrow(ax, along(0.20), along(0.29), "", color, style="-|>")
        error_arrow = dim_arrow(ax, (end, opposite), (end, y1), "$c$", ER,
                                style="-|>", size=24, offset=(side * 23, 0))
        error_arrow.set_zorder(7)  # 器械中心で観測線が重なっても、両矢印の全長を見せる。
        label(ax, *along(0.29), text, color=color, size=24, offset=(0, label_offset))
    return fig


def ellipsoid_height():
    return height_scene(sea=False)


def geoid_surface():
    return height_scene(sea=True)


FIGURES = {
    "08-31-fig": slope_components,
    "08-32-fig": slope_heights,
    "08-33a-fig": instrument_height,
    "08-33b-fig": sight_elevation,
    "08-34-fig": height_difference,
    "08-36a-fig": elevation_angle,
    "08-36b-fig": depression_angle,
    "08-39-fig": reciprocal_observations,
    "08-41-fig": ellipsoid_height,
    "08-42-fig": geoid_surface,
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
