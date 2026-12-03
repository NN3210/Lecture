"""第7回の視準線誤差と杭打ち法に共通の部品。"""

import math
from functools import partial

from matplotlib.patches import Rectangle

from figlib import (AUX, BOXES, ER, SUB, angle_arc, dim_arrow as _dim_arrow,
                    draw_ground, draw_level, draw_point, draw_staff, label as _label,
                    new_figure, sight_line)
from parts_job06 import guide, vertical_dimension as _vertical_dimension

label = partial(_label, size=24)
dim_arrow = partial(_dim_arrow, size=24)


def vertical_dimension(ax, x, column, low, high, symbol, color, side=1):
    _vertical_dimension(ax, x, column, low, high, "", color, side)
    if symbol:
        label(ax, column, (low + high) / 2, symbol, color=color,
              offset=(side * 6, 0), ha="left" if side > 0 else "right")


def scene(box):
    fig, ax = new_figure(box, aspect="equal")
    width = BOXES[box][0]
    ax.set(xlim=(0, width), ylim=(0, 4.8))
    return fig, ax


def ground(ax, y):
    left, right = ax.get_xlim()
    draw_ground(ax, [left + 0.07, right - 0.07], [y, y])


def distance(ax, x0, x1, y, text, color=SUB, *, offset=(0, 3)):
    for x in (x0, x1):
        ax.plot([x, x], [y - 0.08, y + 0.08], lw=AUX, color=color, zorder=5)
    arrow = dim_arrow(ax, (x0, y), (x1, y), "", color)
    if x1 - x0 < 0.8:
        arrow.set_mutation_scale(9)
    label(ax, (x0 + x1) / 2, y, text, color=color, offset=offset, va="bottom")


def incline(ax, x, end, y, slope):
    high = y + abs(end - x) * slope
    sight_line(ax, x, end, y)
    sight_line(ax, x, end, y, y1=high)
    return high


def epsilon(ax, x, y, slope, radius, label_distance, *, offset=(0, 0)):
    angle_arc(ax, (x, y), radius, 0, math.degrees(math.atan(slope)), "", color=ER)
    label(ax, x + label_distance, y + slope * label_distance / 2, r"$\varepsilon$",
          color=ER, offset=offset)


# 縦方向の器械・標尺・杭の寸法は、全景と二つの観測図で共通。
FLOOR = 1.13
STAFF_HEIGHT = 2.44
LEVEL_WIDTH = 0.45
PEG_A, PEG_B = 0.10, 0.80
SLOPE = 0.18


def peg_scene(box, *, floor=FLOOR, staff_height=STAFF_HEIGHT, match_overview=False,
              staff_offsets=((0, 4), (0, 4))):
    fig, ax = scene(box)
    wide = box == "wide"
    if match_overview:
        # 全景と位置2の拡大図で、A・Bの位置を図幅に対してそろえる。
        width = ax.get_xlim()[1]
        a, b = 0.19 * width, 0.83 * width
    else:
        a, b = (2.20, 11.05) if wide else (1.16, 4.86)
    near, middle = a - (b - a) / 10, (a + b) / 2
    ground(ax, floor)
    for (x, height, name), offset in zip(
        [(a, PEG_A, "標尺 A"), (b, PEG_B, "標尺 B")], staff_offsets
    ):
        ax.add_patch(Rectangle((x - 0.11, floor), 0.22, height,
                               fc="#D1D5DB", ec=SUB, lw=AUX, zorder=3))
        base = floor + height
        draw_staff(ax, x, base, staff_height, width=0.11)
        if wide:
            draw_point(ax, x, base, "tp", size=8)
        label(ax, x, base + staff_height, name, offset=offset, va="bottom")
    return fig, ax, a, b, near, middle


def peg_level(ax, x, sight, position, *, pale=False, offset=(0, 25), floor=FLOOR):
    line_start, patch_start = len(ax.lines), len(ax.patches)
    draw_level(ax, x, floor, sight, width=LEVEL_WIDTH)
    if pale:
        for line in list(ax.lines)[line_start:]:
            line.set_color("#A9AFB8")
        for patch in list(ax.patches)[patch_start:]:
            patch.set_facecolor("#A9AFB8")
    label(ax, x, sight, f"位置 {position}", offset=offset)


def read_staff(ax, x, base, high, column, text, color, side, *, label_y=None):
    vertical_dimension(ax, x, column, base, high, "", color)
    if label_y is None:
        label_y = (base + high) / 2 - 0.10
    label(ax, column, label_y, text, color=color,
          offset=(side * 4, 0), ha="left" if side > 0 else "right")


def small_error(ax, x, column, low, high):
    """短いずれは上下の外から矢先を当て、近側でも先端を分離する。"""
    for y in (low, high):
        guide(ax, x, column, y, ER)
    for y, tail in [(low, low - 0.22), (high, high + 0.22)]:
        arrow = dim_arrow(ax, (column, tail), (column, y), "", ER, style="->")
        arrow.set_mutation_scale(9)
