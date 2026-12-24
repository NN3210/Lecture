"""第11回の道筋・撮影計画・標定・検証の図。図 ID を省略すると全9枚を描く。"""

import argparse

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle
from matplotlib.transforms import Affine2D

from fig_photo_job01 import DECK
from fig_photo_job02 import _canvas
from figlib import (AUX, BOXES, ER, GROUND_FILL, GROUND_LINE, KN, LV, MAIN,
                    SUB, TG, dim_arrow, draw_ground, label, save)
from parts_photo import (BASELINE, PALE_BLUE, PALE_GREEN, PALE_ORANGE, cloud_tree,
                         draw_camera, draw_check, draw_field, draw_field_gcps,
                         draw_gcp, draw_lens, draw_photo_frame, draw_points,
                         draw_uav, draw_view, field_xy)


def roadmap():
    fig, ax = _canvas("wide")
    step = BOXES["wide"][0] / 5
    xs = step * (np.arange(5) + .5)
    y = 2.88
    for x, name in zip(xs, ("写す", "重ねる", "合わせる", "確かめる", "使う")):
        label(ax, x, 1.44, name, size=28)
    for mid in xs[:-1] + step / 2:
        dim_arrow(ax, (mid - .24, y), (mid + .24, y), "", SUB, style="->").set_linewidth(AUX)

    draw_photo_frame(ax, xs[0], y, 1.40, 1.12, cross=True)
    for sign in (-1, 1):
        draw_photo_frame(ax, xs[1] + sign * .16, y + sign * .14, 1.26, 1.01,
                         cross=sign > 0)

    x = xs[2]
    for u in (x - .60, x, x + .60):
        draw_camera(ax, u, y + .47, .40)
        ax.plot([u, x], [y + .47, y - .60], lw=MAIN, color=LV)
    draw_points(ax, [x], [y - .60], size=12)
    x = xs[3]
    draw_ground(ax, [x - .78, x + .78], [y, y], bottom=y - .35)
    draw_gcp(ax, x - .40, y, .26)
    draw_check(ax, x + .40, y, .26)
    x = xs[4]
    draw_points(ax, np.linspace(x - .76, x + .76, 13), [y - .60] * 13, size=6)
    draw_points(ax, *cloud_tree(x, y - .60, 1.28).T, size=6)
    return fig


def overlap():
    fig, ax = _canvas()
    x, y, w, h = 3.27, .65, 2.31, 1.85
    dx, dy = .60 * w, .42 * h
    top = y + 2 * dy + h
    # 左列の上2枚と、下段の左右2枚を例にする。共通部分は手前の橙で示す。
    ax.add_patch(Rectangle((x - .12, y - .12), w + dx + .24, top - y + .24,
                           fc=GROUND_FILL, lw=0))
    ax.add_patch(Rectangle((x, y), w + dx, top - y, fc="white", lw=0))
    ax.add_patch(Rectangle((x, y + 2 * dy), w, h - dy, fc=PALE_BLUE, lw=0))
    ax.add_patch(Rectangle((x + dx, y), w - dx, h, fc=PALE_ORANGE, lw=0))
    for left in (x, x + dx):
        for i in range(3):
            # 重なる辺の端を見分けられるよう、各写真の角だけをわずかに丸める。
            edge = "#A1A7AF" if left != x and i else SUB
            ax.add_patch(FancyBboxPatch((left, y + i * dy), w, h, fill=False,
                                        boxstyle="round,pad=0,rounding_size=.14",
                                        ec=edge, lw=AUX))
        center = left + w / 2
        ax.plot([center] * 2, [y - .30, top], ls=(0, (5, 4)), color=SUB, lw=AUX)
        dim_arrow(ax, (center, top), (center, top + .48), "", SUB, style="->")
    label(ax, x + w / 2 - .22, 4.45, "進む向き", color=SUB, ha="right", size=24)
    label(ax, x - .20, .46, "コース", color=SUB, ha="right", size=24)
    ax.plot([x - .10, x + w / 2 - .09], [.38, .38], color=SUB, lw=AUX)
    for name, v, end, height in (("オーバーラップ", 3.01, x + .57, 2.77),
                                 ("サイドラップ", 1.27, x + dx + .42, 1.04)):
        label(ax, 2.54, v, name, ha="right", size=24)
        ax.plot([2.64, end], [v, height], color=SUB, lw=AUX)
        draw_points(ax, [end], [height], SUB, 6)
    return fig


def courses():
    fig, ax = _canvas()
    draw_field(ax)
    # 17 間隔で 204 m。中心を畑にそろえ、両端の撮影位置を 2 m ずつ外へ出す。
    xs, _ = field_xy(100 + BASELINE * (np.arange(18) - 8.5), 0)
    _, ys = field_xy(0, 150 - 30 * np.arange(6))
    for i, y in enumerate(ys):
        ax.plot(xs, np.full_like(xs, y), color=SUB, lw=AUX)
        draw_points(ax, xs, [y] * len(xs), SUB, 5.5)
        if i == len(ys) - 1:
            break
        sign = 1 if i % 2 == 0 else -1
        end = xs[-1] if sign > 0 else xs[0]
        a = np.linspace(0, np.pi, 60)
        mid = (y + ys[i + 1]) / 2
        ax.plot(end + sign * .24 * np.sin(a), mid + .30 * np.cos(a), lw=AUX, color=SUB)
        u = end + sign * .24
        dim_arrow(ax, (u, mid + .045), (u, mid - .065), "", SUB, style="->")

    for x in xs[8:10]:
        ax.plot([x, x], [ys[0] + .075, 4.31], color=TG, lw=AUX)
    arrow = dim_arrow(ax, (xs[8], 4.21), (xs[9], 4.21), "", TG)
    arrow.set_mutation_scale(11)
    arrow.set_linewidth(AUX)
    label(ax, np.mean(xs[8:10]), 4.53, "12 m", color=TG, size=24)
    for y in ys[1:3]:
        ax.plot([xs[-1] + .08, 7.08], [y, y], color=TG, lw=AUX)
    dim_arrow(ax, (6.97, ys[1]), (6.97, ys[2]), "", TG)
    label(ax, 6.42, np.mean(ys[1:3]), "30 m", color=TG, size=24, ha="right", halo=0)
    return fig


def flight_poses():
    fig, ax = _canvas()
    plan = [(2.16, 4.41, 0), (4.07, 4.41, 0), (5.98, 4.41, 0)]
    actual = [(2.30, 1.80, -10), (3.75, 2.06, 11), (6.12, 1.51, -12)]
    for name, ground, poses in (("計画", 2.86, plan), ("実際", .48, actual)):
        label(ax, .64, ground + .77, name, size=24)
        draw_ground(ax, [1.10, 7.13], [ground, ground], bottom=ground - .20)
        for i, (x, y, angle) in enumerate(poses):
            origin = draw_uav(ax, x, y, .93, angle)
            # 機体と一緒に視野を回転し、左右の光線を地面まで延ばす。
            ends = origin[0] + (origin[1] - ground) * np.tan(np.radians([angle - 32, angle + 32]))
            draw_view(ax, origin, *ends, ground, PALE_GREEN)
            if poses is actual and i == 1:
                draw_lens(ax, *origin, .085)
                ax.plot([3.29, origin[0] - .11], [1.45, origin[1] - .08], color=SUB, lw=AUX)
                label(ax, 3.24, 1.35, "位置", ha="right", color=KN, size=24)
                ax.add_patch(FancyArrowPatch((4.32, 1.87), (4.25, 2.43),
                                             arrowstyle="->", connectionstyle="arc3,rad=.40",
                                             lw=MAIN, color=ER, mutation_scale=16))
                label(ax, 4.56, 2.16, "向き", ha="left", size=24, color=ER)
    return fig


def matches():
    fig, ax = _canvas()
    # 同じ高さの目印を対にして、対応線を平行にする。
    x = np.array([2.40, 1.29, 2.89, 2.06, 1.01])
    y = np.array([3.50, 2.99, 2.45, 1.91, 1.38])
    for center, name in ((1.83, "写真 1"), (5.57, "写真 2")):
        draw_photo_frame(ax, center, 2.44, 3.14, 2.98)
        label(ax, center, .56, name, size=24)
    other = x + (5.57 - 1.83) - .38
    ax.hlines(y, x, other, colors=LV, lw=AUX)
    for xs in (x, other):
        draw_points(ax, xs, y, size=13)
    label(ax, 3.70, 4.44, "同じ点", size=24, color=TG)
    for u in (x[0], other[0]):
        ax.plot([u, u], [y[0] + .14, 4.44], color=SUB, lw=AUX)
        ax.plot([u, 3.70 + np.sign(u - 3.70) * .63], [4.44] * 2, lw=AUX, color=SUB)
    return fig


def bundle():
    fig, ax = _canvas()
    ground = .93
    xs = np.array([1.23, 3.14, 4.26, 6.17])
    draw_ground(ax, [.34, 7.06], [ground] * 2, bottom=.27)
    for x, y in ((1.69, 3.84), (3.70, 4.15), (5.71, 3.92)):
        for u in xs:
            ax.plot([x, u], [y, ground], lw=AUX, color=LV)
        draw_camera(ax, x, y, .75, TG)
    draw_points(ax, xs, [ground] * 4, size=15)
    dim_arrow(ax, (6.26, 3.92), (7.02, 3.92), "", SUB)
    ax.add_patch(FancyArrowPatch((5.25, 4.32), (6.17, 4.32), arrowstyle="<->",
                                 connectionstyle="arc3,rad=-.47", lw=AUX,
                                 color=SUB, mutation_scale=16))
    label(ax, 1.69, 4.46, "カメラ", color=TG, size=24)
    label(ax, .72, 2.50, "光線", color=LV, size=24)
    ax.plot([1.14, 1.45], [2.50, 2.50], lw=AUX, color=SUB)
    label(ax, 3.70, .58, "地面の点", color=TG, size=24, halo=0)
    return fig


def registration():
    fig, ax = _canvas()
    # 斜め上から見た畑。座標軸と平行な2辺を基底にする。
    origin = np.array([3.54, 1.26])
    east = np.array([2.28, 0])
    north = np.array([.70, 1.42])
    base = origin + .15 * (east + north)
    for axis, other, count in ((east, north, 8), (north, east, 6)):
        dim_arrow(ax, origin, origin + 1.30 * axis, "", SUB, style="->").set_linewidth(AUX)
        for t in np.arange(1, count + 2) / count:
            p = origin + t * axis
            ax.plot(*zip(p, p - .075 * other / np.linalg.norm(other)), color=SUB, lw=AUX)

    marks = [base, base + east, base + east + 7 / 9 * north]
    grid = [base + u * east + v * north
            for v in np.linspace(0, 1, 10) for u in np.linspace(0, 1, 16)]
    grid = [p for p in grid if all(np.linalg.norm(p - q) > .18 for q in marks)]
    trees = [cloud_tree(*(base + u * east + north), .95, rows=6)
             for u in np.linspace(.10, .90, 4)]
    cloud = np.vstack([grid, *trees])
    # 同じ点列を相似変換する。右では模型の印を地上の標定点に一致させる。
    left = Affine2D().translate(-5.62, -2.52).scale(.61).rotate_deg(17).translate(1.49, 2.83)
    for p in marks:
        draw_gcp(ax, *p, .21)
    for pose, size, side in ((left, 3.5, .14), (Affine2D(), 5, .18)):
        draw_points(ax, *pose.transform(cloud).T, size=size)
        for p in pose.transform(marks):
            draw_gcp(ax, *p, side)
    dim_arrow(ax, (2.65, 2.55), (3.54, 2.55), "", SUB, style="->")
    label(ax, 1.49, .65, "写真だけ", size=24)
    label(ax, 5.33, .65, "座標に合う", size=24)
    u, v = left.transform(base)
    label(ax, 1.49, 1.42, "標定点", size=24, color=KN)
    ax.plot([1.08, u + .08], [1.63, v - .11], color=SUB, lw=AUX)
    return fig


def check_errors():
    fig, ax = _canvas()
    y, amplitude = 2.45, 1.40
    gcps = np.linspace(.74, 6.66, 3)
    checks = (gcps[:-1] + gcps[1:]) / 2
    ax.plot([.26, 7.14], [y, y], color=GROUND_LINE, lw=MAIN)
    # 正弦波のゼロ点が標定点、山と谷が検証点。較差は上下とも誇張。
    t = np.linspace(0, 1, 301)
    ax.plot(gcps[0] + t * np.ptp(gcps), y + amplitude * np.sin(2 * np.pi * t),
            color=TG, lw=MAIN * 1.35)
    for x in gcps:
        draw_gcp(ax, x, y, .19)
    for x, sign in zip(checks, (1, -1)):
        draw_check(ax, x, y, .20)
        dim_arrow(ax, (x, y + sign * .13), (x, y + sign * (amplitude - .03)), "", ER)
    label(ax, checks[0], 4.22, "点群の面", color=TG, size=24)
    label(ax, checks[0] + .51, 3.03, "ずれ", color=ER, size=24)
    label(ax, gcps[0], 2.02, "標定点", color=KN, size=24)
    label(ax, checks[0], 2.02, "検証点", color=ER, size=24)
    label(ax, checks[1], 2.88, "本当の地面", size=24)
    return fig


def field_checks():
    fig, ax = _canvas()
    draw_field(ax, dimensions=False)
    outer, _ = draw_field_gcps(ax)
    # 上半分は3点、下半分は2点。中央列の検証点は内側と上辺の標定点の間。
    checks = [(40, 116), (100, 116), (160, 116), (50, 36), (150, 36)]
    for p in checks:
        draw_check(ax, *field_xy(*p), .17)
    label(ax, .26, 3.65, "標定点 9 点", ha="left", size=24, color=KN)
    label(ax, .26, 1.51, "検証点 5 点", ha="left", size=24, color=ER)
    x, y = outer[6]
    ax.plot([2.01, x - .11], [3.87, y - .12], color=SUB, lw=AUX)
    x, y = field_xy(*checks[3])
    ax.plot([2.13, x - .14], [1.53, y - .02], color=SUB, lw=AUX, zorder=3)
    return fig


FIGURES = {
    "11-05-fig": roadmap,
    "11-24-fig": overlap,
    "11-27-fig": courses,
    "11-30-fig": flight_poses,
    "11-32-fig": matches,
    "11-33-fig": bundle,
    "11-35-fig": registration,
    "11-39-fig": check_errors,
    "11-40-fig": field_checks,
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
