"""指定した4図の修正前（左）と修正後（右）を同じ倍率で並べる。"""
from pathlib import Path
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from job03 import ROOT, fs, spec
from PIL import Image, ImageDraw, ImageFont


def sheet():
    build = ROOT / 'build'
    width, pad, header = 1220, 24, 58
    rows = [('n04',492), ('n08',714), ('n09',714), ('n14',492)]
    height = sum(h + header + pad for _,h in rows)
    page = Image.new('RGB', (2*width + 3*pad, height), fs.WHITE)
    draw = ImageDraw.Draw(page)
    font = ImageFont.truetype(str(fs.FONT), 28)
    y = 0
    for key,h in rows:
        after = ROOT / spec(key)['file']
        before = build / 'before_job05' / after.name
        for i,(path,caption) in enumerate([(before,'修正前'), (after,'修正後')]):
            cx = pad + width//2 + i*(width+pad)
            draw.text((cx,y+header//2), f'{key}　{caption}', font=font,
                      anchor='mm', fill=fs.INK)
            with Image.open(path) as im:
                tile = Image.new('RGB', im.size, fs.BG)
                tile.paste(im, mask=im.getchannel('A'))
                w = round(im.width*h/im.height)
                page.paste(tile.resize((w,h), Image.Resampling.LANCZOS),
                           (cx-w//2,y+header))
        y += h + header + pad
    page.save(build / 'job05_sheet.png')


if __name__ == '__main__':
    sheet()
