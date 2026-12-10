"""光学センサーと NDVI の講義用模式図 7 枚を再生成する。"""
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "scripts" / "figures"))
import rs_style as S
S.apply()

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import to_rgba
from matplotlib.patches import Rectangle, Circle, Ellipse, FancyArrowPatch, PathPatch
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties
from matplotlib.mathtext import MathTextParser
from matplotlib.transforms import Affine2D
from scipy.interpolate import PchipInterpolator

OUT = Path(__file__).resolve().parent
SOIL = "#9A7B2F"
R = np.array([0.05, 0.25, 0.03])
NIR = np.array([0.45, 0.30, 0.02])
NDVI = (NIR - R) / (NIR + R)
assert np.array_equal(np.round(NDVI, 2), [0.80, 0.09, -0.20])


def badge(fig):
    """全図共通の位置・寸法の、角を丸めない模式図札。"""
    fig.add_artist(Rectangle((0.025, 0.92), 0.135, 0.06,
                            transform=fig.transFigure, facecolor=S.PAPER,
                            edgecolor=S.GRAY, linewidth=0.8, zorder=30))
    fig.text(0.0925, 0.95, "模式図", fontsize=17, color=S.GRAY,
             ha="center", va="center", zorder=31)


def canvas():
    fig, ax = S.canvas(S.STD)
    badge(fig)
    return fig, ax


def label(ax, x, y, text, **kwargs):
    return ax.text(x, y, text, fontsize=kwargs.pop("fontsize", S.BASE),
                   ha=kwargs.pop("ha", "center"), va="center", **kwargs)


def arrow(ax, start, end, color=S.INK, width=2.8, head=20, **kwargs):
    patch = FancyArrowPatch(start, end, arrowstyle="-|>",
                            mutation_scale=head, linewidth=width,
                            color=color, shrinkA=0, shrinkB=0, **kwargs)
    ax.add_patch(patch)
    return patch


def satellite(ax, x, y):
    """小さな四角と左右の板による共通の衛星記号。"""
    for dx, w, h, color in [(-0.22, 0.44, 0.44, S.PAPER),
                              (-0.90, 0.60, 0.28, S.GRAY),
                              (0.30, 0.60, 0.28, S.GRAY)]:
        ax.add_patch(Rectangle((x + dx, y - h / 2), w, h,
                               facecolor=color, edgecolor=S.INK, linewidth=1.8))
    ax.plot([x - 0.3, x + 0.3], [y, y], color=S.INK, lw=1.8, zorder=0)


def finish(fig, filename):
    S.save(fig, OUT / filename)


def optical_sensing():
    fig, ax = canvas()
    ax.add_patch(Circle((1.65, 4.65), 0.52, color=S.SAND))
    satellite(ax, 8.0, 4.65)
    label(ax, 8.0, 5.30, "センサー")
    band_width = 8.8 / 3
    for i, color in enumerate([S.TEAL, S.SAND, S.WATER]):
        ax.add_patch(Rectangle((0.6 + i * band_width, 1.25), band_width, 0.85,
                               facecolor=to_rgba(color, 1 if i == 2 else 0.25), edgecolor="none"))
    ax.plot([0.6, 9.4], [2.1, 2.1], color=S.GRAY, lw=1.5)
    arrow(ax, (2.08, 4.17), (3.45, 2.17), S.SAND, 3.6)
    arrow(ax, (3.75, 2.17), (7.62, 4.33), S.INK, 3.6)
    label(ax, 1.45, 3.25, "太陽の光")
    label(ax, 6.45, 2.95, "反射した光")
    for i, name in enumerate(["植生", "土", "水"]):
        label(ax, 0.6 + (i + 0.5) * band_width, 1.675, name, color=S.INK)
    label(ax, 5, 0.76, "地表")
    finish(fig, "optical_sensing.png")


def axes_style(ax):
    ax.set_ylim(0, 0.6)
    ax.set_yticks([0, 0.2, 0.4, 0.6], ["0", "0.2", "0.4", "0.6"])
    ax.set_ylabel("反射率", labelpad=12)
    ax.grid(axis="y")
    ax.set_axisbelow(True)
    ax.tick_params(length=4, pad=7)


def pixel_band():
    fig, ax = canvas()
    palette = [S.TEAL, S.SAND, S.WATER]
    cells = np.array([[0, 0, 1, 1, 1], [0, 0, 0, 1, 1],
                      [1, 0, 0, 0, 2], [1, 1, 0, 2, 2], [1, 1, 2, 2, 2]])
    x0, y0, step = 0.45, 1.55, 0.61
    for row in range(5):
        for col in range(5):
            ax.add_patch(Rectangle((x0 + col * step, y0 + (4-row) * step),
                                   step, step, facecolor=to_rgba(palette[cells[row, col]], 0.35),
                                   edgecolor=S.PAPER, linewidth=1.2))
    x, y = x0 + 2 * step, y0 + 2 * step
    ax.add_patch(Rectangle((x, y), step, step, fill=False, edgecolor=S.INK, linewidth=3))
    ax.plot([x + step / 2, x + step / 2, 1.0],
            [y, 1.17, 1.17], color=S.INK, lw=1.3)
    label(ax, 0.95, 0.91, "1 画素")
    arrow(ax, (3.7, 3.1), (4.40, 3.1), width=1.3, head=15)
    bars = fig.add_axes([0.57, 0.25, 0.39, 0.52])
    values = [0.04, 0.10, R[0], NIR[0]]
    assert np.allclose(values, [0.04, 0.10, 0.05, 0.45])
    bars.bar(range(4), values, width=0.57,
             color=["#5B8DB8", "#5E9E6E", S.ORANGE, S.BLUE])
    axes_style(bars)
    bars.set_xticks(range(4), ["青", "緑", "赤", "近赤外"], fontsize=20)
    bars.set_xlabel("バンド（波長の区分）", fontsize=20, labelpad=8)
    fig.text(0.72, 0.83, "植生の画素の例", ha="center", fontsize=20)
    label(ax, 5, 0.30, "反射率 ＝ 反射した光 ÷ 当たった光")
    finish(fig, "pixel_band.png")


def leaf_section():
    fig, ax = canvas()
    # 断面の上下の余白を等しくし、層と粒・すき間を一緒に移す。
    dy = (ax.get_ylim()[1] - 2.5) / 2 - 1.0
    ax.add_patch(Rectangle((0.65, 2.5 + dy), 8.7, 1.0, facecolor=to_rgba(S.TEAL, 0.17), edgecolor="none"))
    ax.add_patch(Rectangle((0.65, 1.0 + dy), 8.7, 1.5, facecolor=S.PALE, edgecolor="none"))
    for x in np.linspace(1.05, 8.95, 17):
        ax.add_patch(Circle((x, 3.10 + dy), 0.11, facecolor=S.TEAL))
        ax.add_patch(Circle((x + 0.08, 2.73 + dy), 0.09, facecolor=S.TEAL))
    for x, y, w, h in [(1.4, 1.6, 1.0, 0.5), (2.7, 2.0, 0.9, 0.6),
                        (4.0, 1.5, 1.2, 0.5), (5.3, 2.0, 1.0, 0.65),
                        (6.7, 1.5, 1.3, 0.6), (8.2, 2.0, 1.2, 0.6)]:
        ax.add_patch(Ellipse((x, y + dy), w, h, facecolor="white", edgecolor="none"))
    label(ax, 0.65, 1.28, "葉の断面", color=S.GRAY, ha="left")
    ax.plot([4.0, 4.0], [1.25 + dy, 1.52], color=S.INK, lw=1.3)
    label(ax, 3.75, 1.28, "空気のすき間", color=S.INK)
    label(ax, 2.53, 5.30, "赤い光", color=S.ORANGE, fontsize=24, weight="bold")
    stop_x, stop_y = np.linspace(1.05, 8.95, 17)[3], 3.10 + dy
    arrow(ax, (stop_x, 5.00), (stop_x, stop_y), S.ORANGE, 4.0, 23)
    arrow(ax, (1.23, 3.52 + dy), (1.23, 4.48), S.ORANGE, 1.2, 11)
    label(ax, 1.28, 4.76, "反射は少ない", color=S.ORANGE)
    ax.plot([stop_x + .12, 2.80, 2.80], [stop_y, stop_y, 4.45], color=S.GRAY, lw=1.2)
    label(ax, 2.85, 4.76, "クロロフィルが吸収", ha="left", color=S.INK)
    label(ax, 6.60, 5.30, "近赤外の光", color=S.BLUE, fontsize=24, weight="bold")
    # すき間の縁で二度折れ、葉の表面より上まで戻る一続きの光路。
    arrow(ax, (6.2, 5.00), (5.8, 2.0 + dy), S.BLUE, 4.0, 23)
    ax.plot([5.8, 6.7], [2.0 + dy, 1.8 + dy], color=S.BLUE, lw=4)
    arrow(ax, (6.7, 1.8 + dy), (8.3, 4.48), S.BLUE, 4.0, 23)
    label(ax, 8.3, 4.76, "反射が多い", color=S.BLUE)
    label(ax, 7.0, 1.28, "葉の中で散乱して戻る", color=S.INK)
    finish(fig, "leaf_section.png")


def spectral_curves():
    fig = plt.figure(figsize=S.STD)
    badge(fig)
    ax = fig.add_axes([0.14, 0.18, 0.72, 0.61])
    axes_style(ax)
    ax.set_xlim(0.4, 1.0)
    ax.set_xticks([0.4, 0.6, 0.8, 1.0])
    ax.set_xlabel("波長（µm）", labelpad=10)
    ax.axvspan(0.62, 0.67, color=S.ORANGE, alpha=0.13, lw=0)
    ax.axvspan(0.84, 0.88, color=S.BLUE, alpha=0.13, lw=0)
    ax.text(0.645, 0.635, "赤（R）", ha="center", va="bottom", color=S.ORANGE, fontsize=20)
    ax.text(0.86, 0.635, "近赤外（NIR）", ha="center", va="bottom", color=S.BLUE, fontsize=20)
    curves = [
        ("植生", S.TEAL, [0.4, 0.45, 0.55, 0.65, 0.69, 0.70, 0.76, 0.85, 1.0],
         [0.045, 0.04, 0.10, 0.05, 0.06, 0.09, 0.42, 0.45, 0.45]),
        ("土", SOIL, [0.4, 0.50, 0.65, 0.85, 1.0], [0.12, 0.18, 0.25, 0.30, 0.33]),
        ("水", S.BLUE, [0.4, 0.45, 0.65, 0.85, 1.0], [0.055, 0.05, 0.03, 0.02, 0.015]),
    ]
    wl = np.linspace(0.4, 1, 601)
    for i, (name, color, xp, yp) in enumerate(curves):
        curve = PchipInterpolator(xp, yp)
        assert np.allclose(curve([0.65, 0.85]), [R[i], NIR[i]], atol=0.01)
        ax.plot(wl, curve(wl), color=color, lw=3.6 if name == "水" else 3)
        if name == "水":
            ax.text(0.94, 0.085, name, ha="center", va="center", color=color, fontsize=20)
        else:
            ax.text(1.015, curve(1.0), name, ha="left", va="center", color=color, fontsize=20, clip_on=False)
    finish(fig, "spectral_curves.png")


def colored_ndvi(fig):
    """mathtext の分数配置を保ち、立体の NIR と R を個別に着色する。"""
    expression = r"$\mathrm{NDVI}=\dfrac{\mathrm{NIR}-\mathrm{R}}{\mathrm{NIR}+\mathrm{R}}$"
    parsed = MathTextParser("path").parse(expression, dpi=72, prop=FontProperties(size=44))
    width, height, depth, glyphs, rects = parsed
    colors = ([S.INK] * 5 + [S.BLUE] * 3 + [S.INK, S.ORANGE]
              + [S.BLUE] * 3 + [S.INK, S.ORANGE])
    assert len(glyphs) == len(colors)
    left = 0.5 - width / (72 * S.STD[0]) / 2
    transform = (Affine2D().scale(1 / (72 * S.STD[0]), 1 / (72 * S.STD[1]))
                 .translate(left, 0.687) + fig.transFigure)
    for (font, size, code, x, y), color in zip(glyphs, colors):
        path = TextPath((x, y), chr(code), size=size, prop=FontProperties(fname=font.fname))
        fig.add_artist(PathPatch(path, transform=transform, facecolor=color, edgecolor="none"))
    for x, y, w, h in rects:
        fig.add_artist(Rectangle((x, y), w, h, transform=transform,
                                facecolor=S.INK, edgecolor="none"))


def ndvi_equation():
    # 略号・数値を説明文と同じ立体の Yu Gothic にそろえる。
    with plt.rc_context({"mathtext.fontset": "custom", "mathtext.rm": "Yu Gothic",
                         "mathtext.it": "Yu Gothic", "mathtext.bf": "Yu Gothic:bold"}):
        _ndvi_equation()


def _ndvi_equation():
    fig, ax = S.canvas(S.STD)
    fig.text(0.5, 0.88, "正規化植生指数", fontsize=20, color=S.GRAY, ha="center")
    colored_ndvi(fig)
    fig.text(0.255, 0.505, "NIR", fontsize=20, color=S.BLUE, ha="right")
    fig.text(0.255, 0.505, "：近赤外域の反射率", fontsize=20)
    fig.text(0.255, 0.405, "R", fontsize=20, color=S.ORANGE, ha="right")
    fig.text(0.255, 0.405, "：可視赤色域の反射率", fontsize=20)
    ax.plot([1.0, 9.0], [2.12, 2.12], color=S.LIGHT, lw=1.4)
    label(ax, 5, 1.72, "例　NIR = 0.45、R = 0.05 のとき")
    assert np.isclose(NIR[0]-R[0], 0.40) and np.isclose(NIR[0]+R[0], 0.50)
    label(ax, 5, 0.82, r"$\dfrac{0.45-0.05}{0.45+0.05}=\dfrac{0.40}{0.50}=0.80$", fontsize=28)
    finish(fig, "ndvi_equation.png")


def ndvi_compare():
    fig = plt.figure(figsize=S.STD)
    badge(fig)
    ax = fig.add_axes([0.15, 0.29, 0.81, 0.56])
    axes_style(ax)
    x = np.arange(3)
    ax.bar(x - 0.16, R, width=0.27, color=S.ORANGE)
    ax.bar(x + 0.16, NIR, width=0.27, color=S.BLUE)
    ax.set_xlim(-0.55, 2.55)
    ax.set_xticks(x, ["植生", "土", "水"], fontsize=20)
    for i in range(3):
        for offset, values, name, color in [(-0.16, R, "R", S.ORANGE),
                                            (0.16, NIR, "NIR", S.BLUE)]:
            text = (f"{name}\n" if i == 0 else "") + f"{values[i]:.2f}"
            ax.text(i + offset, values[i] + 0.025, text, ha="center",
                    va="bottom", color=color, fontsize=20, linespacing=1.1)
    for i, value in enumerate(NDVI):
        text = f"NDVI {value:.2f}".replace("-", "−")
        ax.text(i, -0.28, text, transform=ax.get_xaxis_transform(),
                ha="center", va="center", fontsize=20, weight="bold", clip_on=False)
    finish(fig, "ndvi_compare.png")


def pixel_250m():
    fig, ax = canvas()
    label(ax, 2.48, 5.15, "広さ：250 m 四方の 1 画素", fontsize=20, weight="bold")
    label(ax, 7.55, 5.15, "期間：16 日間", fontsize=20, weight="bold")
    x0, y0, side = 0.70, 1.05, 3.50
    assert np.isclose(250 * 250 / 10000, 6.25)
    road = 0.065
    # 上下で区画幅も少し変え、細い農道を挟んだ六枚の畑にする。
    for y, height, proportions, colors in [
            (y0, 1.55, [0.29, 0.39, 0.32], [S.SAND, S.LIGHT, S.TEAL]),
            (y0 + 1.55 + road, side - 1.55 - road,
             [0.36, 0.30, 0.34], [S.TEAL, S.SAND, S.PALE])]:
        widths = np.array(proportions) * (side - 2 * road)
        assert np.isclose(widths.sum() + 2 * road, side)
        x = x0
        for w, color in zip(widths, colors):
            ax.add_patch(Rectangle((x, y), w, height, facecolor=color, edgecolor="none"))
            x += w + road
    ax.add_patch(Rectangle((x0, y0), side, side, fill=False, edgecolor=S.INK, linewidth=3))
    ax.add_patch(FancyArrowPatch((x0, 0.78), (x0 + side, 0.78),
                                arrowstyle="<->", mutation_scale=17, color=S.INK, lw=1.5))
    label(ax, 2.45, 0.78, "250 m", bbox=dict(facecolor=S.PAPER, edgecolor="none", pad=2))
    label(ax, 2.45, 0.30, "畑が何枚も入る（約 6 ha）")
    cal_x, cal_y, step, cell = 5.15, 3.35, 0.54, 0.46
    cloudy = {1, 3, 6, 8, 10, 15}
    chosen = 12
    assert chosen not in cloudy and chosen != 0 and len(cloudy) == 6
    assert 2 * 8 == 16
    for i in range(16):
        row, col = divmod(i, 8)
        x, y = cal_x + col * step, cal_y - row * step
        ax.add_patch(Rectangle((x, y), cell, cell,
                               facecolor=S.TEAL if i == chosen else S.PAPER,
                               edgecolor=S.GRAY, linewidth=1.2))
        if i in cloudy:
            ax.add_patch(Ellipse((x + 0.23, y + 0.22), 0.34, 0.16, facecolor=S.GRAY))
            ax.add_patch(Ellipse((x + 0.20, y + 0.28), 0.19, 0.15, facecolor=S.GRAY))
    first_x = cal_x + cell / 2
    label(ax, first_x, 4.15, "開始日")
    ax.plot([first_x, first_x], [3.95, cal_y + cell], color=S.GRAY, lw=1.2)
    label(ax, 6.08, 4.15, "＝ グラフの日付", ha="left", color=S.INK)
    label(ax, 6.15, 2.45, "1 マス ＝ 1 日", fontsize=20)
    chosen_x = cal_x + 4 * step + cell / 2
    ax.plot([chosen_x, chosen_x, 7.3], [cal_y - step, 2.32, 2.32], color=S.INK, lw=1.3)
    label(ax, 7.3, 1.92, "雲の少ない日の値を 1 つ選ぶ")
    finish(fig, "pixel_250m.png")


def main():
    for draw in (optical_sensing, pixel_band, leaf_section, spectral_curves,
                 ndvi_equation, ndvi_compare, pixel_250m):
        draw()
    print("7 図を生成しました。反射率・NDVI・画素面積・日数の検証に合格しました。")


if __name__ == "__main__":
    main()
