"""第9回「衛星で測る」「誤差の正体」の図。引数で図 ID を選べる。"""

import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Arc, Circle, Wedge

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from figlib import (AUX, BOXES, ER, INK, KN, LV, MAIN, SUB, TG, angle_arc,
                    dim_arrow, draw_ground, draw_point, label, new_figure, save)
from parts_gnss import (IONOSPHERE, TROPOSPHERE, draw_building, draw_clock,
                        draw_earth_arc, draw_layer, draw_receiver,
                        draw_satellite, draw_signal, draw_smartphone)

DECK = Path(__file__).resolve().parents[3] / "materials/slides/第09回_GNSS測量"
SAT_SIZE = 1.08
TRIPOD_HEIGHT = 0.74
BUILDING_WIDTH, BUILDING_HEIGHT = 0.86, 1.75
DASH = (0, (3, 2))


def canvas(box):
    fig, ax = new_figure(box, aspect="equal")
    w, h = BOXES[box]
    pad = 0.24 if box != "col2" else 0.14
    ax.set_position((pad / w, pad / h, 1 - 2 * pad / w, 1 - 2 * pad / h))
    ax.set(xlim=(pad, w - pad), ylim=(pad, h - pad))
    return fig, ax


def caption(ax, x, y, text, color=INK, **kwargs):
    return label(ax, x, y, text, color=color, size=24, halo=0, **kwargs)


def leader(ax, start, end):
    ax.plot(*zip(start, end), color=SUB, lw=AUX, zorder=4)


def direction(degrees):
    angle = np.deg2rad(degrees)
    return np.array([np.cos(angle), np.sin(angle)])


def satellite_at_tip(ax, tip, size=SAT_SIZE, angle=0):
    """縮尺や入射角で決めた信号の端点に、衛星のアンテナを合わせる。"""
    body = tip - 0.23 * size * direction(angle - 90)
    return draw_satellite(ax, *body, size, angle=angle)


def earth_distance():
    fig, ax = canvas("wide")
    center, radius = np.array([1.42, 0.79]), 2.44
    radial, normal = direction(18), direction(108)
    receiver = center + radius * radial
    satellite = receiver + radius * (20200 / 6370) * radial
    draw_earth_arc(ax, *center, radius, 0, 360)
    draw_signal(ax, receiver, satellite)
    satellite_at_tip(ax, satellite, 1.24, -12)
    draw_point(ax, *receiver, "target", size=12)
    dim_arrow(ax, center, receiver - 0.08 * radial, "", SUB)
    offset = 0.30 * normal
    dim_arrow(ax, receiver + offset, satellite + offset - 0.18 * radial, "", SUB)
    midpoint = (receiver + satellite) / 2 + 0.61 * normal
    caption(ax, *midpoint, "約 20,200 km", SUB, rotation=18)
    caption(ax, 2.00, 1.48, "半径 約 6,370 km", SUB, rotation=18)
    caption(ax, 1.10, 2.31, "地球")
    caption(ax, 4.62, 1.08, "受信機", TG)
    caption(ax, 10.04, 4.42, "衛星", KN)
    return fig


def broadcast():
    fig, ax = canvas("side")
    floor = 0.54
    draw_ground(ax, ax.get_xlim(), [floor, floor])
    start = draw_satellite(ax, 3.65, 4.21, SAT_SIZE)
    phone = draw_smartphone(ax, 5.98, 1.15, 0.74)
    phone.set(facecolor="#FBE7DC", edgecolor=TG)
    ends = [draw_receiver(ax, 1.38, floor, 0.85),
            (5.98, phone.get_y() + phone.get_height())]
    for end in ends:
        dim_arrow(ax, start, end, "", LV, style="->")
    for r in (0.40, 0.69, 0.98):
        ax.add_patch(Arc(start, 2*r, 2*r, theta1=245, theta2=295,
                         color=LV, lw=MAIN))
    caption(ax, 4.36, 4.22, "衛星", KN, ha="left")
    caption(ax, 3.65, 2.64, "位置と時刻")
    caption(ax, 2.31, 2.64, "電波", LV, ha="right")
    caption(ax, 1.91, 0.96, "受信機", TG, ha="left")
    return fig


def intersecting_ranges():
    fig, ax = canvas("wide")
    r = 0.80
    for count, (x, description) in enumerate(zip(
            (1.99, 6.05, 10.11), ("円の上のどこか", "候補は 2 点", "1 点に決まる")), 1):
        solution = np.array([x, 2.74])
        centers = [solution + r * direction(a) for a in (210, 330, 90)]
        if count == 1:
            centers = [np.array([x, centers[0][1]])]
        for center in centers[:count]:
            ax.add_patch(Circle(center, r, fill=False, ec=LV, lw=MAIN))
            draw_point(ax, *center, "known", size=10)
        if count == 1:
            candidates = [centers[0] + r * direction(a) for a in (35, 146, 238, 310)]
        elif count == 2:
            candidates = [solution, solution - [0, r]]
        else:
            candidates = [solution]
        for point in candidates:
            draw_point(ax, *point, "target", size=14 if count == 3 else 10)
        caption(ax, x, 0.95, f"距離 {count} つ")
        caption(ax, x, 0.45, description, TG)
    return fig


def clock_faces():
    fig, ax = canvas("half")
    x, r = 2.62, 0.69
    for y, angle, color, name in [(3.52, 0, KN, "原子時計"),
                                  (1.36, 20, TG, "水晶時計")]:
        draw_clock(ax, x, y, r, angle, color)
        caption(ax, 3.55, y, name, ha="left")
    draw_satellite(ax, 1.00, 3.54, 1.22, angle=14)
    draw_receiver(ax, 1.00, 0.80, 1.06)
    ax.add_patch(Wedge((x, 1.36), 0.65*r, 70, 90, fc=ER, lw=0, zorder=4.5))
    caption(ax, 3.37, 2.33, "ずれ", ER)
    leader(ax, (3.10, 2.17), (2.72, 1.86))
    return fig


def lower_intersection(c1, r1, c2, r2):
    """2 円の交点のうち下側（衛星より受信機に近い側）を返す。"""
    delta = c2 - c1
    d = np.linalg.norm(delta)
    u = delta / d
    along = (r1**2 - r2**2 + d*d) / (2*d)
    perp = np.array([-u[1], u[0]])
    foot = c1 + along * u
    height = np.sqrt(r1**2 - along**2)
    return min((foot + height * perp, foot - height * perp), key=lambda p: p[1])


def range_arc(center, radius, start, end, extension=0):
    """指定した2方向の間の短い円弧。両端を弧長 extension だけ延長する。"""
    a, b = [np.arctan2(*(p - center)[::-1]) for p in (start, end)]
    span = (b - a + np.pi) % (2*np.pi) - np.pi
    extra = np.sign(span) * extension / radius
    t = np.linspace(a - extra, a + span + extra, 100)
    return center + radius * np.column_stack((np.cos(t), np.sin(t)))


def clock_correction():
    fig, ax = canvas("side")
    ax.set_ylim(np.asarray(ax.get_ylim()) + 0.52)
    caption(ax, 3.70, 4.99, "平面の例: 衛星 3 機", SUB)
    centers = np.array([[-1.26, 2.94], [0, 3.98], [1.26, 2.94]])
    solution = np.array([0, 2.53])
    exact = np.linalg.norm(centers - solution, axis=1)
    bias = 0.50
    biased = exact + bias
    vertices = [lower_intersection(centers[i], biased[i], centers[(i+1) % 3],
                                   biased[(i+1) % 3]) for i in range(3)]
    left, right = 1.76, 5.62
    boundary = []
    for i, center in enumerate(centers):
        for shift in (left, right):
            draw_point(ax, *(center + [shift, 0]), "known", size=10)
        boundary.extend(range_arc(center, biased[i], vertices[i-1], vertices[i]))
        xy = range_arc(center, biased[i], vertices[i-1], vertices[i], 0.32)
        ax.plot(xy[:, 0] + left, xy[:, 1], color=ER, lw=MAIN+0.35, ls=DASH)
        # 補正後は同じ交点を中心として、各円の短い範囲だけを表示。
        v = solution - center
        tangent = np.array([-v[1], v[0]]) / exact[i]
        arm_a = 0.43 if tangent[1] < -0.5 else 0.95
        arm_b = 0.43 if tangent[1] > 0.5 else 0.95
        xy = range_arc(center, exact[i], solution - arm_a*tangent, solution + arm_b*tangent)
        ax.plot(xy[:, 0] + right, xy[:, 1], color=LV, lw=MAIN+0.35)
    boundary = np.asarray(boundary)
    ax.fill(boundary[:, 0] + left, boundary[:, 1], color="#F6DBE6", lw=0)
    draw_point(ax, right, solution[1], "target", size=13)
    center = centers[1] + [right, 0]
    before = range_arc(center, biased[1], center + direction(-80), center + direction(-59))
    ax.plot(*before.T, color=ER, lw=MAIN, ls=DASH)
    u = direction(-71)
    dim_arrow(ax, center + exact[1]*u, center + biased[1]*u, "", ER)
    caption(ax, left, 4.46, "測った距離の円", ER)
    caption(ax, right, 4.46, "同じ量だけ縮める", LV)
    caption(ax, left, 1.03, "すき間", ER)
    leader(ax, (left+0.12, 1.28), (left+0.02, 1.83))
    caption(ax, right-0.68, 3.25, "位置", TG)
    leader(ax, (right-0.55, 3.03), (right-0.09, 2.64))
    caption(ax, right, 1.03, "時計のずれの分", ER)
    leader(ax, (right+0.69, 1.30), (right+0.67, 2.06))
    return fig


def zenith_satellite():
    fig, ax = canvas("side")
    floor, rx = 0.52, 3.08
    draw_ground(ax, ax.get_xlim(), [floor, floor])
    draw_building(ax, 1.01, floor, 1.24, 2.15)
    draw_building(ax, 5.09, floor, 1.00, 2.04)
    end = np.asarray(draw_receiver(ax, rx, floor, TRIPOD_HEIGHT))
    high = draw_satellite(ax, rx, 4.22, SAT_SIZE)
    low = draw_satellite(ax, 6.54, 2.98, 1.02, SUB, angle=-12)
    draw_signal(ax, high, end)
    wall_x = 5.59
    hit = end + (low - end) * ((wall_x-rx) / (low[0]-rx))
    draw_signal(ax, low, hit, SUB)
    ax.plot(*hit, marker="x", color=ER, ms=14, mew=MAIN+0.7, zorder=6)
    caption(ax, 3.83, 4.23, "みちびき", KN, ha="left")
    caption(ax, 6.15, 3.59, "低い衛星", SUB)
    caption(ax, 1.03, 3.02, "建物", SUB)
    caption(ax, rx+0.40, 0.88, "受信機", TG, ha="left")
    caption(ax, 6.42, 1.60, "遮られる", ER)
    leader(ax, (6.09, 1.94), hit + [0.10, -0.09])
    return fig


def standalone_fix():
    fig, ax = canvas("half")
    center, r = np.array([2.65, 2.57]), 1.49
    ax.add_patch(Circle(center, r, fill=False, ec=SUB, ls=DASH, lw=MAIN))
    # 2 本の読み取り線の両脇に余白を取りつつ、円の内外に観測点を配置。
    rings = [(0.32, (20, 129, 275)), (0.57, (13, 89, 155, 190, 254, 298)),
             (0.82, (2, 36, 99, 141, 178, 206, 257, 314)),
             (1.04, (20, 88, 121, 165, 199, 247, 293, 332))]
    for j, (fraction, angles) in enumerate(rings):
        for k, angle in enumerate(angles):
            rho = fraction + 0.065 * np.sin(5*k + 2*j)
            xy = center + r * rho * direction(angle)
            draw_point(ax, *xy, "target", size=8.5)
    for unit in (direction(0), direction(90)):
        ax.plot(*zip(center-0.18*unit, center+0.18*unit), color=KN, lw=MAIN)
    u = direction(60)
    dim_arrow(ax, center + 0.07*u, center + r*u, "", SUB)
    draw_point(ax, *center, "known", size=10)
    caption(ax, 3.92, 4.31, "約 10 m", SUB)
    leader(ax, center + 0.20*direction(225), (1.35, 1.27))
    caption(ax, 1.34, 0.95, "本当の位置", KN)
    return fig


def atmosphere(ax, x0, x1, floor, tropo_top, iono_bottom):
    """対流圏を地表から描き、上空の電離層との間を空ける。"""
    xmin, xmax = ax.get_xlim()
    layers = []
    for bottom, top, color, name in [(floor, tropo_top, TROPOSPHERE, "対流圏"),
                                     (iono_bottom, iono_bottom + 0.22, IONOSPHERE, "電離層")]:
        patch = draw_layer(ax, bottom, top, color)
        patch.set_x((x0 - xmin) / (xmax - xmin))
        patch.set_width((x1 - x0) / (xmax - xmin))
        caption(ax, x0 - 0.15, (bottom + top) / 2, name, SUB, ha="right")
        layers.append((bottom, top))
    return layers


def error_locations():
    fig, ax = canvas("wide")
    floor = 1.05
    draw_ground(ax, ax.get_xlim(), [floor, floor])
    start = draw_satellite(ax, 1.64, 4.00, SAT_SIZE, angle=12)
    end = np.asarray(draw_receiver(ax, 8.65, floor, TRIPOD_HEIGHT))
    building = draw_building(ax, 10.48, floor, BUILDING_WIDTH, BUILDING_HEIGHT)
    atmosphere(ax, 2.09, ax.get_xlim()[1], floor, 2.15, 2.94)
    draw_signal(ax, start, end)
    # 壁に関してアンテナを鏡映し、入射角と反射角が等しい経路を描く。
    wall_x = building.get_x()
    mirror = np.array([2 * wall_x - end[0], end[1]])
    hit = start + (mirror - start) * ((wall_x - start[0]) / (mirror[0] - start[0]))
    ax.plot(*zip(start, hit, end), color=ER, lw=AUX, zorder=3)
    caption(ax, 2.45, 4.13, "① 衛星", ER, ha="left")
    caption(ax, 5.18, 2.48, "② 通り道", ER, ha="right")
    caption(ax, 8.22, 1.45, "③ 受信機のまわり", ER, ha="right")
    return fig


def atmospheric_delay():
    fig, ax = canvas("side")
    floor, rx = 0.43, 1.90
    draw_ground(ax, ax.get_xlim(), [floor, floor])
    end = np.asarray(draw_receiver(ax, rx, floor, TRIPOD_HEIGHT))
    layers = atmosphere(ax, 1.57, 6.96, floor, 1.49, 1.93)
    high = draw_satellite(ax, rx, 4.18, SAT_SIZE)
    low = satellite_at_tip(ax, end + 4.75*direction(15), angle=-12)
    for satellite in (high, low):
        draw_signal(ax, satellite, end)
        delta = satellite - end
        for y0, y1 in layers:
            segment = [end + delta * ((y - end[1]) / delta[1])
                       for y in (max(y0, end[1]), y1)]
            ax.plot(*zip(*segment), color=ER, lw=MAIN*2.3, solid_capstyle="butt",
                    zorder=4)
    # アンテナの高さで地面と平行な基準線を引き、仰角を示す。
    leader(ax, end + [0.24, 0], end + [1.98, 0])
    angle_arc(ax, end, 1.62, 0, 15, "", color=SUB)
    caption(ax, 3.57, 0.88, "15°", SUB)
    caption(ax, 2.64, 4.19, "高い衛星", KN, ha="left")
    caption(ax, 6.14, 3.18, "低い衛星", KN)
    return fig


def multipath():
    fig, ax = canvas("side")
    floor, wall_x = 0.51, 5.89
    draw_ground(ax, ax.get_xlim(), [floor, floor])
    draw_building(ax, wall_x + BUILDING_WIDTH/2, floor, BUILDING_WIDTH, BUILDING_HEIGHT)
    start = draw_satellite(ax, 1.09, 4.17, SAT_SIZE, angle=12)
    end = np.array(draw_receiver(ax, 3.83, floor, TRIPOD_HEIGHT))
    # 受信機を壁の向こうへ鏡映し、等しい入射角・反射角を作る。
    mirror = np.array([2*wall_x - end[0], end[1]])
    hit = start + (mirror - start) * ((wall_x - start[0]) / (mirror[0] - start[0]))
    draw_signal(ax, start, end)
    draw_signal(ax, start, hit, ER)
    draw_signal(ax, hit, end, ER)
    caption(ax, 1.64, 2.48, "直接波", LV)
    caption(ax, 4.27, 3.37, "反射波", ER)
    caption(ax, 6.34, 2.62, "建物", SUB)
    caption(ax, 3.16, 0.87, "受信機", TG, ha="right")
    return fig


def geometry_bands(tilt):
    fig, ax = canvas("col2")
    x_mid, y_mid = 2.85, 0.96
    radius, half_width = 1.67, 0.081
    xs = np.linspace(0.25, 5.45, 2201)
    edges = []
    for sign in (-1, 1):
        cx, cy = np.array([x_mid, y_mid]) + radius * direction(90 + sign*tilt)
        draw_point(ax, cx, cy, "known", size=10)
        # 円環の下側の枝。上限を切り、衛星の点と帯の間に空白を残す。
        dx = xs - cx
        def lower_branch(r):
            return cy - np.sqrt(np.maximum(0, r*r - dx*dx))
        bottom = lower_branch(radius + half_width)
        top = np.minimum(lower_branch(radius - half_width), 1.39)
        edges.append((bottom, top))
        # 受信機に近い同じ弧長だけを見せ、帯の端を半径方向にそろえる。
        bearing = -90 + sign*tilt
        # 両衛星から帯の中心線の交点へ引き、重なりを線の手前に描く。
        ax.plot([cx, x_mid], [cy, y_mid], color="#AEB5BD", lw=1.0, zorder=2)
        sector = Wedge((cx, cy), radius + half_width, bearing-25, bearing+25,
                       width=2*half_width, transform=ax.transData)
        band = ax.fill_between(xs, bottom, top, where=top > bottom, interpolate=True,
                               color="#CEE6D3", lw=0)
        band.set_clip_path(sector)
    lower = np.maximum(edges[0][0], edges[1][0])
    upper = np.minimum(edges[0][1], edges[1][1])
    ax.fill_between(xs, lower, upper, where=upper > lower,
                    interpolate=True, color=ER, lw=0, zorder=3)
    caption(ax, 0.82, 2.28, "衛星", KN)
    nearest = np.array([x_mid, y_mid]) + radius * direction(90 + tilt)
    leader(ax, (1.23, 2.29), nearest + [-0.11, 0])
    caption(ax, x_mid, 0.30, "あいまいさ", ER)
    leader(ax, (x_mid, 0.54), (x_mid, y_mid-0.13))
    return fig


def clustered_satellites():
    return geometry_bands(15)


def spread_satellites():
    return geometry_bands(45)


FIGURES = {
    "09-03-fig": earth_distance, "09-06-fig": broadcast,
    "09-08-fig": intersecting_ranges, "09-09-fig": clock_faces,
    "09-10-fig": clock_correction, "09-13-fig": zenith_satellite,
    "09-14-fig": standalone_fix, "09-16-fig": error_locations,
    "09-17-fig": atmospheric_delay, "09-19-fig": multipath,
    "09-20a-fig": clustered_satellites, "09-20b-fig": spread_satellites,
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
