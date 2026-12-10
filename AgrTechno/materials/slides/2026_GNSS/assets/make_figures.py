"""GNSS の測位方式を、共通の部品で描く。実行すると PNG 3 枚を再生成する。"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "scripts" / "figures"))
import rs_style as S
S.apply()

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Wedge, Polygon, FancyArrowPatch

OUT = Path(__file__).resolve().parent


def text(ax, x, y, s, size=S.BASE, color=S.INK, bold=False, **kw):
    return ax.text(x, y, s, ha="center", va="center", fontsize=size,
                   color=color, weight="bold" if bold else "medium", **kw)


def arrow(ax, a, b, color=S.TEAL, both=False, lw=2, **kw):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="<->" if both else "-|>",
                               mutation_scale=kw.pop("mutation_scale", 13), linewidth=lw, color=color, **kw))


def satellite(ax, x, y):
    """全図で同じ寸法の衛星。"""
    for dx in (-.31, .13):
        ax.add_patch(Rectangle((x+dx, y-.085), .18, .17,
                               fc=S.BLUE, ec=S.INK, lw=1))
    ax.plot([x-.13, x+.13], [y, y], color=S.INK, lw=1.5)
    ax.add_patch(Rectangle((x-.09, y-.12), .18, .24,
                           fc=S.LIGHT, ec=S.INK, lw=1.3))


def receiver(ax, x, y, tripod=False, scale=1):
    """y は受信機の柱の下端。頭部と柱はすべての図で共通。"""
    ax.plot([x, x], [y, y+.25*scale], color=S.INK, lw=2.5, zorder=6)
    ax.add_patch(Wedge((x, y+.25*scale), .19*scale, 0, 180,
                       fc=S.TEAL, ec=S.INK, lw=1.3, zorder=7))
    if tripod:
        for dx in (-.32, 0, .32):
            ax.plot([x, x+dx*scale], [y+.05*scale, y-.64*scale], color=S.INK, lw=2, zorder=5)


def tractor(ax, x, y):
    """車輪の接地点を基準にした、平面の農機。"""
    ax.add_patch(Rectangle((x-.55, y+.34), 1.08, .36, fc=S.SAND, ec=S.INK, lw=1.5))
    ax.add_patch(Rectangle((x-.37, y+.70), .57, .55, fc=S.PALE, ec=S.INK, lw=1.5))
    ax.plot([x-.46, x+.29], [y+1.25]*2, color=S.INK, lw=2.5)
    for dx, r in ((-.35, .34), (.48, .23)):
        ax.add_patch(Circle((x+dx, y+r), r, fc=S.INK, ec=S.INK))
        ax.add_patch(Circle((x+dx, y+r), r*.4, fc=S.LIGHT, ec=S.INK))
    receiver(ax, x-.06, y+1.25)


def split(ax, left, right):
    ax.plot([5, 5], [.35, 5.7], color=S.LIGHT, lw=1.4)
    text(ax, 2.5, 5.62, left, S.BIG, bold=True)
    text(ax, 7.5, 5.62, right, S.BIG, bold=True)


def single_relative():
    fig, ax = S.canvas()
    split(ax, "単独測位", "相対測位")
    left = [(x, 4.45 + (.35 if i in (1, 2) else 0)) for i, x in enumerate((.8, 1.9, 3.1, 4.2))]
    right = [(x+5, y) for x, y in left]
    for sats, ground in ((left, [(2.5, 2.25)]), (right, [(6.65, 2.25), (8.7, 2.25)])):
        for sx, sy in sats:
            for gx, gy in ground:
                ax.plot([sx, gx], [sy-.12, gy+.35], color=S.GRAY, alpha=.65, lw=.8, zorder=1)
            satellite(ax, sx, sy)
        for gx, gy in ground:
            receiver(ax, gx, gy)
    ax.add_patch(Circle((2.5, 2.55), .82, fill=False, ec=S.ORANGE, ls="--", lw=2))
    ax.add_patch(Circle((8.7, 2.55), .31, fill=False, ec=S.ORANGE, ls="--", lw=2))
    text(ax, 2.5, 1.26, "誤差 約10 m", color=S.ORANGE)
    text(ax, 2.5, .69, "受信機 1 台")
    arrow(ax, (6.4, 1.95), (8.55, 1.95))
    text(ax, 7.47, 1.51, "誤差を知らせる", color=S.TEAL)
    text(ax, 6.65, 1.08, "基準局", bold=True)
    text(ax, 6.65, .48, "位置が\n分かっている")
    text(ax, 8.7, 1.08, "移動局", bold=True)
    text(ax, 8.7, .48, "誤差が\n小さくなる", color=S.ORANGE)
    S.save(fig, OUT / "single_relative.png")


def code_carrier():
    fig, ax = S.canvas()
    text(ax, .87, 4.72, "コード", bold=True)
    text(ax, .87, 2.20, "搬送波", bold=True)
    start, end, chip = 2.05, 7.05, 2.0
    xx = np.array([start, start+chip, start+chip, start+2*chip, start+2*chip, end])
    yy = np.array([4.95, 4.95, 4.47, 4.47, 4.95, 4.95])
    ax.plot(xx, yy, color=S.BLUE, lw=2.5)
    arrow(ax, (start, 5.35), (start+chip, 5.35), S.BLUE, both=True)
    text(ax, 3.35, 5.76, "1 目盛り 約300 m", color=S.BLUE)
    text(ax, 5, 3.70, "① 擬似距離測位：単独測位・DGPS")
    wave_count = 24
    wavelength = (end-start) / wave_count
    xx = np.linspace(start, end, 6001)
    ax.plot(xx, 2.2+.27*np.sin(2*np.pi*(xx-start)/wavelength), color=S.TEAL, lw=1.05)
    # 隣り合う山を、コードと同じ太さ・矢尻の両矢印で示す。
    a = start + wavelength/4
    for tip in (a, a+wavelength):
        ax.plot([tip, tip], [2.49, 2.98], color=S.TEAL, lw=1)
    # 一波長が短いので、同じ大きさの矢尻を寸法線の外側に置く。
    ax.plot([a, a+wavelength], [2.82, 2.82], color=S.TEAL, lw=2)
    for tail, tip in ((a-.38, a), (a+wavelength+.38, a+wavelength)):
        ax.add_patch(FancyArrowPatch((tail, 2.82), (tip, 2.82), arrowstyle="->",
                                    mutation_scale=13, linewidth=2, color=S.TEAL,
                                    shrinkA=0, shrinkB=0))
    text(ax, 3.93, 2.96, "1 波長 約19 cm", color=S.TEAL)
    text(ax, 5, .94, "② 搬送波測位：干渉測位\n（スタティック・キネマティック・RTK）")
    text(ax, 6.35, .24, "図の長さは、実際の比ではない", color=S.GRAY)
    assert np.isclose((end-start)/wavelength, 24)
    assert np.allclose(np.sin(2*np.pi*(np.array([a, a+wavelength])-start)/wavelength), 1)
    assert np.isclose(299792458 / 1.023e6, 300, atol=7)
    assert np.isclose(299792458 / 1.57542e9 * 100, 19, atol=.1)
    S.save(fig, OUT / "code_carrier.png")


def static_rtk():
    fig, ax = S.canvas()
    split(ax, "スタティック", "RTK")
    for x in (1.0, 2.5, 4.05, 5.8, 7.3, 9.2):
        satellite(ax, x, 5.05 if x == 2.5 else 4.85)
    # 畑は平らな面と畝の線だけにする。
    for x0 in (.3, 5.25):
        ax.add_patch(Rectangle((x0, 1.75), 4.4, 1.2, fc=S.SAND, alpha=.25, ec="none"))
        for y in (1.9, 2.2, 2.5):
            ax.plot([x0+.12, x0+4.25], [y, y+.13], color=S.SAND, lw=1, zorder=.8)
    receiver(ax, 1.05, 2.95, tripod=True, scale=.8)
    receiver(ax, 3.5, 2.88, tripod=True)
    ax.add_patch(Rectangle((3.43, 1.99), .14, .34, fc=S.SAND, ec=S.INK, lw=1))
    text(ax, 3.5, 1.73, "基準点（杭）", size=S.BASE, color=S.INK)
    ax.add_patch(Circle((.90, 4.15), .29, fc=S.PAPER, ec=S.INK, lw=2))
    ax.plot([.90, .90, 1.08], [4.35, 4.15, 4.08], color=S.INK, lw=1.8)
    text(ax, 2.9, 4.05, "長い時間、\n動かさずに観測")
    text(ax, 7.5, 4.05, "動かしながら観測")
    receiver(ax, 5.85, 2.90, tripod=True)
    # 畝の線が文字を横切らないよう、同じ畑色の小さな面を敷く。
    for x in (1.05, 5.85):
        ax.add_patch(Rectangle((x-.58, 1.76), 1.16, .44, fc=S.PAPER, ec="none", zorder=8))
        ax.add_patch(Rectangle((x-.58, 1.76), 1.16, .44, fc=S.SAND, alpha=.25, ec="none", zorder=8))
        text(ax, x, 1.98, "基準局", color=S.INK, zorder=9)
    tractor(ax, 8.55, 2.03)
    xx = np.linspace(6.12, 7.67, 150)
    ax.plot(xx, 3.22+.055*np.sin(np.linspace(0, 8*np.pi, len(xx))), color=S.TEAL, lw=1.6)
    arrow(ax, (7.63, 3.22), (8.04, 3.22), lw=1.6)
    text(ax, 7.25, 3.60, "補正の情報", color=S.TEAL)
    arrow(ax, (8.55, 1.85), (9.5, 1.85), S.ORANGE)
    text(ax, 2.5, 1.34, "計算は、あとで")
    text(ax, 7.5, 1.34, "計算は、その場で")
    text(ax, 2.5, .59, "畑の基準点を\n精密に決める", color=S.TEAL, bold=True)
    text(ax, 7.5, .59, "走行中の農機を\n今すぐ操舵する", color=S.ORANGE, bold=True)
    S.save(fig, OUT / "static_rtk.png")


if __name__ == "__main__":
    single_relative()
    code_carrier()
    static_rtk()
    print("GNSS：標準寸法の PNG 3 枚を生成しました。")
