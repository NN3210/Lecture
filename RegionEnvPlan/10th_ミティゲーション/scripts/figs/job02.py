"""6図の共通設定。単独で実行すると式2点を描き、8点の一覧を作る。"""
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import figstyle as fs


def spec(key):
    path = ROOT / "specs" / f"{key}.json"
    return json.loads(path.read_text(encoding="utf-8"))


def chart(key):
    info = spec(key)["figure"]
    fig, ax = fs.new_figure(14.3, 13.6)
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0, pad=8)
    ax.set_axisbelow(True)
    return fig, ax, info["data"][1:], info["labels"], ROOT / info["file"]


def grid(ax):
    ax.grid(axis="y", color=fs.GRAY, alpha=.45, linewidth=.8)
    ax.spines["bottom"].set_visible(True)
    ax.spines["bottom"].set_color(fs.GRAY)


def target(ax, value, label, *, vertical=False):
    """2枚とも目標線の上に同じ太さ・書体で目標を書く。"""
    style = dict(color=fs.PURPLE, linewidth=2.8, solid_capstyle="butt")
    if vertical:
        ax.axvline(value, **style)
        xy = (value, 1)
        coords = ("data", "axes fraction")
    else:
        ax.axhline(value, **style)
        xy = (.5, value)
        coords = ("axes fraction", "data")
    ax.annotate(label, xy, xycoords=coords, xytext=(0, 7),
                textcoords="offset points", ha="center", va="bottom",
                color=fs.PURPLE, fontsize=21, weight="bold")


def finish(fig, ax, labels, path):
    """折り返しを許し、ラベルの過不足・切れ・文字同士の衝突を確認する。"""
    fig.canvas.draw()
    clean = lambda s: "".join(s.split())
    items = list(fig.texts) + [t for t in ax.texts if t.get_text()]
    ticks = ax.get_xticklabels() + ax.get_yticklabels()
    actual = [clean(t.get_text()) for t in items]
    actual.extend(clean(t.get_text()) for t in ticks if not t.get_text().isdigit())
    assert sorted(actual) == sorted(map(clean, labels)), actual
    boxes = []
    for t in items + ticks:
        box = t.get_window_extent()
        assert t.get_fontsize() >= 18 and t.get_fontname() == fs.JP_FONT
        assert fig.bbox.contains(*box.min) and fig.bbox.contains(*box.max), t
        for other, rect in boxes:
            assert not rect.overlaps(box), (other, t)
        boxes.append((t, box))
    fs.save(fig, path)
    fs.plt.close(fig)


def formula(key, pt):
    import render_formula as renderer
    from PIL import Image

    info = spec(key)["formula"]
    path = ROOT / info["file"]
    # 既存の描画器の最大48ptを拡大して描く。画素数は実寸200dpiに保つ。
    scale = pt / 48
    original = renderer.DPI
    try:
        renderer.DPI = original * scale
        renderer.render(info["tex"], path, 29.8 / scale, 4.2 / scale)
    finally:
        renderer.DPI = original
    with Image.open(path) as source:
        image = source.copy()
    image.save(path, dpi=(original, original))


def sheet():
    from PIL import Image, ImageDraw, ImageFont

    width, height = 600, 571
    pad, caption = 24, 50
    wide = width * 3 + pad * 2
    short = round(wide * 4.2 / 29.8)
    result = Image.new("RGB", (wide + 2*pad, 2*(height + short) + 4*caption + 5*pad), fs.WHITE)
    draw = ImageDraw.Draw(result)
    font = ImageFont.truetype(str(fs.FONT), 25)
    for i, key in enumerate(("n01", "n02", "n03", "n09", "n13", "n21", "n22", "n23")):
        if i < 6:
            x, y = pad + i % 3 * (width + pad), pad + i // 3 * (height + caption + pad)
            size = width, height
        else:
            x, y = pad, pad + 2*(height + caption + pad) + (i-6)*(short + caption + pad)
            size = wide, short
        path = ROOT / spec(key)["figure" if i < 6 else "formula"]["file"]
        with Image.open(path) as im:
            tile = Image.new("RGB", im.size, fs.BG)
            tile.paste(im, mask=im.getchannel("A"))
            result.paste(tile.resize(size, Image.Resampling.LANCZOS), (x, y))
        draw.text((x + size[0]/2, y + size[1] + caption/2), path.name,
                  anchor="mm", font=font, fill=fs.INK)
    result.save(ROOT / "build" / "job02_sheet.png")


if __name__ == "__main__":
    formula("n22", 120)
    formula("n23", 92)
    sheet()
