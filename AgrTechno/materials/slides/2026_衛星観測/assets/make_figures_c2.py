"""衛星観測（後半）の GIF 2 本・PNG 4 枚を CSV から再生成する。

通常実行は指定の出力名へ保存する。既存 NDVI GIF を保護して確認する場合は
--preserve-existing-ndvi を付けると、その GIF だけ build/gifcheck/ に保存する。
"""
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "scripts" / "figures"))
import rs_style as S
S.apply()

import argparse
import csv
from datetime import date, timedelta
import io
import json

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.dates import date2num
from matplotlib.patches import Rectangle, Circle, Polygon, FancyArrowPatch, PathPatch
from matplotlib.path import Path as MplPath
from PIL import Image

OUT = Path(__file__).resolve().parent
CHECK = OUT.parent / "build" / "gifcheck"
START = date(2024, 1, 1)
END = date(2025, 1, 1)
MONTHS = [date(2024, m, 1) for m in range(1, 13)] + [END]
BOUNDS = np.array([date2num(d) for d in MONTHS])
CENTERS = (BOUNDS[:-1] + BOUNDS[1:]) / 2
REPORT = {}


def read_data():
    """BOM 付き CSV を位置で読み、除外 NDVI は値として保持しない。"""
    with (OUT / "mod13q1_iwamizawa_2024.csv").open(encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f)
        assert len(next(reader)) == 5
        ndvi = []
        for row in reader:
            assert len(row) == 5 and row[4] in ("True", "False")
            keep = row[4] == "True"
            ndvi.append((date.fromisoformat(row[0]), float(row[2]) if keep else None))
    ndvi.sort()
    assert len(ndvi) == 23
    assert sum(value is not None for _, value in ndvi) == 14
    assert all((b[0] - a[0]).days == 16 for a, b in zip(ndvi, ndvi[1:]))
    spring = min((item for item in ndvi if item[1] is not None), key=lambda item: item[1])
    assert spring[0] == date(2024, 4, 6) and abs(spring[1] - 0.28) < 0.001
    assert dict(ndvi)[date(2024, 8, 12)] is None
    summer = [v for d, v in ndvi if 6 <= d.month <= 9 and v is not None]
    assert 0.54 < min(summer) < 0.56 and 0.70 < max(summer) < 0.72
    with (OUT / "nasa_power_iwamizawa_2024.csv").open(encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f)
        assert len(next(reader)) == 2
        radiation = sorted((date.fromisoformat(row[0]), float(row[1])) for row in reader)
    assert len(radiation) == 366 and radiation[0][0] == START
    assert radiation[-1][0] == END - timedelta(days=1)
    assert all((b[0] - a[0]).days == 1 for a, b in zip(radiation, radiation[1:]))
    assert all(v >= 0 for _, v in radiation)
    maximum = max(v for _, v in radiation)
    assert 28 < maximum < 30
    REPORT["データ"] = {"NDVI期間数": 23, "NDVI採用数": 14, "日射日数": 366,
                      "日射最大値": maximum}
    return ndvi, radiation


def badge(fig, observed=False):
    """前半と同じ左上位置・高さ。5 文字が収まる幅を全 C2 図に共用。"""
    fig.add_artist(Rectangle((0.025, 0.92), 0.155, 0.06,
                            transform=fig.transFigure,
                            facecolor=S.TEAL if observed else S.PAPER,
                            edgecolor=S.TEAL if observed else S.GRAY,
                            linewidth=0.8, zorder=30))
    fig.text(0.1025, 0.95, "観測データ" if observed else "模式図", fontsize=17,
             color="white" if observed else S.GRAY, ha="center", va="center", zorder=31)


def label(ax, x, y, text, **kwargs):
    return ax.text(x, y, text, fontsize=kwargs.pop("fontsize", S.BASE),
                   ha=kwargs.pop("ha", "center"), va=kwargs.pop("va", "center"), **kwargs)


def arrow(ax, start, end, color=S.INK, width=2.8, head=20, **kwargs):
    patch = FancyArrowPatch(start, end, arrowstyle="-|>", mutation_scale=head,
                            linewidth=width, color=color, shrinkA=0, shrinkB=0, **kwargs)
    ax.add_patch(patch)
    return patch


def satellite(ax, x, y, alpha=1.0, scale=1.0):
    """前半と同じ四角い本体と左右の太陽電池板。"""
    for dx, w, h, color in [(-0.22, 0.44, 0.44, S.PAPER),
                              (-0.90, 0.60, 0.28, S.GRAY),
                              (0.30, 0.60, 0.28, S.GRAY)]:
        ax.add_patch(Rectangle((x + dx * scale, y - h * scale / 2), w * scale, h * scale,
                               facecolor=color, edgecolor=S.INK, linewidth=1.8,
                               alpha=alpha, zorder=5))
    ax.plot([x - 0.3 * scale, x + 0.3 * scale], [y, y], color=S.INK,
            lw=1.8, alpha=alpha, zorder=4)


def schematic():
    fig, ax = S.canvas(S.STD)
    badge(fig)
    return fig, ax


def cloud(ax, x, y, width=2.7):
    """継ぎ目のない、単純な雲の輪郭。"""
    vertices = [(-1, -.23), (-1.35, -.23), (-1.36, .26), (-.87, .30),
                (-.90, .80), (-.18, .94), (.04, .52), (.40, .85),
                (.94, .63), (.92, .26), (1.38, .28), (1.43, -.23),
                (.96, -.23), (-1, -.23), (-1, -.23)]
    codes = [MplPath.MOVETO] + [MplPath.CURVE4] * 12 + [MplPath.LINETO, MplPath.CLOSEPOLY]
    points = [(x + a * width / 2.8, y + b * .72) for a, b in vertices]
    ax.add_patch(PathPatch(MplPath(points, codes), facecolor=S.LIGHT,
                           edgecolor=S.GRAY, lw=1.4, zorder=1))


def series_axes(wide=True, radiation=False):
    fig = plt.figure(figsize=S.WIDE if wide else S.STD, dpi=S.DPI_GIF if wide else S.DPI)
    badge(fig, True)
    ax = fig.add_axes([0.095, 0.15, 0.885, 0.65] if wide else [0.12, 0.15, 0.85, 0.70])
    ax.set_xlim(BOUNDS[0], BOUNDS[-1])
    # 各月初日の目盛り線と、月中央のラベルを分ける。
    ax.set_xticks(BOUNDS[:-1], [""] * 12)
    ax.set_xticks(CENTERS, [f"{m}月" for m in range(1, 13)], minor=True)
    ax.tick_params(axis="x", which="major", length=5)
    ax.tick_params(axis="x", which="minor", length=0, pad=10, labelsize=S.SMALL)
    ax.tick_params(axis="y", labelsize=S.SMALL, pad=7)
    if radiation:
        ax.set_ylim(0, 35)
        ax.set_yticks([0, 10, 20, 30])
        ax.set_ylabel("日射量（MJ/m²/日）", labelpad=12)
    else:
        ax.set_ylim(0, 1)
        ax.set_yticks(np.arange(0, 1.01, .2), ["0", "0.2", "0.4", "0.6", "0.8", "1.0"])
        ax.set_ylabel("NDVI", labelpad=12)
    ax.grid(axis="y")
    ax.set_axisbelow(True)
    return fig, ax


def ndvi_periods(ax, periods, excluded_label=True):
    bars = []
    connections = []
    for i, (day, value) in enumerate(periods):
        x = date2num(day)
        if value is None:
            ax.axvspan(x, x + 16, facecolor=S.GRAY, edgecolor="none",
                       alpha=.13, zorder=0.5)
        else:
            line, = ax.plot([x, x + 16], [value, value], color=S.TEAL,
                            lw=6, solid_capstyle="butt", zorder=4)
            bars.append(line)
            if i > 0 and periods[i - 1][1] is not None:
                previous_day, previous_value = periods[i - 1]
                line, = ax.plot([date2num(previous_day) + 16, x], [previous_value, value],
                                color=S.TEAL, lw=1.5, zorder=3)
                connections.append(line)
    if excluded_label:
        ax.text(date2num(date(2024, 1, 8)), .075, "灰色：雲・雪で除外した期間",
                fontsize=20, va="bottom", color=S.INK, alpha=.75)
    expected = sum(a[1] is not None and b[1] is not None for a, b in zip(periods, periods[1:]))
    assert len(connections) == expected
    assert len(bars) == sum(v is not None for _, v in periods)
    return bars


def capture(fig):
    stream = io.BytesIO()
    fig.savefig(stream, format="png", dpi=S.DPI_GIF)
    stream.seek(0)
    frame = Image.open(stream).convert("RGB")
    plt.close(fig)
    return frame


def save_animation(frames, path, durations, samples):
    assert len(frames) == len(durations)
    path.parent.mkdir(parents=True, exist_ok=True)
    frames[0].save(path, save_all=True, append_images=frames[1:], duration=durations,
                   loop=0, optimize=False, disposal=2)
    CHECK.mkdir(parents=True, exist_ok=True)
    with Image.open(path) as gif:
        assert gif.n_frames == len(frames), (path.name, gif.n_frames)
        assert gif.info["loop"] == 0
        actual = []
        for i in range(gif.n_frames):
            gif.seek(i)
            actual.append(gif.info["duration"])
            if i in samples:
                gif.convert("RGB").save(CHECK / f"{path.stem}_{i:02d}.png")
        assert actual == durations
        assert gif.size == (1430, 552)
        REPORT[path.name] = {"コマ数": gif.n_frames, "表示時間ms": actual,
                             "無限ループ": True, "画像寸法": list(gif.size),
                             "代表コマ": samples}
    for frame in frames:
        frame.close()


def ndvi_series(ndvi, path):
    frames = []
    for count in range(len(ndvi) + 1):
        fig, ax = series_axes()
        fig.text(.98, .965, "MODIS（Terra 衛星）　岩見沢周辺の 1 画素　2024年\n"
                 "横棒 1 本 ＝ 250 m 四方・16 日間から選んだ 1 日の値", fontsize=20,
                 ha="right", va="top", linespacing=1.2)
        bars = ndvi_periods(ax, ndvi[:count])
        if count == len(ndvi):
            assert len(bars) == 14
        frames.append(capture(fig))
    save_animation(frames, path, [600] * 23 + [10000], [0, 8, 16, 23])


def callout(ax, text, target, position, ha="center"):
    return ax.annotate(text, xy=(date2num(target[0]), target[1]),
                       xytext=(date2num(position[0]), position[1]),
                       fontsize=20, ha=ha, va="center",
                       arrowprops=dict(arrowstyle="-", color=S.INK, lw=1.3,
                                       shrinkA=7, shrinkB=7))


def ndvi_series_read(ndvi):
    fig, ax = series_axes(wide=False)
    bars = ndvi_periods(ax, ndvi, excluded_label=False)
    assert len(bars) == 14
    callout(ax, "雪どけ後は低い", (date(2024, 4, 13), .2801),
            (date(2024, 2, 23), .42))
    callout(ax, "5〜10月中旬は高い", (date(2024, 7, 18), .6634),
            (date(2024, 8, 5), .87))
    callout(ax, "雲で除外：線をつながない", (date(2024, 8, 20), .625),
            (date(2024, 8, 18), .25))
    callout(ax, "10月に少し下がる", (date(2024, 10, 23), .5822),
            (date(2024, 11, 1), .43))
    ax.text(date2num(date(2024, 1, 8)), .075, "灰色：雲・雪で除外した期間", fontsize=20,
            color=S.INK, alpha=.75, va="bottom")
    S.save(fig, OUT / "ndvi_series_read.png")


def radiation_series(radiation):
    frames = []
    means = []
    for month in range(1, 13):
        values = [v for d, v in radiation if d.month == month]
        assert len(values) == (MONTHS[month] - MONTHS[month - 1]).days
        means.append(float(np.mean(values)))
    REPORT["日射月平均"] = means
    for count in range(1, 13):
        fig, ax = series_axes(radiation=True)
        fig.text(.98, .965, "NASA POWER　岩見沢周辺（約 100 km 四方の格子）　2024年\n"
                 "衛星観測などから計算した推定値", fontsize=20,
                 ha="right", va="top", linespacing=1.2)
        shown = [(d, v) for d, v in radiation if d.month <= count]
        ax.bar([date2num(d) for d, _ in shown], [v for _, v in shown],
               width=1, align="edge", color=S.SAND, linewidth=0, zorder=2)
        for m in range(count):
            ax.plot(BOUNDS[m:m+2], [means[m], means[m]], color=S.ORANGE,
                    lw=5, solid_capstyle="butt", zorder=4)
        # 1 月の上の余白へ配置し、後から描く月とも重ならない。
        ax.text(date2num(date(2024, 1, 5)), 27, "1 日ごとの値", fontsize=20, va="center")
        daily_x = date2num(date(2024, 1, 4))
        assert dict(radiation)[date(2024, 1, 4)] > means[0]
        ax.plot([daily_x, daily_x], [24.3, dict(radiation)[date(2024, 1, 4)] + .7],
                color=S.INK, lw=1.3, zorder=5)
        ax.text(date2num(date(2024, 2, 8)), 17, "月の平均", fontsize=20, va="center")
        month_x = date2num(date(2024, 1, 27))
        ax.plot([month_x, month_x, date2num(date(2024, 2, 4))],
                [means[0] + .65, 17, 17], color=S.INK, lw=1.3, zorder=5)
        frames.append(capture(fig))
    save_animation(frames, OUT / "radiation_series.gif", [800] * 11 + [8000], [0, 3, 7, 11])


def sar_active():
    fig, ax = schematic()
    ax.plot([5, 5], [.35, 5.4], color=S.LIGHT, lw=1.3)
    label(ax, 2.5, 5.2, "光学センサー", fontsize=24, weight="bold")
    label(ax, 7.5, 5.2, "SAR（合成開口レーダー）", fontsize=24, weight="bold")
    satellite(ax, 3.8, 4.4)
    satellite(ax, 7.45, 4.4)
    ax.add_patch(Circle((1.0, 4.45), .36, color=S.SAND))
    ax.add_patch(Circle((9.3, 4.48), .26, facecolor=S.SAND, edgecolor="none"))
    ax.add_patch(Circle((9.42, 4.57), .24, facecolor=S.PAPER, edgecolor="none"))
    cloud(ax, 2.55, 3.05)
    cloud(ax, 7.45, 3.05)
    for x in (.3, 5.3):
        ax.add_patch(Rectangle((x, 1.7), 4.4, .36, facecolor=S.PALE, edgecolor="none"))
        ax.plot([x, x + 4.4], [2.06, 2.06], color=S.GRAY, lw=1.4)
    arrow(ax, (1.3, 4.13), (2.08, 3.48), color="#B8962E", width=3)
    # 記号として描く × はフォントによる形の差を避ける。
    ax.plot([2.15, 2.41], [3.38, 3.12], color=S.ORANGE, lw=3)
    ax.plot([2.15, 2.41], [3.12, 3.38], color=S.ORANGE, lw=3)
    arrow(ax, (7.12, 4.12), (7.12, 2.10), color=S.TEAL, zorder=6)
    arrow(ax, (7.82, 2.10), (7.82, 4.12), color=S.TEAL, linestyle="--", zorder=6)
    label(ax, 2.5, 1.22, "太陽の光が必要\n→ 夜は見えない", linespacing=1.25)
    label(ax, 2.5, .42, "光は雲で止まる")
    label(ax, 7.5, 1.22, "自分でマイクロ波を出す\n→ 夜も使える", linespacing=1.25)
    label(ax, 7.5, .42, "マイクロ波は雲を通る")
    S.save(fig, OUT / "sar_active.png")


def sar_synthetic():
    fig, ax = schematic()
    label(ax, 4.3, 5.40, "合成した、大きなアンテナ", fontsize=24, weight="bold")
    ax.plot([.55, .55, 8.05, 8.05], [4.80, 5.00, 5.00, 4.80], color=S.INK, lw=1.5)
    positions = [1.6, 4.3, 7.0]
    for x in positions:
        ax.plot([x, 5], [3.76, 1.35], color=S.TEAL, lw=1.6, zorder=1)
    for i, (x, alpha) in enumerate(zip(positions, [.55, .70, 1]), start=1):
        satellite(ax, x, 4.05, alpha=alpha, scale=1.15)
        label(ax, x, 4.60, f"{i} 回目", color=S.INK)
    for a, b in [(2.70, 3.20), (5.40, 5.90), (8.10, 9.45)]:
        arrow(ax, (a, 4.05), (b, 4.05), width=1.3, head=13)
    label(ax, 8.70, 3.40, "同じ衛星が\n進む向き", linespacing=1.2)
    ax.add_patch(Rectangle((.40, .80), 9.2, .55, facecolor=S.PALE, edgecolor="none"))
    ax.plot([.40, 9.60], [1.35, 1.35], color=S.GRAY, lw=1.4)
    ax.add_patch(Circle((5, 1.35), .10, facecolor=S.ORANGE, zorder=8))
    label(ax, 5, .52, "同じ地点を何度も観測")
    S.save(fig, OUT / "sar_synthetic.png")


def sar_water():
    fig, ax = schematic()
    satellite(ax, 1.65, 4.98, scale=.85)
    # 地表の形だけで粗さを表す。矢印の到達点を上端に合わせる。
    xs = np.linspace(2.0, 5.0, 37)
    ys = np.where(np.arange(len(xs)) % 2 == 0, 2.95, 3.07)
    ax.add_patch(Polygon([(2, 2.62), *zip(xs, ys), (5, 2.62)],
                          closed=True, facecolor=S.SAND, edgecolor="none"))
    ax.plot(xs, ys, color=S.GRAY, lw=1)
    ax.add_patch(Rectangle((6.1, 2.62), 3.25, .39, facecolor=S.WATER, edgecolor="none"))
    ax.plot([6.1, 9.35], [3.01, 3.01], color=S.GRAY, lw=1)
    arrow(ax, (1.78, 4.69), (3.70, 3.09), color=S.TEAL, width=2.3)
    for end in [(3.75, 3.85), (4.65, 3.45)]:
        arrow(ax, (3.70, 3.09), end, color=S.TEAL, width=1.8, head=15)
    arrow(ax, (3.70, 3.09), (1.32, 4.69), color=S.TEAL, width=2.3, linestyle="--")
    label(ax, 4.65, 4.85, "いろいろな\n向きに散る", color=S.INK, linespacing=1.2)
    label(ax, 1.15, 3.75, "衛星に戻る")
    arrow(ax, (2.52, 4.86), (7.14, 3.06), color=S.TEAL, width=2.3)
    arrow(ax, (7.25, 3.07), (9.35, 4.54), color=S.GRAY, width=2.3)
    label(ax, 8.0, 4.93, "反対側へはね返る")
    label(ax, 3.5, 2.25, "陸（でこぼこ）")
    label(ax, 7.73, 2.25, "水面（なめらか）")
    ax.add_patch(Rectangle((2, .70), 3, 1.12, facecolor="#D0D0D0", edgecolor="none"))
    ax.add_patch(Rectangle((6.1, .70), 3.25, 1.12, facecolor="#1E1E1E", edgecolor="none"))
    label(ax, 1.03, 1.26, "SAR の\n画像", linespacing=1.25)
    label(ax, 3.5, .34, "明るい")
    label(ax, 7.73, .34, "暗い")
    S.save(fig, OUT / "sar_water.png")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--preserve-existing-ndvi", action="store_true")
    args = parser.parse_args()
    ndvi, radiation = read_data()
    path = CHECK / "ndvi_series.gif" if args.preserve_existing_ndvi else OUT / "ndvi_series.gif"
    ndvi_series(ndvi, path)
    ndvi_series_read(ndvi)
    radiation_series(radiation)
    sar_active()
    sar_synthetic()
    sar_water()
    for name in ("ndvi_series_read.png", "sar_active.png", "sar_synthetic.png", "sar_water.png"):
        with Image.open(OUT / name) as picture:
            assert picture.size == (1650, 1000)
    REPORT["静止画"] = {"枚数": 4, "画像寸法": [1650, 1000]}
    (CHECK / "c2_validation.json").write_text(json.dumps(REPORT, ensure_ascii=False, indent=2), encoding="utf-8")
    print("GIF 2 本・PNG 4 枚を生成。採用14期間・GIFのコマ数と表示時間・画像寸法を検証しました。")


if __name__ == "__main__":
    main()
