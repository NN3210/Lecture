"""第11回 第5節「点群の利用」。図 ID を省略すると8枚を順に描く。"""

import argparse

import matplotlib.pyplot as plt
import matplotlib.patheffects as effects
import numpy as np
from matplotlib.patches import Circle, Ellipse, Rectangle
from matplotlib.path import Path

from fig_photo_job01 import DECK
from fig_photo_job02 import _canvas
from figlib import (AUX, ER, GROUND_FILL, GROUND_LINE, INK, KN, LV, MAIN,
                    SUB, TG, dim_arrow, draw_ground, label, save)
from parts_photo import (CAMERA_DROP, PALE_ORANGE, cloud_tree, draw_aircraft,
                         draw_channel, draw_grass, draw_mobile_scanner, draw_open_tree,
                         draw_photo_frame, draw_points,
                         draw_shed, draw_tree, draw_tripod_scanner, draw_uav)


def point_cloud():
    fig, ax = _canvas()
    # 畑の2辺を平行投影し、鉛直方向だけ高さを加える。
    def project(u, v, z=0):
        return .38 + 4.90*u + 1.72*v, 1.22 - .88*u + 1.95*v + z

    # 切妻の手前の壁、側壁、屋根を点だけで表す。
    shed, roof = [], []
    front, back = .30, .56
    depth = np.linspace(front, back, 6)
    for t in np.linspace(0, 1, 11):
        u = .63 + .23*t
        ridge = .32 * (1 - abs(2*t - 1))
        for z in np.arange(6) * .108:
            shed.append(project(u, front, z))
        for z in np.arange(.648, .648 + ridge - .085, .108):
            shed.append(project(u, front, z))
        for v in (depth if t >= .5 else [front]):
            roof.append(project(u, v, .648 + ridge))
    for v in depth[1:]:
        for z in np.arange(6) * .108:
            shed.append(project(.86, v, z))
    draw_points(ax, *np.array(shed).T, SUB, 4.4)
    draw_points(ax, *np.array(roof).T, INK, 5.4)
    field = [project(u, v) for u in np.linspace(0, 1, 29)
             for v in np.linspace(0, 1, 17)]
    # 隠れる地面の点を省き、手前の壁との間にもすき間を残す。
    outline = Path([project(.63, front), project(.86, front), project(.86, back),
                    project(.86, back, .648), project(.745, back, .968),
                    project(.745, front, .968), project(.63, front, .648)])
    visible = np.array(field)[~outline.contains_points(field, radius=.27)]
    draw_points(ax, *zip(*visible), GROUND_LINE, 4.5)

    for u in np.linspace(.025, .565, 4):
        tree = cloud_tree(*project(u, 1), 1.42, rows=8)
        draw_points(ax, *tree.T, LV, 5.6)

    tip = tree[2]
    ax.add_patch(Circle(tip, .09, fill=False, ec=INK, lw=AUX))
    ax.plot([tip[0] + .09, 5.50], [tip[1], tip[1]], color=SUB, lw=AUX)
    draw_points(ax, [5.76], [tip[1]], LV, 27)
    label(ax, 5.58, 4.50, "1 点", size=24)
    label(ax, 6.11, tip[1] + .23, "$X, Y, Z$", size=24, ha="left")
    label(ax, 6.11, tip[1] - .23, "色", size=24, ha="left")
    return fig


def _section(mode):
    """11-44〜46 共通。上面の折れ線、除去する点、補間区間を同じ座標から作る。"""
    fig, ax = _canvas()
    ground, height = 1.16, 2.80
    top = ground + height
    trees = (3.28, 4.28)
    grass, shed = .44, 1.24
    base = draw_ground(ax, [.30, 7.10], [ground]*2, bottom=.24)
    draw_grass(ax, 1.38, 2.10, ground, grass)
    for x in trees:
        draw_tree(ax, x, ground, height, 1.)
    draw_shed(ax, 5.76, ground, 1.34, shed)

    # 地面の点と、草・樹冠・屋根の点。樹冠の裾は隣の樹冠と接する。
    bare = [np.linspace(.30, 1.26, 5), np.linspace(2.22, 2.66, 3),
            np.array([4.93]), np.linspace(6.55, 7.10, 4)]
    objects = []
    for x0, x1, n, profile in [
            (1.38, 2.10, 5, [grass, grass]),
            (2.78, 4.78, 29, [.31*height, height, .31*height, height, .31*height]),
            (5.09, 6.43, 7, [.8*shed, shed, .8*shed])]:
        xs = np.linspace(x0, x1, n)
        ys = ground + np.interp(xs, np.linspace(x0, x1, len(profile)), profile)
        objects.append((xs, ys))

    if mode == "terrain":
        base.set_linewidth(.7)
        for left, right in zip(bare, bare[1:]):
            ax.plot([left[-1], right[0]], [ground]*2, lw=MAIN*1.5,
                    color=TG, ls=(0, (3, 2)), zorder=5)
        for xs in bare:
            ax.plot(xs, [ground]*len(xs), lw=MAIN, color=TG, zorder=5)
        label(ax, .78, 2.10, "残す点", color=TG, size=24)
        ax.plot([.78]*2, [1.84, 1.26], color=SUB, lw=AUX)
        label(ax, 3.78, 4.43, "除く点", color=SUB, size=24)
        label(ax, .82, .67, "DTM", color=TG, size=24, halo=0)
        label(ax, 3.78, .56, "周りから埋める", size=24, halo=0)
        ax.plot([3.78]*2, [.81, 1.07], lw=AUX, color=SUB)
    else:
        # 物の縁で上下に切り替わる部分には、観測点を置かない。
        surface = [(.30, ground)]
        for xs, ys in objects:
            surface.extend([(xs[0], ground), *zip(xs, ys), (xs[-1], ground)])
        surface.append((7.10, ground))
        ax.plot(*zip(*surface), color=TG, lw=AUX if mode == "surface" else MAIN*1.6,
                solid_joinstyle="round", zorder=5)
        label(ax, 5.66, 3.59, "DSM", size=24, color=TG)
        ax.plot([5.14, 4.48], [3.59, 3.43], color=SUB, lw=AUX)
        if mode == "surface":
            label(ax, 1.74, 2.02, "草", size=24)
            label(ax, 3.78, 4.43, "防風林", size=24)
            label(ax, 5.76, 2.82, "倉庫", size=24)
            label(ax, 3.78, .56, "点がない", size=24, halo=0)
            ax.plot([3.78]*2, [.81, 1.13], lw=AUX, color=SUB)
        else:
            ax.plot([.30, 7.10], [ground]*2, color=KN, lw=MAIN, zorder=6)
            label(ax, 5.76, .72, "DTM", size=24, color=KN, halo=0)
            ax.plot([2.33, trees[0] - .08], [top]*2, color=SUB, lw=AUX)
            dim_arrow(ax, (2.43, ground), (2.43, top), "10 m", LV,
                      offset=(-12, 0), size=24, ha="right")

    if mode != "height":
        for xs in bare:
            draw_points(ax, xs, [ground]*len(xs), size=8)
        for xs, ys in objects:
            dots = draw_points(ax, xs, ys, SUB if mode == "terrain" else TG, 8)
            if mode == "terrain":
                dots.set(markeredgecolor="white", markeredgewidth=.7)
    return fig


def surface_model():
    return _section("surface")


def terrain_model():
    return _section("terrain")


def tree_height():
    return _section("height")


def _laser(ax, source, hits, *, over_branches=False):
    for hit in hits:
        beam, = ax.plot(*zip(source, hit), color=LV, lw=AUX, zorder=4)
        if over_branches:
            beam.set_path_effects([effects.withStroke(linewidth=4, foreground="white")])
    draw_points(ax, *zip(*hits), size=9)


def leaf_returns():
    fig, ax = _canvas()
    ground, x = .91, 4.97
    draw_ground(ax, [.27, 2.32], [ground]*2, bottom=.24)
    draw_ground(ax, [2.82, 7.13], [ground]*2, bottom=.24)
    small = draw_open_tree(ax, 1.30, ground, .53)
    # 写真側は、同じ横位置で一番高い葉にだけ点を置く。
    for u in np.linspace(.42, 2.18, 15):
        tops = [v + np.sqrt(r*r - (u-c)**2) for c, v, r in small if abs(u-c) < r]
        if tops:
            draw_points(ax, [u], [max(tops)], size=7)
    label(ax, 1.30, 2.38, "写真", size=24)

    leaves = draw_open_tree(ax, x, ground)
    source = draw_uav(ax, x, ground + 2.80 + CAMERA_DROP, 1.)
    # 2本は葉の中心に向け、円の手前の交点で止める。
    hits = []
    for cx, cy, r in (leaves[0], leaves[5]):
        delta = np.array([cx, cy]) - source
        hits.append(source + delta * (1 - r / np.linalg.norm(delta)))
    hits.extend((x + slope*2.80, ground) for slope in (-.48, 0, .48))
    _laser(ax, source, hits, over_branches=True)
    label(ax, x, 4.48, "レーザ", size=24)
    label(ax, 3.15, 3.32, "葉で返る", size=24)
    ax.plot([3.90, hits[0][0] - .08], [3.28, hits[0][1] + .05], lw=AUX, color=SUB)
    label(ax, x, .55, "地面に届く", size=24, halo=0)
    return fig


def laser_platforms():
    fig, ax = _canvas("wide")
    centers = np.linspace(1.62, 10.48, 4)
    ground = 1.57
    for x, name in zip(centers, ("航空レーザ", "UAV レーザ", "車載（MMS）", "地上レーザ")):
        draw_ground(ax, [x - 1.34, x + 1.34], [ground]*2, bottom=.92)
        label(ax, x, .49, name, size=26)

    plane, drone, car, bank = centers
    draw_aircraft(ax, plane, 4.24, 1.52)
    _laser(ax, (plane + .15, 4.14), [(plane + dx, ground) for dx in np.linspace(-1.22, 1.22, 7)])
    source = draw_uav(ax, drone, 3.06, 1.02)
    draw_grass(ax, drone - 1.23, drone + 1.23, ground, .17)
    _laser(ax, source, [(drone + dx, ground + .17) for dx in np.linspace(-.84, .84, 5)])
    source = draw_mobile_scanner(ax, car, ground)
    ax.plot([car - 1.34, car + 1.34], [ground]*2, color=SUB, lw=MAIN*1.6)
    _laser(ax, source, [(car + sign*dx, ground) for sign in (-1, 1)
                        for dx in (.91, 1.08, 1.25)])
    source = draw_tripod_scanner(ax, bank - .83, ground, 1.45)
    _laser(ax, source, draw_channel(ax, bank, ground))
    return fig


def orthophoto():
    fig, ax = _canvas()
    y = 2.16
    # 同じ畦道を、左だけ丘の中心から外向きにずらす。
    for x, name, corrected in [(1.49, "元の写真", False), (5.91, "オルソ画像", True)]:
        label(ax, x, 4.18, name, size=24)
        draw_photo_frame(ax, x, y, 2.48, 3.10)
        ax.add_patch(Ellipse((x, y), 1.84, 2.12, fc=GROUND_FILL, lw=0, zorder=1.1))
        if corrected:
            ax.vlines(x + .31*np.arange(-3, 4), y - 1.55, y + 1.55,
                      colors="#B6BBC2", lw=AUX, zorder=1.2)
            ax.hlines(y + .31*np.arange(-4, 5), x - 1.24, x + 1.24,
                      colors="#B6BBC2", lw=AUX, zorder=1.2)
        for horizontal, offset in [(False, -.31), (False, .31), (True, .31)]:
            half = 1.24 if horizontal else 1.55
            t = np.linspace(-half, half, 201)
            u, v = np.full_like(t, offset), t
            if horizontal:
                u, v = v, u
            r2 = (u/.94)**2 + (v/1.10)**2
            scale = 1 if corrected else 1 + 1.40*np.exp(-3*r2)*np.maximum(0, 1 - r2/1.8)**2
            ax.plot(x + u*scale, y + v*scale, color=INK, lw=MAIN*1.5,
                    solid_capstyle="butt")
    label(ax, 3.70, 2.53, "高さで直す", size=24)
    dim_arrow(ax, (2.95, y), (4.45, y), "", SUB, style="->").set_mutation_scale(24)
    return fig


def earthwork():
    fig, ax = _canvas()
    design = 1.86
    x = np.linspace(.30, 7.10, 401)
    before = (2.44 + 1.36*np.exp(-((x - 2.14)/1.29)**2)
              - 1.22*np.exp(-((x - 4.52)/.84)**2)
              + .11*np.sin(5*x) + .06*np.sin(9*x))
    # 点列を同じ間隔でサンプルし、出来形の差は右の一か所だけ拡大する。
    samples = x[::16]
    i = 20
    after = (design + .075*np.sin(4*samples) + .045*np.cos(7*samples)
             - .94*np.exp(-((samples - samples[i])/.34)**2))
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
    dim_arrow(ax, (u, after[i] + .08), (u, design - .04), "差", ER,
              offset=(44, 0), size=24)
    return fig


FIGURES = {
    "11-43-fig": point_cloud,
    "11-44-fig": surface_model,
    "11-45-fig": terrain_model,
    "11-46-fig": tree_height,
    "11-47-fig": leaf_returns,
    "11-48-fig": laser_platforms,
    "11-49-fig": orthophoto,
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
