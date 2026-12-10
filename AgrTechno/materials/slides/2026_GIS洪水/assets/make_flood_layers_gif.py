"""架空の地域で、住宅の位置と想定浸水深を重ねて読む教材GIFを作る。"""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Polygon, Rectangle
from matplotlib.path import Path as MplPath
from PIL import Image

OUT = Path(__file__).resolve().parent
FRAMES = OUT.parent / "build" / "flood_frames"
plt.rcParams["font.family"] = next((name for name in ("Yu Gothic","Meiryo","Noto Sans CJK JP")
                                    if any(f.name==name for f in font_manager.fontManager.ttflist)), "sans-serif")
PAPER, INK, TEAL = "#faf9f5", "#172e38", "#11675f"
COLORS = ["#f8e995", "#f2b568", "#dc8d89", "#af729f"]
INTERVALS = ["0.5 m 未満", "0.5 m 以上 3 m 未満", "3 m 以上 5 m 未満", "5 m 以上 10 m 未満"]
POLYGONS = [
 [(0.35,1.0),(1.7,.95),(2.8,1.35),(4.0,1.1),(5.4,1.35),(6.9,1.15),(8.6,1.5),(9.2,1.55),(9.2,3.05),(8.4,3.15),(7.2,2.7),(5.8,3.0),(4.3,2.65),(2.8,2.9),(1.4,2.5),(.35,2.65)],
 [(1.0,1.1),(2.5,1.4),(3.8,1.2),(5.0,1.45),(6.4,1.25),(7.4,1.6),(8.9,1.55),(9.2,1.85),(9.2,2.65),(8.2,2.75),(6.5,2.3),(5.0,2.65),(3.9,2.3),(2.7,2.55),(1.0,2.25)],
 [(2.5,1.5),(3.9,1.55),(5.1,1.7),(6.4,1.55),(7.4,1.85),(8.7,1.8),(9.0,2.25),(8.0,2.4),(6.8,2.1),(5.2,2.25),(4.0,2.05),(2.5,2.1)],
 [(4.5,1.7),(5.7,1.78),(6.7,1.88),(7.7,2.05),(7.2,2.25),(6.1,2.12),(5.0,2.1)]]

SITES = {"住宅A": (2.85,1.85), "学校": (4.35,4.16), "避難所": (7.15,1.63)}


def depth_class(xy):
    for i in reversed(range(len(POLYGONS))):
        if MplPath(POLYGONS[i]).contains_point(xy):
            return i
    return None


def write(ax, x, y, message, size=16, color=INK, bold=False, **kwargs):
    return ax.text(x, y, message, color=color, fontsize=size,
                   weight="bold" if bold else "normal", va="center", **kwargs)


def draw(stage):
    fig=plt.figure(figsize=(12,4.9),facecolor=PAPER)
    ax=fig.add_axes([.015,.095,.605,.83],facecolor="#f2f0e5")
    ax.set(xlim=(0,9.45),ylim=(.1,4.75),xticks=[],yticks=[])
    for spine in ax.spines.values():
        spine.set_color("#cbcbbd")
    for x in range(1,10):
        ax.axvline(x,color="#e1e0d5",lw=.6,zorder=0)
    for y in range(1,5):
        ax.axhline(y,color="#e1e0d5",lw=.6,zorder=0)
    if stage>=2:
        for poly,color in zip(POLYGONS,COLORS):
            ax.add_patch(Polygon(poly,facecolor=color,edgecolor="none"))
    river=[(.0,3.95),(1.4,3.65),(2.8,3.4),(4.2,3.1),(5.5,2.8),(6.8,2.45),(8,2.15),(9.45,1.8)]
    ax.plot(*zip(*river),color="#4184a5",lw=9)
    ax.plot(*zip(*river),color="#aed5e3",lw=5)
    road=[(.0,.5),(2.8,1.15),(5,1),(7,1.0),(8.55,.8),(9.45,.62)]
    ax.plot(*zip(*road),color="#78796d",lw=3)
    write(ax,.37,4.15,"青葉川",15,"#225976",True)
    write(ax,7.9,.47,"県道",13,"#5a554a")
    if stage>=1:
        for name,(x,y) in SITES.items():
            if name=="住宅A":
                ax.add_patch(Rectangle((x-.14,y-.12),.28,.23,fc=PAPER,ec=INK,lw=1.7,zorder=4))
                ax.add_patch(Polygon([(x-.22,y+.10),(x,y+.28),(x+.22,y+.10)],fc=INK,zorder=5))
            else:
                ax.scatter([x],[y],marker="s",s=66,c=INK,zorder=4)
            write(ax,x+.25,y+.06,name,16,INK,True,
                  bbox={"facecolor":PAPER,"edgecolor":"none","pad":1.6,"alpha":.96},zorder=5)
    panel=fig.add_axes([.65,.09,.34,.83])
    panel.set(xlim=(0,1),ylim=(0,1))
    panel.axis("off")
    headings=["地図の位置をそろえる","住宅・施設を重ねる","浸水深を重ねる","地点と色を照合する"]
    write(panel,0,.94,headings[stage],21,TEAL,True)
    if stage<2:
        texts=[("川と道路の位置を確認。","次に、住宅や学校を載せる。"),
               ("住宅Aと学校を探そう。","どちらが色の中に入る？")]
        for j,s in enumerate(texts[stage]):
            write(panel,0,.71-.2*j,s,17)
    elif stage==2:
        write(panel,0,.76,"想定される浸水深",16,INK,True)
        for i,(c,t) in enumerate(zip(COLORS,INTERVALS)):
            y=.62-.125*i
            panel.add_patch(Rectangle((0,y-.035),.09,.07,fc=c,ec="#806f60",lw=.5))
            write(panel,.12,y,t,15)
        write(panel,0,.06,"無着色 ＝ 今回の想定区域外",14)
    else:
        for j,(name,xy) in enumerate(SITES.items()):
            y=.70-j*.24
            idx=depth_class(xy)
            color=PAPER if idx is None else COLORS[idx]
            panel.add_patch(Rectangle((0,y-.038),.09,.076,fc=color,ec="#806f60",lw=.8))
            write(panel,.12,y,name,16,INK,True)
            write(panel,.12,y-.105,"今回の想定区域外" if idx is None else INTERVALS[idx],15)
    fig.text(.016,.015,"架空の地域を描いた模式図",color=TEAL,fontsize=13)
    fig.text(.65,.015,f"レイヤーの表示　{stage+1} / 4",color=TEAL,fontsize=13)
    out=FRAMES/f"frame_{stage:02d}.png"
    fig.savefig(out,dpi=120)
    plt.close(fig)
    with Image.open(out) as image:
        return image.convert("RGB")


if __name__=="__main__":
    assert {n:depth_class(xy) for n,xy in SITES.items()} == {"住宅A":2,"学校":None,"避難所":1}
    FRAMES.mkdir(parents=True,exist_ok=True)
    frames=[draw(i) for i in range(4)]
    frames[0].save(OUT/"flood_layers.gif",save_all=True,append_images=frames[1:],
                   duration=[2200,2800,4000,4500],loop=0,disposal=2)
