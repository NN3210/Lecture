"""GNSS・GIS・衛星教材の模式図。計算例と模式図の数値は本文で区別する。"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Rectangle, Polygon, FancyArrowPatch
from matplotlib import font_manager

ROOT = Path(__file__).resolve().parents[2] / "materials/slides"
BG, INK, GREEN, BLUE, ORANGE, LIGHT = "#faf9f5","#172e38","#11675f","#31749a","#a55024","#c3d4c9"
plt.rcParams.update({"font.family": next((f for f in ("Yu Gothic","Noto Sans CJK JP","Meiryo")
                    if any(x.name==f for x in font_manager.fontManager.ttflist)), "sans-serif"),
                    "font.size":18, "figure.facecolor":BG, "axes.facecolor":BG,
                    "text.color":INK, "axes.labelcolor":INK, "axes.unicode_minus":False})


def canvas():
    f, a = plt.subplots(figsize=(8.0, 4.8))
    f.subplots_adjust(0,0,1,1)
    a.set(xlim=(0, 10),ylim=(0,6)); a.axis("off")
    return f,a


def arrow(a,start,end,color=GREEN,style="-|>",width=2.4):
    a.add_patch(FancyArrowPatch(start,end,arrowstyle=style,mutation_scale=15,
                               linewidth=width,color=color))


def txt(a,x,y,s,sz=18,c=INK,ha="center",weight="normal"):
    a.text(x,y,s,ha=ha,va="center",fontsize=sz,color=c,weight=weight)


def save(f,tag,name):
    d=ROOT/("2026_"+tag)/"assets"
    d.mkdir(parents=True,exist_ok=True)
    f.savefig(d/name,dpi=150)
    plt.close(f)


def base_rover():
    f,a=canvas()
    for i,x in enumerate([1.6,3.8,6.1,8.4]):
        for rec in [2.4,7.55]:
            a.plot([x,rec],[4.65,1.7],color=LIGHT,lw=1.5,zorder=0)
        a.add_patch(Rectangle((x-.18,4.50),.36,.3,color=INK))
        for shift in [-.49,.20]:
            a.add_patch(Rectangle((x+shift,4.54),.29,.22,color=BLUE))
    txt(a,5.0,5.55,"同じ衛星の信号を同時に受信",20)
    for x,title,sub in [(2.4,"基準局","位置が分かっている"),(7.55,"移動局","位置を求めたい")]:
        a.scatter([x],[1.72],s=125,color=GREEN)
        txt(a,x,1.13,title,22,GREEN,weight="bold"); txt(a,x,.52,sub,16)
    arrow(a,(2.7,1.72),(7.18,1.72));txt(a,5.0,2.11,"基準局のデータ",16,GREEN)
    save(f,"GNSS","base_rover.png")


def phase():
    f,a=canvas()
    x=np.linspace(1.00,9.0,600)
    y=np.where(((x>2)&(x<3))|((x>4)&(x<6))|((x>7)&(x<8)),.45,0)
    a.step(x,4.17+y,where="post",color=BLUE,lw=3)
    txt(a,1,5.3,"コード　｜　信号の到着時刻を読む",19,BLUE,"left","bold")
    a.axvline(0,alpha=0)
    txt(a,1,2.88,"搬送波　｜　波の周期のどこかを読む",19,GREEN,"left","bold")
    yy=1.54+.48*np.sin((x-1)*np.pi*1.5)
    a.plot(x,yy,color=GREEN,lw=3)
    a.plot([6.6,6.6],[.90,2.23],ls="--",color=ORANGE)
    a.scatter([6.6],[1.54+.48*np.sin(5.6*np.pi*1.5)],s=57,color=ORANGE,zorder=5)
    txt(a,6.6,.54,"観測した位相",16,ORANGE)
    save(f,"GNSS","code_phase.png")


def elevation():
    f,a=canvas()
    terrain=np.array([[.6,3.88],[2.0,3.66],[3.9,2.30],[6.1,1.58],[7.2,1.75],[8.0,2.35],[9.55,3.32]])
    water=3.18
    a.fill_between(terrain[:,0],.54,terrain[:,1],color="#dcd7bf")
    a.plot(*terrain.T,color="#816d43",lw=3)
    xs=np.linspace(.6,9.55,400); land=np.interp(xs,*terrain.T)
    a.fill_between(xs,land,water,where=land<water,color="#a7d4df",interpolate=True)
    a.plot([.67,9.5],[water,water],ls="--",color=BLUE,lw=1.7)
    a.add_patch(Rectangle((5.6,1.8),.8,1.70,color="#f8f4e8",ec=INK,lw=2))
    a.add_patch(Polygon([(5.43,3.49),(6,3.93),(6.57,3.49)],color=ORANGE))
    a.plot([5.5,6.54],[water,water],color=BLUE,lw=2,ls="--")
    arrow(a,(7.1,1.77),(7.1,water),BLUE,"<->")
    txt(a,7.98,2.65,"浸水深",15,BLUE,weight="bold")
    txt(a,3.17,4.35,"想定した水面の高さ",18,BLUE);arrow(a,(3.13,4.0),(3.34,water),BLUE)
    txt(a,3.50,1.00,"地表の高さ（標高）",15,"#6c5733")
    txt(a,5,5.48,"住宅を通る断面（模式図）",19)
    save(f,"GIS洪水","depth_section.png")


def ndvi():
    f,a=canvas()
    for i,(title,val,clr) in enumerate([("赤",.10,ORANGE),("近赤外",.50,GREEN)]):
        y=3.85-i*2.12
        txt(a,.68,y+.64,title,19,clr,"left","bold")
        a.add_patch(Rectangle((.72,y-.25),7.0,.50,color="#e2e5df"))
        a.add_patch(Rectangle((.72,y-.25),7*val/.6,.50,color=clr))
        txt(a,8.6,y,f"{val:.2f}",22,clr,weight="bold")
    txt(a,4.9,5.46,"同じ画素で測った反射率（例）",19)
    txt(a,.72,.68,"0",15)
    txt(a,7.72,.68,"0.60",15);txt(a,4.2,.59,"反射率",16)
    save(f,"衛星観測","ndvi_pair.png")


def sar():
    f,a=canvas()
    txt(a,5,5.61,"衛星が進む方向",18); arrow(a,(1.1,4.92),(9.42,4.92),INK)
    for x,t in [(1.9,"時刻 1"),(4.9,"時刻 2"),(7.9,"時刻 3")]:
        a.add_patch(Rectangle((x-.19,4.15),.38,.31,color=INK))
        for off in [-.52,.22]:
            a.add_patch(Rectangle((x+off,4.19),.30,.22,color=BLUE))
        txt(a,x,3.75,t,16)
        arrow(a,(x,3.45),(4.97,1.55),GREEN,"<->",1.8)
    a.plot([.55,9.45],[1.40,1.40],color="#897a56",lw=3)
    a.scatter([5],[1.40],s=100,color=ORANGE,zorder=10)
    txt(a,5,.78,"同じ地点から戻る電波を記録",19,GREEN,weight="bold")
    save(f,"衛星観測","sar_aperture.png")


if __name__=="__main__":
    base_rover(); phase(); elevation(); ndvi(); sar()
