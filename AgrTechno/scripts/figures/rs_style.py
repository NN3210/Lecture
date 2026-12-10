"""差し替え教材（GNSS・GIS洪水・電磁波・衛星観測）の図に共通の書式。

図を作るスクリプトは、最初にこのモジュールを読み込んで apply() を呼ぶ。

    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "scripts" / "figures"))
    import rs_style as S
    S.apply()

決まり（講義で投影して、教室の後ろから読める図にする）
- 1 枚の図で伝えることは 1 つ。注記は 5 個まで。小さな但し書きを図の中に書かない。
- 色は下の 6 色と灰色だけ。グラデーション・影・光彩・立体表現・飾りの背景は使わない。
- 文字は Yu Gothic。図の中の最小は SMALL（17 pt）、ふつうは BASE（20 pt）、強調は BIG（24 pt）。
- 線は 3 pt 前後。目盛り線は薄い灰色で、主目盛りだけ。
- 凡例の箱は使わず、線や面のすぐそばに名前を直接書く（引き出し線は短く、他の線と交差させない）。
- 文字どうし、文字と線が重ならないこと。保存した PNG を必ず自分で開いて確かめる。
- 図の寸法は 2 種類だけ。
    標準（図＋文章のスライド）: STD = (8.25, 5.0) インチ、dpi 200 → 1650×1000 px
    横長（図だけのスライド・GIF）: WIDE = (13.0, 5.02) インチ、PNG は dpi 160、GIF は dpi 110
- 背景は PAPER（スライドの地色と同じ）。
"""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

PAPER = "#FAF9F5"   # 背景（スライドの地色）
INK = "#172E38"     # 文字・軸
TEAL = "#11675F"    # 主役の色 1（緑がかった青緑）
BLUE = "#2F6F9F"    # 主役の色 2（青）
ORANGE = "#C2562B"  # 強調（赤橙）
SAND = "#D9C27A"    # 補助（黄土）
GRAY = "#8A979B"    # 補助の線・文字
LIGHT = "#DDE5E2"   # 薄い面・目盛り線
PALE = "#E5EFEB"    # 薄い青緑の面
WATER = "#A9D3E0"   # 水の面

STD = (8.25, 5.0)
WIDE = (13.0, 5.02)
DPI = 200
DPI_WIDE = 160
DPI_GIF = 110

SMALL, BASE, BIG = 17, 20, 24
LW = 3.0


def apply() -> None:
    """matplotlib の既定値を教材用に切り替える。"""
    names = {f.name for f in font_manager.fontManager.ttflist}
    family = next((n for n in ("Yu Gothic", "Meiryo", "Noto Sans CJK JP") if n in names), "sans-serif")
    plt.rcParams.update({
        "font.family": family,
        "font.size": BASE,
        "font.weight": "medium",
        "axes.labelsize": BASE,
        "axes.titlesize": BASE,
        "axes.labelweight": "medium",
        "xtick.labelsize": SMALL,
        "ytick.labelsize": SMALL,
        "axes.edgecolor": INK,
        "axes.labelcolor": INK,
        "xtick.color": INK,
        "ytick.color": INK,
        "text.color": INK,
        "axes.linewidth": 1.4,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.unicode_minus": False,
        "figure.facecolor": PAPER,
        "axes.facecolor": PAPER,
        "savefig.facecolor": PAPER,
        "lines.linewidth": LW,
        "grid.color": LIGHT,
        "grid.linewidth": 1.0,
        "mathtext.fontset": "cm",
    })


def canvas(size=STD, xlim=(0, 10), ylim=None):
    """軸のない作図用の紙。座標は x: 0〜10、y: 0〜10×(縦/横)。"""
    fig = plt.figure(figsize=size)
    ax = fig.add_axes([0, 0, 1, 1])
    if ylim is None:
        ylim = (0, (xlim[1] - xlim[0]) * size[1] / size[0])
    ax.set(xlim=xlim, ylim=ylim)
    ax.set_aspect("equal")
    ax.axis("off")
    return fig, ax


def save(fig, path: Path, wide: bool = False) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=DPI_WIDE if wide else DPI)
    plt.close(fig)
