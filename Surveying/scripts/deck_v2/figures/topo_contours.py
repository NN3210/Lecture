"""第10回の等高線の模式図を生成する。"""

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from figlib import GROUND_FILL, GROUND_LINE, KN, LV, MAIN, SUB, TG
from figlib import draw_point, label, new_figure, save

DECK = (
    Path(__file__).resolve().parents[3]
    / "materials/slides/第10回_地形測量・地図編集・GIS"
)
BROWN = "#885338"
ANGLE = np.linspace(0, 2 * np.pi, 361)


def canvas():
    fig, ax = new_figure("side", aspect="equal")
    ax.set(xlim=(0, 10), ylim=(0, 6.6))
    return fig, ax


def caption(ax, x, y, text, **kwargs):
    if kwargs.get("halo", 0) >= 6:
        kwargs["bbox"] = dict(facecolor="white", edgecolor="none", pad=1.3)
    label(ax, x, y, text, size=24, **kwargs)


def line(ax, xs, ys, **kwargs):
    ax.plot(xs, ys, color=BROWN, lw=MAIN, **kwargs)


def arrow(ax, start, end, *, both=False):
    ax.annotate("", xy=end, xytext=start, arrowprops={
        "arrowstyle": "<->" if both else "-|>", "color": LV,
        "lw": MAIN, "mutation_scale": 16, "shrinkA": 0, "shrinkB": 0,
    })


def ring(ax, center, radii, fill=None):
    x = center[0] + radii[0] * np.cos(ANGLE)
    y = center[1] + radii[1] * np.sin(ANGLE)
    if fill:
        ax.fill(x, y, color=fill, linewidth=0)
    line(ax, x, y)


def hill():
    fig, ax = canvas()
    # 左は標高で切った水平断面を斜めから、右は同じ断面を真上から描く。
    levels = [(100, 1.82), (110, 1.29), (120, 0.74)]
    for height, radius in levels:
        ring(ax, (2.18, 1.84 + (height - 100) * 0.144),
             (radius, radius * 0.39), GROUND_FILL)
        ring(ax, (7.55, 3.14), (radius, radius))
        angle = np.deg2rad({100: 25, 110: 145, 120: 270}[height])
        caption(ax, 7.55 + radius * np.cos(angle), 3.14 + radius * np.sin(angle),
                str(height), color=BROWN, halo=6)
    arrow(ax, (4.38, 3.16), (5.42, 3.16))
    caption(ax, 2.18, 0.65, "水平に切る")
    caption(ax, 7.55, 0.65, "真上から見る")
    return fig


def profile():
    fig, ax = new_figure("side")
    ax.set(xlim=(-4.6, 34.6), ylim=(97.2, 111.5))
    a, b, height = 102, 108, 104
    distance = 30
    target = distance * (height - a) / (b - a)
    assert target == 10
    ax.fill_between([0, distance], 100, [a, b], color=GROUND_FILL)
    ax.plot([0, distance], [a, b], color=LV, lw=3)
    ax.hlines(height, 0, target, color=BROWN, lw=MAIN, ls="--")
    ax.vlines([0, target, distance], 99.6, [a, height, b],
              color=SUB, lw=1.25, ls="--")
    for x, y, text, xytext, color, kind, align in (
        (0, a, "A  102 m", (0, -18), KN, "known", "left"),
        (distance, b, "B  108 m", (0, 18), KN, "known", "right"),
        (target, height, "104 m", (10, -17), TG, "target", "left"),
    ):
        draw_point(ax, x, y, kind)
        caption(ax, x, y, text, offset=xytext, color=color, ha=align)
    arrow(ax, (0, 98.95), (distance, 98.95), both=True)
    caption(ax, 15, 98, "水平距離 30 m", color=LV)
    return fig


def triangles():
    fig, ax = canvas()
    points = np.array([[1.0, 1.36], [8.9, 1.36], [7.84, 5.25], [1.2, 5.25]])
    heights = np.array([102, 108, 106, 103])
    perimeter = [0, 1, 2, 3, 0]
    ax.plot(*points[perimeter].T, color=LV, lw=MAIN)
    ax.plot(*points[[0, 2]].T, color=LV, lw=MAIN, ls="--")
    crossings = []
    for i, j in [(0, 1), (0, 2), (3, 2)]:
        fraction = (104 - heights[i]) / (heights[j] - heights[i])
        assert 0 < fraction < 1 and np.isclose(
            heights[i] + fraction * (heights[j] - heights[i]), 104
        )
        crossings.append(points[i] + fraction * (points[j] - points[i]))
    line(ax, *np.array(crossings).T)
    for x, y in crossings:
        draw_point(ax, x, y, "target", size=10)
    for (x, y), height, shift in zip(points, heights, [-18, -18, 18, 18]):
        draw_point(ax, x, y, "known", size=10)
        caption(ax, x, y, str(height), offset=(0, shift), color=KN)
    caption(ax, 4.42, 2.78, "104 m", color=BROWN, ha="left")
    return fig


def contour_types():
    fig, ax = canvas()
    x = np.linspace(0.72, 6.38, 240)
    for height, y, width, style, kind in [
        (100, 1.45, 4.3, "-", "計曲線"),
        (105, 2.45, 1.75, "--", "補助曲線"),
        (110, 3.45, MAIN, "-", "主曲線"),
        (120, 5.45, MAIN, "-", ""),
    ]:
        curve = y + 0.44 * np.sin((x - 0.72) * np.pi / (6.38 - 0.72))
        ax.plot(x, curve, lw=width, ls=style, color=BROWN)
        caption(ax, 5.13, np.interp(5.13, x, curve), f"{height} m",
                color=BROWN, halo=7)
        if kind:
            caption(ax, 6.75, y, kind, ha="left")
    return fig


def spacing():
    fig, ax = canvas()
    for start, end, positions, title in [
        (0.56, 4.68, (1.38, 2.6, 3.82), "緩い斜面"),
        (5.32, 9.44, (6.75, 7.35, 7.95), "急な斜面"),
    ]:
        caption(ax, (start + end) / 2, 5.83, title)
        for height, x in zip((100, 110, 120), positions):
            line(ax, [x, x], [1.25, 4.92])
            caption(ax, x, 4.17, str(height), color=BROWN, rotation=90, halo=6)
        arrow(ax, (positions[0], 2.46), (positions[-1], 2.46), both=True)
    return fig


def valley_or_ridge(*, valley):
    fig, ax = canvas()
    x = np.linspace(0.85, 9.15, 241)
    sign = 1 if valley else -1
    # 標高は上向きに増加し、谷底は横断方向の極小、尾根は極大となる。
    bend = sign * 1.73 * np.exp(-((x - 5) / 1.47) ** 2)
    for height, base in zip((100, 110, 120), (1.05, 2.26, 3.47) if valley
                            else (2.75, 3.96, 5.17)):
        line(ax, x, base + bend)
        caption(ax, 1.73, base, str(height), color=BROWN, halo=7)
    ax.plot([5, 5], [0.66, 5.6], color=LV, lw=MAIN, ls=(0, (3, 4)), zorder=0)
    if valley:
        arrow(ax, (5, 5.34), (5, 5.76))
    caption(ax, 5, 6.03, "上流" if valley else "高い方", color=LV)
    caption(ax, 5, 0.31, "谷筋" if valley else "尾根筋", color=LV)
    return fig


def closed_lines():
    fig, ax = canvas()
    for x, title, elevations, spot in [
        (2.53, "丘", (100, 110, 120), 126),
        (7.47, "くぼ地", (120, 110, 100), 94),
    ]:
        caption(ax, x, 5.85, title)
        for height, radius in zip(elevations, (1.98, 1.47, 0.94)):
            ring(ax, (x, 3.08), (radius, radius))
            angle = np.deg2rad({1.98: 90, 1.47: 270, 0.94: 90}[radius])
            caption(ax, x + radius * np.cos(angle), 3.08 + radius * np.sin(angle),
                    str(height), color=BROWN, halo=6)
        draw_point(ax, x - 0.42, 2.89, "known", size=8)
        caption(ax, x + 0.11, 2.89, str(spot), color=KN)
    return fig


if __name__ == "__main__":
    for number, draw in (
        (13, hill), (14, profile), (17, triangles), (19, contour_types),
        (20, spacing), (21, lambda: valley_or_ridge(valley=True)),
        (22, lambda: valley_or_ridge(valley=False)), (23, closed_lines),
    ):
        figure = draw()
        print(save(figure, DECK, f"10-{number:02d}-fig"))
        plt.close(figure)
