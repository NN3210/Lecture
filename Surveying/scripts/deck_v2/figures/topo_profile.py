"""講義用の平面図と縦断図を同一の測線データから作る。"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from figlib import INK, BOXES, GROUND_FILL, GROUND_LINE, KN, LV, SUB, TG, label, new_figure, np, plt, save
deck=Path('materials/slides/第10回_地形測量・地図編集・GIS')
def finish(fig,n):
    save(fig,deck,f'10-{n:02}-fig')
    plt.close(fig)
def plane(zoom=False):
    fig,ax=new_figure('wide')
    lo,hi=(11,69) if zoom else (-6,86)
    ax.set(xlim=(lo,hi),ylim=(-10.5,10.5) if zoom else (-16,16))
    xx=np.linspace(-10,90,501)
    # 標高関数 z(x,y) = 縦断標高 + 0.065 y。水平な測線が y=0。
    zz=np.interp(xx,[-10,0,20,40,60,80,90],[104.5,104,103,102.5,103,103.5,103.75])
    for h in ([103] if zoom else [103,104]):
        yy=(h-zz)/.065
        ax.plot(xx,np.where(yy < -10.5, np.nan, yy),c=GROUND_LINE,lw=3)
        if h==103:label(ax,40,7.7,'103 m',size=24,color=GROUND_LINE,bbox=dict(facecolor="white",edgecolor="none",pad=2))
        if h==104 and not zoom:label(ax,14,10.8,'104 m',size=24,color=GROUND_LINE,bbox=dict(facecolor="white",edgecolor="none",pad=2))
    ax.plot([0,80],[0,0],lw=3,c=LV)
    for x in (0,20,40,60,80):
        if x<lo or x>hi: continue
        col=TG if x in (20,60) else KN
        ax.scatter(x,0,s=155,c=col,edgecolor='white',lw=1.5,zorder=4)
        label(ax,x,-3.6,({0:'A',80:'B'}.get(x,str(x)+' m')),size=23,color=col,weight='bold')
        if x in (40,80): label(ax,x,3.4,'102.5 m' if x==40 else '103.5 m',size=23,color=KN)
    if not zoom:
        ax.plot([0,80],[-14,-14],c=SUB,lw=1.5,marker='|',ms=14)
        label(ax,40,-14,'水平距離 80 m',size=22,color=SUB,halo=6,bbox=dict(facecolor="white",edgecolor="none",pad=3))
    finish(fig,26 if zoom else 25)
def profile(n,x,z):
    fig=plt.figure(figsize=BOXES['wide'])
    ax=fig.add_axes([.12,.25,.84,.67])
    ax.spines[['top','right']].set_visible(False)
    ax.set(xlim=(-2,x[-1]+2),ylim=(min(z)-.4,max(z)+.45),xticks=x)
    ax.tick_params(labelsize=19,colors=INK,length=0,pad=9)
    ax.grid(axis='y',color='#D7DFE5',lw=1.2)
    ax.set_xlabel('起点からの水平距離（m）',fontsize=21,labelpad=8)
    ax.set_ylabel('標高（m）',fontsize=21,labelpad=8)
    ax.fill_between(x,z, min(z)-1, color=GROUND_FILL)
    ax.vlines(x,min(z)-1,z,colors=SUB,linestyles=':',lw=1.4)
    ax.plot(x,z,c=KN,marker='o',lw=3,ms=9)
    end=5 if n==28 else 4
    ax.plot(x[2:end],z[2:end],c=TG,marker='o',lw=4,ms=10)
    for a,b in zip(x,z):
        label(ax,a,b,f'{b:g}',size=20,offset=(25 if a==0 else 0, -21 if n==56 and a==50 else 24 if n==56 and a==100 else 18),bbox=dict(facecolor='white',edgecolor='none',pad=0.6),color=TG if a in x[2:end] else KN)
    finish(fig,n)
def cross():
    f,a=new_figure('wide')
    a.set(xlim=(0,120),ylim=(0,49))
    a.fill_between([2,51],16,28,color='#D9ECF6')
    for y in [12,16,28,32]: a.plot([2,51],[y,y],color=GROUND_LINE,lw=2)
    a.plot([2,51],[22,22],color=LV,lw=3)
    a.plot([26,26],[6,36],color=TG,lw=3)
    label(a,26,46,'平面図',size=24)
    label(a,26,3,'L',size=21,color=TG)
    label(a,26,39,'R',size=21,color=TG)
    label(a,9,22,'中心線',size=20,color=LV)
    a.annotate('',(62,22),(53,22),arrowprops=dict(arrowstyle='->',color=SUB,lw=2.8))
    xs=[64,75,81,101,107,118]
    ys=[30,30,12,12,30,30]
    a.fill_between(xs,ys,5,color=GROUND_FILL)
    a.fill_between([79,81,101,103],[18,12,12,18],18,color='#D9ECF6')
    a.plot(xs,ys,c=GROUND_LINE,lw=3)
    a.plot([91,91],[8,36],c=LV,ls='--',lw=2)
    label(a,91,44,'横断図',size=24)
    label(a,69,35,'L',size=21,color=TG)
    label(a,113,35,'R',size=21,color=TG)
    finish(f,31)
if __name__=='__main__':
    plane()
    plane(True)
    profile(28,[0,20,40,60,80],[104,103,102.5,103,103.5])
    profile(56,[0,30,50,75,90,100],[102.5,102,101.2,101.8,101,100.5])
    cross()
