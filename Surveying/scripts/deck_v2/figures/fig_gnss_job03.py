"""第9回 GNSS 測量「差で消す」の10図。図 ID を指定すると1枚を生成する。"""

import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Arc, Circle, FancyBboxPatch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from figlib import (AUX, ER, KN, LV, MAIN, SUB, TG, dim_arrow, draw_ground,
                    draw_point, save)
from fig_gnss_job02 import canvas, caption, leader, satellite_at_tip
from parts_gnss import (draw_clock, draw_overbrace, draw_receiver, draw_reference_pillar,
                        draw_rover, draw_ruler, draw_satellite, draw_signal,
                        draw_standing_person, draw_wave)

DECK = Path(__file__).resolve().parents[3] / "materials/slides/第09回_GNSS測量"
DASH = (0, (4, 3))


def baseline_vector():
    fig, ax = canvas("half")
    a = np.array([0.52, 0.98])
    dx, dy, dz = np.array([[3.40, 0], [0.56, 0.86], [0, 2.36]])
    b = a + dx + dy + dz
    # 成分を順につないだ3辺と、残りの9辺を描き分ける。
    for edge, other1, other2, component_start in (
        (dx, dy, dz, a), (dy, dx, dz, a + dx), (dz, dx, dy, a + dx + dy)
    ):
        for start in (a, a + other1, a + other2, a + other1 + other2):
            component = np.allclose(start, component_start)
            ax.plot(*zip(start, start + edge), color=LV if component else SUB,
                    lw=AUX, ls="-" if component else DASH)
    direction = (b - a) / np.linalg.norm(b - a)
    arrow = dim_arrow(ax, a, b - 0.11 * direction, "", LV, style="-|>")
    arrow.set_linewidth(MAIN * 1.65)
    arrow.set_mutation_scale(22)
    draw_point(ax, *a, "known", size=13)
    draw_point(ax, *b, "target", size=13)
    caption(ax, 0.87, 0.54, "既知点 A", KN)
    caption(ax, 4.48, 4.59, "新点 B", TG)
    caption(ax, 2.35, 0.69, r"$\mathit{\Delta X}$", LV)
    caption(ax, 4.37, 1.30, r"$\mathit{\Delta Y}$", LV, ha="left")
    caption(ax, 4.64, 2.90, r"$\mathit{\Delta Z}$", LV, ha="left")
    angle = np.degrees(np.arctan2(direction[1], direction[0]))
    caption(ax, 2.17, 2.67, "基線ベクトル", LV, rotation=angle)
    return fig


def _ruler_comparison(carrier):
    fig, ax = canvas("col2")
    ticks = np.linspace(0.56, 5.14, 31 if carrier else 4)
    bottom, height, wave_y, amplitude = 1.18, 0.38, 1.97, 0.15
    draw_ruler(ax, ticks, bottom, height, margin=0.20)
    if carrier:
        draw_wave(ax, (ticks[0], wave_y), (ticks[-1], wave_y), len(ticks) - 1,
                  amplitude=amplitude)
        i, text = len(ticks) // 2, "約 19 cm"
    else:
        edges = np.r_[ticks[0] - 0.20, ticks, ticks[-1] + 0.20]
        levels = wave_y + amplitude * np.array([1, -1, 1, -1, 1, 1])
        ax.step(edges, levels, where="post", color=SUB, lw=MAIN)
        i, text = 1, "約 300 m"
    x0, x1 = ticks[i:i + 2]
    ax.vlines([x0, x1], 0.81, bottom - 0.05, color=SUB, lw=AUX)
    if carrier:
        # 小さな間隔の外側から寸法矢印を当て、矢じりを重ねない。
        for x, offset in ((x0, -0.34), (x1, 0.34)):
            dim_arrow(ax, (x + offset, 0.89), (x, 0.89), "", SUB, style="->")
    else:
        dim_arrow(ax, (x0, 0.89), (x1, 0.89), "", SUB)
    caption(ax, (x0 + x1) / 2, 0.52, text, SUB)
    return fig


def code_ruler():
    return _ruler_comparison(False)


def carrier_ruler():
    return _ruler_comparison(True)


def carrier_phase():
    fig, ax = canvas("side")
    y, period, amp = 2.40, 0.76, 0.21
    start, end = 0.89, 6.50
    satellite_at_tip(ax, np.array([start, y]), size=1.10, angle=32)
    draw_receiver(ax, end, y - 0.86, 0.86)
    caption(ax, 0.82, 3.15, "衛星", KN)
    caption(ax, end, 1.20, "受信機", TG)
    left_end = start + 3 * period
    fraction_start = end - period / 2
    right_start = fraction_start - 3 * period
    draw_wave(ax, (start, y), (left_end, y), 3, SUB, amplitude=amp)
    draw_wave(ax, (right_start, y), (fraction_start, y), 3, SUB, amplitude=amp)
    draw_wave(ax, (fraction_start, y), (end, y), 0.5, LV, MAIN * 1.5,
              amplitude=amp)
    mid = (left_end + right_start) / 2
    ax.plot(mid + np.array([-0.14, 0, 0.14]), [y] * 3, "o", ms=3.5, color=SUB)
    draw_overbrace(ax, start, fraction_start, 3.51, 0.30)
    caption(ax, (start + fraction_start) / 2, 4.15, "波の数 $k$ = ?", ER)
    caption(ax, 6.33, 2.98, "端数 $\\varphi$", LV)
    x0, x1 = start + period, start + 2 * period
    ax.vlines([x0, x1], 1.89, y - 0.08, color=SUB, lw=AUX)
    dim_arrow(ax, (x0, 1.97), (x1, 1.97), "", SUB)
    caption(ax, (x0 + x1) / 2, 1.59, "波長 $\\lambda$", SUB)
    return fig


def _position_scatter(radius, text):
    fig, ax = canvas("col2")
    x, y = 2.02, 1.40
    arm = 1.18
    ax.plot([x - arm, x + arm], [y, y], color=SUB, lw=AUX)
    ax.plot([x, x], [y - arm, y + arm], color=SUB, lw=AUX)
    ax.add_patch(Circle((x, y), radius, fc="none", ec=SUB, lw=AUX, ls=DASH))
    # 両図で十字と点の印刷サイズをそろえ、測位結果の広がりだけを変える。
    offsets = np.array([(-0.73, 0.24), (-0.39, 0.68), (0.12, 0.77),
                        (0.57, 0.43), (0.77, -0.03), (0.48, -0.58),
                        (-0.09, -0.76), (-0.64, -0.41), (-0.36, -0.04),
                        (0.22, 0.31)])
    ax.plot(x + radius * offsets[:, 0], y + radius * offsets[:, 1],
            "o", color=TG, ms=7.5, mec="none", zorder=4)
    draw_point(ax, x, y, "known", size=12)
    # 円の右半径を下に投影し、点群と寸法線を離す。
    dim_y = y - radius - 0.11
    ax.vlines(x + radius, dim_y - 0.06, y, color=SUB, lw=AUX)
    arrow = dim_arrow(ax, (x, dim_y), (x + radius, dim_y), "", SUB)
    if radius < 0.4:
        arrow.set_mutation_scale(7)
        arrow.set_linewidth(AUX)
    leader(ax, (x + radius + 0.07, dim_y), (3.35, dim_y))
    caption(ax, 3.44, dim_y, text, SUB, ha="left")
    return fig


def float_solution():
    return _position_scatter(0.96, "数十 cm")


def fixed_solution():
    return _position_scatter(0.31, "数 cm")


FLOOR = 1.08
LEFT, RIGHT = 1.18, 6.22
STATION_H, SAT_W = 0.86, 1.16


def _station_scene(ax, rover):
    draw_ground(ax, ax.get_xlim(), [FLOOR, FLOOR])
    base = draw_receiver(ax, LEFT, FLOOR, STATION_H, KN, point=True)
    if rover:
        other = draw_rover(ax, RIGHT, FLOOR, STATION_H)
        draw_point(ax, RIGHT, FLOOR, "target", size=9)
    else:
        other = draw_receiver(ax, RIGHT, FLOOR, STATION_H, TG, point=True)
    caption(ax, LEFT, 0.65, "基準局" if rover else "既知点", KN)
    caption(ax, RIGHT, 0.65, "移動局" if rover else "新点", TG)
    return base, other


def static_survey():
    fig, ax = canvas("side")
    stations = _station_scene(ax, False)
    start = draw_satellite(ax, 1.86, 3.60, SAT_W, angle=12)
    finish = draw_satellite(ax, 5.54, 3.60, SAT_W, color="#88AFCF", angle=-12)
    u = np.linspace(0, 1, 80)
    xs = start[0] + (finish[0] - start[0]) * u
    ys = start[1] + 0.53 * 4 * u * (1 - u)
    ax.plot(xs, ys, color=SUB, lw=AUX)
    dim_arrow(ax, (xs[-4], ys[-4]), finish, "", SUB, style="->")
    for source in (start, finish):
        for station in stations:
            draw_signal(ax, source, station).set_linewidth(AUX)
    draw_clock(ax, 2.61, 4.40, 0.21, 0)
    caption(ax, 2.96, 4.40, "60 分以上", ha="left")
    caption(ax, 3.70, 1.58, "同時に観測")
    return fig


def rtk_survey():
    fig, ax = canvas("side")
    stations = _station_scene(ax, True)
    for x, angle in ((1.56, 12), (5.84, -12)):
        source = draw_satellite(ax, x, 4.18, SAT_W, angle=angle)
        for station in stations:
            draw_signal(ax, source, station).set_linewidth(AUX)
    caption(ax, 3.70, 4.18, "2 台で同じ衛星", KN)
    arrow = dim_arrow(ax, (LEFT + 0.35, 1.34), (RIGHT - 0.22, 1.34),
                      "", SUB, style="-|>")
    arrow.set_linestyle(DASH)
    for r in (0.16, 0.27, 0.38):
        ax.add_patch(Arc((1.89, 1.52), 2 * r, 2 * r, theta1=8, theta2=70,
                         color=SUB, lw=AUX))
    caption(ax, 3.79, 1.70, "観測データ", SUB)
    return fig


def reference_station():
    fig, ax = canvas("half")
    floor, height, x = 0.76, 3.39, 2.69
    draw_ground(ax, ax.get_xlim(), [floor, floor])
    draw_reference_pillar(ax, x, floor, height)
    draw_standing_person(ax, 4.14, floor, height / 3)
    top = floor + height
    dim_x = 1.60
    ax.hlines(top, dim_x - 0.08, x - 0.11, color=SUB, lw=AUX)
    dim_arrow(ax, (dim_x, floor + 0.02), (dim_x, top), "", SUB)
    caption(ax, dim_x - 0.14, floor + height / 2, "約 5 m", SUB, ha="right")
    caption(ax, x + 0.43, top - 0.15, "アンテナ", KN, ha="left")
    return fig


def network_rtk():
    fig, ax = canvas("side")
    stations = [(0.40, 1.03), (2.49, 4.15), (3.25, 0.78)]
    rover, virtual = (2.36, 2.26), (1.76, 1.86)
    left, bottom, width, height = 5.26, 1.64, 1.88, 1.24
    ax.plot(*zip(*stations, stations[0]), color="#A9C6DF", lw=AUX)
    for station in stations:
        draw_point(ax, *station, "known", size=12)
    network_edge = 0.82 * np.array(stations[1]) + 0.18 * np.array(stations[2])
    feed = dim_arrow(ax, network_edge, (left + width / 2, bottom + height),
                     "", "#A7ACB3", style="->")
    feed.set_linewidth(AUX)
    ax.add_patch(FancyBboxPatch((left, bottom), width, height,
                                boxstyle="round,pad=0,rounding_size=0.10",
                                fc="#F3F4F6", ec=SUB, lw=AUX))
    caption(ax, left + width / 2, bottom + height / 2, "配信事業者")
    for gap, outbound in [(0.09, True), (-0.09, False)]:
        near = (rover[0] + 0.10, rover[1] + gap)
        far = (left, rover[1] + gap)
        start, end = (near, far) if outbound else (far, near)
        arrow = dim_arrow(ax, start, end, "", SUB, style="->")
        arrow.set_linestyle(DASH)
        arrow.set_linewidth(AUX)
    draw_point(ax, *rover, "target", size=13)
    ax.add_patch(Circle(virtual, 0.105, ec=KN, fc="white", lw=MAIN, ls=(0, (2, 1))))
    caption(ax, 2.49, 4.55, "電子基準点", KN)
    caption(ax, 4.00, 2.68, "おおよその位置", SUB)
    caption(ax, 4.11, 1.84, "補正データ", SUB)
    caption(ax, 2.19, 2.63, "移動局", TG)
    caption(ax, 1.81, 1.46, "仮想の基準局", KN)
    return fig


FIGURES = {
    "09-24-fig": baseline_vector,
    "09-25a-fig": code_ruler,
    "09-25b-fig": carrier_ruler,
    "09-26-fig": carrier_phase,
    "09-27a-fig": float_solution,
    "09-27b-fig": fixed_solution,
    "09-29-fig": static_survey,
    "09-30-fig": rtk_survey,
    "09-31-fig": reference_station,
    "09-32-fig": network_rtk,
}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("figure_id", nargs="?", choices=FIGURES)
    selected = parser.parse_args().figure_id
    for figure_id in ([selected] if selected else FIGURES):
        figure = FIGURES[figure_id]()
        try:
            save(figure, DECK, figure_id)
        finally:
            plt.close(figure)
