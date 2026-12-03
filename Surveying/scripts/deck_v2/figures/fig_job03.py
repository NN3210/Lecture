"""第7回の依頼3の図を描く。図IDを指定すると、その図だけを保存する。"""

import argparse
import sys
from functools import partial
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Circle, Rectangle

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from figlib import (AUX, ER, INK, KN, LV, MAIN, SUB, TG, dim_arrow as _dim_arrow, draw_ground,
                    draw_level, draw_point, draw_staff, label as _label, new_figure, save, sight_line)
from parts_job03 import (CENTERS, FLOORS, HEIGHTS, PROFILE_X, PROFILE_Y, SIGHTS,
                         STATIONS, bubble_vial, cutaway, ground_height, leader, tripod_head)

DECK = Path(__file__).resolve().parents[3] / "materials" / "slides" / "第07回_水準測量I"


label = partial(_label, size=24)
dim_arrow = partial(_dim_arrow, size=24)


def compensator():
    fig, ax = new_figure("side", aspect="equal")
    ax.set(xlim=(0, 7.4), ylim=(0, 4.8))
    for y, angle, name in [(3.69, 0, "水平"), (1.35, -6, "わずかに傾く")]:
        px, py = cutaway(ax, 2.03, y, angle)
        left, right = 0.34, 7.19
        slope = np.tan(np.deg2rad(angle))
        # 入射側は本体の軸に沿い、吊られたプリズムで水平に折れる。
        ax.plot([left, px, right], [py + (left - px) * slope, py, py],
                color=LV, lw=MAIN, linestyle=(0, (5, 3)), zorder=7)
        label(ax, 0.34, y + (0.84 if angle == 0 else 1.00), name, ha="left")
        if angle == 0:
            leader(ax, (px + 0.10, py - 0.11), (2.96, 2.79), (3.22, 2.79))
            label(ax, 3.31, 2.79, "振り子", ha="left")
            label(ax, right, py + 0.33, "視準線", color=LV, ha="right")
        else:
            end_y = py + (right - px) * slope
            ax.plot([px, right], [py, end_y], color=ER, lw=AUX,
                    linestyle=(0, (3, 2.5)), zorder=6)
            label(ax, right, py + 0.32, "視準線", color=LV, ha="right")
            label(ax, right, end_y - 0.35, "振り子がないとき", color=ER, ha="right")
    return fig


def leveling_screws():
    fig, ax = new_figure("side", aspect="equal")
    ax.set(xlim=(0, 7.4), ylim=(0, 4.8))
    ax.plot([3.70, 3.70], [0.16, 4.62], lw=AUX, color=SUB)
    for x, tilt, left, right in [(1.72, -15, 0.06, 3.59), (4.92, 0, 3.81, 7.33)]:
        draw_ground(ax, [left, right], [0.37, 0.37], bottom=0.13)
        head, screw = tripod_head(ax, x, 0.37, tilt)
        bx, by = bubble_vial(ax, x, 3.76, centered=(tilt == 0))
        if tilt == 0:
            leader(ax, (bx + 0.09, by + 0.05), (5.63, 4.23), (5.83, 4.23))
            label(ax, 5.92, 4.23, "気泡", ha="left")
            leader(ax, (x + 0.23, 3.63), (5.63, 3.43), (5.83, 3.43))
            label(ax, 5.92, 3.43, "中央の円", ha="left")
            leader(ax, screw, (5.85, 2.12), (5.99, 2.12))
            label(ax, 6.07, 2.12, "整準ねじ", ha="left")
            leader(ax, head, (5.85, 1.46), (5.99, 1.46))
            label(ax, 6.07, 1.46, "脚頭", ha="left")
        else:
            leader(ax, (bx - 0.08, by + 0.07), (0.87, 4.25), (0.78, 4.25))
            label(ax, 0.69, 4.25, "気泡", ha="right")
    return fig


def reticle():
    fig, ax = new_figure("side", aspect="equal")
    ax.set(xlim=(0, 7.4), ylim=(0, 4.8))
    cx, cy, radius = 2.75, 2.40, 2.13
    rim = Circle((cx, cy), radius, fc="none", ec=INK, lw=MAIN, zorder=7)
    ax.add_patch(rim)
    # 1 cm を同じ長さで描き、1.582 m を十字線の原点に取る。
    def tick_y(cm):
        return cy + (cm - 158.2) * 0.207

    left, right = cx - 0.99, cx + 0.99
    staff = Rectangle((left, cy - radius), right - left, 2 * radius,
                      fc="#E5E7EB", ec=INK, lw=AUX)
    ax.add_patch(staff)
    staff.set_clip_path(rim)
    for cm in range(147, 170):
        y = tick_y(cm)
        length = 0.54 if cm % 5 == 0 else 0.36
        tick, = ax.plot([right - length, right], [y, y], color=INK, lw=AUX)
        tick.set_clip_path(rim)
    for cm, name in [(150, "1.5"), (160, "1.6")]:
        label(ax, (left + cx) / 2, tick_y(cm), name, halo=0)
    ax.plot([cx, cx], [cy - radius, cy + radius], color=INK, lw=AUX, zorder=5)
    ax.plot([cx - radius, cx + radius], [cy, cy], color=LV, lw=AUX, zorder=5)
    for cm, anchor_y, text in [(159, 3.64, "1.59"), (158, 1.13, "1.58")]:
        # 目盛端を指す斜線。始点に余白を取り、緑の横線との間を空ける。
        end_x = 4.94
        gap = 0.08 if cm == 158 else 0.015
        start_y = tick_y(cm) + gap * (anchor_y - tick_y(cm)) / (end_x - right)
        leader(ax, (right + gap, start_y), (end_x, anchor_y), (5.18, anchor_y))
        label(ax, 5.29, anchor_y, text, ha="left")
    label(ax, 5.29, cy, "1.582 m", color=INK, ha="left", weight="bold")
    leader(ax, (cx, cy), (0.75, 1.12), (0.52, 1.12))
    label(ax, 0.64, 0.72, "十字線")
    return fig


def digital_level():
    fig, ax = new_figure("side", aspect="equal")
    ax.set(xlim=(0, 7.4), ylim=(0, 4.8))
    floor, sight = 0.51, 2.72
    draw_ground(ax, [0.08, 7.32], [floor, floor], bottom=0.12)
    left, width, height = 1.04, 0.32, 3.35
    ax.add_patch(Rectangle((left, floor), width, height, fc="white", ec=INK, lw=AUX, zorder=4))
    bars = [2, 1, 4, 2, 1, 3, 2, 4, 1, 2, 3, 1, 2, 2, 1, 4, 3, 1, 2, 3,
            1, 2, 4, 1, 2, 3, 1, 4, 2, 1, 2, 3, 1, 1, 4, 2, 2, 1, 3]
    unit = height / sum(bars)
    base = floor
    for i, n in enumerate(bars):
        if i % 2 == 0:
            ax.add_patch(Rectangle((left, base), width, n * unit, fc=INK, lw=0, zorder=5))
        base += n * unit
    x = 5.50
    sight_line(ax, left + width, x, sight)
    draw_level(ax, x, floor, sight, width=1.61)
    ax.add_patch(Rectangle((x - 0.77, sight - 0.28), 1.54, 0.56, fc=INK, ec=INK, lw=MAIN, zorder=5))
    ax.add_patch(Rectangle((x - 0.88, sight - 0.17), 0.11, 0.34, fc=SUB, ec=INK, lw=AUX, zorder=5))
    ax.add_patch(Rectangle((x - 0.38, sight - 0.19), 1.01, 0.38, fc="white", ec=SUB, lw=AUX, zorder=6))
    # 固定幅の表示窓に収めるため、24 pt の字形を保ち、各文字の中心だけを配置する。
    for digit, dx in zip("1.582", (-26.7, -19.8, -8.9, 8.2, 25.5)):
        label(ax, x + 0.125, sight, digit, offset=(dx, 0), halo=0)
    label(ax, 1.32, 4.31, "バーコード標尺")
    label(ax, x, sight + 0.64, "電子レベル")
    label(ax, 3.02, sight, "視準線", color=LV, offset=(0, 16))
    return fig


def turning_point():
    fig, ax = new_figure("side")
    tp, base = STATIONS[1], HEIGHTS[1]
    ax.set(xlim=(tp - 2.17, tp + 2.17), ylim=(9.76, 13.03))
    draw_ground(ax, PROFILE_X, PROFILE_Y)
    draw_staff(ax, tp, base, SIGHTS[1] - base + 0.22, width=0.095)
    draw_point(ax, tp, base, "tp")
    for i, sign, name, color in [(0, -1, "前視", TG), (1, 1, "後視", KN)]:
        x, y = CENTERS[i], SIGHTS[i]
        sight_line(ax, x, tp, y)
        draw_level(ax, x, FLOORS[i], y, width=0.65, terrain=ground_height)
        dim_arrow(ax, (tp + sign * 0.48, y), (tp + sign * 0.055, y), "",
                  color, style="-|>")
        label(ax, tp + sign * 0.51, y, name, color=color, offset=(0, 18))
        label(ax, x, y, f"据付 {i + 1}", offset=(0, 27))
    label(ax, tp, base, "TP1", offset=(0, -22))
    label(ax, tp, base, "動かさない", offset=(0, -48))
    return fig


def sum_of_readings():
    fig, ax = new_figure("half")
    ax.set(xlim=(0, 12), ylim=(9.35, 13.80))
    draw_ground(ax, PROFILE_X, PROFILE_Y)
    for i, (x, base, kind) in enumerate(zip(STATIONS, HEIGHTS, ["known", "tp", "tp", "target"])):
        top = max(SIGHTS[max(0, i - 1):min(i + 1, 3)]) + 0.22
        draw_staff(ax, x, base, top - base, width=0.16, divisions=round((top - base) * 9))
        draw_point(ax, x, base, kind)
    for i, (x, floor, y) in enumerate(zip(CENTERS, FLOORS, SIGHTS)):
        line = sight_line(ax, STATIONS[i], STATIONS[i + 1], y)
        line.set_dashes((3.1, 2.0))
        draw_level(ax, x, floor, y, width=0.88, terrain=ground_height)
        for pos, sign, color in [(STATIONS[i], 1, KN), (STATIONS[i + 1], -1, TG)]:
            dim_arrow(ax, (pos + sign * 0.48, y), (pos + sign * 0.085, y), "",
                      color, style="-|>")
    for x, y, char, color in [(STATIONS[0], HEIGHTS[0], "A", KN),
                               (STATIONS[-1], HEIGHTS[-1], "B", TG)]:
        label(ax, x, y, char, color=color, offset=(0, -21))
    for x, sign, color, name in [(3.0, -1, KN, "後視"), (7.0, 1, TG, "前視")]:
        y = 13.44
        dim_arrow(ax, (x - 0.36 * sign, y), (x + 0.36 * sign, y), "", color, style="-|>")
        label(ax, x + 0.59, y, name, color=color, ha="left")
    return fig


def intermediate_point():
    fig, ax = new_figure("side")
    ax.set(xlim=(3.00, 8.94), ylim=(10.22, 12.99))
    y = SIGHTS[1]
    p, ground_p = 6.48, y - 1.210
    # 中間点の標高は共通の視準線から求める。既存の地形の節点と据付は保つ。
    index = np.searchsorted(PROFILE_X, p)
    xs = np.insert(PROFILE_X, index, p)
    ys = np.insert(PROFILE_Y, index, ground_p)
    draw_ground(ax, xs, ys)
    sight_line(ax, STATIONS[1], STATIONS[2], y)
    draw_level(ax, CENTERS[1], FLOORS[1], y, width=0.65, terrain=lambda x: np.interp(x, xs, ys))
    label(ax, CENTERS[1] - 0.66, y, "水平な視準線", color=LV, offset=(0, 29))
    for x, base, kind, name, reading, color, side in [
        (STATIONS[1], HEIGHTS[1], "tp", "TP1", "BS\n1.763", KN, -1),
        (p, ground_p, "target", "P", "IS 1.210", TG, 1),
        (STATIONS[2], HEIGHTS[2], "tp", "TP2", "FS\n0.628", TG, 1),
    ]:
        height = y - base + 0.22
        draw_staff(ax, x, base, height, width=0.095, divisions=round(height * 9))
        draw_point(ax, x, base, kind)
        label(ax, x, base, name, color=TG if kind == "target" else INK,
              offset=(0, -32 if name == "TP2" else -25))
        col = x + side * 0.20
        for end in (base, y):
            ax.plot([x, col + side * 0.06], [end, end], color=color, lw=AUX, zorder=5)
        if kind == "target":
            arrow = dim_arrow(ax, (col, base), (col, y), "", color)
            arrow.set_linestyle(":")
            leader(ax, (col, y + 0.025), (col + 0.12, y + 0.38),
                   (col + 0.22, y + 0.38))
            label(ax, col + 0.26, y + 0.38, reading, color=color, ha="left")
        else:
            dim_arrow(ax, (col, base), (col, y), reading, color,
                      offset=(side * 5, 0), ha="left" if side > 0 else "right")
    return fig


def height_of_instrument():
    fig, ax = new_figure("half")
    ax.set(xlim=(0, 5.6), ylim=(0, 4.8))
    zero, base, y = 0.53, 2.62, 4.02
    staff, level = 4.19, 4.98
    draw_ground(ax, [0.12, staff, 4.39, level, 5.53],
                [base, base, base + 0.015, base + 0.06, base + 0.06], bottom=zero)
    ax.plot([0.12, 5.53], [zero, zero], color=LV, lw=MAIN)
    label(ax, 0.15, zero, "標高 0 m", color=LV, ha="left", offset=(0, -17))
    sight_line(ax, 0.23, level, y)
    draw_staff(ax, staff, base, y - base + 0.27, width=0.105)
    draw_point(ax, staff, base, "known")
    draw_level(ax, level, base + 0.06, y, width=0.94,
               terrain=lambda x: np.interp(x, [4.39, level, 5.53],
                                            [base + 0.015, base + 0.06, base + 0.06]))
    col = 2.31
    ax.plot([col - 0.09, staff], [base, base], color=KN, lw=AUX)
    # 同じ波形で地層と二つの寸法線を切り、省略区間の両端には矢尻を付けない。
    def wave(x):
        return 1.17 + 0.045 * np.sin(2 * np.pi * (x - 0.12) / 0.95)

    xs = np.linspace(0.12, 5.53, 480)
    gap = 0.075
    ax.fill_between(xs, wave(xs) - gap, wave(xs) + gap, color="white", lw=0, zorder=4)
    for edge in (-gap, gap):
        ax.plot(xs, wave(xs) + edge, color=SUB, lw=AUX, zorder=5)
    for x, top, color in [(0.23, y, LV), (col, base, KN)]:
        dim_arrow(ax, (x, wave(x) - gap), (x, zero), "", color, style="->")
        dim_arrow(ax, (x, wave(x) + gap), (x, top), "", color, style="->")
    dim_arrow(ax, (col, base), (col, y), "", KN)
    label(ax, 0.36, 3.29, "HI\n11.582 m", color=LV, ha="left")
    label(ax, col + 0.13, 3.29, "BS\n1.582 m", color=KN, ha="left")
    label(ax, col + 0.13, 1.93, "$H_A$\n10.000 m", color=KN, ha="left")
    label(ax, staff, base, "既知点 A", color=KN, offset=(27, -20))
    label(ax, 1.30, y, "視準線", color=LV, offset=(0, 15))
    label(ax, level, y, "レベル", offset=(0, 23))
    return fig


FIGURES = {
    "07-18-fig": compensator,
    "07-19-fig": leveling_screws,
    "07-20-fig": reticle,
    "07-21-fig": digital_level,
    "07-24-fig": turning_point,
    "07-25-fig": sum_of_readings,
    "07-29-fig": intermediate_point,
    "07-30-fig": height_of_instrument,
}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("figure", nargs="?", choices=FIGURES)
    selected = parser.parse_args().figure
    for fig_id in ([selected] if selected else FIGURES):
        fig = FIGURES[fig_id]()
        try:
            save(fig, DECK, fig_id)
        finally:
            plt.close(fig)
