"""第7回の誤差・杭打ち法・往復観測の図。引数を省略すると全図を再描画する。"""

import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyBboxPatch, Rectangle

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from figlib import (AUX, ER, INK, KN, MAIN, SUB, TG, draw_level,
                    draw_point, draw_staff, save, sight_line)
from parts_job03 import leader
from parts_job06 import guide
from parts_job04 import (FLOOR, PEG_A, PEG_B, SLOPE, dim_arrow, distance, epsilon, ground,
                         incline, label, peg_level, peg_scene, read_staff, scene, small_error,
                         vertical_dimension)

DECK = Path(__file__).resolve().parents[3] / "materials/slides" / "第07回_水準測量I"
ERROR = r"$d\varepsilon$"


def single_sight():
    fig, ax = scene("half")
    floor, sight, slope = 0.86, 2.55, 0.34
    x, staff = 0.78, 4.46
    ground(ax, floor)
    high = incline(ax, x, staff, sight, slope)
    draw_level(ax, x, floor, sight, width=0.72)
    draw_staff(ax, staff, floor, 3.31, width=0.12)
    label(ax, x, sight, "レベル", offset=(0, 25))
    label(ax, staff, 4.17, "標尺", offset=(0, 16))
    epsilon(ax, x, sight, slope, 0.98, 1.31)
    vertical_dimension(ax, staff, staff + 0.31, sight, high, ERROR, ER)
    distance(ax, x, staff, 0.28, "$d$")
    return fig


def balanced_sights():
    fig, ax = scene("half")
    floor, sight, slope = 0.86, 2.55, 0.34
    center = 2.80
    ground(ax, floor)
    for x, side, name, kind, color, symbol in [
        (0.88, -1, "後視", "known", KN, "$d_1$"),
        (4.72, 1, "前視", "target", TG, "$d_2$"),
    ]:
        high = incline(ax, center, x, sight, slope)
        draw_staff(ax, x, floor, 3.05, width=0.12)
        draw_point(ax, x, floor, kind)
        label(ax, x, 3.91, name, color=color, offset=(0, 19))
        vertical_dimension(ax, x, x + side * 0.24, sight, high, ERROR, ER, side)
        distance(ax, min(x, center), max(x, center), 0.28, symbol, color)
    draw_level(ax, center, floor, sight, width=0.72)
    label(ax, center, sight, "レベル", offset=(0, 36))
    epsilon(ax, center, sight, slope, 0.78, 1.17)
    return fig


def peg_overview():
    floor = 1.78
    fig, ax, a, b, near, middle = peg_scene(
        "wide", floor=floor, staff_height=1.69, match_overview=True)
    peg_level(ax, middle, 3.15, 1, floor=floor)
    peg_level(ax, near, 2.97, 2, pale=True, floor=floor)
    for left, right in [(a, middle), (middle, b)]:
        distance(ax, left, right, 1.21, "15 m")
    distance(ax, near, a, 0.65, "3 m", offset=(0, 8))
    distance(ax, a, b, 0.65, "30 m")
    distance(ax, near, b, 0.09, "33 m")
    return fig


def peg_midpoint():
    fig, ax, a, b, _, middle = peg_scene("half")
    sight = 2.86
    for x, side, peg, text, color in [
        (a, -1, PEG_A, "$a_1$ =\n1.537", KN), (b, 1, PEG_B, "$b_1$ =\n1.284", TG),
    ]:
        high = incline(ax, middle, x, sight, SLOPE)
        read_staff(ax, x, FLOOR + peg, high, x - side * 0.16, text, color, -side,
                   label_y=1.98 if side < 0 else 2.29)
        vertical_dimension(ax, x, x + side * 0.21, sight, high, ERROR, ER, side)
        distance(ax, min(x, middle), max(x, middle), 0.50, "15 m")
    peg_level(ax, middle, sight, 1, offset=(0, 33))
    epsilon(ax, middle, sight, SLOPE, 0.73, 1.39, offset=(0, 3))
    return fig


def peg_end():
    staff_height = 1.91
    fig, ax, a, b, near, _ = peg_scene(
        "half", staff_height=staff_height, match_overview=True, staff_offsets=((57, 43), (0, 4)))
    staff_top = FLOOR + PEG_A + staff_height
    ax.plot([a + 0.06, a + 0.32, a + 0.80], [staff_top, staff_top, staff_top + 0.59],
            color=SUB, lw=AUX)
    sight = 2.60
    high_b = incline(ax, near, b, sight, SLOPE)
    high_a = sight + (a - near) * SLOPE
    peg_level(ax, near, sight, 2, offset=(0, 54))
    small_error(ax, a, a + 0.22, sight, high_a)
    vertical_dimension(ax, b, b + 0.21, sight, high_b, "", ER)
    label(ax, b + 0.21, (sight + high_b) / 2, "ずれ", color=ER, ha="left", offset=(4, 0))
    read_staff(ax, a, FLOOR + PEG_A, high_a, a + 0.45, "$a_2$ = 1.421 m", KN, 1,
               label_y=1.53)
    read_staff(ax, b, FLOOR + PEG_B, high_b, b - 0.26, "$b_2$ = 1.180 m", TG, -1,
               label_y=2.22)
    distance(ax, near, a, 0.75, "3 m", offset=(0, -30))
    distance(ax, near, b, 0.13, "33 m")
    return fig


def expanded_staff():
    fig, ax = scene("side")
    base, normal, expanded, warm = 0.77, 3.30, 3.88, 4.54
    left, right, width = 1.20, 4.00, 0.46
    guide(ax, left - 0.58, right + 0.63, base)
    for x, top, fill in [(left, normal, "#D1D5DB"), (right, expanded, "white")]:
        ax.add_patch(Rectangle((x - width / 2, base), width, top - base,
                               ec=INK, fc=fill, lw=MAIN, zorder=4))
        if x == right:
            ax.add_patch(Rectangle((x - width / 2, normal), width, expanded - normal,
                                   fc=ER, ec=ER, lw=AUX, zorder=5))
        for i in range(1, 20):
            y = base + (top - base) * i / 20
            length = width * (0.70 if i % 5 == 0 else 0.42)
            ax.plot([x - width / 2, x - width / 2 + length], [y, y],
                    color=INK, lw=AUX, zorder=6)
    guide(ax, left + width / 2, right - width / 2, normal)
    edge = right - width / 2
    ax.add_patch(Rectangle((edge, expanded), width, warm - expanded,
                           fc="none", ec=ER, lw=MAIN, linestyle=":", zorder=5))
    column = edge - 0.34
    for low, high, term in [(normal, expanded, "$C_0$"),
                            (expanded, warm, r"$(T-T_0)\alpha$")]:
        vertical_dimension(ax, edge, column, low, high, "", ER)
        label(ax, column, (low + high) / 2, term, offset=(-7, 0), ha="right")
    label(ax, left, base, "正しい 1 m", offset=(0, -24))
    label(ax, right, base, "標尺（誇張）", offset=(0, -24))
    x, bulb, top = right + 1.12, 1.63, 3.24
    ax.add_patch(FancyBboxPatch((x - 0.12, bulb), 0.24, top - bulb,
                                boxstyle="round,pad=0,rounding_size=0.12",
                                fc="white", ec=INK, lw=MAIN))
    ax.plot([x, x], [bulb, top - 0.53], color=ER, lw=MAIN + 1, zorder=3)
    ax.add_patch(Circle((x, bulb), 0.23, fc=ER, ec=INK, lw=MAIN, zorder=4))
    arrow = dim_arrow(ax, (x, top + 0.06), (right + width / 2 + 0.05, (expanded + warm) / 2),
                      "", ER, style="-|>")
    arrow.set_linewidth(AUX)
    label(ax, x, bulb, "温度", ha="left", offset=(22, 0))
    return fig


def alternating_staffs():
    fig, ax = scene("side")
    floor, gap, top, sight = 0.85, 0.18, 3.93, 2.77
    a, tp, b = 0.71, 3.70, 6.69
    ground(ax, floor)
    for index, (x0, x1) in enumerate([(a, tp), (tp, b)], start=1):
        x = (x0 + x1) / 2
        sight_line(ax, x0, x1, sight)
        draw_level(ax, x, floor, sight, width=0.67)
        label(ax, x, sight, f"据付 {index}", offset=(0, 24))
    for x, name, numeral, kind, color in [(a, "A", "Ⅰ", "known", KN),
                                          (tp, "TP", "Ⅱ", "tp", SUB),
                                          (b, "B", "Ⅰ", "target", TG)]:
        start = len(ax.patches)
        draw_staff(ax, x, floor + gap, top - floor - gap, width=0.15)
        if x == tp:
            ruler, *ticks = list(ax.patches)[start:]
            ruler.set_edgecolor(SUB)
            for tick in ticks:
                tick.set_facecolor("#A9AFB8")
        ax.add_patch(Rectangle((x - 0.075, floor), 0.15, gap, ec=ER,
                               fc="#F8DCE6", lw=AUX, zorder=5))
        draw_point(ax, x, floor, kind, size=8)
        label(ax, x, top, f"標尺 {numeral}", offset=(0, 18))
        label(ax, x, floor, name, color=color, offset=(0, -19))
    leader(ax, (tp + 0.11, floor + gap / 2), (tp + 0.45, 0.46), (tp + 0.56, 0.46))
    label(ax, tp + 0.62, 0.46, "零点誤差", color=ER, ha="left")
    return fig


def round_trip():
    fig, ax = scene("half")
    a, b, y = 0.54, 5.06, 2.41
    ax.plot([a, b], [y, y], color=SUB, lw=MAIN)
    for x, name, kind, color in [(a, "A", "known", KN), (b, "B", "target", TG)]:
        draw_point(ax, x, y, kind)
        label(ax, x, y, name, color=color, offset=(0, 16))
    mid = (a + b) / 2
    label(ax, mid, y, "片道 1.0 km", offset=(0, -17))
    for start, end, h, text in [(a, b, 3.43, "往 +2.531 m"),
                                (b, a, 1.04, "復 −2.527 m")]:
        dim_arrow(ax, (start, h), (end, h), "", INK, style="-|>")
        label(ax, mid, h, text, color=INK, offset=(0, 18))
    return fig


FIGURES = {
    "07-35-fig": single_sight, "07-36-fig": balanced_sights,
    "07-38-fig": peg_overview, "07-39-fig": peg_midpoint, "07-40-fig": peg_end,
    "07-43-fig": expanded_staff, "07-47-fig": alternating_staffs, "07-49-fig": round_trip,
}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("figure", choices=FIGURES, nargs="?", help="描き直す図の ID")
    target = parser.parse_args().figure
    for fig_id in ([target] if target else FIGURES):
        fig = FIGURES[fig_id]()
        try:
            save(fig, DECK, fig_id)
        finally:
            plt.close(fig)
