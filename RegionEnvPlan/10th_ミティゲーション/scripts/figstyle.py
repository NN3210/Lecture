"""講義の図を配置寸法のまま描く。new_figure は (fig, ax) を返す。"""
import os
from pathlib import Path

os.environ["MPLCONFIGDIR"] = str(Path(__file__).resolve().parent / "_fontcache")
import sys
from importlib.util import find_spec

# この PC のシステム版 matplotlib 3.7 は NumPy 2 と非互換。
# -I でも互換版と不足する依存だけを既設のユーザー領域から読み込む。
import site
from importlib.machinery import PathFinder
from importlib.util import module_from_spec
from importlib.metadata import version

user = site.getusersitepackages()
for name in ("packaging", "six", "matplotlib"):
    if name in sys.modules:
        continue
    if find_spec(name) and not (name == "matplotlib" and version(name).startswith("3.7")
                                and version("numpy").startswith("2.")):
        continue
    spec = PathFinder.find_spec(name, [user])
    if spec:
        sys.modules[name] = module_from_spec(spec)
        spec.loader.exec_module(sys.modules[name])

import matplotlib as mpl
mpl.use("Agg")
from matplotlib import font_manager, pyplot as plt

INK, BG, WHITE, BLACK = "#292929", "#F2F2F2", "#FFFFFF", "#000000"
RED, GREEN, LIGHT_GREEN = "#EA5548", "#70AD47", "#B5CC7A"
BLUE, TABLE_BLUE, CALLOUT = "#339CDE", "#4472C4", "#99C7FF"
PURPLE, PAGE = "#533594", "#9C7EE0"
YELLOW, LIGHT_YELLOW, GRAY = "#FFC000", "#FFF9A8", "#A5A5A5"
DPI = 200

# メイリオは TTC の先頭の書体。ファイルを抽出せず直接登録する。
FONT = Path("C:/Windows/Fonts/meiryo.ttc")
font_manager.fontManager.addfont(FONT)
JP_FONT = font_manager.FontProperties(fname=FONT).get_name()
mpl.rcParams.update({"font.family": JP_FONT, "font.size": 18, "text.color": INK,
                     "axes.labelcolor": INK, "axes.edgecolor": INK,
                     "xtick.color": INK, "ytick.color": INK})


def new_figure(width_cm, height_cm, *, transparent=False):
    bg = "none" if transparent else BG
    fig, ax = plt.subplots(figsize=(width_cm / 2.54, height_cm / 2.54),
                           dpi=DPI, facecolor=bg)
    ax.set_facecolor(bg)
    return fig, ax


def save(fig, out):
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with mpl.rc_context({"savefig.bbox": None}):
        fig.savefig(out, dpi=DPI, facecolor=fig.get_facecolor(),
                    transparent=fig.get_facecolor()[3] == 0)
    return out


def samples():
    folder = Path(__file__).resolve().parents[1] / "figures"
    for name, w, h in [("bar", 14.3, 13.6), ("line", 31, 12.5), ("full", 31.9, 14.8)]:
        fig, ax = new_figure(w, h)
        fig.subplots_adjust(left=.14 if name == "bar" else .09, right=.95,
                            bottom=.15, top=.80)
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.tick_params(length=0, pad=10)
        ax.set_axisbelow(True)
        ax.grid(axis="y", color=GRAY, alpha=.45)
        ax.set_ylim(0, 10)
        ax.set_yticks(range(0, 11, 2))
        if name == "bar":
            bars = ax.bar(["草地", "水辺", "林縁"], [8, 5, 3], width=.58,
                          color=[GREEN, BLUE, LIGHT_GREEN])
            ax.bar_label(bars, padding=5)
            title = "環境ごとの確認種数（仮想例）"
        else:
            years = list(range(2020, 2027))
            ax.set_xticks(years, [f"{y}年" for y in years])
            series = [("草地", GREEN, [2, 4, 3, 5, 7, 7, 9], "o")]
            if name == "full":
                series.append(("水辺", BLUE, [7, 6, 6, 5, 4, 5, 6], "s"))
            for label, color, values, marker in series:
                ax.plot(years, values, marker=marker, ms=13, lw=4, color=color, label=label)
            if name == "full":
                ax.legend(loc="upper left", ncol=2, frameon=False)
            title = ("草地" if name == "line" else "草地と水辺") + "で確認した種数の推移（仮想例）"
        ax.set_title(title, loc="left", fontsize=19 if name == "bar" else 24, pad=18)
        save(fig, folder / f"_sample_{name}.png")
        plt.close(fig)


if __name__ == "__main__":
    samples()
