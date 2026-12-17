"""第10回の地形測量の模式図を生成する。"""

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from figlib import (
    ER, GROUND_FILL, KN, LV, MAIN, SUB, TG, angle_arc, draw_point, label,
    new_figure, save,
)

DECK = (
    Path(__file__).resolve().parents[3]
    / "materials/slides/第10回_地形測量・地図編集・GIS"
)


def canvas():
    fig, ax = new_figure("side", aspect="equal")
    ax.set(xlim=(0, 10), ylim=(0, 6.5))
    return fig, ax


def spot_heights():
    fig, ax = canvas()
    x = np.linspace(0.65, 9.35, 150)
    for base in (1.1, 2.15, 3.2, 4.25, 5.3):
        y = base + 0.38 * np.sin(0.73 * x) - 0.085 * (x - 5)
        ax.plot(x, y, color=GROUND_FILL, lw=MAIN)
    points = [
        (1.25, 4.65), (2.35, 4.15), (3.5, 5.08), (5.3, 5.55),
        (6.7, 4.65), (8.5, 5.1), (1.65, 2.95), (2.95, 2.25),
        (4.8, 3.28), (6.1, 2.75), (8.25, 2.5), (9.02, 3.55),
        (1.05, 1.3), (4.15, 1.15), (5.9, 1.5), (8.8, 1.05),
    ]
    for point in points:
        draw_point(ax, *point, "known", size=9)
    label(ax, 2.35, 4.15, "103.2 m", color=KN, size=24, offset=(10, 0), ha="left")
    label(ax, 8.25, 2.5, "101.6 m", color=KN, size=24, offset=(0, -17))
    return fig


def breaklines():
    fig, ax = canvas()
    x = [0.8, 3.1, 6.0, 9.2]
    y = [4.4, 4.4, 1.8, 1.8]
    ax.fill_between(x, 1.05, y, color=GROUND_FILL)
    ax.plot(x, y, color=LV, lw=MAIN + 0.7)
    ax.plot(x[::3], y[::3], color=ER, lw=MAIN, ls=(0, (5, 3)))
    for point in zip(x, y):
        ax.plot(*point, "o", color=LV, ms=8, mec="white", zorder=7)
    label(ax, x[1], y[1], "法肩", color=LV, size=24, offset=(0, 18))
    label(ax, x[2], y[2], "法尻", color=LV, size=24, offset=(-8, -20))
    ax.plot([5.9, 6.9], [5.65, 5.65], color=ER, lw=MAIN, ls=(0, (5, 3)))
    label(ax, 7.15, 5.65, "両端のみ", color=ER, size=24, ha="left")
    return fig


def radiation():
    fig, ax = canvas()
    origin, backsight, target = (1.45, 1.3), (8.5, 1.3), (7.1, 5.2)
    for end in (backsight, target):
        ax.plot(*zip(origin, end), color=LV, lw=MAIN)
    for point, kind in ((origin, "known"), (backsight, "known"), (target, "target")):
        draw_point(ax, *point, kind)
    direction = np.degrees(np.arctan2(target[1] - origin[1], target[0] - origin[0]))
    angle_arc(ax, origin, 1.75, 0, direction, "", color=LV)
    label(ax, 3.5, 1.92, "水平角 θ", color=LV, size=24, ha="left")
    label(ax, 4.3, 3.26, "水平距離 D", color=LV, size=24, offset=(-9, 44))
    label(ax, *origin, "O", color=KN, size=24, offset=(0, -18))
    label(ax, *backsight, "A（後視）", color=KN, size=24, offset=(0, -18))
    label(ax, *target, "P", color=TG, size=24, offset=(15, 7))
    return fig


def resection():
    fig, ax = canvas()
    station = (5.05, 1.2)
    controls = ((1.45, 3.55), (4.15, 5.25), (8.55, 4.55))
    for name, point in zip("ABC", controls):
        ax.annotate(
            "", xy=point, xytext=station,
            arrowprops=dict(arrowstyle="-|>", color=LV, lw=MAIN,
                            shrinkA=7, shrinkB=10, mutation_scale=16),
        )
        draw_point(ax, *point, "known")
        label(ax, *point, name, color=KN, size=24, offset=(0, 17))
    bearings = [np.degrees(np.arctan2(y - station[1], x - station[0])) for x, y in controls]
    angle_arc(ax, station, 1.35, bearings[1], bearings[0], "", color=LV)
    angle_arc(ax, station, 1.57, bearings[2], bearings[1], "", color=LV)
    draw_point(ax, *station, "target")
    label(ax, *station, "S（器械点）", color=TG, size=24, offset=(0, -19))
    return fig


def point_cloud():
    fig, ax = canvas()
    rng = np.random.default_rng(10)
    terrain_x = np.linspace(0.6, 9.4, 90)
    terrain_y = 1.4 + 0.26 * np.sin(0.95 * terrain_x) + 0.075 * terrain_x
    ax.fill_between(terrain_x, 0.85, terrain_y, color=GROUND_FILL)
    ground_y = terrain_y + rng.normal(0, 0.05, len(terrain_x))
    ax.scatter(terrain_x, ground_y, s=16, c=LV, zorder=4)
    for center, height, width in ((2.9, 4.2, 1.07), (6.0, 4.65, 1.25)):
        angle = rng.uniform(0, 2 * np.pi, 115)
        radius = np.sqrt(rng.uniform(0, 1, len(angle)))
        crown_x = center + width * radius * np.cos(angle)
        crown_y = height + 0.9 * radius * np.sin(angle)
        ax.scatter(crown_x, crown_y, s=13, c=SUB, alpha=0.58)
        trunk_y = rng.uniform(np.interp(center, terrain_x, terrain_y) + 0.2, height, 30)
        trunk_x = center + rng.normal(0, 0.09, len(trunk_y))
        ax.scatter(trunk_x, trunk_y, s=13, c=SUB, alpha=0.58)
    label(ax, 4.3, 5.7, "樹木の点", color=SUB, size=24)
    label(ax, 7.1, 0.42, "抽出した地表点", color=LV, size=24)
    return fig


if __name__ == "__main__":
    for number, draw in (
        (6, spot_heights), (7, breaklines), (8, radiation),
        (9, resection), (11, point_cloud),
    ):
        figure = draw()
        print(save(figure, DECK, f"10-{number:02d}-fig"))
        plt.close(figure)
