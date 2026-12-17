"""第10回の距離計算と等高線読図の問題図を作る。"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from figlib import GROUND_LINE, KN, label, new_figure, np, plt, save


DECK = (
    Path(__file__).resolve().parents[3]
    / "materials" / "slides" / "第10回_地形測量・地図編集・GIS"
)


def distance_triangle():
    fig, ax = new_figure("side", aspect="equal")
    ax.set(xlim=(-16, 56), ylim=(-11, 41))
    ax.plot([0, 40, 0, 0], [0, 0, 30, 0], color=KN, linewidth=3)
    ax.scatter([0, 40, 0], [0, 0, 30], color=KN, s=65)
    for x, y, text in [(0, -5,"P  96 m"), (40, -5,"Q  104 m"), (0, 35,"R  100 m")]:
        label(ax, x, y, text, size=24, color=KN, weight="bold")
    for x, y, text in [(-7, 15,"30 m"), (20, -4,"40 m"), (26, 17,"50 m")]:
        label(ax, x, y, text, size=23)
    save(fig, DECK, "10-49-fig")
    plt.close(fig)


def contour_quiz():
    fig, ax = new_figure("side")
    ax.set(xlim=(0, 11.5), ylim=(-3, 3))
    y = np.linspace(-2.75, 2.75, 301)
    bend = 1.85 * np.exp(-(y / 1.03) ** 2)
    for x, elevation in ((1.65, 90), (4.85, 100), (8.05, 110)):
        ax.plot(x + bend, y, color=GROUND_LINE, linewidth=3.3)
        label(ax, x, 2.02, f"{elevation} m", color="black",
              size=26, weight="bold", halo=7, bbox=dict(facecolor="white",edgecolor="none",pad=2))
    save(fig, DECK, "10-52-fig")
    plt.close(fig)


if __name__ == "__main__":
    distance_triangle()
    contour_quiz()
