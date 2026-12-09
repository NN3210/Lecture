# -*- coding: utf-8 -*-
"""09-01-fig: 表紙の右側に置く中山間地域の風景（文字なし）。
奥に重なる山並み、中ほどの斜面に等高線に沿った棚田、脇に家、手前に曲がって下りる川。"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "deck_v2"))
import figlib as F  # noqa: E402
from matplotlib.patches import Polygon  # noqa: E402

DECK = Path(__file__).resolve().parents[2] / "9th_HillyMountain_中山間地域の現状と課題"
W, H = 6.4, 7.5
XS = np.linspace(0, W, 500)


def ridge(x, base, peaks):
    """山の稜線。peaks は (中心, 高さ, 幅) の一覧。"""
    y = np.full_like(x, base)
    for c, h, w in peaks:
        y = np.maximum(y, base + h * np.exp(-((x - c) / w) ** 2))
    return y


def fill_under(ax, ys, bottom, fc, ec, z, lw=F.AUX):
    pts = list(zip(XS, ys)) + [(W, bottom), (0, bottom)]
    ax.add_patch(Polygon(pts, closed=True, fc=fc, ec="none", zorder=z))
    ax.plot(XS, ys, color=ec, lw=lw, zorder=z + 0.05, solid_capstyle="round")


def fade_left(x, x0, x1):
    """左端で山の裾を下げて消すための係数（x0 以下で 0、x1 以上で 1）。"""
    t = np.clip((x - x0) / (x1 - x0), 0, 1)
    return t * t * (3 - 2 * t)


def main():
    fig, ax = F.new_figure("cover", margins=(0.0, 0.0, 1.0, 1.0))
    ax.set_xlim(0, W)
    ax.set_ylim(0, H)

    # 棚田のある斜面の上端。左へ行くほど低く、左端の手前で終わる
    hill = 0.55 + fade_left(XS, -0.2, 3.6) * (ridge(XS, 2.45, [(4.4, 1.0, 1.8)]) - 0.55)
    xa = 0.35                                     # 風景の左端

    def layer(ys, fc, ec, z):
        m = XS >= xa
        xs, yy = XS[m], ys[m]
        hb = hill[m]
        pts = list(zip(xs, yy)) + list(zip(xs[::-1], hb[::-1]))
        ax.add_patch(Polygon(pts, closed=True, fc=fc, ec="none", zorder=z))
        ax.plot(xs, yy, color=ec, lw=F.AUX, zorder=z + 0.05)

    # 奥の山並み（薄い緑）。左は裾が斜面に溶けて消える
    far = ridge(XS, 3.7, [(3.3, 1.65, 1.0), (5.3, 2.15, 1.05)])
    far = hill + fade_left(XS, 0.6, 3.0) * np.maximum(far - hill, 0)
    layer(far, F.MTN_T, F.FOREST, 1)
    # 中ほどの山（森の色）
    mid = ridge(XS, 3.15, [(4.5, 1.05, 0.8), (6.3, 1.35, 0.85)])
    mid = hill + fade_left(XS, 2.0, 3.6) * np.maximum(mid - hill, 0)
    layer(mid, F.FOREST, F.FOREST_DARK, 2)

    # 斜面（田畑の色）: 下端は左下を白く残す曲線
    m = XS >= xa
    bx = np.linspace(W, xa, 120)
    t = (bx - xa) / (W - xa)
    by = hill[m][0] * np.clip(1 - t / 0.45, 0, 1) ** 1.6
    pts = list(zip(XS[m], hill[m])) + list(zip(bx, by))
    ax.add_patch(Polygon(pts, closed=True, fc=F.FIELD, ec="none", zorder=3))
    ax.plot(XS[m], hill[m], color=F.FIELD_LINE, lw=F.AUX, zorder=3.05)

    # 針葉樹（斜面の上端）
    for tx, s in ((2.45, 0.55), (2.72, 0.7), (6.05, 0.62), (6.3, 0.78)):
        ty = float(np.interp(tx, XS, hill)) - 0.06
        F.tree(ax, tx, ty, s, kind="conifer", z=3.6, lw=1.2)

    # 棚田: 等高線に沿った曲線の帯。上から順に描き、下の段が手前に重なる
    xc = 4.15
    for k in range(6):
        top = 3.2 - k * 0.3
        half = 0.85 + k * 0.17
        xs = np.linspace(xc - half, xc + half, 120)
        u = (xs - xc) / half
        up = top - 0.30 * u ** 2 - 0.06 * u
        lo = up - 0.18
        pts = list(zip(xs, up)) + list(zip(xs[::-1], lo[::-1]))
        ax.add_patch(Polygon(pts, closed=True, fc=F.PADDY, ec=F.PADDY_LINE, lw=F.AUX,
                             zorder=4 + k * 0.1, joinstyle="round"))

    # 家（棚田の左脇に 2 軒、右上に 2 軒）
    F.house(ax, 2.05, 1.85, 0.40, z=6)
    F.house(ax, 2.55, 2.05, 0.32, z=6)
    F.house(ax, 5.55, 2.75, 0.38, z=6)
    F.house(ax, 5.15, 2.98, 0.30, z=6)

    # 手前の川: 右の山あいからゆるく曲がって手前へ下りてくる
    ts = np.linspace(0, 1, 200)
    cx = 6.4 - 1.2 * ts - 1.6 * np.sin(ts * np.pi / 2) ** 2 + 0.35 * np.sin(ts * np.pi)
    cy = 1.55 - 1.55 * ts
    wid = 0.05 + 0.22 * ts
    ax.add_patch(Polygon(list(zip(cx - wid, cy)) + list(zip(cx + wid, cy))[::-1], closed=True,
                         fc=F.WATER, ec=F.FLAT, lw=1.0, zorder=5))

    F.save(fig, DECK, "09-01-fig")


if __name__ == "__main__":
    main()
