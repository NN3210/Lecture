"""GNSS 測量の模式図で共用する記号。縦横同縮尺の座標軸で使う。"""

import numpy as np
from matplotlib.patches import Circle, FancyBboxPatch, PathPatch, Polygon, Rectangle, Wedge
from matplotlib.path import Path
from matplotlib.transforms import Affine2D

from figlib import AUX, INK, KN, LV, MAIN, SUB, TG


IONOSPHERE = "#ECE6F6"
TROPOSPHERE = "#DCEEFB"


def draw_satellite(ax, x, y, size, color=KN, *, angle=0):
    """size は両翼端の間隔。反時計回りに angle 度回転し、アンテナ先端を返す。"""
    pose = Affine2D().scale(size).rotate_deg(angle).translate(x, y)
    transform = pose + ax.transData
    for left, bottom, width, height in [
        (-0.11, -0.11, 0.22, 0.22),
        (-0.50, -0.075, 0.34, 0.15),
        (0.16, -0.075, 0.34, 0.15),
    ]:
        ax.add_patch(Rectangle((left, bottom), width, height, transform=transform,
                               facecolor=color, linewidth=0, zorder=5))
    ax.plot([-0.18, 0.18], [0, 0], color=color, lw=AUX, transform=transform, zorder=4)
    ax.plot([0, 0], [-0.10, -0.23], color=color, lw=MAIN, transform=transform,
            solid_capstyle="round", zorder=5)
    return pose.transform((0, -0.23))


def _antenna(ax, x, y_top, height, color):
    theta = np.linspace(0, np.pi, 48)
    points = np.column_stack((x + 0.33 * height * np.cos(theta),
                              y_top - 0.15 * height + 0.15 * height * np.sin(theta)))
    ax.add_patch(Polygon(points, closed=True, facecolor=color, edgecolor=color,
                         lw=AUX, joinstyle="round", zorder=5))


def draw_receiver(ax, x, y_ground, height, color=TG, *, point=False):
    """三脚の受信機を描き、信号線をつなぐアンテナ上端を返す。"""
    top = y_ground + height
    joint = top - 0.24 * height
    ax.plot([x, x], [top - 0.12 * height, joint], color=INK, lw=MAIN, zorder=4)
    for dx in [-0.30 * height, 0, 0.30 * height]:
        ax.plot([x, x + dx], [joint, y_ground], color=INK, lw=MAIN,
                solid_capstyle="round", zorder=4)
    _antenna(ax, x, top, height, color)
    if point:
        ax.plot(x, y_ground, "o", ms=9, mfc=color, mec="white", mew=AUX, zorder=7)
    return x, top


def draw_rover(ax, x, y_ground, height, color=TG):
    """ポール式移動局を描き、アンテナ上端を返す。"""
    top = y_ground + height
    ax.plot([x, x], [y_ground, top - 0.12 * height], color=INK, lw=MAIN, zorder=4)
    _antenna(ax, x, top, height, color)
    return x, top


def draw_smartphone(ax, x, y, height):
    """中心が (x, y) のスマートフォン。"""
    width = 0.51 * height
    return ax.add_patch(FancyBboxPatch((x - width / 2, y - height / 2), width, height,
                                       boxstyle=f"round,pad=0,rounding_size={0.07 * height}",
                                       facecolor="white", edgecolor=INK, lw=MAIN, zorder=4))


def draw_handheld_phone(ax, x, y, height):
    """手首から親指にかけての輪郭を添え、端末の上端を返す。"""
    phone = draw_smartphone(ax, x, y, height)
    phone.set_edgecolor(TG)
    hand = np.array([[-0.49, -0.79], [-0.60, -0.50], [-0.60, 0.03],
                     [-0.53, 0.13], [-0.45, 0.11], [-0.26, -0.18],
                     [-0.16, -0.10]])
    ax.plot(x + height * hand[:, 0], y + height * hand[:, 1], color=SUB,
            lw=MAIN, solid_capstyle="round", solid_joinstyle="round", zorder=5)
    ax.plot(x + height * np.array([0.17, 0.26, 0.12]),
            y + height * np.array([-0.51, -0.55, -0.79]), color=SUB, lw=MAIN)
    return np.array([x, y + height / 2])


def draw_building(ax, x, y_ground, width, height):
    """底辺の中点を指定して、反射面になる建物を描く。"""
    return ax.add_patch(Rectangle((x - width / 2, y_ground), width, height,
                                  facecolor="#E5E7EB", edgecolor=INK, lw=MAIN, zorder=3))


def draw_clock(ax, x, y, r, minute_angle, rim_color=SUB):
    """針の角度は 12 時を 0 度として時計回り。"""
    ax.add_patch(Circle((x, y), r, facecolor="white", edgecolor=rim_color, lw=MAIN,
                        zorder=4))
    for dx, dy in [(0, 1), (1, 0), (0, -1), (-1, 0)]:
        ax.plot([x + r * 0.76 * dx, x + r * dx], [y + r * 0.76 * dy, y + r * dy],
                color=rim_color, lw=AUX, zorder=5)
    theta = np.deg2rad(minute_angle)
    ax.plot([x, x + 0.65 * r * np.sin(theta)], [y, y + 0.65 * r * np.cos(theta)],
            color=INK, lw=MAIN, solid_capstyle="round", zorder=5)


def draw_wave(ax, p0, p1, n_waves, color=LV, lw=MAIN, *, amplitude=None):
    """両端が節の正弦波。振幅はデータ座標で指定できる。"""
    delta = np.subtract(p1, p0)
    length = np.linalg.norm(delta)
    if length == 0 or n_waves <= 0:
        raise ValueError("波の長さと波数は正にしてください")
    normal = np.array([-delta[1], delta[0]]) / length
    if amplitude is None:
        amplitude = 0.16 * length / n_waves
    t = np.linspace(0, 1, int(np.ceil(48 * n_waves)) + 1)
    xy = p0 + np.outer(t, delta) + np.outer(amplitude * np.sin(2 * np.pi * n_waves * t), normal)
    return ax.plot(*xy.T, color=color, lw=lw, zorder=3)[0]


def draw_signal(ax, p0, p1, color=LV, style="-"):
    return ax.plot(*zip(p0, p1), color=color, ls=style, lw=MAIN, zorder=3)[0]


def draw_layer(ax, y0, y1, color):
    return ax.axhspan(y0, y1, facecolor=color, edgecolor="none", zorder=0)


def draw_earth_arc(ax, x, y, radius, theta0=0, theta1=180):
    """中心・半径と反時計回りの角度（度）で指定。円弧と弦の間を塗る。"""
    theta = np.deg2rad(np.linspace(theta0, theta1, 360))
    xs, ys = x + radius * np.cos(theta), y + radius * np.sin(theta)
    ax.fill(xs, ys, color="#D7EDE9", lw=0, zorder=0)
    return ax.plot(xs, ys, color=SUB, lw=MAIN, zorder=2)[0]


def draw_ruler(ax, ticks, bottom, height, margin):
    """両端の目盛の外に同じ余りを持つ白い物差し。"""
    left, right = ticks[0] - margin, ticks[-1] + margin
    ax.add_patch(Rectangle((left, bottom), right - left, height, fc="white",
                           ec=INK, lw=MAIN))
    ax.vlines(ticks, bottom + height * 0.36, bottom + height, color=INK, lw=AUX)


def draw_overbrace(ax, left, right, y, height):
    """上側の波かっこ。座標 y は左右の先端の高さ。"""
    mid = (left + right) / 2
    curl = min(height, (right - left) / 8)
    shelf = y + height / 2
    points = [(left, y), (left, shelf), (left + curl, shelf),
              (mid - curl, shelf), (mid, shelf), (mid, y + height),
              (mid, shelf), (mid + curl, shelf), (right - curl, shelf),
              (right, shelf), (right, y)]
    codes = [Path.MOVETO, Path.CURVE3, Path.CURVE3, Path.LINETO,
             Path.CURVE3, Path.CURVE3, Path.CURVE3, Path.CURVE3,
             Path.LINETO, Path.CURVE3, Path.CURVE3]
    ax.add_patch(PathPatch(Path(points, codes), fc="none", ec=SUB, lw=AUX))


def draw_reference_pillar(ax, x, floor, height):
    """電子基準点の金属柱と半球形のアンテナ。"""
    radius = 0.086 * height
    shoulder = floor + height - radius
    width = 0.105 * height
    ax.add_patch(Rectangle((x - width / 2, floor), width, shoulder - floor,
                           fc="#E5E7EB", ec=SUB, lw=MAIN))
    ax.add_patch(Wedge((x, shoulder), radius, 0, 180, fc=KN, ec=KN, lw=AUX))


def draw_standing_person(ax, x, floor, height):
    """電子基準点と高さを比べるための直立した人物。"""
    ax.add_patch(Circle((x, floor + 0.90 * height), 0.10 * height,
                        fc=SUB, ec="none"))
    outline = np.array([[-.09, .77], [.09, .77], [.14, .71], [.21, .45],
                        [.15, .42], [.09, .60], [.10, .40], [.10, 0],
                        [.035, 0], [0, .34], [-.035, 0], [-.10, 0],
                        [-.10, .40], [-.09, .60], [-.15, .42], [-.21, .45],
                        [-.14, .71]])
    ax.add_patch(Polygon(outline * height + [x, floor], fc=SUB, ec="none"))


def draw_tractor(ax, x, y, length):
    """右向きのトラクタを平面で描く。後輪を大きくし、橙の車体に運転席を置く。"""
    pose = Affine2D().scale(length).translate(x, y) + ax.transData
    for left, width, outer, inner in [(-.47, .35, .36, .17), (.22, .23, .29, .14)]:
        for bottom in [-outer, inner]:
            ax.add_patch(FancyBboxPatch(
                (left, bottom), width, outer - inner, transform=pose,
                boxstyle="round,pad=0,rounding_size=0.04", fc=INK, lw=0, zorder=5))
    ax.add_patch(FancyBboxPatch((-.41, -.19), .88, .38, transform=pose,
                                boxstyle="round,pad=0,rounding_size=0.06",
                                fc=TG, lw=0, zorder=6))
    ax.add_patch(Rectangle((-.33, -.17), .32, .34, transform=pose,
                           fc="white", ec=TG, lw=MAIN, zorder=7))


def draw_bulldozer(ax, x, floor, scale):
    """右向きの履帯式ブルドーザ。アンテナ上端と刃先の位置を返す。"""
    pose = Affine2D().scale(scale).translate(x, floor)
    transform = pose + ax.transData
    ax.add_patch(FancyBboxPatch((0, 0), 1.72, .38, transform=transform,
                                boxstyle="round,pad=0,rounding_size=0.19",
                                fc=INK, lw=0, zorder=5))
    ax.plot([.21, 1.50], [.19, .19], color="white", lw=MAIN,
            solid_capstyle="round", transform=transform, zorder=6)
    body = [(.14, .37), (.14, .76), (.34, .76), (.34, 1.30), (.96, 1.30),
            (1.08, .81), (1.56, .74), (1.63, .44), (1.52, .37)]
    ax.add_patch(Polygon(body, transform=transform, fc=INK, lw=0, zorder=5))
    ax.add_patch(Polygon([(.44, .82), (.44, 1.21), (.88, 1.21), (.98, .82)],
                         transform=transform, fc="white", lw=0, zorder=6))
    ax.plot([1.43, 2.02], [.47, .23], color=INK, lw=MAIN * 2,
            transform=transform, zorder=4)
    blade = [(1.96, .73), (2.09, .75), (2.06, .36), (2.21, .02), (2.02, .08),
             (1.91, .33)]
    ax.add_patch(Polygon(blade, transform=transform, fc=INK, lw=0, zorder=5))
    ax.plot([.64, .64], [1.30, 1.62], color=TG, lw=MAIN, transform=transform)
    antenna = pose.transform((.64, 1.69))
    _antenna(ax, *antenna, .60 * scale, TG)
    tip = pose.transform((2.21, .02))
    ax.plot(*tip, "o", ms=8, color=TG, zorder=7)
    return antenna, tip
