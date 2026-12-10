"""第9回 GNSS 測量の見本図。図 ID を省略すると 2 枚すべてを再生成する。"""

import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from figlib import (AUX, BOXES, ER, KN, LV, MAIN, SUB, TG, dim_arrow, draw_ground,
                    label, new_figure, save)
from parts_gnss import (TROPOSPHERE, draw_clock, draw_layer, draw_receiver,
                        draw_satellite, draw_signal)

DECK = Path(__file__).resolve().parents[3] / "materials/slides/第09回_GNSS測量"


def _canvas(box):
    """1 座標単位を 1 インチとし、四辺に同じ余白を残す。"""
    fig, ax = new_figure(box, aspect="equal")
    w, h = BOXES[box]
    pad = 0.24
    ax.set_position((pad / w, pad / h, 1 - 2 * pad / w, 1 - 2 * pad / h))
    ax.set(xlim=(pad, w - pad), ylim=(pad, h - pad))
    return fig, ax


def travel_time():
    fig, ax = _canvas("half")
    floor = 0.86
    draw_ground(ax, [2.75, 5.34], [floor, floor], bottom=0.26)
    start = draw_satellite(ax, 1.09, 3.78, 1.32, angle=18)
    end = draw_receiver(ax, 4.19, floor, 0.94)
    draw_signal(ax, start, end)
    label(ax, 1.09, 4.40, "衛星", color=KN, size=24)
    label(ax, 4.19, 0.54, "受信機", color=TG, size=24, halo=0)
    label(ax, 2.82, 2.90, "$r$", color=LV, size=24)

    draw_clock(ax, 2.47, 3.89, 0.25, -12)
    label(ax, 2.89, 3.89, "出た時刻", size=24, ha="left")
    draw_clock(ax, 3.16, 1.38, 0.25, 35)
    label(ax, 2.74, 1.38, "届いた時刻", size=24, ha="right")
    return fig


def common_error():
    fig, ax = _canvas("wide")
    floor = 1.08
    a, b = 2.04, 10.06
    draw_ground(ax, ax.get_xlim(), [floor, floor])
    band_center = 2.56
    draw_layer(ax, band_center - 0.27, band_center + 0.27, TROPOSPHERE)
    stations = [draw_receiver(ax, x, floor, 0.86, color, point=True)
                for x, color in [(a, KN), (b, TG)]]
    center_x = (a + b) / 2
    start = draw_satellite(ax, center_x, 4.18, 1.16)
    for end in stations:
        draw_signal(ax, start, end)
        direction = np.subtract(end, start)
        middle = start + direction * ((band_center - start[1]) / direction[1])
        half_mark = 0.105 * direction / np.linalg.norm(direction)
        ax.plot(*zip(middle - half_mark, middle + half_mark), color=ER,
                lw=MAIN * 2.5, solid_capstyle="butt", zorder=5)

    label(ax, center_x + 0.78, 4.18, "同じ衛星", color=KN, size=24, ha="left")
    label(ax, center_x, band_center, "共通の誤差", color=ER, size=24, halo=0)
    label(ax, a + 0.50, 1.43, "既知点 A", color=KN, size=24, ha="left")
    label(ax, b - 0.50, 1.43, "新点 B", color=TG, size=24, ha="right")
    for x in [a, b]:
        ax.plot([x, x], [0.35, floor - 0.10], color=SUB, lw=AUX)
    dim_arrow(ax, (a, 0.42), (b, 0.42), "", SUB)
    label(ax, (a + b) / 2, 0.72, "基線", color=SUB, size=24, halo=0)
    return fig


FIGURES = {"09-07-fig": travel_time,
           "09-23-fig": common_error}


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
