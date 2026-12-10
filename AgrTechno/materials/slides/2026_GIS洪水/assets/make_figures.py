"""架空の共通地形から GIS・浸水深の図と固定画角の GIF を生成する。

GIF は flood_layers.gif に保存する。
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "scripts" / "figures"))
import rs_style as S
S.apply()

import io
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Polygon, FancyArrowPatch
from matplotlib.colors import to_rgb
from PIL import Image

OUT = Path(__file__).resolve().parent
CHECK = OUT.parent / "build" / "b4_review"
W = 15.0
DEPTH_COLORS = [tuple(v/255 for v in rgb) for rgb in
                [(247,245,169), (255,216,192), (255,183,183), (232,116,124)]]
DURATIONS = [3000, 4000, 6000, 8000, 10000]
GIF_NAME = "flood_layers.gif"

# 第5コマの札の移動で、第1〜4コマの量子化色を変えない固定パレット。
GIF_PALETTE = (
    "faf9f5172e3811675f2f6f9fc2562bd9c27a8a979bdde5e2e5efeba9d3e0fffffff7f5a9ffd8c0ffb7b7e8747cffffff"
    "fbfbfbfaf9f5f6f9f9fff8f4f9f8f4f8f7f3f7f8f8f7f7f4f7f7f3f7f6f2f6f6f4f6f5f2f6f5f1f4f5f2f4f4f0f2f2ef"
    "f0f1eef0f0edecf3f2ecf2f1ecf2eeebf1edeaf1f1eaf1edeaf0edeaf0ecefefededeeebedede0f7f5a9f4f2a8efeea8"
    "e9f1efe9efece9efebe9edeae8eeeae8ece9e7ece9e7ece8e4edeaffe1d2ffd8d8ffd8c0ffcdcde9ebe8e6ebe9e6ebe7"
    "e8e9e6e6eae7e6e8e5e4eae7e4e9e6e1e9e7e3e8e5e0e8e5e4e6e3e3e5e2e0e6e3dde9e8dde5e2f6e6e0e8e8aae1e4e1"
    "dee4e1dfe2e0e9e1dae1e2a6dddfdcfdd8c1fbd5bef3d5b6f0cbb5e3c8b7d7e6e7dbe3e0dae0ded8dfdddbdedcd7dedb"
    "daddb5d8dcdad4dbd9d5dad8d5d8d7d5d8bcd0e1e3d1d8d7d0d6d5d0d5d3cdd5d3d0d4c1c7e0e5c3dadeb8d9e2aed5e0"
    "ced2d2cdd1d1ccd2d1cad2d1cbd0cfc7cfceccd0a5c7cecdc6cccccbc9c5c4cacac2cbcac2c9c9c1c8c8abd2deb7cad1"
    "c1c6c6bfc7c7bfc5c5bdc5c5bac5c8a9d3e0a9d2dfa6ccd7ffbbbbffb7b7fababad9c2b4d1beb1bdc2c5c7bcc3bac2c2"
    "b7c2c2b8c0c1b7bebeb4bfbfb4bdbeb3bcbdb3bbbbb1b8b9afbabbafb8b9a9b9bbff9191fdb6b6fab5b5f4b4b4efb0af"
    "e6afb0ddaeafd9acaed3afb3d7a9add0aaabcaa8aaf29b9cfc9696f79697fc9191f49192e7a2a4e59293dd9293ec9191"
    "c4a1a3d49394cf9394d89294adb5b6abb5b6aab4b6a9b3b5a8b1b3a6b1b3a6b0b2a5aeb0a4afb1a3aeb0a3adafa2adb0"
    "a2adafa1adafa2acaea0acaea1abad9ea9abb0a5a79da7a9b1999ca29a9d9aa8ac99a4a798a3a696a1a4949fa2919da0"
    "919a9d8e9a9d8d9a9d8d999c8c999e8b989c8c979b8a979b73a6a18c95986c92918b8c8c7c888c7683877380846d7e82"
    "6a787d6473795e6e74c65e36c2562cc2562b5c696e56666d5061684b5d6445575e3e5a5f3d5058394c5434485030444d"
    "2b4048273c452238411e353e1e343e1e343d1d333d1b313b1a313a182f39176b63172e3813686012686011675f000000"
)


def z(x, y):
    """川から離れると高くなる、なだらかにうねった共通の標高。"""
    return 8.5 + 1.4*np.asarray(y) + .45*np.sin(.8*np.asarray(x)) + .12*np.sin(1.5*np.asarray(y)+.35*np.asarray(x))


def y_at_height(x, height):
    lo, hi = 0., 6.
    for _ in range(60):
        mid = (lo+hi)/2
        if z(x, mid) < height:
            lo = mid
        else:
            hi = mid
    return (lo+hi)/2


SITES = {name: (x, y_at_height(x, height)) for name, x, height in
         [("住宅A", 1.8, 11.0), ("避難所", 5.5, 13.2), ("学校", 8.5, 16.5)]}
X, Y = np.meshgrid(np.linspace(0, 10, 801), np.linspace(0, 6, 481))
Z = z(X, Y)


def depth_class(depth):
    if depth <= 0:
        return -1
    return int(np.digitize(depth, [.5, 3., 5.]))


def verify_model():
    for name, expected, category in [("住宅A", 4., 2), ("避難所", 1.8, 1), ("学校", -1.5, -1)]:
        depth = W-z(*SITES[name])
        assert abs(depth-expected) < 1e-9
        assert depth_class(depth) == category
        assert min(abs(depth-v) for v in (0, .5, 3, 5)) > .7
    assert np.all(np.diff(Z, axis=0) > 0)
    assert np.allclose(W-np.array([0., .5, 3., 5.]), [15., 14.5, 12., 10.])
    assert set(np.unique(np.digitize(W-Z, [0, .5, 3, 5]))) == {0, 1, 2, 3, 4}


def text(ax, x, y, s, size=S.BASE, bold=False, color=S.INK, **kw):
    return ax.text(x, y, s, fontsize=size, color=color, weight="bold" if bold else "medium",
                   va="center", ha=kw.pop("ha", "center"), **kw)


def river_y(x):
    return .49 + .12*np.sin(.7*np.asarray(x)+.3)


def road_y(x):
    return 1.02 + .12*np.sin(.7*np.asarray(x)+.3)


def river_road(ax, flood_labels=False):
    xx = np.linspace(0, 10, 401)
    ax.fill_between(xx, river_y(xx)-.13, river_y(xx)+.13, color=S.WATER, zorder=4)
    ax.plot(xx, road_y(xx), color=S.GRAY, lw=2.0, zorder=4)
    label_color = S.INK if flood_labels else S.GRAY
    text(ax, 8.4, river_y(8.4), "川", color=label_color, zorder=5)
    text(ax, 9.1, road_y(9.1)+.27, "道路", color=label_color, zorder=5)


def contours(ax, pale=False, labels=True):
    alpha = (.65 if labels else .4) if pale else .75
    cs = ax.contour(X, Y, Z, levels=[10, 12, 15], colors=[S.GRAY],
                    linewidths=.85, alpha=alpha, zorder=3)
    ax.contour(X, Y, Z, levels=[14.5], colors=[S.GRAY],
               linewidths=.85, alpha=alpha, zorder=3)
    if labels:
        positions = [(x, y_at_height(x, h)) for x, h in [(5.7, 10), (3.8, 12), (2.0, 15)]]
        contour_labels = ax.clabel(cs, levels=[10, 12, 15], fmt=lambda n: f"標高{n:g} m", fontsize=S.BASE,
                                  manual=positions, inline=True, inline_spacing=5)
        if pale:
            for label in contour_labels:
                label.set_color(S.INK)
                label.set_alpha(.75)


def relief(ax):
    # 濃淡は四段階の平らな面。連続グラデーションにはしない。
    light, pale = np.array(to_rgb(S.LIGHT)), np.array(to_rgb(S.PALE))
    colors = [tuple((1-t)*light+t*pale) for t in np.linspace(0, 1, 4)]
    ax.contourf(X, Y, Z, levels=[0, 10, 12, 15, 30], colors=colors, alpha=.65, zorder=1)


def flood(ax):
    depth = np.ma.masked_less_equal(W-Z, 0)
    ax.contourf(X, Y, depth, levels=[0, .5, 3, 5, 30], colors=DEPTH_COLORS, zorder=2)


def site_points(ax, names=True):
    for name, (x, y) in SITES.items():
        ax.plot(x, y, "o", ms=8*1.6, color=S.INK, mec="white", mew=1.3, zorder=7)
        if names:
            text(ax, x+.20, y+(-.30 if name == "学校" else .34), name, bold=True, ha="left", zorder=8,
                 bbox=dict(fc=S.PAPER, ec="none", pad=1.5))


def callouts(ax, full=False):
    positions = {"住宅A": (.95, 1.95), "避難所": (7.55, 3.5), "学校": (7.1, 5.45)}
    if full:
        positions = {"住宅A": (2.0, 1.91), "避難所": (7.5, 3.4), "学校": (7.0, 5.35)}
    values = {"住宅A": "3〜5 m", "避難所": "0.5〜3 m", "学校": "色なし"}
    labels = []
    for name, xy in SITES.items():
        label = f"{name}：{values[name]}" if full else values[name]
        annotation = ax.annotate(label, xy=xy, xytext=positions[name], ha="center", va="center",
                    fontsize=20, weight="bold", color=S.INK, zorder=10,
                    bbox=dict(boxstyle="square,pad=.22", fc="white", ec=S.ORANGE, lw=1.5),
                    arrowprops=dict(arrowstyle="-", color=S.ORANGE, lw=1.5,
                                    shrinkA=3, shrinkB=5, connectionstyle="arc3"))
        labels.append((name, annotation))
    # 札の枠全体が、その地点と同じ浸水深区分に収まることを検算する。
    ax.figure.canvas.draw()
    for name, annotation in labels:
        bounds = annotation.get_bbox_patch().get_extents().transformed(ax.transData.inverted())
        assert 0 < bounds.x0 < bounds.x1 < 10 and 0 < bounds.y0 < bounds.y1 < 6
        xx, yy = np.meshgrid(np.linspace(bounds.x0, bounds.x1, 61),
                             np.linspace(bounds.y0, bounds.y1, 21))
        depths = W-z(xx, yy)
        categories = np.where(depths <= 0, -1, np.digitize(depths, [.5, 3., 5.]))
        assert np.all(categories == depth_class(W-z(*SITES[name]))), name


def legend(ax, x, y, size=20, step=.39, square=.22, background=False):
    entries = [(DEPTH_COLORS[3], "5 m 以上"), (DEPTH_COLORS[2], "3〜5 m"),
               (DEPTH_COLORS[1], "0.5〜3 m"), (DEPTH_COLORS[0], "0.5 m 未満"),
               ("white", "色なし：浸水しない想定")]
    if background:
        ax.add_patch(Rectangle((x-.16, y-4*step-.59), 3.43, 4*step+.85,
                               fc=S.PAPER, ec="none", zorder=12))
    for i, (color, label) in enumerate(entries):
        yy = y-i*step
        ax.add_patch(Rectangle((x, yy-square/2), square, square, fc=color, ec=S.GRAY, lw=.7, zorder=13))
        if i == 4:
            label = "色なし：\n浸水しない想定"
            yy -= .17
        text(ax, x+square+.14, yy, label, size, ha="left", zorder=14)


def layer_stack():
    fig, ax = S.canvas()
    text(ax, 5, 5.68, "レイヤー（層）", S.BIG, bold=True)
    # 地図の (x,y) を同じ投影で三枚に写す。対応点は垂直にそろう。
    def proj(x, y, base):
        return 1.0 + .40*np.asarray(x)+.14*np.asarray(y), base+.115*np.asarray(y)
    outlines = []
    for base, label, kind in [(0.65, "川・道路", 0), (2.13, "標高（地面の高さ）", 1), (3.61, "住宅・施設", 2)]:
        px, py = proj(np.array([0, 10, 10, 0]), np.array([0, 0, 6, 6]), base)
        board = Polygon(np.c_[px, py], fc=S.PAPER, ec=S.GRAY, lw=1.5, zorder=1)
        ax.add_patch(board)
        if kind == 0:
            xx = np.linspace(0, 10, 300)
            for yy, color, width in [(river_y(xx)+1.4, S.WATER, 5), (road_y(xx)+2.0, S.GRAY, 2)]:
                qx, qy = proj(xx, yy, base)
                ax.plot(qx, qy, color=color, lw=width, clip_path=board)
        elif kind == 1:
            for low, high, color in [(0, 12, S.LIGHT), (12, 15, S.PALE), (15, 30, S.PAPER)]:
                xx = np.linspace(0, 10, 200)
                lower = np.zeros_like(xx) if low == 0 else np.array([y_at_height(a, low) for a in xx])
                upper = np.full_like(xx, 6) if high == 30 else np.array([y_at_height(a, high) for a in xx])
                qx, qy = proj(np.r_[xx, xx[::-1]], np.r_[lower, upper[::-1]], base)
                ax.add_patch(Polygon(np.c_[qx, qy], fc=color, ec="none", clip_path=board))
            ax.add_patch(Polygon(np.c_[px, py], fill=False, ec=S.GRAY, lw=1.5))
        else:
            for xy in SITES.values():
                qx, qy = proj(*xy, base)
                ax.plot(qx, qy, "o", color=S.INK, ms=6)
        text(ax, 6.1, base+.36, label, ha="left")
    spot = (4.3, 3.4)
    px, _ = proj(*spot, 0)
    ax.plot([px, px], [1.041, 4.75], color=S.ORANGE, ls="--", lw=2, zorder=10)
    for base in (.65, 2.13, 3.61):
        qx, qy = proj(*spot, base)
        ax.plot(qx, qy, "o", color=S.ORANGE, ms=6, zorder=11)
    text(ax, px, 5.05, "同じ場所", color=S.ORANGE)
    qx, qy = proj(*spot, 3.61)
    text(ax, qx-.24, qy, "この家", ha="right")
    S.save(fig, OUT / "layer_stack.png")


def section_ground(xx):
    """三地点を通る地表の経路。標高は地図と同じ z(x,y)。"""
    nodes_x = [0] + [v[0] for v in SITES.values()] + [10]
    nodes_y = [.49] + [v[1] for v in SITES.values()] + [6]
    yy = np.interp(xx, nodes_x, nodes_y)
    return z(xx, yy)


def flood_section():
    fig, ax = S.canvas()
    # 地面・建物・浸水深は、すべて 1 m = 0.30 作図単位。
    scale = .30
    height, width = 6*scale, 6*.8*scale
    floor = 3*scale
    elevation_y = lambda h: 1.3+scale*(h-11)
    xx = np.linspace(0, 10, 2001)
    gx = .35+.92*xx
    gy = elevation_y(section_ground(xx))
    wy = elevation_y(W)
    # 水平な敷地を設け、斜面とのすき間を地面と同じ色で埋める。
    buildings = []
    for name, (sx, sy) in SITES.items():
        right = .35+.92*sx
        left = right-width
        ground = elevation_y(z(sx, sy))
        terrace = (gx >= left-.12) & (gx <= right+.20)
        gy[terrace] = ground
        buildings.append((name, left, right, ground))
    # 川底を図の左端近くまで連続させる。
    gx, gy = np.r_[.10, gx], np.r_[gy[0], gy]
    ax.fill_between(gx, .35, gy, color=S.SAND, alpha=.33)
    ax.fill_between(gx, gy, wy, where=gy<=wy, interpolate=True, color=S.WATER, alpha=.55)
    ax.plot(gx, gy, color=S.INK, lw=2)
    for name, left, right, ground in buildings:
        center = (left+right)/2
        outline = [(left, ground), (right, ground), (right, ground+5*scale),
                   (center, ground+height), (left, ground+5*scale)]
        house = Polygon(outline, fc=S.PAPER, ec=S.INK, lw=1.5, zorder=6)
        ax.add_patch(house)
        if ground < wy:
            ax.add_patch(Rectangle((left, ground), width, wy-ground, fc=S.WATER,
                                   alpha=.55, ec="none", clip_path=house, zorder=6.1))
            ax.add_patch(Polygon(outline, fill=False, ec=S.INK, lw=1.5, zorder=6.2))
        ax.plot([left, right], [ground+floor]*2, color=S.INK, lw=1, zorder=7)
        text(ax, center, ground-.46, name, bold=True)
        assert np.isclose(height/scale, 6) and np.isclose(width/height, .8)
        if name != "学校":
            expected = 4 if name == "住宅A" else 1.8
            assert np.isclose((wy-ground)/scale, expected)
            assert ground < wy < ground+height
            assert (wy > ground+floor) == (name == "住宅A")
            ax.add_patch(FancyArrowPatch((right+.15, ground), (right+.15, wy),
                         arrowstyle="<->", mutation_scale=13, color=S.ORANGE, lw=2,
                         shrinkA=0, shrinkB=0, zorder=8))
            label = "浸水深 約4 m" if name == "住宅A" else "約1.8 m"
            if name == "住宅A":
                text(ax, right+.30, ground-.25, label, color=S.ORANGE, ha="left")
            else:
                text(ax, right+.30, ground-.32, label, color=S.ORANGE, ha="left")
        else:
            assert ground > wy
            text(ax, center, ground+height+.42, "浸水しない")
    crossing = gx[np.flatnonzero(gy <= wy)[-1]]
    ax.plot([gx[0], crossing], [wy, wy], color=S.BLUE, lw=2.5, zorder=7)
    text(ax, 2.9, wy+.35, "想定の水面", color=S.BLUE)
    text(ax, .28, 1.82, "川", color=S.BLUE)
    S.save(fig, OUT / "flood_section.png")


def map_axes(fig, rect):
    ax = fig.add_axes(rect)
    ax.set(xlim=(0, 10), ylim=(0, 6), xticks=[], yticks=[])
    # 同じ固定矩形を全コマで使う。地図上の位置は常に同じ画素。
    for spine in ax.spines.values():
        spine.set_visible(True)
        spine.set_color(S.LIGHT)
    return ax


def draw_map(ax, stage, answer=False):
    if stage in (2, 3):
        relief(ax)
    if stage >= 4:
        flood(ax)
    if stage >= 2:
        contours(ax, pale=stage>=4, labels=not answer)
    river_road(ax, flood_labels=stage>=4)
    if stage >= 3:
        site_points(ax, names=not answer)
    if stage in (2, 3):
        for x, y, s in [(7.1, 1.48, "低い"), (4.5, 5.5, "高い")]:
            text(ax, x, y, s, color=S.GRAY)
    if stage == 5:
        callouts(ax, full=answer)
    text(ax, .14, .13, "架空の地域の模式図", S.SMALL, color=S.GRAY,
         ha="left", zorder=15, bbox=dict(fc=S.PAPER, ec="none", pad=1))


def checklist(fig, stage):
    ax = fig.add_axes([.752, .02, .244, .96])
    ax.set(xlim=(0, 3.15), ylim=(0, 6))
    ax.axis("off")
    text(ax, .05, 5.70, "重ねたレイヤー", bold=True, ha="left")
    for i, label in enumerate(["川・道路", "標高", "住宅・施設", "想定浸水深"]):
        yy = 5.05-.60*i
        active = stage >= i+1
        ax.add_patch(Rectangle((.05, yy-.14), .28, .28, fc=S.TEAL if active else S.PAPER,
                               ec=S.TEAL if active else S.GRAY, lw=1.3))
        if active:
            ax.plot([.10, .16, .28], [yy, yy-.07, yy+.08], color="white", lw=1.7)
        text(ax, .47, yy, label, bold=active, color=S.INK if active else S.GRAY, ha="left")
    if stage >= 4:
        legend(ax, .05, 2.58, step=.48, square=.25)


def flood_layers():
    CHECK.mkdir(parents=True, exist_ok=True)
    frames = []
    locations = []
    for stage in range(1, 6):
        fig = plt.figure(figsize=S.WIDE, dpi=S.DPI_GIF)
        ax = map_axes(fig, [.018, .05, .711, .90])
        draw_map(ax, stage)
        checklist(fig, stage)
        fig.canvas.draw()
        locations.append(ax.transData.transform(np.array(list(SITES.values()))))
        buf = io.BytesIO()
        fig.savefig(buf, format="png", dpi=S.DPI_GIF)
        plt.close(fig)
        buf.seek(0)
        frames.append(Image.open(buf).convert("RGB"))
    assert all(np.array_equal(locations[0], a) for a in locations[1:])
    # 共通パレットで、指定の浸水深色を量子化後もそのまま保持する。
    palette_colors = [tuple(round(c*255) for c in to_rgb(v)) for v in
                      [S.PAPER, S.INK, S.TEAL, S.BLUE, S.ORANGE, S.SAND, S.GRAY, S.LIGHT, S.PALE, S.WATER,
                       "white", *DEPTH_COLORS]]
    rgb = list(bytes.fromhex(GIF_PALETTE))
    palette = Image.new("P", (1, 1))
    palette.putpalette(rgb)
    indexed = []
    for frame in frames:
        reduced = frame.quantize(palette=palette, dither=Image.Dither.NONE)
        indices = np.asarray(reduced).copy()
        original = np.asarray(frame)
        # Pillow の近似色検索キャッシュによる RGB のずれを避ける。
        for i, color in enumerate(palette_colors):
            indices[np.all(original == color, axis=2)] = i
        exact = Image.fromarray(indices)
        exact.putpalette(rgb)
        indexed.append(exact)
    target = OUT / GIF_NAME
    indexed[0].save(target, save_all=True, append_images=indexed[1:], duration=DURATIONS,
                    loop=0, disposal=2, optimize=False)
    with Image.open(target) as gif:
        assert gif.n_frames == 5
        assert gif.info["loop"] == 0
        actual = []
        for i in range(5):
            gif.seek(i)
            actual.append(gif.info["duration"])
            assert gif.size == (1430, 552)
            frame = gif.convert("RGB")
            frame.save(CHECK / f"frame_{i+1:02d}.png")
            if i in (3, 4):
                # 第4コマで4色すべてが、凡例だけでなく地図内に現れる。
                pixels = np.asarray(frame)[:, :1040, :]
                for color in DEPTH_COLORS:
                    rgb = np.rint(np.array(color)*255).astype(np.uint8)
                    assert np.count_nonzero(np.all(pixels == rgb, axis=2)) > 1000
        assert actual == DURATIONS
    print("GIF：5 コマ、表示時間 3000/4000/6000/8000/10000 ms、無限ループを確認。")


def flood_answer():
    fig = plt.figure(figsize=S.STD)
    ax = map_axes(fig, [.025, .04, .95, .92])
    draw_map(ax, 5, answer=True)
    legend(ax, .25, 5.63, size=S.SMALL, step=.43, square=.25, background=True)
    S.save(fig, OUT / "flood_answer.png")


if __name__ == "__main__":
    verify_model()
    layer_stack()
    flood_section()
    flood_layers()
    flood_answer()
    print("GIS：PNG 3 枚・flood_layers.gif・確認用 PNG 5 枚を生成しました。")
