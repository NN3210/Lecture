"""引数なしで写真を修正。組み立て後に --check で照合と比較表の作成。"""
from collections import Counter
from copy import deepcopy
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import sys

from lxml import etree
from PIL import Image, ImageChops, ImageDraw, ImageFont
from pptx import Presentation
from pptx.oxml.ns import qn

ROOT = Path(__file__).resolve().parents[2]
FONT = "C:/Windows/Fonts/meiryo.ttc"
FIXED = ROOT / "figures/k12_forest_left_fixed.png"
BAND = (100, 320, 294, 338)  # 右端・下端を含まない。元の文字は x=107〜289、y=322〜335。


def original():
    slide = Presentation(ROOT / "261224_ミティゲーション.pptm").slides[11]
    sh = slide.shapes[6]
    assert sh.name == "図 7" and sh.shape_id == 8
    im = Image.open(BytesIO(sh.image.blob))
    assert im.size == (387, 347) and im.mode == "RGBA"
    return slide, im


def caption(im):
    out = im.copy()
    colors = Counter(im.crop(BAND).get_flattened_data())
    bg = colors.most_common(1)[0][0]
    ink = min(colors)
    assert bg[:3] == (255, 255, 247) and ink[:3] == (153, 153, 153)
    out.paste(bg, BAND)
    font = ImageFont.truetype(FONT, 14)
    label = "管理が行き届いていない森林"
    l, t, r, b = font.getbbox(label)
    x, y = (im.width-l-r)//2, (BAND[1]+BAND[3]-t-b)//2
    ImageDraw.Draw(out).text((x, y), label, font=font, fill=ink)
    return out


def check(src, im, path=ROOT / "261224_ミティゲーション_改1.pptm"):
    prs = Presentation(path)
    assert len(prs.slides) == 85
    dst = prs.slides[12]
    a, b = src.shapes[6], dst.shapes[6]
    assert [s.shape_id for s in src.shapes] == [s.shape_id for s in dst.shapes]
    pic = deepcopy(b._element)
    pic.xpath("./p:blipFill/a:blip")[0].set(qn("r:embed"), a._element.blip_rId)
    assert etree.tostring(a._element) == etree.tostring(pic)
    timings = [etree.tostring(s._element.xpath("./p:timing")[0]) for s in (src, dst)]
    assert timings[0] == timings[1]
    digest = sha256(b.image.blob).hexdigest()
    assert digest == sha256(FIXED.read_bytes()).hexdigest() != sha256(a.image.blob).hexdigest()
    print("図形ID", a.shape_id, b.shape_id, "画像参照以外の図形XML・順序・timing一致", digest)
    new = Image.open(FIXED)
    assert im.size == new.size and im.mode == new.mode
    diff = ImageChops.difference(im, new)
    print("画素差の範囲（右・下を除く）", diff.getbbox(alpha_only=False))
    diff.paste((0, 0, 0, 0), BAND)
    assert diff.getbbox(alpha_only=False) is None
    assert new.tobytes() == caption(im).tobytes()
    pairs = [("k12", im, new)]
    for name in ("n09_toki_population.png", "n14_river_network.png", "n21_wetland_recovery.png"):
        old = Image.open(ROOT / "build/before_job07" / name)
        after = Image.open(ROOT / "figures" / name)
        rect = ImageChops.difference(old, after).getbbox(alpha_only=False)
        assert rect and rect[3] < old.height*.18, rect
        print(name, old.size, rect)
        pairs.append((name[:3], old, after))
    sheet(pairs)


def sheet(pairs):
    sizes = [(774, 694), (790, 751), (1220, 492), (790, 751)]
    canvas = Image.new("RGB", (2520, 96+sum(h+60 for w,h in sizes)), "white")
    draw = ImageDraw.Draw(canvas)
    font = ImageFont.truetype(FONT, 32)
    for center, title in zip((640, 1880), ("修正前", "修正後")):
        draw.text((center, 44), title, font=font, anchor="mm", fill="#292929")
    y = 96
    for (key, old, new), (w, h) in zip(pairs, sizes):
        draw.text((1260, y+18), key, font=font, anchor="mm", fill="#533594")
        for center, img in zip((640, 1880), (old, new)):
            tile = Image.new("RGB", img.size, "#F2F2F2")
            tile.paste(img, mask=img.getchannel("A"))
            canvas.paste(tile.resize((w, h), Image.Resampling.LANCZOS), (center-w//2, y+44))
        y += h+60
    canvas.save(ROOT / "build/job07_sheet.png")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf8")
    slide, photo = original()
    if sys.argv[1:2] == ["--check"] and len(sys.argv) <= 3:
        check(slide, photo, *sys.argv[2:])
    elif not sys.argv[1:]:
        caption(photo).save(FIXED)
    else:
        sys.exit("引数なしで写真修正、--check で組み立て後の検証")
