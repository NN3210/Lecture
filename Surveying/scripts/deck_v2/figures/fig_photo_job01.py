"""第11回 写真測量の見本図。図 ID を省略すると全図を再生成する。"""

import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from figlib import (AUX, BOXES, INK, KN, LV, MAIN, SUB, TG, dim_arrow, draw_ground,
                    label, new_figure, save)
from parts_photo import (ALTITUDE, BASELINE, CAMERA_DROP, PALE_BLUE, TREE_HEIGHT, draw_field,
                         draw_field_gcps, draw_lens, draw_photo_frame, draw_points,
                         draw_tree, draw_uav, draw_view, photo_tree_positions,
                         projected_offset)

DECK = Path(__file__).resolve().parents[3] / "materials/slides/第11回_写真測量・UAV・点群"


def _canvas():
    """座標単位はインチ。図の外周には短辺の 4% 以上を空ける。"""
    fig, ax = new_figure("side", aspect="equal")
    w, h = BOXES["side"]
    ax.set_position((0, 0, 1, 1))
    ax.set(xlim=(0, w), ylim=(0, h))
    return fig, ax


def similar_triangles():
    fig, ax = _canvas()
    x, lens, sensor, ground = 3.28, 3.05, 4.14, .87
    half = 2.71
    # f を拡大した模式図。両方の三角形に同じ傾きを使う。
    small = half * (sensor - lens) / (lens - ground)
    draw_ground(ax, [x - half, x + half], [ground, ground], bottom=.24)
    draw_view(ax, (x, lens), x - half, x + half, ground)
    draw_view(ax, (x, lens), x - small, x + small, sensor, PALE_BLUE)
    ax.plot([x - small, x + small], [sensor, sensor], color=INK, lw=MAIN, zorder=4)
    draw_lens(ax, x, lens, .095)
    label(ax, x - .40, lens, "レンズ", size=24, color=KN, ha="right")
    label(ax, x, 4.47, "写真の上の長さ", size=24)
    label(ax, x, .55, "地面の長さ", size=24, color=TG, halo=0)

    dim_x = 6.38
    for start, y in [(x + small, sensor), (x, lens), (x + half, ground)]:
        ax.plot([start + .14, dim_x + .08], [y, y], color=SUB, lw=AUX)
    for y, symbol in [(sensor, "$f$"), (ground, "$H$")]:
        dim_arrow(ax, (dim_x, lens), (dim_x, y), symbol, KN, offset=(21, 0), size=24)
    return fig


def relief_displacement():
    fig, ax = _canvas()
    x, lens, ground, tree = .67, 4.14, .84, 2.77
    root = (tree, ground)
    draw_ground(ax, [.25, 3.58], [ground, ground], bottom=.24)
    top = draw_tree(ax, tree, ground, (lens - ground) * TREE_HEIGHT / ALTITUDE, .21)
    for u, v in [root, top]:
        ax.plot([x, u], [lens, v], color=LV, lw=MAIN, zorder=5)
    beyond = x + projected_offset(tree - x)
    ax.plot([tree, beyond], [top[1], ground], color=LV, lw=MAIN,
            linestyle=(0, (3, 2)), zorder=5)
    draw_lens(ax, x, lens, .095)
    draw_points(ax, [x, tree], [ground, ground], INK, 9)
    draw_points(ax, [tree], [top[1]], TG, 11)
    label(ax, x, .53, "真下", size=24, halo=0)
    label(ax, tree, .53, "根元", size=24, halo=0)
    ax.plot([tree + .07, 3.02], [top[1] + .10, 1.96], color=SUB, lw=AUX)
    label(ax, 3.06, 2.21, "てっぺん", size=24, color=TG)

    cx, cy, side = 5.54, 2.45, 3.20
    draw_photo_frame(ax, cx, cy, side, side, cross=True)
    base, tip = photo_tree_positions(cx, cy, side)
    ax.plot(*zip(base, tip), color=LV, lw=MAIN * 2.4)
    draw_points(ax, [base[0]], [base[1]], INK, 11)
    draw_points(ax, [tip[0]], [tip[1]], TG, 11)
    label(ax, cx, cy - .45, "写真の中心", size=24)
    label(ax, 6.40, 3.65, "外へ倒れる", size=24, color=LV, ha="right")
    return fig


def parallax():
    fig, ax = _canvas()
    cx, ground, camera = 3.70, 1.83, 3.78
    height = (camera - ground) * TREE_HEIGHT / ALTITUDE
    draw_ground(ax, [.73, 6.67], [ground, ground], bottom=1.69)
    top = draw_tree(ax, cx, ground, height, .17)
    # 断面は機体を見分けられるように横方向を広げる。
    half_gap = (camera - ground) * (BASELINE / 2) / ALTITUDE * 1.85
    left, right = cx - half_gap, cx + half_gap
    size = .58
    for x in (left, right):
        origin = draw_uav(ax, x, camera + CAMERA_DROP * size, size)
        for end in [(cx, ground), top]:
            ax.plot(*zip(origin, end), color=LV, lw=MAIN, zorder=3)
        ax.plot([x, x], [4.06, 4.25], color=SUB, lw=AUX)
    dim_arrow(ax, (left, 4.18), (right, 4.18), "12 m", offset=(0, 23), size=24)
    draw_points(ax, [cx], [ground], INK, 7)
    draw_points(ax, [cx], [top[1]], TG, 7)
    label(ax, 2.93, 2.17, "根元", size=24, ha="right")
    ax.plot([3.03, cx - .09], [2.12, ground + .035], color=SUB, lw=AUX)
    label(ax, 4.47, 2.52, "てっぺん", size=24, color=TG, ha="left")
    ax.plot([4.37, cx + .105], [2.47, top[1] + .05], color=SUB, lw=AUX)

    # 同じ倍率で写真の中央部を拡大。視差の比は 960 / 800。
    for x, name, sign in [(1.93, "左の写真", 1), (5.47, "右の写真", -1)]:
        draw_photo_frame(ax, x, 1.08, 3.28, .78)
        dx = sign * .98
        draw_points(ax, [x + dx], [1.08], INK, 10)
        draw_points(ax, [x + projected_offset(dx)], [1.08], TG, 10)
        label(ax, x, .40, name, size=24)
    return fig


def control_points():
    fig, ax = _canvas()
    draw_field(ax)
    outer, (cx, cy) = draw_field_gcps(ax)
    label(ax, cx, outer[5][1] + .31, "外側標定点", size=24, color=KN)
    label(ax, cx, cy - .36, "内側標定点", size=24, color=KN, halo=0)
    return fig


FIGURES = {"11-08-fig": similar_triangles,
           "11-15-fig": relief_displacement,
           "11-19-fig": parallax,
           "11-36-fig": control_points}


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
