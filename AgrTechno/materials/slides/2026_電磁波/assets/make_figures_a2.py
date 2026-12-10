"""黒体放射と太陽スペクトルの講義用7図を再生成する。"""

import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "scripts" / "figures"))
import rs_style as S

S.apply()
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import NullLocator

OUT = Path(__file__).resolve().parent
H, C, K_B = 6.62607015e-34, 299792458, 1.380649e-23
SIGMA = 5.670374419e-8
K = 1361 / (SIGMA * 5800**4)
TEMPERATURES = (1000, 2000, 5800, 10000, 100000, 1000000)
NAMES = ("1,000 K", "2,000 K", "5,800 K", "1 万 K", "10 万 K", "100 万 K")
BACK = dict(facecolor=S.PAPER, edgecolor="none", alpha=1, pad=1.2)


def planck(wavelength_nm, temperature):
    """黒体の放射発散度［W m⁻² nm⁻¹］。短波長端の桁あふれを避ける。"""
    wavelength_m = np.asarray(wavelength_nm, dtype=float) * 1e-9
    exponent = H * C / (wavelength_m * K_B * temperature)
    # 1/(exp(x)-1) を exp(-x)/(1-exp(-x)) として計算する。
    return (2 * np.pi * H * C**2 / wavelength_m**5
            * np.exp(-exponent) / (-np.expm1(-exponent)) * 1e-9)


def received(wavelength_nm, temperature=5800):
    """太陽と同じ大きさ・距離で地球に届く放射照度に換算する。"""
    return K * planck(wavelength_nm, temperature)


def validate():
    for temperature, expected_um in ((5800, .50), (300, 9.66), (1000, 2.90)):
        wien_um = 2898 / temperature
        assert abs(wien_um / expected_um - 1) < .02
        wavelength = np.geomspace(wien_um * 500, wien_um * 2000, 20001)
        numerical_um = wavelength[np.argmax(planck(wavelength, temperature))] / 1000
        assert abs(numerical_um / wien_um - 1) < .02
    peak = received(2898e3 / 5800)
    assert 1.7 < peak < 1.9, peak
    assert np.isclose(K * SIGMA * 5800**4, 1361)
    print(f"数値検証済み：5,800 K の山頂 = {peak:.4f} W m⁻² nm⁻¹")


def axes(left=.14, top=.91):
    fig, ax = plt.subplots(figsize=S.STD)
    fig.subplots_adjust(left=left, right=.965, bottom=.18, top=top)
    ax.tick_params(which="major", length=5, pad=7)
    return fig, ax


def label(ax, text, xy, xytext, color=S.INK, **kwargs):
    arrowprops = kwargs.pop("arrowprops", dict(arrowstyle="-", color=color, lw=1.3,
                                             shrinkA=5, shrinkB=5))
    return ax.annotate(text, xy=xy, xytext=xytext, color=color,
                       fontsize=S.BASE, va="center", linespacing=1.3,
                       arrowprops=arrowprops, **kwargs)


def linear_blackbody_axes():
    fig, ax = axes(left=.11, top=.94)
    ax.set(xlim=(0, 3), ylim=(0, 2.25), xlabel="波長（µm）", ylabel="放射の強さ")
    ax.set_xticks(np.arange(0, 3.1, .5), ["0", "0.5", "1.0", "1.5", "2.0", "2.5", "3.0"])
    ax.set_yticks([])
    return fig, ax


def planck_reading():
    fig, ax = linear_blackbody_axes()
    x = np.linspace(.015, 3, 2000)
    y = received(x * 1000)
    ax.axvspan(.40, .80, color=S.SAND, alpha=.27, zorder=0)
    ax.text(.60, 2.14, "可視光", ha="center", va="top")
    ax.plot(x, y, color=S.TEAL, lw=3.5)
    ax.plot(x, .7 * y, color=S.GRAY, lw=2.5, ls="--")
    label(ax, "黒体（5,800 K）", (.72, received(720)), (.95, 1.90), S.TEAL)
    label(ax, "ふつうの物質\n（放射率 0.7 の例）",
          (1.3, .7 * received(1300)), (1.72, .64), S.GRAY)
    height = received(1000)
    ax.annotate("", (1, height), (1, 0),
                arrowprops=dict(arrowstyle="<->", color=S.ORANGE, lw=2.2,
                                shrinkA=0, shrinkB=0))
    ax.scatter([1], [height], color=S.ORANGE, s=65, zorder=5)
    label(ax, "高さ ＝ この波長で出る\n放射の強さ", (1, height / 2), (1.43, 1.49), S.INK,
          arrowprops=dict(arrowstyle="-", color=S.INK, lw=1.3, shrinkA=5, shrinkB=0))
    for tick in ax.get_xticklabels():
        if tick.get_text() == "1.0":
            tick.set_color(S.ORANGE)
            tick.set_weight("bold")
    S.save(fig, OUT / "planck_reading.png")


def log_axes():
    fig, ax = axes(left=.16, top=.94)
    fig.subplots_adjust(right=.93)
    # 100万 K の山頂（約2.73×10¹¹）も示すため、上限のみ拡張。
    # mathregular は通常本文の Yu Gothic を使う。負の指数も欠字なく組む。
    # 数式自体の Computer Modern は変更しない。
    ax.set(xscale="log", yscale="log", xlim=(1, 1e4), ylim=(1e-5, 1e12),
           xlabel="波長（nm）", ylabel=r"放射の強さ（$\mathregular{W\ m^{-2}\ nm^{-1}}$）")
    ax.set_xticks([1, 10, 100, 1000, 10000], ["1", "10", "100", "1,000", "10,000"])
    ax.set_yticks([1e-5, 1e-1, 1e3, 1e7, 1e11],
                  [r"$\mathregular{10^{-5}}$", r"$\mathregular{10^{-1}}$",
                   r"$\mathregular{10^{3}}$", r"$\mathregular{10^{7}}$", r"$\mathregular{10^{11}}$"])
    ax.xaxis.set_minor_locator(NullLocator())
    ax.yaxis.set_minor_locator(NullLocator())
    ax.grid(which="major", lw=.7, zorder=0)
    return fig, ax


def planck_temperatures():
    fig, ax = log_axes()
    fig.subplots_adjust(right=.70)
    wavelength = np.geomspace(1, 1e4, 4000)
    # 曲線と接続しない線見本を、上下順の一覧として枠外に置く。
    names = ("100万 K", "10万 K", "1万 K", "5,800 K", "2,000 K", "1,000 K")
    fig.text(.73, .85, "上の曲線から順に", fontsize=18, color=S.INK,
             ha="left", va="center")
    for temperature, name, y in zip(reversed(TEMPERATURES), names,
                                     np.linspace(.76, .35, 6)):
        color = S.ORANGE if temperature == 5800 else S.BLUE
        width = 3.5 if temperature == 5800 else 2.3
        ax.plot(wavelength, received(wavelength, temperature), color=color,
                lw=width)
        fig.add_artist(plt.Line2D([.74, .78], [y, y], transform=fig.transFigure,
                                 color=color, lw=width))
        fig.text(.80, y, name, fontsize=S.BASE, color=color, ha="left", va="center",
                 weight="bold" if temperature == 5800 else "medium")
    S.save(fig, OUT / "planck_temperatures.png")


def wien_shift():
    fig, ax = log_axes()
    wavelength = np.geomspace(1, 1e4, 4000)
    peaks = 2898e3 / np.array(TEMPERATURES)
    heights = np.array([received(x, t) for x, t in zip(peaks, TEMPERATURES)])
    assert np.allclose(peaks[::-1], [2.9, 29, 290, 500, 1450, 2900], rtol=.01)
    for temperature in TEMPERATURES:
        ax.plot(wavelength, received(wavelength, temperature), color=S.BLUE,
                alpha=.55 if temperature == 5800 else .25, lw=1.4)
    ax.plot(peaks, heights, color=S.ORANGE, ls="--", lw=2)
    ax.scatter(peaks, heights, color=S.ORANGE, s=46, zorder=4)
    # 近接する1万 Kと5,800 Kは点の反対側へ分ける。
    for index, text in enumerate(("1,000 K", "2,000 K", "5,800 K",
                                  "1万 K", "10万 K", "100万 K")):
        lower_left = index in (0, 2, 4)
        offset = (-10, -1 if index == 0 else -8) if lower_left else (10, 8)
        ax.annotate(text, (peaks[index], heights[index]),
                    xytext=offset,
                    textcoords="offset points", fontsize=S.BASE, color=S.ORANGE,
                    ha="right" if lower_left else "left",
                    va="top" if lower_left else "bottom",
                    weight="bold" if index == 2 else "medium", bbox=BACK)
    ax.annotate("", xy=(.27, .35), xytext=(.44, .18), xycoords="axes fraction",
                arrowprops=dict(arrowstyle="->", color=S.ORANGE, lw=2))
    ax.text(.03, .08, "温度が高いほど、\n山頂は短い波長へ", transform=ax.transAxes,
            fontsize=S.BASE, color=S.ORANGE, linespacing=1.4, bbox=BACK)
    ax.text(.76, .90, r"$\lambda_{\max} = \dfrac{2898}{T}$", transform=ax.transAxes,
            fontsize=30, ha="center", va="center", bbox=BACK, zorder=6)
    ax.text(.50, .74, r"$\lambda_{\max}$：山頂の波長（µm）", transform=ax.transAxes,
            fontsize=S.BASE, va="center", bbox=BACK, zorder=6)
    ax.text(.60, .65, "T：絶対温度（K）", transform=ax.transAxes,
            fontsize=S.BASE, va="center", bbox=BACK, zorder=6)
    S.save(fig, OUT / "wien_shift.png")


def three_laws():
    fig, ax = linear_blackbody_axes()
    x = np.linspace(.015, 3, 2500)
    y = received(x * 1000)
    ax.fill_between(x, 0, y, color=S.TEAL, alpha=.22)
    ax.plot(x, y, color=S.INK, lw=3.2)
    peak = 2898 / 5800
    ax.vlines(peak, 0, received(peak * 1000), color=S.ORANGE, lw=1.5, ls=":")
    ax.scatter([peak], [received(peak * 1000)], color=S.ORANGE, s=65, zorder=5)
    label(ax, "② 山頂の波長\nウィーンの法則", (peak, received(peak * 1000)),
          (.86, 1.98), S.ORANGE)
    ax.annotate("", (1.5, received(1500)), (1.5, 0),
                arrowprops=dict(arrowstyle="<->", color=S.BLUE, lw=2,
                                shrinkA=0, shrinkB=0))
    ax.scatter([1.5], [received(1500)], color=S.BLUE, s=60, zorder=5)
    label(ax, "① 高さ ＝ その波長での強さ\nプランクの法則", (1.5, received(1500)),
          (1.48, .69), S.BLUE)
    area_point = (.85, .70)
    assert 0 < area_point[1] < received(area_point[0] * 1000)
    label(ax, "③ 面積 ＝ 全波長の合計\nステファン・ボルツマンの法則", area_point,
          (1.15, 1.28), S.TEAL,
          arrowprops=dict(arrowstyle="-", color=S.TEAL, lw=1.3, shrinkA=5, shrinkB=0))
    ax.plot(*area_point, "o", color=S.TEAL, ms=4, zorder=5)
    S.save(fig, OUT / "three_laws.png")


def sun_earth_peaks():
    fig, ax = axes(left=.12, top=.75)
    ax.set(xscale="log", xlim=(.1, 100), ylim=(0, 1.32), xlabel="波長（µm）",
           ylabel="放射の強さ")
    fig.subplots_adjust(left=.17)
    ax.yaxis.set_label_coords(-.075, .5)
    ax.set_xticks([.1, 1, 10, 100], ["0.1", "1", "10", "100"])
    ax.xaxis.set_minor_locator(NullLocator())
    ax.set_yticks([])
    ax.axvspan(.40, .80, color=S.SAND, alpha=.27)
    wavelength = np.geomspace(.1, 100, 5000)
    for temperature, color, name, peak_text in (
        (5800, S.ORANGE, "太陽 5,800 K", "約 0.5 µm"),
        (300, S.BLUE, "地表 300 K", "約 10 µm")):
        values = planck(wavelength * 1000, temperature)
        peak = wavelength[np.argmax(values)]
        ax.plot(wavelength, values / values.max(), color=color, lw=3.2)
        ax.vlines(peak, 0, 1, color=color, ls=":", lw=1.3)
        ax.text(peak, 1.11, name, color=color, ha="center", fontsize=S.BASE)
        ax.text(peak, .04, peak_text, color=color, ha="center", fontsize=S.BASE, bbox=BACK)
    ax.text(.60, 1.025, "可視光", transform=ax.get_xaxis_transform(),
            fontsize=S.BASE, ha="center", va="bottom")
    fig.text(.40, .98, "山の高さはそろえてある。\n実際は、太陽のほうがずっと強い",
             color=S.INK, fontsize=22, va="top", linespacing=1.4)
    S.save(fig, OUT / "sun_earth_peaks.png")


def solar_data():
    """既存コード同様、1 nm に補間して10点ずつ平均（CSVの範囲内のみ）。"""
    values = np.loadtxt(OUT / "ASTMG173.csv", delimiter=",", skiprows=2)
    wavelength = np.arange(280, 2501)
    starts = np.arange(0, len(wavelength) - 9, 10)
    x = wavelength[starts] + 4.5
    spectra = []
    for column in (1, 3):
        interpolated = np.interp(wavelength, values[:, 0], values[:, column])
        spectra.append(np.array([interpolated[i:i+10].mean() for i in starts]))
    assert np.allclose(np.diff(x), 10)
    assert np.all(spectra[1] <= spectra[0])
    assert np.max(spectra[1][x < 300]) < .001
    for center in (1400, 1900):
        assert np.min(spectra[1][abs(x - center) < 35]) < .01
    return x, *spectra


def solar_axes():
    fig, ax = axes(left=.15, top=.90)
    ax.set(xlim=(250, 2500), ylim=(0, 2.2), xlabel="波長（nm）",
           ylabel=r"放射の強さ（$\mathregular{W\ m^{-2}\ nm^{-1}}$）")
    fig.subplots_adjust(right=.94)
    ax.set_xticks([500, 1000, 1500, 2000, 2500], ["500", "1,000", "1,500", "2,000", "2,500"])
    ax.set_yticks([0, .5, 1, 1.5, 2], ["0", "0.5", "1.0", "1.5", "2.0"])
    return fig, ax


def solar_three_curves():
    fig, ax = solar_axes()
    x, outer, direct = solar_data()
    theory_x = np.linspace(250, 2500, 2500)
    ax.axvspan(400, 800, color=S.SAND, alpha=.27)
    ax.plot(theory_x, received(theory_x), color=S.INK, ls="--", lw=2.6, zorder=4)
    ax.plot(x, outer, color=S.ORANGE, lw=2.4)
    ax.plot(x, direct, color=S.BLUE, lw=2.4)
    ax.text(580, 2.23, "可視光", ha="center", va="bottom", fontsize=S.BASE)
    ax.text(900, 2.23, "赤外線 →", va="bottom", fontsize=S.BASE)
    ax.text(270, 2.23, "← 紫外線", ha="right", va="bottom", fontsize=S.BASE)
    label(ax, "黒体の理論曲線\n（5,800 K）", (604.5, received(604.5)), (1130, 1.48), S.INK,
          arrowprops=dict(arrowstyle="->", color=S.INK, lw=1.3, shrinkB=0))
    label(ax, "大気圏外", (474.5, np.interp(474.5, x, outer)),
          (950, 2.03), S.ORANGE)
    label(ax, "地上\n（直達光）", (644.5, np.interp(644.5, x, direct)),
          (650, .45), S.BLUE, ha="center",
          arrowprops=dict(arrowstyle="->", color=S.BLUE, lw=1.3, shrinkB=0))
    S.save(fig, OUT / "solar_three_curves.png")


def solar_absorption():
    fig, ax = solar_axes()
    x, outer, direct = solar_data()
    ax.fill_between(x, 0, direct, color=S.WATER, alpha=.55)
    ax.fill_between(x, direct, outer, color=S.SAND, alpha=.45)
    ax.plot(x, outer, color=S.ORANGE, lw=2.4)
    ax.plot(x, direct, color=S.BLUE, lw=2.4)
    area_point = (604.5, 1.53)
    assert np.interp(area_point[0], x, direct) < area_point[1] < np.interp(area_point[0], x, outer)
    label(ax, "大気で吸収・散乱された分", area_point, (900, 1.87), S.INK,
          arrowprops=dict(arrowstyle="-", color=S.INK, lw=1.3, shrinkA=5, shrinkB=0))
    ax.plot(*area_point, "o", color=S.INK, ms=4, zorder=5)
    label(ax, "大気圏外", (794.5, np.interp(794.5, x, outer)),
          (1280, 1.20), S.ORANGE)
    ax.text(650, .48, "地上\n（直達光）", fontsize=S.BASE, ha="center", color=S.BLUE,
            linespacing=1.2)
    ax.text(1670, .72, "水蒸気が吸収", fontsize=S.BASE, ha="center", color=S.BLUE)
    for center, start in ((1400, (1530, .65)), (1900, (1800, .65))):
        selection = np.flatnonzero(abs(x - center) < 35)
        index = selection[np.argmin(direct[selection])]
        ax.annotate("", (x[index], direct[index]), start,
                    arrowprops=dict(arrowstyle="->", color=S.BLUE, lw=1.5, shrinkB=4))
    label(ax, "紫外線はオゾンが吸収", (294.5, np.interp(294.5, x, direct)),
          (280, 2.12), S.INK,
          arrowprops=dict(arrowstyle="->", color=S.INK, lw=1.2, shrinkA=5, shrinkB=0,
                          relpos=(0, .5)))
    S.save(fig, OUT / "solar_absorption.png")


if __name__ == "__main__":
    validate()
    for draw in (planck_reading, planck_temperatures, wien_shift, three_laws,
                 sun_earth_peaks, solar_three_curves, solar_absorption):
        draw()
        print(f"作成：{draw.__name__}.png")
