"""概念図の共通部品。長さは左上原点の cm、文字と線幅は pt。単独実行で一覧を更新。"""
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'scripts'))
import figstyle as fs
from matplotlib.patches import Circle, FancyBboxPatch, PathPatch, Polygon
from matplotlib.path import Path as MPath
from matplotlib.backends.backend_agg import RendererAgg
from PIL import Image, ImageDraw, ImageFont


def spec(key):
    return json.loads((ROOT / 'specs' / f'{key}.json').read_text(encoding='utf-8'))['figure']


class Diagram:
    def __init__(self, key):
        self.key = key
        self.info = spec(key)
        self.labels = self.info['labels']
        self.w, self.h = (14.3, 13.6) if key in ('n06', 'n08') else (31, 12.5)
        self.fig, self.ax = fs.new_figure(self.w, self.h)
        self.ax.set_position([0, 0, 1, 1])
        self.ax.set(xlim=(0, self.w), ylim=(self.h, 0))
        self.ax.set_axis_off()

    def box(self, x, y, w, h, fill, edge='none', lw=2.5, r=.18, ls='-'):
        self.ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f'round,pad=0,rounding_size={r}',
                          fc=fill, ec=edge, lw=lw, ls=ls))

    def dot(self, x, y, radius, color, edge='none', lw=2.5):
        self.ax.add_patch(Circle((x, y), radius, fc=color, ec=edge, lw=lw))

    def poly(self, pts, color, edge='none', lw=2):
        self.ax.add_patch(Polygon(pts, fc=color, ec=edge, lw=lw, joinstyle='round'))

    def path(self, pts, fill='none', edge='none', lw=2.2, ls='-', origin=(0, 0), scale=(1, 1)):
        """始点以後、2要素は直線、4要素は2次、6要素は3次ベジェ曲線。"""
        verts, codes = [], []
        for p in pts:
            n = len(p)//2
            codes.extend([MPath.MOVETO if not verts else n+1]*n)
            verts.extend((origin[0]+x*scale[0], origin[1]+y*scale[1])
                         for x, y in zip(p[::2], p[1::2]))
        if fill != 'none':
            verts.append(verts[0])
            codes.append(MPath.CLOSEPOLY)
        self.ax.add_patch(PathPatch(MPath(verts, codes), fc=fill, ec=edge, lw=lw,
                                    ls=ls, capstyle='round', joinstyle='round'))

    def line(self, pts, color=fs.INK, lw=2, ls='-'):
        self.path(pts, edge=color, lw=lw, ls=ls)

    def leader(self, pts):
        self.line(pts)
        self.dot(*pts[-1], .10, fs.INK)

    def text(self, x, y, s, pt=22, bold=False, color=fs.INK, ha='center'):
        return self.ax.text(x, y, s, fontsize=pt, weight='bold' if bold else 'normal',
                            color=color, ha=ha, va='center', linespacing=1.22)

    def emphasis(self, x, y, s, term, pt, highlight, center=False):
        """部分的に色・大きさを変え、文字幅を実測して同じベースラインに並べる。"""
        before, after = s.split(term)
        texts = [self.text(0, y, part, highlight if i==1 else pt, i==1,
                           fs.PURPLE if i==1 else fs.INK, 'left')
                 for i, part in enumerate((before, term, after))]
        widths = [t.get_window_extent(self.fig.canvas.get_renderer()).width*2.54/fs.DPI
                  for t in texts]
        if center:
            x -= sum(widths)/2
        for t, width in zip(texts, widths):
            t.set_va('baseline')
            t.set_position((x, y+.36*pt*2.54/72))
            x += width

    def axis(self, y, color):
        self.poly([(.4,y-.12),(29.63,y-.12),(29.63,y-.49),(30.72,y),
                   (29.63,y+.49),(29.63,y+.12),(.4,y+.12)], color)

    def year(self, x, y, label_y, label, color, ink, hollow=False):
        self.dot(x, y, .36, fs.WHITE if hollow else color, color if hollow else fs.BG, 2.6)
        self.text(x, label_y, label, 28, True, ink)

    def grass(self, x, y, h):
        for dx, rise in [(-.65,.68),(-.28,1),(.16,.86),(.62,.72)]:
            self.path([(-.13,0),(dx*.52,-rise*.77,dx,-rise),
                       (dx*.45,-rise*.8,.14,0)], fs.GREEN, origin=(x,y), scale=(h,h))

    def bird(self, x, y, h, direction=1, crown=False):
        """足元を基準に、細い脚、胴と尾、湾曲した首、頭、くちばしを描く。"""
        def shape(pts, color=fs.INK):
            self.path(pts, color, origin=(x,y), scale=(h*direction,h))

        for a, b in [(-.07,-.14),(.045,.09)]:
            shape([(a-.018,-.39),(a-.011,-.22),(b-.009,-.01),(b-.035,.004),
                   (b+.085,.004),(b+.012,-.013),(a+.012,-.22),(a+.025,-.39)])
        shape([(-.414,-.347),(-.30,-.48,-.21,-.57,-.025,-.539),
               (.08,-.521,.143,-.503,.14,-.652),(.137,-.776,.217,-.834,.233,-.93),
               (.235,-1.008,.316,-1.025,.357,-.966),(.58,-.927),(.35,-.923),
               (.329,-.894,.297,-.902,.284,-.895),(.244,-.817,.182,-.738,.217,-.61),
               (.263,-.448,.168,-.336,.035,-.333),(-.079,-.306,-.21,-.369,-.252,-.38),
               (-.33,-.32),(-.318,-.36)])
        if crown:
            shape([(.242,-.962),(.26,-1.012,.332,-1.012,.353,-.966),
                   (.31,-.977,.29,-.945,.242,-.962)], fs.RED)

    def finish(self):
        """照合対象は実際に描く全テキスト。個別に描いた文字の不透明画素の外接矩形も検査。"""
        self.fig.canvas.draw()
        clean = lambda s: ''.join(s.split())
        wanted = ''.join(self.labels)
        if self.key == 'n18':
            wanted = wanted.replace('：', '')
        actual = ''.join(t.get_text() for t in self.ax.texts)
        assert clean(actual) == clean(wanted), actual
        w, h = self.fig.canvas.get_width_height()
        renderer = RendererAgg(w, h, fs.DPI)
        boxes = []
        for t in self.ax.texts:
            assert t.get_fontname() == fs.JP_FONT and t.get_fontsize() >= 18
            renderer.clear()
            t.draw(renderer)
            rect = Image.frombuffer('RGBA', (w,h), renderer.buffer_rgba(), 'raw', 'RGBA', 0, 1).getbbox()
            l, top, r, bottom = rect
            assert 0 < l < r < w and 0 < top < bottom < h, t
            for (a,b,c,d), other in boxes:
                assert r<=a or c<=l or bottom<=b or d<=top, (other,t)
            boxes.append((rect,t))
        out = fs.save(self.fig, ROOT / self.info['file'])
        print(out.name, w, h, min(t.get_fontsize() for t in self.ax.texts))
        fs.plt.close(self.fig)


def sheet():
    width, pad, caption = 1116, 24, 48
    height = 450
    result = Image.new('RGB', (2*width+3*pad, 3*(height+caption)+4*pad), fs.WHITE)
    draw = ImageDraw.Draw(result)
    font = ImageFont.truetype(str(fs.FONT), 24)
    for i, group in enumerate([('n04',), ('n06','n08'), ('n11',), ('n14',), ('n16',), ('n18',)]):
        x, y = pad+(i%2)*(width+pad), pad+(i//2)*(height+caption+pad)
        for j, key in enumerate(group):
            path = ROOT / spec(key)['file']
            with Image.open(path) as im:
                size = round(im.width*height/im.height), height
                cx = x + (2*j+1)*width//(2*len(group))
                result.paste(im.convert('RGB').resize(size, Image.Resampling.LANCZOS), (cx-size[0]//2,y))
                draw.text((cx,y+height+caption/2), path.name, font=font, fill=fs.INK, anchor='mm')
    result.save(ROOT / 'build' / 'job03_sheet.png')
    print(result.size)


if __name__ == '__main__':
    sheet()
