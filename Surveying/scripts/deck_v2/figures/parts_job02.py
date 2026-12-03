"""第7回の作図に用いる水準原点の台座と、標尺を2本立てる観測場面。"""

import numpy as np
from matplotlib.patches import Rectangle

from figlib import (AUX, KN, SUB, TG, dim_arrow, draw_ground, draw_level,
                    draw_point, draw_staff, label, new_figure, sight_line)


def pedestal(ax, x, y, width, height):
    """地表 (x, y) に二段の台座を置き、上端を原点とする。"""
    for w, bottom, h in [(width, y, 0.25 * height),
                         (0.62 * width, y + 0.25 * height, 0.75 * height)]:
        ax.add_patch(Rectangle((x - w / 2, bottom), w, h, facecolor="white",
                               edgecolor=SUB, lw=AUX, zorder=4))
    draw_point(ax, x, y + height, "known")


def staff_pair(box, bs, fs):
    """見本 07-13 の地形を両端の標高に合わせ、実測値から標尺の読み位置を決める。"""
    fig, ax = new_figure(box)
    compact = box == "col2"
    size = 34 if compact else 24
    ax.set(xlim=(0, 5.6), ylim=(-0.72, 2.82) if compact else (-0.48, 2.44))
    a, b = (1.37, 4.23) if compact else (1.36, 3.70)
    center = (a + b) / 2
    sight = 1.582
    floor_a, floor_b = sight - bs, sight - fs
    # 07-13 の A・中央・B の間で断面を補間し、上り・下りとも中央の据付高を保つ。
    ref_x = [2.0, 3.4, 4.4, 6.0, 7.3, 8.8, 10.0]
    ref_y = [0, 0.035, 0.14, 0.22, 0.28, 0.55, 0.635]
    xs = [0.05, a - 0.45, *np.interp(ref_x, [2, 10], [a, b])]
    ys = [floor_a - 0.04, floor_a,
          *np.interp(ref_y, [0, 0.22, 0.635], [floor_a, 0.22, floor_b])]
    if compact:
        xs.extend([b + 0.6, 5.55])
        ys.extend([floor_b + 0.025, floor_b + 0.065])
    else:
        # 標尺などの画像上の位置を保ったまま、地面を用紙の右端まで延ばす。
        right = ax.transData.inverted().transform((fig.bbox.xmax, 0))[0]
        frame = ax.get_position()
        ax.set_position((frame.x0, frame.y0, 1 - frame.x0, frame.height))
        ax.set_xlim(right=right)
        xs.append(right)
        ys.append(floor_b)
    draw_ground(ax, xs, ys)
    sight_line(ax, a, b, sight)
    draw_level(ax, center, 0.22, sight, width=0.53 if compact else 0.78,
               terrain=lambda x: np.interp(x, xs, ys))
    for x, floor, side, kind, name, reading, prefix, color in [
        (a, floor_a, -1, "known", "A", bs, "BS", KN),
        (b, floor_b, 1, "target", "B", fs, "FS", TG),
    ]:
        height = 1.98 - floor
        draw_staff(ax, x, floor, height, width=0.09 if compact else 0.12,
                   divisions=round(height * 10))
        draw_point(ax, x, floor, kind)
        label(ax, x, floor, name, color=color, offset=(0, -6), va="top", size=size)
        arrow_x = x + side * 0.23
        for y in (floor, sight):
            ax.plot([x, arrow_x + side * 0.07], [y, y], color=color, lw=AUX, zorder=5)
        dim_arrow(ax, (arrow_x, floor), (arrow_x, sight), "", color)
        value = f"{reading:.3f} m"
        label(ax, arrow_x, floor + height, value if compact else f"{prefix} {value}",
              color=color, size=size, offset=(0, 4), va="bottom")
    if not compact:
        delta_x = 4.66
        ax.plot([a, delta_x], [floor_a, floor_a], color=SUB, lw=0.9,
                ls=(0, (4, 3)), zorder=2)
        # mathtext の \Delta は立体になるため、数学用の斜体大文字デルタを指定する。
        dim_arrow(ax, (delta_x, floor_a), (delta_x, floor_b), "$𝛥H$",
                  offset=(6, 0), ha="left", size=size)
    return fig
