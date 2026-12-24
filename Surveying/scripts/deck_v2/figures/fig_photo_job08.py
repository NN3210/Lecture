"""第11回の重なり・地形モデル・土工の図。図 ID を省略すると3枚を順に描く。"""

import argparse

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Rectangle

from fig_photo_job01 import DECK
from fig_photo_job02 import _canvas
from fig_photo_job04 import terrain_model as original_terrain
from figlib import (AUX, ER, GROUND_LINE, INK, KN, MAIN, SUB, TG,
                    dim_arrow, label, save)
from parts_photo import PALE_BLUE, PALE_ORANGE, draw_points


def overlap():
    """上は同じコースの連続写真、下は隣り合うコースの写真。"""
    fig, ax = _canvas()
    cx, upper, lower = 4.99, 3.32, 1.28
    w, h = 2.94, 1.20
    for y, dx, dy, fill, name in [
            (upper, 0, .4*h, PALE_BLUE, "オーバーラップ"),
            (lower, .4*w, 0, PALE_ORANGE, "サイドラップ")]:
        left, bottom = cx - (w + dx)/2, y - (h + dy)/2
        # 2枚の共通部分だけを一度塗り、その上に角のある輪郭を重ねる。
        ax.add_patch(Rectangle((left + dx, bottom + dy), w - dx, h - dy,
                               fc=fill, lw=0))
        for i, edge in enumerate((INK, SUB)):
            ax.add_patch(Rectangle((left + i*dx, bottom + i*dy), w, h,
                                   fill=False, ec=edge, lw=MAIN))
        # 下段の指示点は、塗りの左端と左コースの中間に置く。
        end = left + dx + (w/2 - dx)/2 if dx else left + .24
        label(ax, 2.54, y, name, ha="right", size=24)
        ax.plot([2.64, end], [y, y], color=SUB, lw=AUX)
        draw_points(ax, [end], [y], SUB, 6)

    top = upper + .7*h
    dash = (0, (5, 4))
    ax.plot([cx]*2, [upper - .7*h - .15, top], color=SUB, lw=AUX, ls=dash)
    dim_arrow(ax, (cx, top), (cx, 4.65), "", SUB, style="->")
    label(ax, cx - .20, 4.47, "進む向き", color=SUB, ha="right", size=24)
    for x in (cx - .2*w, cx + .2*w):
        ax.plot([x]*2, [.24, lower + h/2 + .17], color=SUB, lw=AUX, ls=dash)
    label(ax, 3.64, .39, "コース", color=SUB, ha="right", size=24)
    ax.plot([3.74, cx - .2*w - .06], [.39]*2, color=SUB, lw=AUX)
    return fig


def terrain_model():
    """11-44・46 と共通の断面で、地面の点・線・文字だけを DTM の青にそろえる。"""
    fig = original_terrain()
    ax = fig.axes[0]
    for line in ax.lines:
        if line.get_color() == TG:
            line.set_color(KN)
        if line.get_markerfacecolor() == TG:
            line.set_markerfacecolor(KN)
    for text in ax.texts:
        if text.get_text() in ("残す点", "DTM"):
            text.set_color(KN)
    return fig


def earthwork():
    """工事後の点列のうち、設計面との差を示す4点を浅い弧に並べる。"""
    fig, ax = _canvas()
    design = 1.86
    x = np.linspace(.30, 7.10, 401)
    before = (2.44 + 1.36*np.exp(-((x - 2.14)/1.29)**2)
              - 1.22*np.exp(-((x - 4.52)/.84)**2)
              + .11*np.sin(5*x) + .06*np.sin(9*x))
    samples = x[::16]
    i = 20
    # 4点の外側では元の点列と塗りの境界を保つ。
    after = (design + .075*np.sin(4*samples) + .045*np.cos(7*samples)
             - .94*np.exp(-((samples - samples[i])/.34)**2))
    after[i-1:i+3] = design - np.array([.32, .55, .52, .32])
    ax.fill_between(x, before, np.interp(x, samples, after), fc=PALE_ORANGE, lw=0)
    ax.plot(x, before, color=GROUND_LINE, lw=AUX)
    ax.plot([x[0], x[-1]], [design]*2, color=KN, lw=MAIN*1.75)
    draw_points(ax, samples, after, size=10)
    label(ax, 1.88, 4.32, "工事前", size=24, color=GROUND_LINE)
    label(ax, 2.14, 2.80, "土の量", size=24, halo=0)
    label(ax, 1.00, .75, "設計の面", size=24, color=KN)
    u = (samples[2] + samples[3])/2
    ax.plot([u, u], [1.03, design - .05], color=SUB, lw=AUX)
    label(ax, samples[11], .75, "工事後の点群", size=24, color=TG)
    ax.plot([samples[11]]*2, [1.03, after[11] - .10], color=SUB, lw=AUX)
    u = samples[i]
    low, high = after[i] + .08, design - .04
    dim_arrow(ax, (u, low), (u, high), "", ER)
    label(ax, u, (low + high)/2, "差", color=ER, offset=(19, 0), size=24, halo=0)
    return fig


FIGURES = {
    "11-24-fig": overlap,
    "11-45-fig": terrain_model,
    "11-50-fig": earthwork,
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
