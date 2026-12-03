"""三角水準の観測図と、楕円体高・ジオイドの連続図で共用する作図部品。"""

import numpy as np
from matplotlib.patches import Ellipse, Polygon, Rectangle
from matplotlib.transforms import Affine2D

from figlib import (AUX, GROUND_LINE, INK, KN, LV, MAIN, SUB, TG, angle_arc,
                    dim_arrow, draw_ground, draw_level, draw_point, draw_target,
                    draw_total_station, label, new_figure, right_angle, sight_line)


def guide(ax, x0, x1, y, color=SUB):
    ax.plot([x0, x1], [y, y], color=color, lw=AUX, ls=(0, (2, 2)), zorder=3)


def vertical_dimension(ax, x, offset_x, low, high, symbol, color, side=1, *, size=24):
    """測点と寸法線の高さを、両端の引き出し線で対応させる。"""
    for end in (low, high):
        guide(ax, x, offset_x, end, color)
    dim_arrow(ax, (offset_x, low), (offset_x, high), symbol, color,
              size=size, offset=(side * 6, 0), ha="left" if side > 0 else "right")


def triangle_scene(box, *, heights):
    compact = box == "half"
    size = 24 if heights else 28
    fig, ax = new_figure(box, aspect="equal")
    width = 5.6 if compact else 12.1
    ax.set(xlim=(0, width), ylim=(0, 4.8))
    a, b = (0.85, 3.45) if compact else (2.40, 9.10)
    floor_a, floor_b, center, target = 0.58, 1.61, 2.20, 4.26
    span = b - a
    draw_ground(ax, [0.06, a - 0.4, a + 0.4, a + 0.36 * span,
                     a + 0.68 * span, b - 0.25, b + 0.28, width - 0.06],
                [0.50, floor_a, floor_a, 0.73, 1.21, floor_b, floor_b, 1.68])
    draw_total_station(ax, a, floor_a, center - floor_a, width=0.71)
    draw_target(ax, b, floor_b, target - floor_b, width=0.27)
    sight_line(ax, a, b, center)
    sight_line(ax, a, b, center, y1=target, color=INK)
    angle = np.degrees(np.arctan2(target - center, span))
    angle_arc(ax, (a, center), 0.50 if compact else 1.05, 0, angle,
              "")
    radius = 1.10 if compact else (1.87 if heights else 2.22)
    mid = np.deg2rad(angle / 2)
    label(ax, a + radius * np.cos(mid), center + radius * np.sin(mid), r"$\alpha$", size=size)
    label(ax, a + span * 0.54, center + (target - center) * 0.54,
          "$s$", size=size, offset=(-5, 18))
    for x, y, kind, name, color in [(a, floor_a, "known", "A", KN),
                                     (b, floor_b, "target", "B", TG)]:
        draw_point(ax, x, y, kind)
        label(ax, x, y, name, color=color, size=size, offset=(0, -23))

    if heights:
        vertical_dimension(ax, a, a - 0.50, floor_a, center, "$i$", KN, -1)
        vertical_dimension(ax, b, b + 0.36, floor_b, target, "$t$", TG)
        dim_x = b + (1.00 if compact else 1.08)
        vertical_dimension(ax, b, dim_x, center, target, r"$s\,\sin\alpha$", INK)
        guide(ax, a + 0.09, b + 0.36, floor_a)
        dim_arrow(ax, (b + 0.36, floor_a), (b + 0.36, floor_b),
                  r"$\Delta H$", size=size, offset=(8, 0), ha="left")
    else:
        vertical_dimension(ax, b, b + 0.48, center, target, r"$s\,\sin\alpha$", INK, size=size)
        right_angle(ax, (b, center), (-1, 0), (0, 1), 0.21)
        y = center - 0.37
        ax.plot([b, b], [y - 0.06, center], color=SUB, lw=AUX, ls=":")
        dim_arrow(ax, (a, y), (b, y), r"$s\,\cos\alpha$", size=size, offset=(-5, -20))
    return fig


def aimed_level(ax, x, floor, center, width, angle, terrain=None):
    """共通レベルの脚は鉛直のまま、鏡筒を観測方向に合わせる。"""
    draw_level(ax, x, floor, center, width=width, terrain=terrain)
    turn = Affine2D().rotate_deg_around(x, center, angle)
    for barrel in list(ax.patches)[-2:]:
        barrel.set_transform(turn + ax.transData)


def signed_sight(sign):
    fig, ax = new_figure("col2", aspect="equal")
    ax.set(xlim=(0, 5.5), ylim=(0, 2.65))
    a, b, horizontal, rise = 0.43, 3.94, 1.325, 1.20
    target = horizontal + sign * rise
    sight_line(ax, a, b, horizontal)
    angle = np.degrees(np.arctan2(target - horizontal, b - a))
    aimed_level(ax, a, 0.45, horizontal, 0.66, angle)
    sight_line(ax, a, b, horizontal, y1=target, color=INK)
    radius = 1.99
    angle_arc(ax, (a, horizontal), radius, min(angle, 0), max(angle, 0), "")
    label(ax, a + radius + 0.06, horizontal + sign * 0.37,
          r"$\alpha$（+）" if sign > 0 else r"$\alpha$（−）", size=34, ha="left")
    label(ax, a + (b - a) * 0.51, horizontal + sign * rise * 0.51,
          "$s$", size=34, offset=(-11, sign * 21))
    label(ax, b - 0.40, horizontal, "水平線", size=34, color=LV, offset=(-4, -sign * 24))
    dim_arrow(ax, (b, horizontal), (b, target), "", style="-|>")
    ax.plot(b, target, "o", ms=7, mec=TG, mfc=TG, zorder=5)
    label(ax, b + 0.08, (target + horizontal) / 2, r"$s\,\sin\alpha$", size=34, ha="left")
    return fig


def gnss_antenna(ax, x, y, terrain):
    """三脚に、ポールと扁平な測量用アンテナを載せる。"""
    stem = y + 0.57
    for dx in (-0.31, 0, 0.31):
        ax.plot([x + dx, x], [terrain(x + dx), stem], lw=MAIN + 0.5, color=INK)
    ax.plot([x, x], [stem, stem + 0.16], lw=MAIN, color=INK)
    ax.add_patch(Ellipse((x, stem + 0.20), 0.56, 0.15,
                         ec=INK, fc="white", lw=MAIN, zorder=5))


def satellite(ax, x, y):
    """衛星本体と左右の太陽電池パネルを一体で回転する。"""
    transform = Affine2D().rotate_deg(-18).translate(x, y) + ax.transData
    ax.plot([-0.70, 0.70], [0, 0], color=INK, lw=MAIN, transform=transform)
    for sign in (-1, 1):
        left = 0.31 if sign > 0 else -0.94
        ax.add_patch(Rectangle((left, -0.13), 0.63, 0.26, transform=transform,
                               ec=INK, fc="white", lw=AUX, zorder=4))
        for tick in (0.21, 0.42):
            ax.plot([left + tick] * 2, [-0.13, 0.13], color=SUB,
                    lw=AUX, transform=transform, zorder=5)
    ax.add_patch(Rectangle((-0.17, -0.18), 0.34, 0.36, transform=transform,
                           ec=INK, fc=SUB, lw=AUX, zorder=4))
    ax.add_patch(Polygon([(-0.16, -0.22), (0.16, -0.22), (0, -0.35)],
                         transform=transform, fc=INK, lw=0))


def height_scene(*, sea):
    fig, ax = new_figure("wide", aspect="equal")
    ax.set(xlim=(0, 12.1), ylim=(0, 4.8))
    x = np.linspace(0.07, 12.03, 1201)
    p = 7.10

    def ground(t):
        return (0.75 + 1.32 / (1 + np.exp(-(t - 3.48) * 1.55))
                + 1.00 * np.exp(-((t - p) / 1.45) ** 2)
                + 0.25 * np.exp(-((t - 10.72) / 0.76) ** 2))

    def ellipsoid(t):
        return 0.52 - 0.0068 * (t - p) ** 2

    draw_ground(ax, x, ground(x))
    if sea:
        # 同じ曲線を水面とジオイドに使い、地表との交点を海岸とする。
        geoid = 1.46 + 0.18 * np.sin(1.55 * x - 0.15)
        ax.fill_between(x, ground(x), geoid, where=ground(x) < geoid,
                        interpolate=True, color="#CDEAF5", linewidth=0, zorder=1)
        ax.plot(x, geoid, color=TG, lw=MAIN + 0.4, zorder=3)
        label(ax, 0.97, 1.18, "海", size=24)
        label(ax, 4.45, 1.12, "ジオイド", size=24, color=TG)
        label(ax, 9.85, 1.01, "標高 0 m の面", size=24, color=TG)
    ax.plot(x, ellipsoid(x), color=KN, lw=MAIN + 0.4, zorder=2)
    gnss_antenna(ax, p, ground(p), ground)
    satellite(ax, 3.45, 3.96)
    point, = ax.plot(p, ground(p), "o", ms=9, mfc=INK, mec="white", mew=AUX, zorder=7)
    arrow = dim_arrow(ax, (p, ellipsoid(p)), (p, ground(p)), "$h$", KN,
                      style="-|>", offset=(-16, 0), size=24)
    # 点 P の外縁までの距離を線幅と同じポイント単位で確保する。
    outer_radius = (point.get_markersize() + point.get_markeredgewidth()) / 2
    arrow.shrinkB = outer_radius - arrow.get_linewidth() / 2
    label(ax, p, ground(p), "点 P", size=24, offset=(31, -31))
    label(ax, 10.72, ground(10.72), "地表", color=GROUND_LINE, size=24, offset=(0, 19))
    label(ax, 0.4, ellipsoid(0.4), "楕円体", color=KN, size=24, offset=(0, 19), ha="left")
    if not sea:
        label(ax, 3.45, 3.96, "衛星", size=24, offset=(0, 36))
        label(ax, p + 0.49, ground(p) + 0.81, "GNSS アンテナ", size=24, ha="left")
    return fig
