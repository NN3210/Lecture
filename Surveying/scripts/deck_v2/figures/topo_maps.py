"""第10回の地図編集・GISの模式図を生成する。"""

import sys
from pathlib import Path

from matplotlib import pyplot as plt
from matplotlib.patches import Polygon, Rectangle

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from figlib import INK, KN, LV, SUB, TG, label, new_figure, save

DECK = (
    Path(__file__).resolve().parents[3]
    / "materials/slides/第10回_地形測量・地図編集・GIS"
)


def canvas():
    fig, ax = new_figure("side", aspect="equal")
    ax.set(xlim=(0, 10), ylim=(0, 6.6))
    return fig, ax


def panel(ax, x, title):
    ax.add_patch(Rectangle((x, 1.45), 3.8, 3.8, fc="#F7FAFC", ec="#CBD5E1", lw=1.4))
    label(ax, x + 1.9, 5.8, title, size=24, weight="bold")


def building(ax, x, y, width=0.62, height=0.43, *, ghost=False):
    ax.add_patch(
        Rectangle((x, y), width, height, fc="none" if ghost else TG,
                  ec=TG if ghost else "white", lw=1.7,
                  linestyle="--" if ghost else "-", zorder=4)
    )


def road(ax, x, y):
    ax.plot([x + 0.18, x + 3.62], [y, y], lw=20, color="#A9C8E4", solid_capstyle="butt")
    ax.plot([x + 0.18, x + 3.62], [y, y], lw=1.7, color=KN, solid_capstyle="butt")


def arrow(ax, start, end, *, color=SUB):
    ax.annotate("", xy=end, xytext=start,
                arrowprops=dict(arrowstyle="-|>", color=color, lw=2.2, mutation_scale=18))


def scale():
    fig, ax = canvas()
    for x, title, factor in ((0.3, "大縮尺", 1), (5.9, "小縮尺", 0.45)):
        panel(ax, x, title)
        road(ax, x, 3.2)
        for dx, dy in ((-1.22, 0.31), (0.36, 0.68), (-0.25, -1.03)):
            building(ax, x + 1.9 + dx * factor, 3.2 + dy * factor)
    label(ax, 5, 0.75, "道路と建物の記号", size=24)
    return fig


def generalization():
    fig, ax = canvas()
    for x, title, simplified in ((0.3, "編集前", False), (5.9, "編集後", True)):
        panel(ax, x, title)
        if simplified:
            xs, ys = [0.17, 1.3, 2.5, 3.63], [2.2, 2.85, 2.98, 4.25]
        else:
            xs = [0.17, 0.62, 0.89, 1.3, 1.75, 2.08, 2.5, 2.86, 3.18, 3.4, 3.63]
            ys = [2.2, 2.28, 2.76, 2.85, 3.1, 2.75, 2.98, 3.62, 3.67, 4.13, 4.25]
        ax.plot([x + v for v in xs], ys, color=KN, lw=5)
        building(ax, x + 0.75, 3.58)
        building(ax, x + 2.52, 2.0)
        if not simplified:
            building(ax, x + 1.68, 4.23, 0.28, 0.23)
            building(ax, x + 0.67, 1.72, 0.28, 0.23)
    arrow(ax, (4.35, 3.35), (5.65, 3.35))
    label(ax, 5, 0.75, "水路のつながりを残す", size=24)
    return fig


def displacement():
    fig, ax = canvas()
    for x, title in ((0.3, "転位前"), (5.9, "転位後")):
        panel(ax, x, title)
        road(ax, x, 3.2)
        building(ax, x + 0.65, 2.25)
    building(ax, 2.61, 3.32)
    building(ax, 8.21, 3.32, ghost=True)
    building(ax, 8.21, 3.80)
    arrow(ax, (9.1, 3.45), (9.1, 4.05), color=TG)
    arrow(ax, (4.35, 3.35), (5.65, 3.35))
    label(ax, 5, 0.75, "道路の同じ側で移動", size=24)
    return fig


def symbols():
    fig, ax = canvas()
    panel(ax, 0.3, "記号")
    panel(ax, 5.9, "注記")
    # 国土地理院の電子地形図25000「田」は青い縦線２本。
    for x in (2.01, 2.39):
        ax.plot([x, x], [3.0, 3.72], color=KN, lw=3, solid_capstyle="butt")
    label(ax, 7.8, 3.35, "緑野", size=24)
    label(ax, 2.2, 0.75, "田", color=KN, size=24)
    label(ax, 7.8, 0.75, "架空の地名", size=24)
    return fig


def representations():
    fig, ax = canvas()
    panel(ax, 0.3, "ベクタ")
    panel(ax, 5.9, "ラスタ")
    ax.add_patch(Polygon([(0.85, 2.32), (2.32, 2.50), (3.38, 4.25), (1.3, 4.63)],
                         closed=True, fc="#D8EEDB", ec=LV, lw=2.2))
    ax.plot([0.52, 1.75, 2.57, 3.85], [1.82, 2.08, 2.55, 4.73], color=KN, lw=3.5)
    ax.plot(2.22, 3.52, "o", color=TG, ms=12, mec="white", mew=1.3)
    values = ((104, 104, 103), (104, 103, 102), (103, 102, 101))
    colors = {101: "#EAF5FC", 102: "#DAEDF9", 103: "#BBDCF0", 104: "#97C6E4"}
    for row, heights in enumerate(values):
        for col, height in enumerate(heights):
            x, y = 6.075 + 1.15 * col, 3.925 - 1.15 * row
            ax.add_patch(Rectangle((x, y), 1.15, 1.15, fc=colors[height], ec="white", lw=2))
            label(ax, x + 0.575, y + 0.575, str(height), size=24, halo=0)
    for x, name, color in ((0.88, "測点", TG), (2.18, "水路", KN), (3.48, "区画", LV)):
        label(ax, x, 0.75, name, color=color, size=24)
    label(ax, 7.8, 0.75, "標高（m）", size=24)
    return fig


def grid_sampling():
    fig, ax = canvas()
    x = [0.65, 4.14, 4.49, 5.51, 5.86, 9.35]
    y = [3.1, 3.1, 1.58, 1.58, 3.1, 3.1]
    ax.fill_between(x, 1.1, y, color="#D8EEDB")
    ax.plot(x, y, color=LV, lw=3)
    samples = [1.25, 3.75, 6.25, 8.75]
    for sample in samples:
        ax.plot([sample, sample], [3.1, 4.45], color="#A9C8E4", lw=1.5, ls="--")
    ax.plot(samples, [3.1] * 4, "o--", color=KN, lw=2.2, ms=10, mec="white", zorder=5)
    ax.annotate("", xy=(6.25, 4.48), xytext=(3.75, 4.48),
                arrowprops=dict(arrowstyle="<->", color=INK, lw=2, shrinkA=0, shrinkB=0))
    label(ax, 5, 4.98, "格子間隔", size=24)
    label(ax, 2.5, 5.78, "格子点の標高", color=KN, size=24)
    label(ax, 5, 0.62, "細い水路", color=LV, size=24)
    return fig


if __name__ == "__main__":
    for number, draw in (
        (35, scale), (37, generalization), (38, displacement),
        (39, symbols), (45, representations), (46, grid_sampling),
    ):
        figure = draw()
        print(save(figure, DECK, f"10-{number:02d}-fig"))
        plt.close(figure)
