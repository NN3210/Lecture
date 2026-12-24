"""第11回 写真測量の第1・2節。図 ID を省略すると9枚を順に描く。"""

import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Rectangle

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from figlib import (AUX, BOXES, GROUND_FILL, INK, KN, LV, MAIN, SUB, TG,
                    dim_arrow, draw_ground, label, new_figure, save)
from fig_photo_job01 import DECK
from parts_photo import (CAMERA_DROP, PALE_GREEN, SEA, STEREO_GAP, TREE_FRACTION,
                         draw_lens, draw_points, draw_relief_photo, draw_shed,
                         draw_stereo_photo, draw_tree, draw_uav, draw_uav_top,
                         draw_view, projected_offset)


def _canvas(box="side"):
    """各枠の左下を原点とし、縦横ともインチで指定する。"""
    fig, ax = new_figure(box, aspect="equal")
    w, h = BOXES[box]
    ax.set_position((0, 0, 1, 1))
    ax.set(xlim=(0, w), ylim=(0, h))
    return fig, ax


def _projection(central):
    fig, ax = _canvas("col2")
    ground, high = .34, 2.22
    xs = np.linspace(.37, 5.33, 5)
    draw_ground(ax, [.22, 5.48], [ground, ground], bottom=.15)
    draw_shed(ax, xs[1], ground, .86, .39)
    tip = draw_tree(ax, xs[3], ground, .73, .37)
    ends = [(xs[0], ground), (xs[1], ground + .39), (xs[2], ground),
            tip, (xs[4], ground)]
    if central:
        ends[0], ends[-1] = (.22, ground), (5.48, ground)
        for p in ends:
            ax.plot(*zip((xs[2], high), p), color=LV, lw=MAIN, zorder=3)
        draw_lens(ax, xs[2], high, .095)
        label(ax, xs[2] - .21, high + .20, "レンズ", color=KN, ha="right", size=24)
        label(ax, xs[2] + .25, high + .20, "1 点に集まる光", color=LV, ha="left", size=24)
    else:
        for x, y in ends:
            dim_arrow(ax, (x, high), (x, y), "", LV, style="->")
        label(ax, xs[2], 2.48, "平行な視線", color=LV, size=24)
    return fig


def orthographic():
    return _projection(False)


def perspective():
    return _projection(True)


def footprint():
    fig, ax = _canvas("half")
    x, y, scale = 1.65, 1.34, .040
    w, h = 75 * scale, 60 * scale
    ax.add_patch(Rectangle((x - .15, y - .15), w + .30, h + .30,
                           fc=GROUND_FILL, lw=0))
    ax.add_patch(Rectangle((x, y), w, h, fill=False, ec=TG, lw=MAIN))
    draw_uav_top(ax, x + w / 2, y + h / 2, .47)
    left, bottom = x - .38, y - .38
    for edge in (x, x + w):
        ax.plot([edge, edge], [bottom - .10, bottom + .16], color=SUB, lw=AUX)
    for edge in (y, y + h):
        ax.plot([left - .10, left + .16], [edge, edge], color=SUB, lw=AUX)
    dim_arrow(ax, (x, bottom), (x + w, bottom), "75 m", offset=(0, -20), size=24)
    dim_arrow(ax, (left, y), (left, y + h), "60 m", offset=(-9, 0), ha="right", size=24)
    dim_arrow(ax, (5.08, y), (5.08, y + h), "", SUB, style="->")
    label(ax, 5.34, 4.18, "進む向き", color=SUB, ha="right", size=24)
    return fig


def flight_height():
    fig, ax = _canvas()
    ground, size = .87, .85
    draw_ground(ax, [.25, 7.15], [ground, ground], bottom=.24)
    # 高さ・写る幅をそれぞれ同じ倍率で2倍にする。
    for left, dim, factor in ((.76, .34, 1), (3.26, 3.01, 2)):
        width = 1.90 * factor
        x, y = left + width / 2, ground + 1.52 * factor
        camera = draw_uav(ax, x, y + CAMERA_DROP * size, size)
        draw_view(ax, camera, left, left + width, ground, PALE_GREEN)
        ax.plot([left, left + width], [ground, ground], color=TG,
                solid_capstyle="butt", lw=MAIN * 2.2, zorder=4)
        label(ax, x, .54, f"{75 * factor} m", size=24, color=TG, halo=0)
        ax.plot([dim - .09, x - .14], [y, y], color=SUB, lw=AUX)
        dim_arrow(ax, (dim, ground), (dim, y), "", KN)
        label(ax, dim - .10, y + .28, f"{60 * factor} m", size=24,
              color=KN, ha="left")
    return fig


def terrain():
    fig, ax = _canvas()
    sea, scale = .67, .043
    flight = sea + 80 * scale
    field, hill = sea + 20 * scale, sea + 32 * scale
    ax.add_patch(Rectangle((.25, .23), 6.90, sea - .23, fc=SEA, lw=0))
    t = np.linspace(0, 1, 80)
    xs = np.r_[1.42, 3.73 + 1.62 * t, 7.15]
    ys = np.r_[field, field + (hill - field) * (1 - np.cos(np.pi * t)) / 2, hill]
    draw_ground(ax, xs, ys, bottom=sea)
    ax.plot([.25, 7.15], [flight, flight], color=SUB, lw=AUX, ls=(0, (5, 4)))
    size = .92
    draw_uav(ax, 4.34, flight + CAMERA_DROP * size, size)
    dim_arrow(ax, (.72, sea), (.72, flight), "")
    label(ax, .25, flight + .31, "撮影高度 80 m", size=24, ha="left")
    for x, y, text, name in [(2.17, field, "60 m", "畑"), (5.67, hill, "48 m", "丘")]:
        dim_arrow(ax, (x, y), (x, flight), text, KN, offset=(11, 0), ha="left", size=24)
        label(ax, x, y - .36, name, size=24, halo=0)
    label(ax, .72, .45, "海面", size=24, halo=0)
    return fig


def relief_displacement():
    fig, ax = _canvas()
    x, lens, ground, tree = .71, 4.09, .86, 2.44
    size = .88
    draw_ground(ax, [.25, 3.53], [ground, ground], bottom=.24)
    draw_uav(ax, x, lens + .10 + CAMERA_DROP * size, size)
    height = (lens - ground) * TREE_FRACTION
    top = draw_tree(ax, tree, ground, height, .29)
    beyond = x + projected_offset(tree - x, height, lens - ground)
    for end in [(tree, ground), top]:
        ax.plot(*zip((x, lens), end), color=LV, lw=MAIN, zorder=5)
    ax.plot(*zip(top, (beyond, ground)), color=LV, lw=MAIN, ls=(0, (3, 2)), zorder=5)
    ax.plot([tree, beyond], [ground, ground], color=LV, lw=MAIN * 2.4, zorder=5)
    draw_lens(ax, x, lens, .095)
    draw_points(ax, [x], [ground], INK, 9)
    draw_points(ax, [tree], [ground], INK, 12)
    draw_points(ax, [tree], [top[1]], TG, 12)
    draw_points(ax, [beyond], [ground], LV, 12)
    label(ax, x, .53, "真下", size=24, halo=0)
    label(ax, tree, .53, "根元", size=24, halo=0)
    ax.plot([tree + .08, 2.82], [top[1] + .09, 2.40], color=SUB, lw=AUX)
    label(ax, 2.91, 2.64, "てっぺん", size=24, color=TG)

    cx, cy = 5.45, 2.45
    draw_relief_photo(ax, cx, cy)
    label(ax, cx, cy - .44, "写真の中心", size=24)
    label(ax, cx - .45, cy + 1.04, "外へ倒れる", size=24, color=LV)
    return fig


def relief_dimensions():
    fig, ax = _canvas("half")
    x, y = 2.80, 2.45
    center, root, tip = draw_relief_photo(ax, x, y)
    label(ax, x, y - .44, "写真の中心", size=24)
    label(ax, root[0], y + .02, "根元", size=24)
    ax.plot([root[0]] * 2, [y + .24, root[1] - .14], color=SUB, lw=AUX)
    label(ax, tip[0], 4.48, "てっぺん", size=24, color=TG)
    ax.plot([tip[0]] * 2, [tip[1] + .14, 4.26], color=SUB, lw=AUX)

    # 半径と倒れの寸法線は、同じ放射線の両側へ平行移動する。
    normal = np.array([-.24, .24])
    for start, end, shift in [(center, tip, normal), (root, tip, -normal)]:
        for p in (start, end):
            ax.plot(*zip(p + .42 * shift, p + 1.18 * shift), color=SUB, lw=AUX)
    dim_arrow(ax, center + normal, tip + normal, "$r$", LV,
              offset=(-13, 13), size=24).set_linewidth(AUX)
    dim_arrow(ax, root - normal, tip - normal, "", LV).set_linewidth(3.2)
    label(ax, x + 1.35, y + .43, r"$\Delta r$", color=LV, size=24)
    return fig


def parallax():
    fig, ax = _canvas()
    cx, ground, camera = 3.70, 1.81, 3.98
    height = (camera - ground) * TREE_FRACTION
    draw_ground(ax, [.44, 6.96], [ground, ground], bottom=1.65)
    top = draw_tree(ax, cx, ground, height, .32)
    left, right = cx - STEREO_GAP / 2, cx + STEREO_GAP / 2
    size = .78
    for x in (left, right):
        origin = draw_uav(ax, x, camera + CAMERA_DROP * size, size)
        for end in [(cx, ground), top]:
            ax.plot(*zip(origin, end), color=LV, lw=MAIN, zorder=3)
        ax.plot([x, x], [4.26, 4.46], color=SUB, lw=AUX)
    dim_arrow(ax, (left, 4.34), (right, 4.34), "")
    label(ax, cx, 4.55, "12 m", size=24)
    draw_points(ax, [cx], [ground], INK, 10)
    draw_points(ax, [cx], [top[1]], TG, 10)
    label(ax, 2.62, 2.14, "根元", size=24, ha="right")
    ax.plot([2.71, cx - .12], [2.10, ground + .03], color=SUB, lw=AUX)
    label(ax, cx, 3.53, "てっぺん", color=TG, size=24)
    ax.plot([cx, cx], [3.28, top[1] + .12], color=SUB, lw=AUX)

    for x, name in [(left, "左の写真"), (right, "右の写真")]:
        draw_stereo_photo(ax, x, 1.08, left=x == left)
        label(ax, x, .40, name, size=24)
    return fig


def parallax_difference():
    fig, ax = _canvas()
    cx, upper, lower = 4.12, 4.12, .78
    a, b = draw_stereo_photo(ax, cx, upper, left=True)
    c, d = draw_stereo_photo(ax, cx, lower, left=False)
    label(ax, 2.22, upper, "左の写真", ha="right", size=24)
    label(ax, 2.22, lower, "右の写真", ha="right", size=24)
    for x0, x1, y, text, color in [(c, a, 3.05, "800", KN), (d, b, 2.17, "960", LV)]:
        ax.plot([x0, x0], [lower + .15, y + .08], color=SUB, lw=AUX, ls=(0, (3, 3)))
        ax.plot([x1, x1], [upper - .15, y - .08], color=SUB, lw=AUX, ls=(0, (3, 3)))
        dim_arrow(ax, (x0, y), (x1, y), text, color, offset=(0, 18), size=24)

    # 2本の左端をそろえて比較。両側の余りを合わせた長さが視差の差。
    split = d + (a - c)
    ax.plot([d, split], [1.78, 1.78], color=KN, lw=MAIN, solid_capstyle="butt")
    ax.plot([split, b], [1.78, 1.78], color=LV, lw=MAIN * 2.6, solid_capstyle="butt")
    label(ax, b + .18, 1.78, "差 160", color=LV, ha="left", size=24)
    return fig


FIGURES = {
    "11-07a-fig": orthographic,
    "11-07b-fig": perspective,
    "11-11-fig": footprint,
    "11-12-fig": flight_height,
    "11-14-fig": terrain,
    "11-15-fig": relief_displacement,
    "11-16-fig": relief_dimensions,
    "11-19-fig": parallax,
    "11-20-fig": parallax_difference,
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
