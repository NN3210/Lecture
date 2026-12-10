"""電磁波の伝わり方と黒体放射を示す自作図を、このフォルダーに再生成する。"""

from io import BytesIO
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
import numpy as np
from PIL import Image


OUT = Path(__file__).resolve().parent
for family in ("BIZ UDGothic", "Noto Sans CJK JP", "Yu Gothic"):
    if any(font.name == family for font in font_manager.fontManager.ttflist):
        plt.rcParams["font.family"] = family
        break
plt.rcParams.update({"font.size": 17, "axes.spines.right": False,
                     "axes.spines.top": False, "axes.unicode_minus": False})
BLUE, RED, INK = "#126a82", "#b84a2b", "#1c3541"


def field_wave():
    # 斜投影で直交する二平面を表す。両振幅は異なる単位なので別々に規格化。
    fig, ax = plt.subplots(figsize=(8.6, 4.6))
    fig.subplots_adjust(left=.01, right=.97, top=.97, bottom=.03)
    ax.set(xlim=(-.55, 8.7), ylim=(-1.6, 1.68), aspect="equal")
    ax.axis("off")
    x = np.linspace(0, 6.65, 300)
    phase = 2 * np.pi * x / 3.32
    e, = ax.plot([], [], color=BLUE, lw=4, zorder=3)
    b, = ax.plot([], [], color=RED, lw=4, zorder=3)
    for a, b_end in [((0, -1.12), (0, 1.36)), ((-.49, -.38), (.72, .56)),
                     ((-.18, 0), (7.8, 0))]:
        ax.annotate("", b_end, a, arrowprops={"arrowstyle": "->", "color": INK, "lw": 1.7})
    ax.text(.03, 1.42, "電界", color=BLUE, weight="bold")
    ax.text(.57, .61, "磁界", color=RED, weight="bold")
    ax.text(6.45, -.42, "進む向き", color=INK, weight="bold")
    stems = np.linspace(.12, 6.6, 24)
    lines_e = ax.vlines(stems, 0, 0, color=BLUE, lw=.9, alpha=.5)
    lines_b = ax.vlines(stems, 0, 0, color=RED, lw=.9, alpha=.5)
    frames = []
    for angle in np.linspace(0, 2*np.pi, 32, endpoint=False):
        displacement = np.sin(phase - angle)
        e.set_data(x, displacement)
        b.set_data(x + .66*displacement, .51*displacement)
        offsets = np.sin(2*np.pi*stems/3.32 - angle)
        lines_e.set_segments([[(p, 0), (p, s)] for p,s in zip(stems,offsets)])
        lines_b.set_segments([[(p, 0), (p+.66*s, .51*s)] for p,s in zip(stems,offsets)])
        stream = BytesIO()
        fig.savefig(stream, format="png", dpi=110)
        stream.seek(0)
        frames.append(Image.open(stream).convert("RGB"))
    frames[0].save(OUT/"場の伝播.gif", save_all=True, append_images=frames[1:],
                   duration=100, loop=0, optimize=False, disposal=2)
    plt.close(fig)


def water_wave():
    fig, axes = plt.subplots(2, 1, figsize=(8.2, 4.6))
    fig.subplots_adjust(left=.06, right=.98, top=.91, bottom=.06, hspace=.25)
    x = np.linspace(-.3, 7.3, 400)
    for ax, shift, title in zip(axes, (0, .83), ("いま", "少しあと")):
        y = .55*np.sin(2*np.pi*(x-shift)/3.32)
        ax.fill_between(x, -1.05, y, color="#dbedf1")
        ax.plot(x, y, color=BLUE, lw=3)
        ax.axvline(3.32, color=INK, linestyle=":", lw=1.2)
        ax.scatter([3.32], [.55*np.sin(2*np.pi*(3.32-shift)/3.32)],
                   color=RED, s=125, zorder=5)
        ax.text(-.22, .85, title, color=INK, weight="bold")
        ax.annotate("山", (4.15+shift,.55), (4.15+shift,1.05), ha="center",
                    color=BLUE, arrowprops={"arrowstyle":"-", "color":BLUE})
        ax.set(xlim=(-.35,7.35), ylim=(-1.05,1.42))
        ax.axis("off")
    fig.savefig(OUT/"水面波.png", dpi=145)
    plt.close(fig)


def peak_curves():
    fig, ax = plt.subplots(figsize=(8.2, 5.2))
    fig.subplots_adjust(left=.18, right=.94, bottom=.17, top=.94)
    wl = np.geomspace(1, 16000, 1500)
    c, h, k = 299792458, 6.62607015e-34, 1.380649e-23
    colors = ["#425b6d", "#607a83", RED, "#388b80", "#997134", "#735e85"]
    for temp, color in zip([1000, 2000, 5800, 10000, 100000, 1000000], colors):
        m = wl * 1e-9
        exponent = h*c/(m*k*temp)
        valid = exponent < 600
        emission = np.full(m.shape, np.nan)
        emission[valid] = 2*np.pi*h*c**2 / (m[valid]**5*np.expm1(exponent[valid]))*1e-9
        ax.loglog(wl, emission, color=color, lw=2.8)
        peak = np.nanargmax(emission)
        ax.scatter(wl[peak], emission[peak], color=color, s=32)
        label = {1000:"1,000", 2000:"2,000", 5800:"5,800", 10000:"1万",
                 100000:"10万",1000000:"100万"}[temp] + " K"
        ax.annotate(label,(wl[peak],emission[peak]),xytext=(5,4),textcoords="offset points",
                    color=color, fontsize=13, weight="bold")
    ax.axvspan(380,780,color="#edd791",alpha=.32, zorder=-1)
    ax.set(xlim=(1,16000), ylim=(.4,2e16), xlabel="波長（nm）",
           ylabel="分光放射発散度（W / m² / nm）")
    ax.set_xticks([1,10,100,1000,10000], ["1","10","100","1,000","10,000"])
    ax.grid(which="major",alpha=.18)
    fig.savefig(OUT/"黒体の温度とピーク.png",dpi=145)
    plt.close(fig)


def spectrum_bands():
    fig, ax = plt.subplots(figsize=(8.2, 4.7))
    fig.subplots_adjust(left=.03, right=.98, top=.96, bottom=.02)
    ax.set(xlim=(-.1,6.1), ylim=(-.1,3.7))
    ax.axis("off")
    ax.annotate("", (6,3.25),(0,3.25), arrowprops={"arrowstyle":"->","lw":2, "color":INK})
    ax.text(0,3.38,"短波長",color=INK)
    ax.text(6,3.38,"長波長",horizontalalignment="right",color=INK)
    for i, (name, fill) in enumerate(zip(
        ["γ線", "X線", "紫外線", "可視光", "赤外線", "電波"],
        ["#d6dae8", "#d5dee7", "#e4dbef", "#f1e4bd", "#f0d4bf", "#c7dfdf"])):
        ax.add_patch(plt.Rectangle((i,2.35),.99,.65,color=fill))
        ax.text(i+.5,2.67,name,ha="center",va="center",fontsize=17,weight="bold")
    ax.annotate("可視光を拡大",xy=(3.5,2.34),xytext=(3.5,1.73),ha="center",va="center",
                fontsize=16,arrowprops={"arrowstyle":"-", "color":INK})
    colors = ["#5b4193","#365cb2","#2680be","#48a48a","#8eb454","#e1c458","#df8847","#b54136"]
    for i,color in enumerate(colors):
        ax.add_patch(plt.Rectangle((.5+5*i/8, .9),5/8+.005,.46,color=color,lw=0))
    ax.text(.5,.70,"380 nm",ha="left",va="top",fontsize=19,weight="bold")
    ax.text(5.5,.70,"780 nm",ha="right",va="top",fontsize=19,weight="bold")
    ax.text(3,.19,"波長の境界には幅がある",ha="center",fontsize=15,color=INK)
    fig.savefig(OUT/"電磁波の帯域.png", dpi=145)
    plt.close(fig)


def solar_spectra():
    # ASTM G173-03, NLR 公開値の pvlib 配布版（URL は原稿のノート）。
    # 地上の直達光と大気圏外の値を同じ法線面・同じ単位で示す。
    values = np.loadtxt(OUT/"ASTMG173.csv", delimiter=",",skiprows=2)
    wl = np.arange(280,2501)
    outer = np.interp(wl,values[:,0],values[:,1])
    direct = np.interp(wl,values[:,0],values[:,3])
    # 可読性のため、1 nm 刻みの値を10 nm幅で平均する。
    starts = np.arange(0,len(wl)-9,10)
    wl_plot = wl[starts]+4.5
    outer_plot = np.array([outer[i:i+10].mean() for i in starts])
    direct_plot = np.array([direct[i:i+10].mean() for i in starts])
    h,c,k = 6.62607015e-34,299792458,1.380649e-23
    m = wl*1e-9
    temp = 5800
    # ステファン・ボルツマンの法則と太陽定数で1 AUの放射照度に規格化する。
    blackbody = 2*np.pi*h*c**2/(m**5*np.expm1(h*c/(m*k*temp)))
    blackbody *= 1e-9*1361/(5.670374419e-8*temp**4)
    fig, ax = plt.subplots(figsize=(8.2,4.8))
    fig.subplots_adjust(left=.16,right=.94,top=.96,bottom=.19)
    ax.axvspan(380,780,color="#f4e7c2",alpha=.65,zorder=-1)
    ax.plot(wl,blackbody,color=INK, lw=2.6, ls="--", label="5,800 Kの黒体")
    ax.plot(wl_plot,outer_plot,color=RED, lw=2.5, label="大気圏外")
    ax.plot(wl_plot,direct_plot,color=BLUE, lw=2.5, label="地上の直達光")
    ax.set(xlim=(280,2500),ylim=(0,2.08),xlabel="波長（nm）",
           ylabel="分光放射照度（W / m² / nm）")
    ax.set_xticks([500,1000,1500,2000,2500])
    ax.set_yticks([0,0.5,1,1.5,2])
    ax.grid(axis="y",alpha=.18)
    ax.legend(loc="upper right",frameon=False,fontsize=17)
    ax.annotate("吸収の谷",xy=(1400,.015),xytext=(1560,.65),color=BLUE,
                fontsize=16,arrowprops={"arrowstyle":"->","color":BLUE})
    fig.savefig(OUT/"太陽スペクトルの三曲線.png",dpi=145)
    plt.close(fig)


if __name__ == "__main__":
    field_wave()
    water_wave()
    peak_curves()
    spectrum_bands()
    solar_spectra()
