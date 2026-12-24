"""第11回の作図部品。縦横同縮尺のデータ座標を使い、線幅は pt で固定する。"""

import numpy as np
from matplotlib.patches import Circle, Polygon, Rectangle
from matplotlib.transforms import Affine2D

from figlib import (AUX, ER, GROUND_FILL, INK, KN, LV, MAIN, SUB, TG,
                    dim_arrow)

PALE_BLUE, PALE_ORANGE, PALE_GREEN = "#E3EEF8", "#FBE9DD", "#E3F1E5"
SEA, LEAVES, WALL = "#DCEEFB", "#7FB08A", "#E5E7EB"
ALTITUDE, TREE_HEIGHT, BASELINE = 60, 10, 12  # m
CAMERA_DROP = .19  # 胴体中心からカメラ下端までの距離 / 機体全幅


def projected_offset(distance, height=TREE_HEIGHT, altitude=ALTITUDE):
    """真下から根元までの距離を、同じ縮尺でのてっぺんの投影距離に換算する。"""
    return distance * altitude / (altitude - height)


def photo_tree_positions(x, y, side):
    """11-15・16 共通。正方形写真の中心と一辺から根元とてっぺんの座標を返す。"""
    d = .35 * side
    t = projected_offset(d)
    return (x + d, y + d), (x + t, y + t)


def draw_uav(ax, x, y, size, tilt=0):
    """胴体中心、プロペラ両端の幅、反時計回りの角度（度）を指定。カメラ下端を返す。"""
    pose = Affine2D().scale(size).rotate_deg(tilt).translate(x, y)
    transform = pose + ax.transData
    for left, bottom, w, h in [(-.17, -.065, .34, .13), (-.065, -CAMERA_DROP, .13, .10)]:
        ax.add_patch(Rectangle((left, bottom), w, h, fc=INK, lw=0,
                               transform=transform, zorder=5))
    for sign in (-1, 1):
        ax.plot([sign * .14, sign * .36, sign * .36], [0, .055, .14],
                color=INK, lw=MAIN, transform=transform, zorder=5)
        ax.plot([sign * .22, sign * .50], [.14, .14], color=INK, lw=MAIN,
                solid_capstyle="round", transform=transform, zorder=5)
    return pose.transform((0, -CAMERA_DROP))


def draw_uav_top(ax, x, y, size):
    """平面図の機体。size は全幅。"""
    ax.add_patch(Circle((x, y), .19 * size, fc=INK, lw=0, zorder=5))
    for i in (-1, 1):
        for j in (-1, 1):
            u, v = x + i * .39 * size, y + j * .39 * size
            ax.plot([x, u], [y, v], color=INK, lw=MAIN, zorder=5)
            ax.add_patch(Circle((u, v), .11 * size, fc=INK, lw=0, zorder=5))


def draw_lens(ax, x, y, r):
    return ax.add_patch(Circle((x, y), r, fc=KN, lw=0, zorder=7))


def draw_camera(ax, x, y, width, color=INK):
    """正面から見たカメラの記号。レンズ中心を (x, y) に置く。"""
    transform = Affine2D().scale(width).translate(x, y) + ax.transData
    outline = [(-.5, -.30), (-.5, .27), (-.24, .27), (-.16, .40),
               (.16, .40), (.24, .27), (.5, .27), (.5, -.30)]
    for shape in (Polygon(outline), Circle((0, 0), .16)):
        shape.set(transform=transform, fc="white", ec=color, lw=MAIN,
                  joinstyle="round", zorder=5)
        ax.add_patch(shape)


def cloud_tree(x, y, height, rows=7):
    """点群の木。根元を基準に、幹と三角形の樹冠の点列を返す。"""
    points = [(x, y + height * t) for t in (.10, .20)]
    for i, t in enumerate(np.linspace(1, .30, rows)):
        points.extend((x + height * .27 * j / (rows - 1), y + height * t)
                      for j in range(-i, i + 1, 2))
    return np.array(points)


def draw_view(ax, apex, x_left, x_right, y_ground, fill=PALE_ORANGE):
    """撮影範囲。撮像面側を描く場合は上辺の高さを y_ground に渡す。"""
    ends = [(x_left, y_ground), apex, (x_right, y_ground)]
    ax.add_patch(Polygon(ends, fc=fill, lw=0, zorder=1))
    ax.plot(*zip(*ends), color=LV, lw=MAIN, solid_capstyle="butt", zorder=3)


def draw_tree(ax, x, y_ground, height, width):
    """地面から先端までが height。先端の座標を返す。"""
    top = (x, y_ground + height)
    base = y_ground + .31 * height
    ax.plot([x, x], [y_ground, base], color=INK, lw=MAIN,
            solid_capstyle="butt", zorder=3)
    ax.add_patch(Polygon([(x - width / 2, base), top, (x + width / 2, base)],
                         fc=LEAVES, lw=0, zorder=4))
    return top


def draw_shed(ax, x, y_ground, width, height):
    """屋根の頂点までを高さとする。"""
    left, right = x - width / 2, x + width / 2
    eaves = y_ground + .8 * height
    ax.add_patch(Rectangle((left, y_ground), width, eaves - y_ground,
                           fc=WALL, lw=0, zorder=3))
    ax.add_patch(Polygon([(left, eaves), (x, y_ground + height), (right, eaves)],
                         fc=SUB, lw=0, zorder=4))


def draw_grass(ax, x0, x1, y_ground, height):
    n = max(2, 1 + round(2 * abs(x1 - x0) / height))
    ax.vlines(np.linspace(x0, x1, n), y_ground, y_ground + height,
              colors=LEAVES, lw=MAIN, zorder=3)


def draw_photo_frame(ax, x, y, w, h, *, cross=False):
    """中心を (x, y) として写真を描く。"""
    ax.add_patch(Rectangle((x - w / 2, y - h / 2), w, h, fc="white",
                           ec=INK, lw=AUX, zorder=1))
    if cross:
        d = .04 * min(w, h)
        ax.plot([x - d, x + d], [y, y], color=INK, lw=MAIN)
        ax.plot([x, x], [y - d, y + d], color=INK, lw=MAIN)


def draw_gcp(ax, x, y, size):
    """標定点。一辺を指定。"""
    return ax.add_patch(Rectangle((x - size / 2, y - size / 2), size, size,
                                  fc=KN, lw=0, zorder=6))


def draw_check(ax, x, y, size):
    """検証点。直径を指定。"""
    return ax.add_patch(Circle((x, y), size / 2, fc="white", ec=ER, lw=MAIN, zorder=6))


# 11-27・36・40 の side 枠で共用。畑の左下と 1 m あたりのインチ数。
FIELD_X, FIELD_Y, FIELD_SCALE = 2.49, 1.02, .020


def field_xy(east, north):
    """畑の左下を原点とする m 座標を図の座標に変換する。"""
    return FIELD_X + east * FIELD_SCALE, FIELD_Y + north * FIELD_SCALE


def draw_field(ax, *, dimensions=True):
    """200 m × 150 m の畑。寸法補助線は畑の辺に合わせる。"""
    x0, y0 = field_xy(0, 0)
    x1, y1 = field_xy(200, 150)
    ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc=GROUND_FILL, lw=0, zorder=0))
    if dimensions:
        left, bottom = x0 - .48, y0 - .44
        for x in (x0, x1):
            ax.plot([x, x], [bottom - .10, bottom + .18], color=SUB, lw=AUX)
        for y in (y0, y1):
            ax.plot([left - .10, left + .20], [y, y], color=SUB, lw=AUX)
        dim_arrow(ax, (x0, bottom), (x1, bottom), "200 m", offset=(0, -17), size=24)
        dim_arrow(ax, (left, y0), (left, y1), "150 m", offset=(-12, 0),
                  ha="right", size=24)


def draw_field_gcps(ax):
    """畑の外側 8 点と内側 1 点を描き、外周の点列と中心を返す。"""
    cx, cy = field_xy(100, 75)
    x0, y0 = FIELD_X - .18, FIELD_Y - .18
    x1, y1 = 2 * cx - x0, 2 * cy - y0
    outer = [(x0, y0), (cx, y0), (x1, y0), (x1, cy),
             (x1, y1), (cx, y1), (x0, y1), (x0, cy)]
    ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False,
                           ec=KN, lw=AUX, linestyle=(0, (5, 4)), zorder=2))
    for x, y in outer + [(cx, cy)]:
        draw_gcp(ax, x, y, .16)
    return outer, (cx, cy)


def draw_field_gcps_11(ax):
    """11-36・40 共通。畑から5 m離した外周10点と中心1点を描き、分割座標を返す。"""
    xs, ys = field_xy(np.linspace(-5, 205, 4), np.linspace(-5, 155, 3))
    ax.add_patch(Rectangle((xs[0], ys[0]), np.ptp(xs), np.ptp(ys), fill=False,
                           ec=KN, lw=AUX, linestyle=(0, (5, 4)), zorder=2))
    for y in (ys[0], ys[-1]):
        for x in xs:
            draw_gcp(ax, x, y, .16)
    for x in (xs[0], xs[-1]):
        draw_gcp(ax, x, ys[1], .16)
    draw_gcp(ax, *field_xy(100, 75), .16)
    return xs, ys


def draw_points(ax, xs, ys, color=TG, size=5):
    """点群。size は丸の直径（pt）。"""
    return ax.plot(xs, ys, "o", ms=size, mfc=color, mew=0, zorder=6)[0]


# 11-15・16・19・20 の模式図。木の高さを対地高度の約 1/3 に拡大する。
TREE_FRACTION = 1 / 3


def draw_relief_photo(ax, x, y):
    """11-15・16 の正方形写真。写真の中心、根元、てっぺんを返す。"""
    side = 3.38
    draw_photo_frame(ax, x, y, side, side, cross=True)
    center = np.array([x, y])
    distance = .25 * side
    root = center + distance
    tip = center + projected_offset(distance, TREE_FRACTION, 1)
    ax.plot(*zip(center, tip + .26), color=SUB, lw=AUX, ls=(0, (4, 3)), zorder=1.5)
    ax.plot(*zip(root, tip), color=LV, lw=MAIN * 2.4)
    for point, color in [(root, INK), (tip, TG)]:
        draw_points(ax, [point[0]], [point[1]], color, 15)
    return center, root, tip


STEREO_GAP = 3.66  # 断面の撮影位置の間隔（図上のインチ）


def draw_stereo_photo(ax, x, y, *, left):
    """11-19・20 で同じ断面を投影し、写真内の根元とてっぺんの横座標を返す。"""
    draw_photo_frame(ax, x, y, 3.28, .80)
    # 木は2機の中間。地面での水平距離を写真では半分に縮める。
    distance = (1 if left else -1) * STEREO_GAP / 2 * .5
    root = x + distance
    tip = x + projected_offset(distance, TREE_FRACTION, 1)
    draw_points(ax, [root], [y], INK, 14)
    draw_points(ax, [tip], [y], TG, 14)
    return root, tip


def draw_aircraft(ax, x, y, size):
    """右を向く航空機の側面。size は全長。"""
    transform = Affine2D().scale(size).translate(x, y) + ax.transData
    body = [(-.5, .22), (-.41, .22), (-.29, .06), (.32, .06), (.40, .04),
            (.5, -.035), (.44, -.075), (.08, -.075), (-.18, -.26),
            (-.29, -.26), (-.13, -.075), (-.38, -.04)]
    ax.add_patch(Polygon(body, fc=INK, lw=0, transform=transform, zorder=5))


def draw_car(ax, x, y, size):
    """右を向く車。y は路面、size は全長。"""
    transform = Affine2D().scale(size).translate(x, y) + ax.transData
    body = [(-.5, .11), (-.5, .26), (-.39, .28), (-.28, .43), (.13, .43),
            (.29, .27), (.47, .23), (.5, .11)]
    ax.add_patch(Polygon(body, fc=INK, lw=0, transform=transform, zorder=5))
    for dx in (-.3, .3):
        ax.add_patch(Circle((dx, .09), .09, fc=INK, lw=0, transform=transform, zorder=5))


def draw_tripod_scanner(ax, x, y, size):
    """地上レーザスキャナ。y は地面、size は全高。装置の中心を返す。"""
    for dx in (-.30, 0, .30):
        ax.plot([x, x + dx * size], [y + .68 * size, y], color=INK,
                lw=MAIN, solid_capstyle="round", zorder=4)
    ax.add_patch(Rectangle((x - .14 * size, y + .66 * size), .28 * size,
                           .34 * size, fc=INK, lw=0, zorder=5))
    return x, y + .83 * size


def draw_open_tree(ax, x, ground, scale=1):
    """11-47 の比較用。葉の間を3方向に空け、樹冠の各円の中心と半径を返す。"""
    trunk = x - .31 * scale
    fork = ground + .62 * scale
    ax.plot([trunk, trunk], [ground, fork], color=INK, lw=MAIN, zorder=2)
    leaves = []
    for sign in (-1, 1):
        for slope, depth, radius in [(.24, 1.10, .19), (.24, 1.42, .255),
                                     (.24, 1.82, .34), (.72, 1.70, .265),
                                     (.72, 1.99, .31)]:
            cx = x + sign * slope * depth * scale
            cy = ground + (2.80 - depth) * scale
            if depth in (1.82, 1.99):
                ax.plot([trunk, cx], [fork, cy], color=INK, lw=MAIN, zorder=2)
            ax.add_patch(Circle((cx, cy), radius * scale, fc=LEAVES, lw=0, zorder=3))
            leaves.append((cx, cy, radius * scale))
    return leaves


def draw_mobile_scanner(ax, x, ground):
    """車の屋根の測距装置。光線の始点を返す。"""
    draw_car(ax, x, ground, 1.16)
    ax.plot([x, x], [ground + .48, ground + .94], lw=MAIN*1.6, color=INK)
    ax.add_patch(Rectangle((x - .13, ground + .88), .26, .25, fc=INK, lw=0, zorder=5))
    return x, ground + 1.01


def draw_channel(ax, x, ground):
    """水路の横断面。左側の三脚から見通せる縁・底・対岸の点を返す。"""
    left, right = x - .18, x + 1.08
    bottom = ground - .45
    ax.add_patch(Rectangle((left - .10, bottom - .10), right - left + .20, .55,
                           fc=WALL, lw=0, zorder=2.1))
    ax.add_patch(Rectangle((left, bottom), right - left, .48, fc="white", lw=0,
                           zorder=2.2))
    ax.plot([left - .10, left, left, right, right, right + .10],
            [ground, ground, bottom, bottom, ground, ground],
            color=SUB, lw=MAIN, zorder=3)
    return [(left, ground), (x + .22, bottom), (x + .52, bottom),
            (x + .82, bottom), (right, bottom + .12), (right, ground)]
