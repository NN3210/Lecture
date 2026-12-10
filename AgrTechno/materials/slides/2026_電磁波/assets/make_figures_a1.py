"""依頼A1の8図を再生成する。既存の生成スクリプトと旧図は変更しない。"""

import sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "scripts" / "figures"))
import rs_style as S
S.apply()

from io import BytesIO
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
from matplotlib.mathtext import MathTextParser
from matplotlib.patches import Circle, Polygon, Rectangle, PathPatch, FancyArrowPatch
from matplotlib.textpath import TextPath
from matplotlib.transforms import Affine2D
from PIL import Image

OUT = Path(__file__).resolve().parent
HEIGHT = 10 * S.STD[1] / S.STD[0]


def label(ax, x, y, text, color=S.INK, size=S.BASE, ha="center", **kwargs):
    return ax.text(x, y, text, color=color, fontsize=size, ha=ha,
                   va="center", **kwargs)


def arrow(ax, start, end, color=S.INK, lw=1.8, both=False, **kwargs):
    patch = FancyArrowPatch(start, end, arrowstyle="<->" if both else "->",
                            mutation_scale=15, linewidth=lw, color=color,
                            shrinkA=0, shrinkB=0, **kwargs)
    ax.add_patch(patch)
    return patch


def save(fig, filename):
    # 固定寸法の外へはみ出す文字を自動でも確認する。
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    for ax in fig.axes:
        for text in ax.texts:
            box = text.get_window_extent(renderer)
            assert box.x0 >= 0 and box.y0 >= 0, (filename, text.get_text())
            assert box.x1 <= fig.bbox.width and box.y1 <= fig.bbox.height, (filename, text.get_text())
    S.save(fig, OUT / filename)


def rich_line(ax, x, y, runs, size=S.BASE, centered=True):
    """色を分けた日本語を実測した文字幅でつなぐ。"""
    fig = ax.figure
    texts = [label(ax, 0, y, text, color, size, ha="left") for text, color in runs]
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    scale = ax.transData.transform((1, 0))[0] - ax.transData.transform((0, 0))[0]
    widths = [t.get_window_extent(renderer).width / scale for t in texts]
    cursor = x - sum(widths) / 2 if centered else x
    for text, width in zip(texts, widths):
        text.set_x(cursor)
        cursor += width


def colored_math(ax, x, y, expression, size=44):
    """mathtextの分数・上付き配置を保ち、記号ごとに指定色を付ける。"""
    parsed = MathTextParser("path").parse(expression, dpi=72, prop=FontProperties(size=size))
    unit = 10 / (S.STD[0] * 72)
    transform = Affine2D().scale(unit).translate(x, y) + ax.transData
    # Computer ModernのlambdaはUnicodeではなく独自の符号位置に入る。
    colors = {"λ": S.TEAL, chr(184): S.TEAL, "f": S.BLUE, "E": S.ORANGE}
    for font, fontsize, codepoint, gx, gy in parsed.glyphs:
        path = TextPath((gx, gy), chr(codepoint),
                        prop=FontProperties(fname=font.fname, size=fontsize))
        ax.add_patch(PathPatch(path, transform=transform,
                               color=colors.get(chr(codepoint), S.INK), lw=0))
    for rx, ry, rw, rh in parsed.rects:
        ax.add_patch(Rectangle((rx, ry), rw, rh, transform=transform,
                               facecolor=S.INK, lw=0))


def em_wave():
    wavelength, a, b = 4., -.35, -.35
    assert abs(a) * 2 * np.pi / wavelength < .6
    x = np.linspace(0, 8, 641)
    stems = np.arange(0, 8.01, wavelength / 8)
    frames = []
    for frame in range(24):
        fig, ax = S.canvas()
        # 高さの約7割を波形に使い、電界・磁界を同じ投影倍率で拡大する。
        origin, scale, baseline = .85, .9, 3.0
        vertical = 2.0
        phase = 2 * np.pi * frame / 24
        field = np.sin(2 * np.pi * x / wavelength - phase)
        arrow(ax, (.5, baseline), (8.55, baseline), lw=1.4)
        # 上・手前（左下）・右の直交3方向。
        arrow(ax, (origin, baseline), (origin, baseline + .8*vertical), lw=1.4)
        arrow(ax, (origin, baseline), (origin - .5, baseline - .5*vertical), lw=1.4)
        arrow(ax, (origin, baseline), (origin + .8, baseline), lw=1.4)
        for p in stems:
            value = np.sin(2 * np.pi * p / wavelength - phase)
            ax.plot([origin + scale*p]*2, [baseline, baseline + vertical*value],
                    color=S.TEAL, alpha=.32, lw=1.2)
            ax.plot([origin + scale*p, origin + scale*(p+a*value)],
                    [baseline, baseline+vertical*b*value], color=S.ORANGE, alpha=.4, lw=1.2)
        ax.plot(origin + scale*x, baseline + vertical*field, color=S.TEAL, lw=3)
        ax.plot(origin + scale*(x+a*field), baseline + vertical*b*field, color=S.ORANGE, lw=3)
        # 波形の位相によらず、振動方向を示す軸のそばに固定する。
        electric_label = label(ax, origin, 5.25, "電界", S.TEAL, S.BIG, weight="bold")
        magnetic_label = label(ax, .02, 1.65, "磁界", S.ORANGE, S.BIG, ha="left", weight="bold")
        label(ax, 9.65, 5.5, "進む向き", size=S.BIG, ha="right", weight="bold")
        arrow(ax, (7.35, 5.12), (9.55, 5.12), lw=1.4)
        # A6の対象外である静止画は従来の内容を保つ。
        if frame == 0:
            save(fig, "em_wave.png")
        electric_label.set(text="電界（上下に振動）", position=(.5, 5.6),
                           fontsize=S.BASE, ha="left")
        magnetic_label.set(text="磁界（手前と奥に振動）", position=(.5, .5),
                           fontsize=S.BASE)
        stream = BytesIO()
        fig.savefig(stream, format="png", dpi=S.DPI_GIF)
        stream.seek(0)
        frames.append(Image.open(stream).convert("RGB"))
        plt.close(fig)
    frames[0].save(OUT / "em_wave.gif", save_all=True, append_images=frames[1:],
                   duration=120, loop=0, optimize=False, disposal=2)
    with Image.open(OUT / "em_wave.gif") as gif:
        assert gif.n_frames == 24 and gif.info["loop"] == 0
        assert gif.size == (907, 550)
        for frame in range(24):
            gif.seek(frame)
            assert gif.info["duration"] == 120


def water_wave():
    fig, ax = S.canvas()
    x = np.linspace(.6, 9.4, 600)
    wavelength, amplitude, marker = 4., .53, 6.0
    baselines = [4.45, 1.55]
    ax.plot([marker, marker], [.45, 5.18], color=S.GRAY, ls=(0, (3, 3)), lw=1.3, zorder=3)
    for index, (baseline, title) in enumerate(zip(baselines, ["いま", "少しあと"])):
        shift = index * wavelength / 4
        y = baseline + amplitude*np.cos(2*np.pi*(x-2.5-shift)/wavelength)
        ax.fill_between(x, baseline-.8, y, color=S.WATER)
        ax.plot(x, y, color=S.TEAL)
        marker_y = baseline + amplitude*np.cos(2*np.pi*(marker-2.5-shift)/wavelength)
        ax.plot(marker, marker_y, "o", ms=12, color=S.ORANGE, zorder=5)
        label(ax, .6, baseline + 1.05, title, ha="left")
        label(ax, 2.5+shift, baseline+.84, "山", size=S.SMALL)
    # 上下それぞれの山と同じ横位置を矢印の両端にする。
    arrow(ax, (2.5, 3), (3.5, 3), color=S.TEAL)
    label(ax, 3.0, 3.4, "山は右へ進む", size=S.SMALL)
    arrow(ax, (6.38, 2.65), (6.38, 3.35), S.ORANGE, both=True)
    label(ax, 6.7, 3.0, "水はその場で上下", size=S.SMALL, ha="left")
    save(fig, "water_wave.png")


def wavelength_frequency():
    fig, ax = S.canvas()
    x = np.linspace(1, 9, 641)
    for y, wavelength, color, left, right in [
        (4.05, 4, S.BLUE, "波長が長い", "周波数が低い"),
        (1.7, 2, S.TEAL, "波長が短い（半分）", "周波数が高い（2倍）"),
    ]:
        label(ax, .65, y+1.45, left, color, S.SMALL, ha="left")
        label(ax, 9.35, y+1.45, right, color, S.SMALL, ha="right")
        ax.plot(x, y+.5*np.sin(2*np.pi*(x-1)/wavelength), color=color)
        p = 1+wavelength/4
        arrow(ax, (p, y+.72), (p+wavelength, y+.72), color, both=True)
        label(ax, p+wavelength/2, y+.98, "波長 λ", color, S.SMALL)
    label(ax, 7.65, 5.0, "この形の波を、正弦波という", S.GRAY, size=16)
    label(ax, 5, .36, "同じ速さで進むので、短い波ほど 1 秒間に多くの山が通る", size=S.SMALL)
    save(fig, "wavelength_frequency.png")


def eq_wave():
    fig, ax = S.canvas()
    colored_math(ax, 3.65, 4.65, r"$\lambda = \dfrac{c}{f}$", size=44)
    rich_line(ax, 5, 3.75, [("波長", S.TEAL), (" ＝ 光速 ÷ ", S.INK), ("周波数", S.BLUE)])
    ax.plot([1, 9], [3.2, 3.2], color=S.LIGHT, lw=1)
    colored_math(ax, 3.65, 2.35, r"$E = h f$", size=44)
    rich_line(ax, 5, 1.8, [("光子1個の", S.INK), ("エネルギー", S.ORANGE),
                          (" ＝ プランク定数 × ", S.INK), ("周波数", S.BLUE)], size=S.SMALL)
    label(ax, 5, .95, r"$c$（光速）≈ 3.0 × $10^{8}$ m/s", size=S.SMALL)
    label(ax, 5, .45, r"$h$（プランク定数）≈ 6.63 × $10^{-34}$ J·s", size=S.SMALL)
    save(fig, "eq_wave.png")


def em_bands():
    fig, ax = S.canvas()
    label(ax, .5, 5.65, "波長が短い", ha="left")
    label(ax, 9.5, 5.65, "波長が長い", ha="right")
    arrow(ax, (3.25, 5.65), (6.75, 5.65), both=True)
    label(ax, .5, 5.12, "周波数・エネルギーが高い", S.GRAY, ha="left")
    label(ax, 9.5, 5.12, "低い", S.GRAY, ha="right")
    arrow(ax, (6.0, 5.12), (8.65, 5.12), S.GRAY, both=True, lw=1.2)
    bounds = np.linspace(.5, 9.5, 7)
    for start, end, name in [(0, 2, "放射線"), (2, 5, "光"), (5, 6, "電波")]:
        left, right = bounds[start]+.04, bounds[end]-.04
        ax.plot([left, left, right, right], [4.0, 4.25, 4.25, 4.0], color=S.GRAY, lw=1.2)
        label(ax, (left+right)/2, 4.55, name)
    names = ["ガンマ線", "X線", "紫外線", "可視光線", "赤外線", "電波"]
    colors = [S.LIGHT, S.PALE, S.WATER, S.SAND, S.PALE, S.LIGHT]
    for i, (name, color) in enumerate(zip(names, colors)):
        ax.add_patch(Rectangle((bounds[i], 3.15), 1.5, .72, facecolor=color, edgecolor=S.PAPER, lw=2))
        label(ax, bounds[i]+.75, 3.51, name)
    # 目安は境界に細い縦線で対応させ、隣の文字との距離を確保する。
    for boundary, value, y, tx, ha in [(2, "約10 nm", 2.75, 3.5, "center"),
                                      (3, "約400 nm", 2.75, 5, "center"),
                                      (4, "約800 nm", 2.75, 6.5, "center"),
                                      (5, "約0.1 mm", 2.75, 8, "center")]:
        ax.plot([bounds[boundary]]*2, [3.12, 3.0], color=S.GRAY, lw=.9)
        label(ax, tx, y, value, size=S.SMALL, ha=ha)
    left, right, bottom, height = 3.875, 7.625, .95, .7
    # 数値の行の下から引き、可視光の2.5倍幅の拡大帯の角へつなぐ。
    ax.plot([5, left], [2.42, bottom+height], color=S.GRAY, lw=.8, zorder=0)
    ax.plot([6.5, right], [2.42, bottom+height], color=S.GRAY, lw=.8, zorder=0)
    rainbow = ["#9D8EB5", "#7B9BC5", "#8DBA96", "#E2D780", "#DEAD79", "#C9817C"]
    for i, color in enumerate(rainbow):
        ax.add_patch(Rectangle((left+i*(right-left)/6, bottom), (right-left)/6, height, facecolor=color, lw=0))
    for index, name in enumerate(["紫", "青", "緑", "黄", "橙", "赤"]):
        label(ax, left+(index+.5)*(right-left)/6, .52, name)
    label(ax, .5, 1.9, "帯の幅は、波長の長さに\n比例していない",
          S.INK, size=S.BASE, ha="left")
    save(fig, "em_bands.png")


def thermal_glow():
    fig, ax = S.canvas()
    centers = [1.7, 5, 8.3]
    for x, name, temp, light in zip(centers,
            ["人の体", "電熱線", "太陽の表面"], ["約310 K（37 ℃）", "約1,000 K", "約5,800 K"],
            ["赤外線\n（目に見えない）", "赤く光る", "白く光る"]):
        label(ax, x, 3.1, name)
        label(ax, x, 2.45, temp, size=S.SMALL)
        arrow(ax, (x, 2.08), (x, 1.8), color=S.GRAY, lw=1.3)
        label(ax, x, 1.3, light)
    x = centers[0]
    ax.add_patch(Circle((x, 4.8), .23, facecolor=S.LIGHT, edgecolor=S.INK, lw=1.5))
    ax.add_patch(Polygon([(x-.23, 4.43), (x+.23, 4.43), (x+.48, 3.65), (x-.48, 3.65)],
                         facecolor=S.LIGHT, edgecolor=S.INK, lw=1.5))
    for start, direction in [((x-.52, 4.4), (-1, .35)), ((x+.52, 4.4), (1, .35)), ((x, 5.18), (0, 1))]:
        t = np.linspace(0, .55, 70)
        direction = np.array(direction, dtype=float)
        direction /= np.linalg.norm(direction)
        perpendicular = np.array([-direction[1], direction[0]])
        curve = np.array(start)[:, None]+direction[:, None]*t+perpendicular[:, None]*.045*np.sin(t*25)
        ax.plot(*curve, color=S.GRAY, lw=1.5)
        arrow(ax, curve[:, -6], curve[:, -1], S.GRAY, lw=1.3)
    x = centers[1]
    xs = np.linspace(x-.65, x+.65, 11)
    ys = np.array([4.4]+[4.4+(.4 if i % 2 else -.4) for i in range(1, 10)]+[4.4])
    ax.plot(xs, ys, color=S.ORANGE, lw=3)
    x = centers[2]
    ax.add_patch(Circle((x, 4.4), .55, facecolor=S.SAND, edgecolor=S.INK, lw=1.3))
    for angle in np.linspace(0, 2*np.pi, 12, endpoint=False):
        ax.plot(x+np.array([.7, .9])*np.cos(angle), 4.4+np.array([.7, .9])*np.sin(angle), color=S.INK, lw=1.3)
    arrow(ax, (.7, .4), (9.3, .4))
    label(ax, .7, .65, "温度が低い", ha="left")
    label(ax, 9.3, .65, "温度が高い", ha="right")
    save(fig, "thermal_glow.png")


def stefan_boltzmann():
    sigma = 5.670374419e-8
    temperatures = np.array([300., 600.])
    radiation = sigma*temperatures**4
    assert abs(radiation[0]-459) <= 1
    assert abs(radiation[1]-7349) <= 2
    assert np.isclose(radiation[1]/radiation[0], 16)
    fig, ax = S.canvas()
    colored_math(ax, .55, 5.1, r"$M = \sigma T^{4}$", size=38)
    label(ax, 3.4, 5.48, "M：1 m²から毎秒出る\n放射エネルギー（W/m²）", ha="left")
    label(ax, 3.4, 4.65, "T：絶対温度（K）", ha="left")
    label(ax, 3.4, 4.15, "σ：定数。黒体の場合の式", ha="left")
    graph = fig.add_axes([.15, .14, .79, .48])
    graph.set_ylim(0, 8000)
    graph.set_xlim(-.6, 1.6)
    graph.set_yticks([0, 2000, 4000, 6000, 8000], ["0", "2,000", "4,000", "6,000", "8,000"])
    graph.grid(False)
    graph.bar([0, 1], radiation, width=.42, color=[S.BLUE, S.ORANGE], zorder=2)
    graph.set_xticks([0, 1], ["300 K（27 ℃）", "600 K（327 ℃）"])
    graph.tick_params(axis="x", length=0, pad=12)
    for x, value, text in zip([0, 1], radiation, ["約460 W/m²", "約7,350 W/m²"]):
        label(graph, x, value+350, text, size=S.SMALL).set_verticalalignment("bottom")
    label(graph, .1, 4700, "温度 2 倍 → 放射 16 倍")
    arrow(graph, (.25, 3700), (.7, 3700), S.INK, zorder=4)
    save(fig, "stefan_boltzmann.png")


def absorb_emit():
    fig, ax = S.canvas()
    label(ax, 5, 5.35, "同じ温度・同じ波長で比べた、吸収と放射\n（完全黒体を 100 とする）")
    for x, name, face, amount in [(1.65, "白い物体", S.LIGHT, 20),
                                  (5, "黒い物体", "#4A4A4A", 90),
                                  (8.35, "完全黒体", "#111111", 100)]:
        label(ax, x, 4.05, name)
        ax.add_patch(Rectangle((x-.75, 2.05), 1.5, 1.5, facecolor=face,
                               edgecolor=S.INK if amount == 20 else face, lw=1.4))
        width = amount*.085
        arrow(ax, (x-1.48, 2.8), (x-.8, 2.8), S.BLUE, lw=width)
        arrow(ax, (x+.8, 2.8), (x+1.48, 2.8), S.ORANGE, lw=width)
        label(ax, x-1.14, 1.64, f"吸収\n{amount}", S.BLUE)
        label(ax, x+1.14, 1.64, f"放射\n{amount}", S.ORANGE)
    save(fig, "absorb_emit.png")


def main():
    for function in [em_wave, water_wave, wavelength_frequency, eq_wave,
                     em_bands, thermal_glow, stefan_boltzmann, absorb_emit]:
        function()
        print(f"作成済み: {function.__name__}")
    for name in ["em_wave", "water_wave", "wavelength_frequency", "eq_wave",
                 "em_bands", "thermal_glow", "stefan_boltzmann", "absorb_emit"]:
        with Image.open(OUT / f"{name}.png") as image:
            assert image.size == (1650, 1000)


if __name__ == "__main__":
    main()
