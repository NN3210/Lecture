# -*- coding: utf-8 -*-
"""09-07〜09-11-fig: 農業集落の形の 4 分類（密居・集居・散居・散在）を真上から見た模式地図で描く。

- draw_settlement() が 1 つの集落を描く。個別図（side）と一覧（wide）で同じ関数を使う。
- 座標は地図の中で 0〜1 の正方形。乱数は種を固定する。
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "deck_v2"))
import figlib as F  # noqa: E402
from matplotlib.patches import Circle, FancyBboxPatch, Rectangle  # noqa: E402

DECK = Path(__file__).resolve().parents[2] / "9th_HillyMountain_中山間地域の現状と課題"

KINDS = {"dense": "密居集落", "cluster": "集居集落", "scatter": "散居集落", "disperse": "散在集落"}
FIG_IDS = {"dense": "09-08-fig", "cluster": "09-09-fig", "scatter": "09-10-fig", "disperse": "09-11-fig"}


class Map:
    """0〜1 の地図座標を図の座標（インチ）に直して描く小道具。"""

    def __init__(self, ax, ox, oy, size):
        self.ax, self.ox, self.oy, self.S = ax, ox, oy, size
        self.k = size / 4.5          # 線の太さの倍率（個別図で 1）

    def p(self, u, v):
        return self.ox + u * self.S, self.oy + v * self.S

    def rect(self, u, v, w, h, fc, ec="none", lw=1.0, z=2):
        x, y = self.p(u, v)
        self.ax.add_patch(Rectangle((x, y), w * self.S, h * self.S, fc=fc, ec=ec, lw=lw * self.k, zorder=z))

    def fields(self, u0, v0, u1, v1, nx, ny, z=2):
        w, h = (u1 - u0) / nx, (v1 - v0) / ny
        for i in range(nx):
            for j in range(ny):
                self.rect(u0 + i * w, v0 + j * h, w, h, F.FIELD, F.FIELD_LINE, lw=1.1, z=z)

    def house(self, u, v, s, farm=True, z=6):
        x, y = self.p(u, v)
        F.house_plan(self.ax, x, y, s * self.S, fc=F.ROOF if farm else F.ROOF_GRAY,
                     ec=F.INK, lw=0.8 * self.k, z=z)

    def line(self, pts, color, lw, z=3, **kw):
        pts = np.asarray(pts, dtype=float)
        xs, ys = self.ox + pts[:, 0] * self.S, self.oy + pts[:, 1] * self.S
        self.ax.plot(xs, ys, color=color, lw=lw * self.k, zorder=z, solid_capstyle="round", **kw)

    def circle(self, u, v, r, fc, ec="none", lw=1.0, z=4):
        x, y = self.p(u, v)
        self.ax.add_patch(Circle((x, y), r * self.S, fc=fc, ec=ec, lw=lw * self.k, zorder=z))


def smooth(pts, n=60):
    """折れ線をなめらかな曲線にする（Catmull-Rom）。"""
    P = np.asarray(pts, dtype=float)
    P = np.vstack([P[0], P, P[-1]])
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t ** 2
                              + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(P[-2])
    return np.array(out)


# ------------------------------------------------------------------ 4 種の描き方
def _dense(m):
    rng = np.random.default_rng(7)
    hs = 0.042
    # 左: 市街地（灰の家がびっしり並ぶ街区）
    m.rect(0, 0, 0.40, 1, F.URBAN_T, z=1)
    for bx in (0.0, 0.135, 0.27):
        for by in (0.0, 0.2, 0.4, 0.6, 0.8):
            for i in range(2):
                for j in range(3):
                    m.house(bx + 0.035 + i * 0.062, by + 0.04 + j * 0.06, hs, farm=False)
    # 右: 農家と非農家が混じって密集。端に田畑が少し残る
    m.fields(0.70, 0.0, 1.0, 0.32, 2, 2)
    for u in np.arange(0.445, 0.98, 0.062):
        for v in np.arange(0.04, 0.98, 0.066):
            if u > 0.66 and v < 0.36:
                continue
            if abs(v - 0.5) < 0.04:
                continue
            uu, vv = u + rng.uniform(-0.01, 0.01), v + rng.uniform(-0.01, 0.01)
            if rng.random() < 0.05:
                continue
            m.house(uu, vv, hs, farm=rng.random() < 0.45)
    # 道（街区の碁盤目と、右へ伸びる道）
    for u in (0.135, 0.27, 0.405):
        m.line([(u - 0.005, 0), (u - 0.005, 1)], F.ROAD, 3.0)
    for v in (0.2, 0.4, 0.6, 0.8):
        m.line([(0, v - 0.008), (0.405, v - 0.008)], F.ROAD, 3.0)
    m.line([(0.405, 0.5), (1, 0.5)], F.ROAD, 3.0)


def _cluster(m):
    rng = np.random.default_rng(3)
    m.fields(0, 0, 1, 1, 6, 6)
    # 川（左上の角）
    m.line(smooth([(0, 0.70), (0.12, 0.82), (0.22, 0.92), (0.30, 1.0)]), F.WATER, 6.0, z=3)
    # 居住地区（家のかたまり）
    c = (0.50, 0.50)
    m.circle(*c, 0.27, F.WHITE, ec=F.FIELD_LINE, lw=1.1, z=2.5)
    m.line([(0, 0.50), (1, 0.50)], F.ROAD, 3.0, z=3)
    m.line([(0.50, 0), (0.50, 1)], F.ROAD, 3.0, z=3)
    pts = []
    offs = [0.5 + sg * (0.045 + 0.068 * k) for sg in (-1, 1) for k in range(3)]
    for u in offs:
        for v in offs:
            if (u - c[0]) ** 2 + (v - c[1]) ** 2 < 0.225 ** 2 and rng.random() > 0.15:
                pts.append((u + rng.uniform(-0.007, 0.007), v + rng.uniform(-0.007, 0.007)))
    for i, (u, v) in enumerate(pts):
        m.house(u, v, 0.042, farm=(i % 7 != 3))


def _scatter(m):
    m.fields(0, 0, 1, 1, 5, 5)
    m.line([(0.4, 0), (0.4, 1)], F.ROAD, 3.0, z=3)
    m.line([(0, 0.6), (1, 0.6)], F.ROAD, 3.0, z=3)
    # 家を 1 軒ずつ、田畑をはさんで散らす（家の北西に屋敷林）
    spots = [(0.10, 0.88), (0.50, 0.92), (0.88, 0.75), (0.28, 0.68), (0.70, 0.50),
             (0.12, 0.42), (0.52, 0.30), (0.90, 0.25), (0.28, 0.10), (0.70, 0.08)]
    for i, (u, v) in enumerate(spots):
        for du, dv in ((-0.045, 0.035), (-0.01, 0.055), (-0.055, -0.005)):
            m.circle(u + du, v + dv, 0.024, F.FOREST, ec=F.FOREST_DARK, lw=0.8, z=4)
        m.house(u + 0.01, v - 0.01, 0.055, farm=(i != 6))


def _disperse(m):
    rng = np.random.default_rng(11)
    m.rect(0, 0, 1, 1, F.MTN_T, z=1)
    # 等高線（谷で上流側へとがる）
    us = np.linspace(0, 1, 120)
    for c in (0.30, 0.52, 0.74, 0.96):
        vs = c - 0.20 * np.sqrt((us - 0.48) ** 2 + 0.012) + 0.12
        m.line(np.c_[us, vs], F.SOIL_LINE, 1.2, z=1.5)
    # 谷筋の川と道
    main = smooth([(0.56, 0), (0.52, 0.25), (0.47, 0.50), (0.46, 0.75), (0.48, 1.0)])
    right = smooth([(0.47, 0.52), (0.66, 0.64), (0.84, 0.72), (1.0, 0.78)])
    left = smooth([(0.50, 0.30), (0.32, 0.40), (0.16, 0.50), (0.0, 0.55)])
    for r in (main, right, left):
        m.line(r, F.WATER, 5.0, z=3)
    m.line(main + [0.045, 0], F.ROAD, 2.4, z=3)
    m.line(right + [0.0, -0.04], F.ROAD, 2.4, z=3)
    m.line(left + [0.0, -0.04], F.ROAD, 2.4, z=3)
    # 谷あいごとの家（2〜4 軒）と小さな田
    groups = [((0.76, 0.14), 3), ((0.33, 0.30), 2), ((0.62, 0.42), 2),
              ((0.75, 0.78), 3), ((0.10, 0.62), 2), ((0.36, 0.86), 3)]
    for (u, v), n in groups:
        m.rect(u - 0.06, v - 0.075, 0.12, 0.05, F.FIELD, F.FIELD_LINE, lw=1.1, z=2)
        for k in range(n):
            m.house(u + 0.058 * (k - (n - 1) / 2) + rng.uniform(-0.004, 0.004),
                    v + 0.012 + (0.018 if k % 2 else 0), 0.045, farm=True)


DRAW = {"dense": _dense, "cluster": _cluster, "scatter": _scatter, "disperse": _disperse}


def draw_settlement(ax, kind, ox, oy, size):
    """(ox, oy) を左下、一辺 size の正方形に、集落 1 つの模式地図を角丸の枠付きで描く。"""
    before = len(ax.patches), len(ax.lines)
    m = Map(ax, ox, oy, size)
    DRAW[kind](m)
    frame = FancyBboxPatch((ox, oy), size, size, boxstyle=f"round,pad=0,rounding_size={size * 0.05}",
                           fc="none", ec=F.INK, lw=F.MAIN, zorder=20, transform=ax.transData)
    clip = FancyBboxPatch((ox, oy), size, size, boxstyle=f"round,pad=0,rounding_size={size * 0.05}",
                          fc="none", ec="none", transform=ax.transData)
    for a in ax.patches[before[0]:] + ax.lines[before[1]:]:
        a.set_clip_path(clip)
    ax.add_patch(frame)


def legend(ax, x, y, items, step=0.52):
    """凡例（小さな四角＋文字）を (x, y) から下へ並べる。"""
    for i, (txt, fc, ec) in enumerate(items):
        yy = y - i * step
        ax.add_patch(Rectangle((x, yy - 0.15), 0.30, 0.30, fc=fc, ec=ec, lw=1.0, zorder=5))
        F.label(ax, x + 0.45, yy, txt, ha="left", size=20, halo=0)


def main():
    for kind in KINDS:
        fig, ax = F.new_figure("side", margins=(0.0, 0.0, 1.0, 1.0))
        ax.set_xlim(0, 7.4)
        ax.set_ylim(0, 4.9)
        draw_settlement(ax, kind, 0.2, 0.2, 4.5)
        items = [("農家", F.ROOF, F.INK)]
        if kind == "disperse":
            items += [("田畑", F.FIELD, F.FIELD_LINE), ("森林", F.MTN_T, F.MTN)]
        else:
            items += [("非農家", F.ROOF_GRAY, F.INK), ("田畑", F.FIELD, F.FIELD_LINE)]
        legend(ax, 5.15, 1.45, items)
        F.save(fig, DECK, FIG_IDS[kind])

    fig, ax = F.new_figure("wide", margins=(0.0, 0.0, 1.0, 1.0))
    ax.set_xlim(0, 12.1)
    ax.set_ylim(0, 4.9)
    size, gap = 2.9, 0.12
    x0 = (12.1 - 4 * size - 3 * gap) / 2
    for i, (kind, name) in enumerate(KINDS.items()):
        ox = x0 + i * (size + gap)
        draw_settlement(ax, kind, ox, 1.35, size)
        F.label(ax, ox + size / 2, 0.85, name, size=24, weight="bold", halo=0)
    F.save(fig, DECK, "09-07-fig")


if __name__ == "__main__":
    main()
