"""第10回の表紙と章扉に使う地形図を描く。"""
from pathlib import Path
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from figlib import BOXES, save


DECK = Path(__file__).resolve().parents[3] / "materials/slides/第10回_地形測量・地図編集・GIS"
PAPER, SAGE, BROWN = "#f8f5ec", "#a8b69b", "#997758"
BLUE, ORANGE = "#74a9bf", "#c76d36"


def river(y):
    return 5.35 + 1.21 * np.sin(y * .52) + .42 * np.sin(y * 1.19 + .6)


def ground(x, y):
    bank = np.abs(x - river(y))
    west = 146 * np.exp(-(((x - 1.7) / 2.25) ** 2 + ((y - 8.2) / 3.2) ** 2))
    east = 177 * np.exp(-(((x - 9.1) / 2.7) ** 2 + ((y - 3.2) / 3.4) ** 2))
    spur = 79 * np.exp(-(((x + .3) / 2.6) ** 2 + ((y - 1.0) / 2.0) ** 2))
    texture = 19 + 5 * np.sin(x * 1.6 + y * .6) * np.cos(y * .85)
    return 14 + .4 * y + (west + east + spur + texture) * (1 - np.exp(-bank ** 2 / 1.5))


def map_image(ax, *, detail=True, layer="all", ylim=(0, 11.72)):
    ax.set_axis_off()
    ax.set_xlim(0, 10)
    ax.set_ylim(*ylim)
    ax.add_patch(Polygon([(0, ylim[0]), (10, ylim[0]), (10, ylim[1]), (0, ylim[1])],
                         fc=PAPER, ec="none"))
    x, y = np.meshgrid(np.linspace(0, 10, 401), np.linspace(*ylim, 471))
    z = ground(x, y)
    if layer in ("all", "terrain"):
        forest = z + 11 * np.sin(x * 2.5 + y * 1.3) + 7 * np.cos(y * 2.3 - x)
        ax.contourf(x, y, forest, levels=[53, 85, 125, 170, 300],
                    colors=["#e4e9d7", "#d7dfc9", "#c3d0b5", SAGE])
        step = 5 if detail else 16
        levels = np.arange(25, 211, step)
        widths = [.82 if (level - 25) % (step * 5) == 0 else .38 for level in levels]
        ax.contour(x, y, z, levels=levels, colors=BROWN, linewidths=widths, alpha=.77)
    if layer in ("all", "fields"):
        rng = np.random.default_rng(71)
        palette = ["#e9dcad", "#e8e5c5", "#ead6b5", "#d6dfbb", "#f0e5c6"]
        for a in np.arange(-.5, 10.5, .56):
            for b in np.arange(0, 12.5, .40):
                px = np.array([a, a + .54, a + .32, a - .22]) + .46
                py = np.array([b, b + .10, b + .48, b + .38])
                offset = np.abs(px - river(py))
                if offset.min() > .26 and ground(px, py).max() < 44:
                    ax.add_patch(Polygon(np.c_[px, py], fc=rng.choice(palette),
                                         ec=PAPER, lw=.48))
                    if detail:
                        for f in (.23, .45, .67):
                            ax.plot(px[:2] * (1-f) + px[[3, 2]] * f,
                                    py[:2] * (1-f) + py[[3, 2]] * f,
                                    color="#b3a578", lw=.25, alpha=.65)
    if layer != "terrain":
        yy = np.linspace(*ylim, 430)
        xx = river(yy)
        width = .135 + .026 * np.cos(yy * 1.3) + .016 * np.sin(yy * 4)
        ax.fill_betweenx(yy, xx - width - .024, xx + width + .024,
                         color=PAPER, lw=0, zorder=3)
        ax.fill_betweenx(yy, xx - width, xx + width, color=BLUE, lw=0, zorder=4)


def stations(ax, x, y, *, linked=True):
    if linked:
        ax.plot(x, y, color=ORANGE, lw=1.3, zorder=5)
    ax.scatter(x, y, s=21, facecolor=PAPER, edgecolor=ORANGE, linewidth=1.2, zorder=6)


def output(fig, number):
    save(fig, DECK, f"10-{number:02}-fig")
    plt.close(fig)


def main():
    fig = plt.figure(figsize=BOXES["cover"])
    ax = fig.add_axes((0, 0, 1, 1))
    map_image(ax)
    stations(ax, [1.3, 3.2, 5.3, 7.1, 9.1], [3.5, 4.8, 6.3, 7.5, 8.7])
    stations(ax, [3.2, 4.0, 4.7, 5.3], [4.8, 3.2, 4.0, 6.3])
    output(fig, 1)

    fig = plt.figure(figsize=BOXES["door"])
    ax = fig.add_axes((.12, .12, .76, .76))
    map_image(ax, detail=False, ylim=(.7, 10.7))
    stations(ax, [2, 3.3, 5.6, 7.9, 8.6], [3.8, 5.9, 4.9, 6.6, 8.3])
    stations(ax, [2.5, 4.7, 7.5], [7.9, 7.3, 3.0], linked=False)
    output(fig, 5)

    fig = plt.figure(figsize=BOXES["door"])
    ax = fig.add_axes((.1, .1, .8, .8))
    ax.set_axis_off()
    x, y = np.meshgrid(np.linspace(-4, 4, 321), np.linspace(-4, 4, 321))
    z = 130 * np.exp(-((x - .38 * y) ** 2 / 2.9 + (y - .45) ** 2 / 3.7))
    z += 54 * np.exp(-((x + 1.35) ** 2 / 1.5 + (y + .96) ** 2 / 2.4))
    ax.contourf(x, y, z, levels=[7, 24, 52, 81, 110, 150],
                colors=[PAPER, "#e4e9d7", "#d7dfc9", "#c3d0b5", SAGE])
    ax.contour(x, y, z, levels=np.arange(7, 135, 8), colors=BROWN, linewidths=.7)
    output(fig, 12)

    fig = plt.figure(figsize=BOXES["door"])
    ax = fig.add_axes((.13, .36, .74, .55))
    map_image(ax, detail=False, ylim=(2, 9.4))
    xx = np.linspace(1, 9, 241)
    yy = 7.3 - .46 * (xx - 1)
    stations(ax, xx[::40], yy[::40])
    profile = fig.add_axes((.204, .11, .592, .19))
    profile.set_axis_off()
    z = ground(xx, yy)
    distance = (xx - xx[0]) * np.hypot(1, .46)
    profile.set(xlim=(distance[0], distance[-1]), ylim=(0, 185))
    profile.fill_between(distance, 0, z, color="#e3e8d7")
    profile.plot(distance, z, c=BROWN, lw=1.1)
    stations(profile, distance[::40], z[::40], linked=False)
    output(fig, 24)

    fig = plt.figure(figsize=BOXES["door"])
    map_image(fig.add_axes((.08, .43, .49, .49)), ylim=(.7, 10.7))
    map_image(fig.add_axes((.64, .19, .28, .28)), detail=False, ylim=(.7, 10.7))
    output(fig, 32)

    fig = plt.figure(figsize=BOXES["door"])
    for left, bottom, layer in [(.22, .10, "terrain"), (.17, .26, "fields"), (.12, .42, "all")]:
        map_image(fig.add_axes((left, bottom, .65, .46)), detail=False,
                  layer=layer, ylim=(2.4, 9.48))
    output(fig, 41)


if __name__ == "__main__":
    main()
