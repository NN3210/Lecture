"""第11回の全数点検後の図。図 ID を省略すると全図を順に保存する。"""

import argparse

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyArrowPatch, Polygon, Rectangle

from fig_photo_job01 import DECK
import fig_photo_job02 as job02
import fig_photo_job03 as job03
import fig_photo_job04 as job04
from fig_photo_job02 import _canvas
from figlib import (AUX, ER, GROUND_FILL, INK, KN, LV, MAIN, SUB, TG,
                    dim_arrow, draw_ground, label, save)
from parts_photo import (CAMERA_DROP, PALE_BLUE, PALE_GREEN, SEA, draw_check, draw_field,
                         draw_field_gcps_11,
                         draw_lens, draw_points, draw_relief_photo, draw_stereo_photo,
                         draw_uav, draw_view, field_xy, projected_offset)


def _projection(central):
    fig = job02._projection(central)
    ax = fig.axes[0]
    for line in [*ax.lines, *ax.patches]:
        line.set_linewidth(1.3 * line.get_linewidth())
    for text in ax.texts:
        text.set_fontsize(30)
    if central:
        # 拡大した文字の右端を枠内に収め、レンズの上に余白を残す。
        for text in ax.texts:
            text.xy = (2.32 if text.get_text() == "レンズ" else 2.56, 2.46)
        # 光線の終点を使い、屋根と樹頂を通る2本だけを地面まで延長する。
        ground = min(min(line.get_ydata()) for line in ax.lines)
        for ray in list(ax.lines):
            if ray.get_color() != LV:
                continue
            (cx, cy), (x, y) = ray.get_xydata()
            if y > ground:
                end = cx + projected_offset(x - cx, y - ground, cy - ground)
                ax.plot([x, end], [y, ground], color=LV, lw=MAIN*1.3,
                        linestyle=(0, (2, 1.5)), zorder=5)
                draw_points(ax, [end], [ground], LV, 9)
    else:
        ax.texts[0].xy = (2.85, 2.47)
    return fig


def orthographic():
    return _projection(False)


def perspective():
    return _projection(True)


def similar_triangles():
    fig, ax = _canvas("half")
    x, lens, sensor, ground = 2.26, 3.05, 4.14, .87
    half, dim_x = 2.00, 4.65
    small = half * (sensor - lens) / (lens - ground)
    draw_ground(ax, [x - half, x + half], [ground, ground], bottom=.24)
    draw_view(ax, (x, lens), x - half, x + half, ground)
    draw_view(ax, (x, lens), x - small, x + small, sensor, PALE_BLUE)
    ax.plot([x - small, x + small], [sensor, sensor], color=INK, lw=MAIN, zorder=4)
    draw_lens(ax, x, lens, .095)
    label(ax, x - .40, lens, "レンズ", size=24, color=KN, ha="right")
    label(ax, x, 4.47, "写真の上の長さ", size=24)
    label(ax, x, .55, "地面の長さ", size=24, color=TG, halo=0)
    for start, y in [(x + small, sensor), (x, lens), (x + half, ground)]:
        ax.plot([start + .14, dim_x + .08], [y, y], color=SUB, lw=AUX)
    for y, symbol in [(sensor, "$f$"), (ground, "$H$")]:
        dim_arrow(ax, (dim_x, lens), (dim_x, y), symbol, KN,
                  offset=(25, 0), size=26).set_linewidth(MAIN * 1.2)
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
    draw_uav(ax, 4.34, flight + CAMERA_DROP * .92, .92)
    dim_arrow(ax, (.72, sea), (.72, flight), "", KN)
    label(ax, .25, flight + .31, "撮影高度 80 m", color=KN, size=24, ha="left")
    for x, z, top in [(2.17, 20, field), (5.25, 32, hill)]:
        dim_arrow(ax, (x, top), (x, flight), f"{80-z} m", TG, offset=(11, 0),
                  ha="left", size=24)
        dim_arrow(ax, (x, sea), (x, top), "", KN)
        label(ax, x, (sea + top)/2, f"標高 {z} m", size=24, color=KN,
              offset=(8, 0), ha="left", halo=0)
    label(ax, .72, .45, "海面", size=24, halo=0)
    return fig


def relief_dimensions():
    fig, ax = _canvas("half")
    x, y = 2.80, 2.45
    center, root, tip = draw_relief_photo(ax, x, y)
    label(ax, x, y - .44, "写真の中心", size=24)
    label(ax, 4.02, 2.35, "根元", size=24)
    ax.plot([root[0], 3.82], [root[1], 2.58], color=SUB, lw=AUX)
    label(ax, 2.52, 3.86, "てっぺん", size=24, color=TG)
    normal = np.array([-.24, .24])
    # 引き出し線の先を r の寸法補助線と共用する。
    ax.plot(*zip((3.23, 3.94), tip + 1.18 * normal, tip), color=SUB, lw=AUX)
    for p, shift in [(center, normal), (root, -normal), (tip, -normal)]:
        ax.plot(*zip(p + .42 * shift, p + 1.18 * shift), color=SUB, lw=AUX)
    dim_arrow(ax, center + normal, tip + normal, "$r$", LV,
              offset=(-20, 11), size=26).set_linewidth(1.9)
    dim_arrow(ax, root - normal, tip - normal, "", LV).set_linewidth(3.2)
    label(ax, 4.12, 2.87, r"$\Delta r$", color=LV, size=26)
    return fig


def _parallax(box, cx):
    fig, ax = _canvas(box)
    upper, lower = 3.92, .78
    a, b = draw_stereo_photo(ax, cx, upper, left=True)
    c, d = draw_stereo_photo(ax, cx, lower, left=False)
    if box == "half":
        label(ax, cx - .77, upper, "左の写真", size=24)
        label(ax, cx + .77, lower, "右の写真", size=24)
    else:
        label(ax, 2.22, upper, "左の写真", ha="right", size=24)
        label(ax, 2.22, lower, "右の写真", ha="right", size=24)
    # 点の間隔よりも文字幅が大きいので、左右に振り分ける。
    label(ax, a + .08, 4.53, "根元", ha="right", size=24)
    label(ax, b - .17, 4.53, "てっぺん", ha="left", color=TG, size=24)
    for x0, x1, y, text, color in [(c, a, 3.05, "800", KN), (d, b, 2.17, "960", LV)]:
        ax.plot([x0, x0], [lower + .15, y + .08], color=SUB, lw=AUX, ls=(0, (3, 3)))
        ax.plot([x1, x1], [upper - .15, y - .08], color=SUB, lw=AUX, ls=(0, (3, 3)))
        dim_arrow(ax, (x0, y), (x1, y), text, color, offset=(0, 18), size=24)

    split = d + (a - c)
    ax.plot([d, split], [1.78, 1.78], color=KN, lw=MAIN, solid_capstyle="butt")
    ax.plot([split, b], [1.78, 1.78], color=LV, lw=MAIN * 2.6, solid_capstyle="butt")
    label(ax, b + .18, 1.78, "差 160", color=LV, ha="left", size=24)
    return fig


def parallax_difference():
    return _parallax("side", 4.12)


def parallax_half():
    return _parallax("half", 2.64)


def courses():
    fig = job03.courses()
    ax = fig.axes[0]
    label(ax, 2.15, 4.47, "進む向き", ha="right", color=SUB, size=24)
    dim_arrow(ax, (2.31, 4.47), (3.63, 4.47), "", SUB, style="->").set_linewidth(AUX)
    return fig


def flight_poses():
    fig, ax = _canvas()
    # 計画では半画角を、地上の写る幅が撮影間隔の2倍になるように決める。
    step, size = 1.48, .93
    angle = np.degrees(np.arctan(step / (4.41 - CAMERA_DROP * size - 2.86)))
    plan = [(4.115 + i * step, 4.41, 0) for i in (-1, 0, 1)]
    actual = [(2.64, 1.80, -5), (4.07, 2.06, 11), (6.12, 1.51, -12)]
    for name, ground, poses in (("計画", 2.86, plan), ("実際", .48, actual)):
        label(ax, .64, ground + .77, name, size=24)
        draw_ground(ax, [1.10, 7.13], [ground, ground], bottom=ground - .20)
        for i, (x, y, tilt) in enumerate(poses):
            origin = draw_uav(ax, x, y, size, tilt)
            ends = origin[0] + (origin[1] - ground) * np.tan(
                np.radians([tilt - angle, tilt + angle]))
            draw_view(ax, origin, *ends, ground, PALE_GREEN)
            if poses is actual and i == 1:
                draw_lens(ax, *origin, .085).set_facecolor(TG)
                ax.plot([3.69, origin[0] - .11], [1.64, origin[1] - .04],
                        color=SUB, lw=AUX)
                label(ax, 3.61, 1.54, "位置", ha="right", color=TG, size=24)
                ax.add_patch(FancyArrowPatch((4.64, 1.87), (4.57, 2.43),
                                             arrowstyle="->", connectionstyle="arc3,rad=.40",
                                             lw=MAIN, color=TG, mutation_scale=16))
                label(ax, 4.88, 2.16, "向き", ha="left", size=24, color=TG)
    return fig


def registration():
    fig = job03.registration()
    ax = fig.axes[0]
    for mark in ax.patches:
        if isinstance(mark, Rectangle) and mark.get_x() < 3:
            mark.set(fc="white", ec=KN, lw=AUX)
    origin = np.array([3.54, 1.26])
    east, north = np.array([2.28, 0]), np.array([.70, 1.42])
    base = origin + .15 * (east + north)
    ground = [base, base + east, base + east + north, base + north]
    ax.add_patch(Polygon(ground, fc=GROUND_FILL, lw=0, zorder=0))
    label(ax, 6.77, 1.26, "X", color=SUB, size=24)
    label(ax, 4.40, 3.39, "Y", color=SUB, size=24)
    # 元図で最後に描いた引き出し線の先を右手前の標定点へ移す。
    for text in ax.texts:
        if text.get_text() == "標定点":
            text.xy = (2.75, 1.78)
    ax.lines[-1].set_data([3.28, base[0] - .14], [1.73, base[1] + .04])
    return fig


def control_points():
    fig, ax = _canvas()
    draw_field(ax)
    draw_field_gcps_11(ax)
    cx, cy = field_xy(100, 75)
    label(ax, cx, 4.51, "外側標定点", size=24, color=KN)
    label(ax, cx, cy - .36, "内側標定点", size=24, color=KN, halo=0)
    return fig


def field_checks():
    fig, ax = _canvas()
    draw_field(ax, dimensions=False)
    xs, ys = draw_field_gcps_11(ax)
    mx = (xs[:-1] + xs[1:]) / 2
    my = (ys[:-1] + ys[1:]) / 2
    for y in my:
        for x in mx:
            draw_check(ax, x, y, .17)
    label(ax, .26, 3.65, "標定点 11 点", ha="left", size=24, color=KN)
    label(ax, .26, 1.51, "検証点 6 点", ha="left", size=24, color=ER)
    ax.plot([2.10, xs[0] - .11], [3.86, ys[-1] - .12], color=SUB, lw=AUX)
    ax.plot([2.13, mx[0] - .14], [1.53, my[0] - .02], color=SUB, lw=AUX, zorder=3)
    return fig


def tree_height():
    fig = job04.tree_height()
    ax = fig.axes[0]
    surface = next(line for line in ax.lines if line.get_color() == TG)
    terrain = next(line for line in ax.lines if line.get_color() == KN)
    width = surface.get_linewidth()
    terrain.set_linewidth(width)
    # 地面に重なる部分だけDSMを線1本分上げ、DTMは元の地面の高さに保つ。
    ys = np.array(surface.get_ydata())
    ys[ys == terrain.get_ydata()[0]] += width / 72
    surface.set_ydata(ys)
    return fig


def laser_platforms():
    fig = job04.laser_platforms()
    ax = fig.axes[0]
    # 2番目の場面だけ、元の5本を地面まで延長し、草の上で返る2本を加える。
    drone = np.linspace(1.62, 10.48, 4)[1]
    ground = 1.57
    beams = [line for line in ax.lines
             if line.get_color() == LV and np.isclose(line.get_xdata()[0], drone)]
    dots = next(line for line in ax.lines if line.get_marker() == "o"
                and np.isclose(np.mean(line.get_xdata()), drone))
    source = beams[0].get_xydata()[0]
    # 草の列は29間隔。地面の点を草の間に、上の点を草の先に合わせる。
    pitch = 2.46 / 29
    hits = [(drone + pitch * i, ground) for i in (-12, -6, 0, 6, 12)]
    for line, hit in zip(beams, hits):
        line.set_data(*zip(source, hit))
    dots.set_data(*zip(*hits))
    job04._laser(ax, source, [(drone + pitch * i, ground + .17) for i in (-7.5, 7.5)])
    return fig


def orthophoto():
    fig = job04.orthophoto()
    ax = fig.axes[0]
    label(ax, .59, 3.34, "丘", size=24)
    ax.plot([.69, .99], [3.13, 2.87], color=SUB, lw=AUX)
    label(ax, 1.49, 2.10, "あぜ道", size=24, halo=0)
    ax.plot([1.64, 1.94], [1.89, 1.61], color=SUB, lw=AUX)
    return fig


FIGURES = {
    "11-07a-fig": orthographic,
    "11-07b-fig": perspective,
    "11-09-fig": similar_triangles,
    "11-14-fig": terrain,
    "11-15-fig": job02.relief_displacement,
    "11-16-fig": relief_dimensions,
    "11-20-fig": parallax_difference,
    "11-22-fig": parallax_half,
    "11-27-fig": courses,
    "11-30-fig": flight_poses,
    "11-35-fig": registration,
    "11-36-fig": control_points,
    "11-40-fig": field_checks,
    "11-46-fig": tree_height,
    "11-48-fig": laser_platforms,
    "11-49-fig": orthophoto,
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
