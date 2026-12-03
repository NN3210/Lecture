"""第7回の器械の拡大図と、見本 07-23 と同じ路線の地形。"""

import numpy as np
from matplotlib.patches import Circle, Polygon, Rectangle
from matplotlib.transforms import Affine2D

from figlib import AUX, ER, INK, MAIN, SUB, draw_level


# 07-23 の標高、後視、器械の据付位置。部分図も同じ地形から切り出す。
STATIONS = np.array([1.0, 4.28, 7.60, 10.95])
HEIGHTS = np.array([10.000, 10.635, 11.770, 11.132])
CENTERS = (STATIONS[:-1] + STATIONS[1:]) / 2
SIGHTS = HEIGHTS[:-1] + [1.582, 1.763, 0.854]
FLOORS = (HEIGHTS[:-1] + HEIGHTS[1:]) / 2 - 0.10
PROFILE_X = np.r_[0.10, np.column_stack([STATIONS[:-1], CENTERS]).ravel(),
                  STATIONS[-1], 11.90]
PROFILE_Y = np.r_[9.96, np.column_stack([HEIGHTS[:-1], FLOORS]).ravel(),
                  HEIGHTS[-1], 11.06]


def ground_height(x):
    return np.interp(x, PROFILE_X, PROFILE_Y)


def leader(ax, *vertices):
    ax.plot(*zip(*vertices), lw=AUX, color=SUB, solid_capstyle="round", zorder=6)


def cutaway(ax, x, y, angle):
    """筒だけを傾け、吊り点から糸とプリズムを重力の方向に配置する。"""
    rotation = Affine2D().rotate_deg_around(x, y, angle)
    transform = rotation + ax.transData
    for left, bottom, width, height, face, edge in [
        (-1.60, -0.53, 3.20, 1.06, INK, INK),
        (-1.45, -0.43, 2.90, 0.86, "white", INK),
        (-1.69, -0.37, 0.11, 0.74, SUB, INK),
        (1.59, -0.57, 0.13, 1.14, SUB, INK),
    ]:
        ax.add_patch(Rectangle((x + left, y + bottom), width, height,
                               fc=face, ec=edge, lw=AUX, transform=transform, zorder=4))
    px, top = rotation.transform((x + 0.16, y + 0.43))
    py = top - 0.32
    ax.plot([px, px], [top, py], color=SUB, lw=AUX, zorder=6)
    ax.plot(px, top, "o", ms=4, color=INK, zorder=6)
    ax.add_patch(Polygon([(px - 0.24, py), (px + 0.24, py),
                          (px + 0.12, py - 0.22), (px - 0.12, py - 0.22)],
                         fc="#D1D5DB", ec=INK, lw=AUX, zorder=5))
    return px, py - 0.11


def tripod_head(ax, x, floor, angle):
    """見本の望遠鏡と三脚に、脚頭とその上の整準ねじを側面から描き足す。"""
    sight = floor + 2.00
    joint = sight - 0.32
    rotation = Affine2D().rotate_deg_around(x, joint, angle)
    transform = rotation + ax.transData
    # 傾けた後も3本の脚が地表面に着くよう、回転前の地表面を逆算する。
    theta = np.deg2rad(angle)
    def foot(t):
        return joint + (floor - joint - np.sin(theta) * (t - x)) / np.cos(theta)

    old_lines, old_patches = len(ax.lines), len(ax.patches)
    draw_level(ax, x, floor, sight, width=1.65, terrain=foot)
    for artist in [*ax.lines[old_lines:], *ax.patches[old_patches:]]:
        artist.set_transform(transform)
    head_y = joint - 0.23
    ax.add_patch(Rectangle((x - 0.44, head_y - 0.04), 0.88, 0.08,
                           fc=INK, ec=INK, lw=AUX, transform=transform, zorder=5))
    for dx in (-0.26, 0.26):
        ax.add_patch(Rectangle((x + dx - 0.045, head_y + 0.04), 0.09, 0.18,
                               fc=SUB, ec=INK, lw=AUX, transform=transform, zorder=5))
        ax.add_patch(Rectangle((x + dx - 0.105, head_y + 0.12), 0.21, 0.05,
                               fc=INK, ec=INK, lw=AUX, transform=transform, zorder=5))
    return rotation.transform((x + 0.43, head_y)), rotation.transform((x + 0.36, head_y + 0.15))


def bubble_vial(ax, x, y, centered):
    # 淡い面が気泡管の外形。内側に刻む目標の輪は一つだけ。
    ax.add_patch(Circle((x, y), 0.70, fc="#E5E7EB", ec="none", zorder=4))
    ax.add_patch(Circle((x, y), 0.265, fc="none", ec=SUB, lw=AUX, zorder=4))
    dx, dy = (0, 0) if centered else (-0.47, 0.15)
    bubble = (x + dx, y + dy)
    ax.add_patch(Circle(bubble, 0.103, ec=INK, fc="white", lw=AUX, zorder=5))
    if not centered:
        for sign in (-1, 1):
            ax.plot([x + 0.85, x + 1.10], [y - sign * 0.125, y + sign * 0.125],
                    color=ER, lw=MAIN, solid_capstyle="round")
    return bubble
