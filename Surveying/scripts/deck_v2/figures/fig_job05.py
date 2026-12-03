"""第8回の水準測量の図を生成する。引数は省略可、または図ID。"""

import argparse
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from figlib import (AUX, ER, INK, JP_FONT, KN, LV, MAIN, SUB, TG, dim_arrow, draw_ground,
                    draw_level, draw_point, draw_staff, label, new_figure,
                    right_angle, save, sight_line)

DECK = (Path(__file__).resolve().parents[3] / "materials" / "slides"
        / "第08回_水準測量IIと間接水準測量")


def setup_errors():
    fig, ax = new_figure("wide")
    ax.set(xlim=(0, 12), ylim=(0, 4.9))
    stations = np.linspace(0.85, 9.6, 8)
    floor = 3.2
    draw_ground(ax, [0.15, 10.28], [floor, floor], bottom=2.58)
    for x in stations:
        draw_level(ax, x, floor, 4.03, width=0.55)
    for i in (0, 7):
        label(ax, stations[i], 2.89, f"据付 {i + 1}", size=24)
    base = 1.08
    errors = np.array([0.61, -0.27, 0.47, 0.72, -0.36, -0.20, 0.53, -0.32])
    ax.hlines(base, 0.42, 11.82, color=SUB, lw=AUX)
    for sign, dy in [("+", 0.44), ("0", 0), ("−", -0.44)]:
        label(ax, 0.22, base + dy, sign, color=SUB, size=24)
    ax.vlines(stations, base, base + errors, color=ER, lw=MAIN + 1.4)
    label(ax, stations[3], base + errors[3] / 2, "誤差", color=ER, size=24,
          offset=(8, 0), ha="left")
    total_x = 11.30
    ax.vlines(total_x, base, base + errors.sum(), color=ER, lw=2.8 * MAIN)
    bracket_y = 0.31
    ax.plot([stations[0], stations[0], stations[-1], stations[-1]],
            [bracket_y + 0.18, bracket_y, bracket_y, bracket_y + 0.18],
            color=SUB, lw=AUX)
    ax.annotate("", xy=(total_x, base), xytext=(stations[-1], bracket_y),
                arrowprops=dict(arrowstyle="->", color=SUB, lw=AUX, shrinkA=0, shrinkB=4))
    label(ax, total_x, base + errors.sum(), "合計", color=ER, size=24,
          offset=(0, 5), va="bottom")
    return fig


def graph_axes(box, rect, xlim, ylim, xticks, yticks, xlabel, ylabel):
    fig, ax = new_figure(box)
    ax.set_position(rect)
    ax.set_axis_on()
    ax.set(xlim=xlim, ylim=ylim, xticks=xticks, yticks=yticks)
    ax.spines[["top", "right"]].set_visible(False)
    for side in ("bottom", "left"):
        ax.spines[side].set(color=SUB, linewidth=AUX)
    ax.tick_params(axis="both", colors=SUB, labelsize=24, width=AUX, length=4)
    ax.tick_params(axis="x", pad=5)
    ax.set_xlabel(xlabel, fontsize=24, fontfamily=JP_FONT, labelpad=1, color=INK)
    label(ax, xlim[0], ylim[1], ylabel, size=24, ha="left", va="bottom", offset=(0, 8))
    return fig, ax


def tolerance_curve():
    fig, ax = graph_axes("half", (0.14, 0.18, 0.80, 0.66), (0, 4.18), (0, 22),
                         np.arange(5), [0, 5, 10, 15, 20],
                         "$S$ (km)", "許容範囲 (mm)")
    distance = np.linspace(0, 2, 251) ** 2
    ax.plot(distance, 10 * np.sqrt(distance), color=INK, lw=MAIN)
    for x, y in [(1, 10), (4, 20)]:
        ax.plot([0, x, x], [y, y, 0], color=SUB, lw=AUX, ls=(0, (3, 3)), zorder=1)
        ax.plot(x, y, "o", ms=8, color=INK)
    label(ax, 1, 10, "(1, 10)", size=24, offset=(10, -18), ha="left")
    label(ax, 4, 20, "(4, 20)", size=24, offset=(0, 18), ha="right")
    label(ax, 1.95, 10 * np.sqrt(1.95), r"10$\sqrt{S}$", size=24, offset=(-15, 28))
    return fig


def link_closure():
    fig, ax = new_figure("half")
    ax.set(xlim=(-0.1, 5.5), ylim=(0, 4.9))
    x = np.array([0.59, 1.83, 3.09, 4.34])
    ground = np.array([0.94, 1.76, 2.50, 3.28])
    closure = 0.20 * (ground[-1] - ground[0])
    measured = ground + closure * np.array([0, 0.28, 0.60, 1])
    draw_ground(ax, np.r_[0, x, 5.42], np.r_[0.88, ground, ground[-1]])
    xx, yy = [x[0]], [measured[0]]
    for i in range(1, len(x)):
        riser = x[i - 1] + 0.16
        xx.extend([riser, riser, x[i]])
        yy.extend([measured[i - 1], measured[i], measured[i]])
    ax.plot(xx, yy, color=INK, lw=AUX, zorder=3)
    for i, (px, py, name) in enumerate(zip(x, ground, ["既知点 A", "点 1", "点 2", "既知点 B"])):
        known = i in (0, 3)
        draw_point(ax, px, py, "known" if known else "target")
        offset = [(11, -24), (0, -27), (0, -27), (5, -46)][i]
        label(ax, px, py, name, color=KN if known else TG, size=24, offset=offset)
    dim_x = 4.83
    for elevation, color in [(ground[-1], KN), (measured[-1], SUB)]:
        ax.hlines(elevation, x[-1], dim_x + 0.10, color=color, lw=AUX, zorder=4)
    ax.plot(x[-1], measured[-1], "o", mfc="white", mec=INK, mew=AUX, ms=9, zorder=6)
    label(ax, x[-1], measured[-1], "観測の到達点", size=24, offset=(6, 21), ha="right")
    dim_arrow(ax, (dim_x, ground[-1]), (dim_x, measured[-1]), "$w$", ER,
              size=24, offset=(8, 0), ha="left")
    return fig


def loop_closure():
    fig, ax = new_figure("half")
    ax.set(xlim=(0, 5.6), ylim=(0, 4.9))
    corners = [(1.19, 1.12), (4.70, 1.12), (4.70, 3.96), (1.19, 3.96)]
    bm_x, bm_y = corners[0]
    reached = bm_y + 0.85
    for i, (start, end) in enumerate(zip(corners, [*corners[1:], (bm_x, reached)])):
        ax.plot(*zip(start, end), color=INK, lw=MAIN)
        start, end = np.array(start), np.array(end)
        mid = (start + end) / 2
        direction = (end - start) / np.linalg.norm(end - start)
        dim_arrow(ax, mid - 0.15 * direction, mid + 0.15 * direction, "", style="-|>")
        offset = [(0, -21), (-9, 0), (0, 19), (9, 0)][i]
        align = ["center", "right", "center", "left"][i]
        label(ax, *mid, rf"$\Delta H_{i + 1}$", size=24, offset=offset, ha=align)
    for i, (px, py) in enumerate(corners):
        draw_point(ax, px, py, "target" if i else "known")
    ax.plot(bm_x, reached, "o", mfc="white", mec=INK, mew=AUX, ms=9, zorder=6)
    label(ax, bm_x, reached, "到達点", size=24, offset=(10, 0), ha="left")
    label(ax, bm_x, bm_y, "BM", color=KN, size=24, offset=(0, -21))
    dim_x = 0.52
    ax.hlines(bm_y, dim_x - 0.09, bm_x, color=KN, lw=AUX)
    ax.hlines(reached, dim_x - 0.09, bm_x, color=SUB, lw=AUX)
    dim_arrow(ax, (dim_x, bm_y), (dim_x, reached), "$w$", ER, size=24, offset=(-6, 0), ha="right")
    return fig


def distance_corrections():
    fig, ax = new_figure("side")
    ax.set(xlim=(-0.08, 2.08), ylim=(0, 4.9))
    ends = np.array([0.0, 0.6, 1.4, 2.0])
    route, floor, dim_y = 2.33, 2.74, 3.56
    ax.hlines(route, ends[0], ends[-1], color=INK, lw=MAIN)
    for i, x in enumerate(ends):
        known = i in (0, 3)
        draw_point(ax, x, route, "known" if known else "target")
        label(ax, x, route, ["A", "1", "2", "B"][i],
              color=KN if known else TG, size=24, offset=(0, -20))
        ax.vlines(x, dim_y - 0.12, dim_y + 0.12, color=SUB, lw=AUX)
    for a, b, count, correction in zip(ends[:-1], ends[1:], [6, 8, 6], [3, 4, 3]):
        mid = (a + b) / 2
        dim_arrow(ax, (a, dim_y), (b, dim_y), f"{b - a:.1f} km",
                  size=24, offset=(0, 20))
        for px in a + (np.arange(count) + 0.5) * (b - a) / count:
            draw_level(ax, px, floor, floor + 0.39, width=0.059)
        low = route - 0.34 * correction
        ax.vlines(mid, low, route, color=ER, lw=MAIN + 1.4)
        label(ax, mid, low, f"補正 −{correction} mm", color=ER, size=24, offset=(0, -20))
    return fig


def curved_scene(box, refracted):
    """標尺位置で、水平な視準線を基準に球差と気差を測る。"""
    fig, ax = new_figure(box, aspect="equal")
    ax.set(xlim=(-0.65, 6.45 if refracted else 5.68),
           ylim=(-2.65, 2.85) if refracted else (-1.28, 1.66))
    level_x, staff_x, sight, height = 0.0, 4.30, 0.96, 0.68
    drop = 2.35 if refracted else 1.42

    def surface(x):
        return sight - drop * ((x - level_x) / (staff_x - level_x)) ** 2

    def ground(x):
        return surface(x) - height

    terrain_x = np.linspace(-0.54, staff_x + 0.07, 301)
    draw_ground(ax, terrain_x, ground(terrain_x), bottom=-2.45 if refracted else -1.25)
    xs = np.linspace(terrain_x[0], staff_x, 301)
    ax.plot(xs, surface(xs), color=LV, lw=MAIN, solid_capstyle="butt", zorder=4.5)
    draw_level(ax, level_x, ground(level_x), sight, width=0.39, terrain=ground)
    staff_top = sight + 0.22
    draw_staff(ax, staff_x, ground(staff_x), staff_top - ground(staff_x), width=0.08)
    sight_line(ax, level_x, staff_x, sight)
    label(ax, level_x, sight, "レベル", size=24, offset=(0, 22))
    label(ax, 2.26, sight, "水平な視準線", color=LV, size=24, offset=(0, 20))
    sphere_x = staff_x + (1.00 if refracted else 0.32)
    surface_y = surface(staff_x)
    ax.hlines([sight, surface_y], staff_x, sphere_x + 0.08, color=SUB, lw=AUX, zorder=5)
    dim_arrow(ax, (sphere_x, surface_y), (sphere_x, sight), "球差", ER,
              offset=(7, 0), ha="left", size=24).set_linewidth(AUX)
    if refracted:
        xs = np.linspace(level_x, staff_x, 301)
        ray = sight - 0.13 * (sight - surface(xs))
        ax.plot(xs, ray, color=INK, lw=MAIN, zorder=5)
        label(ax, 3.95, np.interp(3.95, xs, ray), "実際の視線", size=24,
              offset=(6, 90), arrowprops=dict(arrowstyle="-", color=INK, lw=AUX,
                                              shrinkA=3, shrinkB=2))
        label(ax, 3.38, surface(3.38), "水準面", color=LV, size=24, offset=(0, 41))
        label(ax, staff_x, ground(staff_x), "標尺", size=24, offset=(8, 0), ha="left")
        refraction_x = staff_x + 0.44
        ray_y = ray[-1]
        ax.hlines(ray_y, staff_x, refraction_x + 0.08, color=SUB, lw=AUX, zorder=5)
        # 短い寸法は矢を外側から当て、端と端の間隔をそのまま見せる。
        for y, tail in [(sight, 0.42), (ray_y, -0.42)]:
            dim_arrow(ax, (refraction_x, y + tail), (refraction_x, y), "", ER,
                      style="->").set_linewidth(AUX)
        label(ax, refraction_x, sight + 0.43, "気差", color=ER, size=24,
              offset=(3, 1), ha="left", va="bottom")
    else:
        label(ax, 1.65, surface(1.65), "水準面", color=LV, size=24, offset=(0, -25))
        label(ax, staff_x, staff_top, "標尺", size=24, offset=(0, 18))
    return fig


def curvature_profile():
    return curved_scene("wide", refracted=False)


def curvature_geometry():
    fig, ax = new_figure("half", aspect="equal")
    ax.set(xlim=(-0.22, 5.31), ylim=(-0.18, 4.52))
    center = np.array([0.84, 0.38])
    radius, distance = 2.92, 3.52
    tangent = center + [0, radius]
    end = tangent + [distance, 0]
    direction = (end - center) / np.linalg.norm(end - center)
    intersection = center + radius * direction
    theta = np.deg2rad(np.linspace(13, 108, 301))
    ax.plot(center[0] + radius * np.cos(theta), center[1] + radius * np.sin(theta),
            color=LV, lw=MAIN)
    ax.plot(*zip(center, tangent), color=INK, lw=MAIN)
    ax.plot(*zip(center, end), color=INK, lw=MAIN)
    ax.plot(*zip(intersection, end), color=ER, lw=MAIN + 1.5)
    sight_line(ax, tangent[0], end[0], tangent[1])
    right_angle(ax, tangent, (1, 0), (0, -1), 0.25)
    draw_level(ax, tangent[0], tangent[1] - 0.64, tangent[1], width=0.45)
    ax.plot(*center, "o", color=INK, ms=7)
    label(ax, *center, "O", size=24, offset=(-15, -14))
    label(ax, *tangent, "レベル", size=24, offset=(0, 23))
    label(ax, center[0], center[1] + 0.44 * radius, "$R$", size=24, offset=(-16, 0))
    label(ax, tangent[0] + 1.34, tangent[1], "視準線", color=LV, size=24, offset=(0, 19))
    label(ax, end[0] - 0.51, end[1], "$d$", size=24, offset=(0, 18))
    label(ax, center[0] + radius * np.cos(theta[0]), center[1] + radius * np.sin(theta[0]),
          "水準面", color=LV, size=24, offset=(5, -14), ha="left")
    label(ax, *(center + 0.39 * (end - center)), "$R+x$", size=24, offset=(17, -26))
    shift = 0.28 * np.array([direction[1], -direction[0]])
    for point in [intersection, end]:
        ax.plot(*zip(point, point + 1.28 * shift), color=SUB, lw=AUX)
    dim_arrow(ax, intersection + shift, end + shift, "$x$", ER, size=24, offset=(13, -13))
    return fig


def refraction_profile():
    return curved_scene("half", refracted=True)


def combined_curve():
    fig, ax = graph_axes("side", (0.12, 0.18, 0.73, 0.66), (0, 2.04), (0, 300),
                         [0, 0.5, 1, 1.5, 2], [0, 100, 200, 300],
                         "$d$ (km)", "$c$ (mm)")
    ax.set_xticks([0, 0.5, 1, 1.5, 2], ["0", "0.5", "1", "1.5", "2"])
    ax.set_axisbelow(True)
    ax.grid(axis="y", color=SUB, lw=AUX, alpha=0.33, linestyle=(0, (2, 3)))
    # d と地球半径を km でそろえて計算し、最後に mm に変換する。
    factor = (1 - 0.13) * 1_000_000 / (2 * 6370)
    xs = np.linspace(0, 2, 401)
    ax.plot(xs, factor * xs**2, color=ER, lw=MAIN)
    for x, value, offset in [(0.1, "100 m 0.7 mm", (93, 140)), (0.5, "17 mm", (0, 34)),
                             (1, "68 mm", (-12, 37)), (2, "273 mm", (-18, 1))]:
        y = factor * x**2
        ax.plot(x, y, "o", color=ER, ms=8, clip_on=False, zorder=4)
        leader = {"arrowprops": dict(arrowstyle="-", color=SUB, lw=AUX,
                                      relpos=(0.09, 0), shrinkA=2, shrinkB=5)} if x == 0.1 else {}
        label(ax, x, y, value, color=ER, size=24,
              offset=offset, ha="right" if x == 2 else "center",
              bbox=dict(facecolor="white", edgecolor="none", pad=0.8), **leader)
    return fig


FIGURES = {
    "08-07-fig": setup_errors, "08-09-fig": tolerance_curve,
    "08-15-fig": link_closure, "08-16-fig": loop_closure,
    "08-18-fig": distance_corrections, "08-24-fig": curvature_profile,
    "08-25-fig": curvature_geometry, "08-26-fig": refraction_profile,
    "08-28-fig": combined_curve,
}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fig_id", nargs="?", choices=FIGURES)
    selected = parser.parse_args().fig_id
    for fig_id in ([selected] if selected else FIGURES):
        fig = FIGURES[fig_id]()
        try:
            save(fig, DECK, fig_id)
        finally:
            plt.close(fig)
