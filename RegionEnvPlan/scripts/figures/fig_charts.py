# -*- coding: utf-8 -*-
"""教科書の表・図のデータ（data/textbook_data.json）からグラフを描く。
09-15, 09-17, 09-20, 09-21, 09-22, 09-23, 09-25, 09-27, 09-31, 09-33
"""
import json
from decimal import ROUND_HALF_UP, Decimal
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "deck_v2"))
import figlib as F  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

DECK = Path(__file__).resolve().parents[2] / "9th_HillyMountain_中山間地域の現状と課題"
D = json.loads((DECK / "data" / "textbook_data.json").read_text(encoding="utf-8"))
TYPES = ["都市的地域", "平地農業地域", "中間農業地域", "山間農業地域"]
TCOL = [F.TYPE_COLORS[t] for t in TYPES]
SEQ3 = ["#F6D9C9", "#EE9A6B", F.MID]          # 淡 → 濃（橙の 3 段）
SEQ3_TXT = [F.INK, F.INK, F.WHITE]


def rnd(v):
    """四捨五入（Python の round は 8.5 を 8 にするので使わない）。"""
    return int(Decimal(str(v)).quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def fig_15():
    """農村（DID 以外）と都市（DID）: 面積と人口。"""
    fig, ax = F.new_chart("wide", left=0.12, right=0.97, bottom=0.08, top=0.80)
    t = D["本文_DID以外"]
    rows = [("面積", t["面積"], 100 - t["面積"]), ("人口", t["人口"], 100 - t["人口"])]
    ys = [1, 0]
    for y, (name, rural, urban) in zip(ys, rows):
        ax.barh(y, rural, height=0.56, color=F.MTN, edgecolor=F.WHITE, linewidth=2, zorder=3)
        ax.barh(y, urban, left=rural, height=0.56, color=F.URBAN, edgecolor=F.WHITE, linewidth=2, zorder=3)
        ax.text(rural / 2, y, f"農村 {rural} %", ha="center", va="center", color=F.WHITE, fontsize=28,
                fontweight="bold", zorder=4)
        if urban >= 10:
            ax.text(rural + urban / 2, y, f"都市 {urban} %", ha="center", va="center", color=F.WHITE,
                    fontsize=28, fontweight="bold", zorder=4)
        else:
            ax.text(100, y + 0.40, f"都市 {urban} %", ha="right", va="bottom", color=F.URBAN, fontsize=24,
                    fontweight="bold", zorder=4)
    ax.set_yticks(ys)
    ax.set_yticklabels([r[0] for r in rows], fontsize=28, fontweight="bold")
    ax.set_xlim(0, 100)
    ax.set_ylim(-0.5, 1.75)
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.tick_params(length=0)
    ax.set_xticks([])
    F.save(fig, DECK, "09-15-fig")


def fig_17():
    """中山間地域（中間＋山間）が全国に占める割合。"""
    t = {r[0]: r for r in D["表6.1"]["rows"]}
    items = [("総面積", "総面積（千ha）"), ("総農家数", "総農家数（千戸）"), ("耕地面積", "耕地面積（千ha）"),
             ("農業粗生産額", "農業粗生産額（億円）"), ("総人口", "総人口（千人）")]
    fig, ax = F.new_chart("wide", left=0.20, right=0.93, bottom=0.05, top=0.86)
    n = len(items)
    ys = np.arange(n)[::-1]
    for y, (name, key) in zip(ys, items):
        tot, mid, mtn = t[key][3], t[key][4], t[key][5]
        ax.barh(y, 100, height=0.6, color=F.FACE, zorder=2)
        ax.barh(y, mid, height=0.6, color=F.MID, edgecolor=F.WHITE, linewidth=1.5, zorder=3)
        ax.barh(y, mtn, left=mid, height=0.6, color=F.MTN, edgecolor=F.WHITE, linewidth=1.5, zorder=3)
        ax.text(tot + 1.5, y, f"{tot:.0f} %", ha="left", va="center", fontsize=26, fontweight="bold",
                color=F.INK, zorder=4)
    ax.set_yticks(ys)
    ax.set_yticklabels([i[0] for i in items], fontsize=24)
    ax.set_xlim(0, 100)
    ax.set_ylim(-0.6, n - 0.4)
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.tick_params(length=0)
    ax.set_xticks([])
    ax.text(100, n - 0.42, "全国 = 100 %", ha="right", va="bottom", fontsize=20, color=F.SUB)
    h = [Rectangle((0, 0), 1, 1, fc=F.MID), Rectangle((0, 0), 1, 1, fc=F.MTN)]
    ax.legend(h, ["中間農業地域", "山間農業地域"], loc="lower left", bbox_to_anchor=(0.0, 1.0), ncol=2,
              frameon=False, fontsize=22, handlelength=1.0, handleheight=1.0, borderaxespad=0.0,
              columnspacing=1.6, handletextpad=0.4)
    F.save(fig, DECK, "09-17-fig")


def _stack(fig_id, names, parts, part_names, colors, txt, **kw):
    fig, ax = F.new_chart("wide", left=0.20, right=0.97, bottom=0.04, top=0.86)
    kw.setdefault("min_label", 4.5)
    labels = [[rnd(v) for v in p] for p in parts]
    norm = [[v * 100.0 / sum(p) for v in p] for p in parts]      # 四捨五入で 99〜101 になる行の幅をそろえる
    F.stacked100(ax, names, norm, part_names, colors, text_colors=txt, size=24, legend=False, **kw)
    for t in list(ax.texts):
        t.remove()
    ys = list(range(len(names)))[::-1]
    for y, row, lab in zip(ys, norm, labels):
        left = 0.0
        for j, (v, lv) in enumerate(zip(row, lab)):
            if v >= kw["min_label"]:
                ax.text(left + v / 2, y, str(lv), ha="center", va="center", fontsize=24, color=txt[j],
                        fontweight="bold", zorder=4)
            left += v
    hs = [Rectangle((0, 0), 1, 1, fc=c) for c in colors]
    many = len(part_names) >= 5
    fig.legend(hs, part_names, loc="upper left", bbox_to_anchor=(0.03 if many else 0.20, 0.995),
               ncol=len(part_names), frameon=False, fontsize=20 if many else 22, handlelength=1.0,
               handleheight=1.0, columnspacing=0.9 if many else 1.3, handletextpad=0.4, borderaxespad=0.0)
    for lab, nm in zip(ax.get_yticklabels(), names):
        lab.set_fontsize(24)
        if nm in F.TYPE_COLORS:
            lab.set_color(F.TYPE_COLORS[nm])
            lab.set_fontweight("bold")
    ax.axhline(len(names) - 1.5, color=F.RULE, lw=1.2, zorder=1)
    F.save(fig, DECK, fig_id)


def fig_20():
    r = D["表6.2"]["rows"]
    names = ["全国"] + TYPES
    _stack("09-20-fig", names, [r[n][:3] for n in names], ["1/100 未満", "1/100〜1/20", "1/20 以上"],
           SEQ3, SEQ3_TXT)


def fig_22():
    r = D["図6.1"]["rows"]
    names = ["全国"] + TYPES
    _stack("09-22-fig", names, [r[n] for n in names], ["30 分未満", "30 分〜1 時間", "1 時間以上"],
           SEQ3, SEQ3_TXT)


def fig_27():
    r = D["表6.3"]["rows"]
    # 5 区分を 3 つにまとめる（29 戸以下／30〜99 戸／100 戸以上）
    groups = [["9戸以下", "10〜29戸"], ["30〜49戸", "50〜99戸"], ["100戸以上"]]
    cols = D["表6.3"]["columns"]
    names = ["全国"] + TYPES
    parts = [[sum(Decimal(str(r[c][cols.index(n)])) for c in g) for g in groups] for n in names]
    parts = [[float(v) for v in p] for p in parts]
    colors = [F.ISSUE, "#DDE1E6", "#9AA5B1"]
    txt = [F.WHITE, F.INK, F.INK]
    _stack("09-27-fig", names, parts, ["29 戸以下", "30〜99 戸", "100 戸以上"], colors, txt, min_label=5.0)


def fig_21():
    r = D["表6.2"]["rows"]
    fig = F.plt.figure(figsize=F.BOXES["wide"], facecolor="white")
    axl = fig.add_axes((0.20, 0.05, 0.34, 0.72))
    axr = fig.add_axes((0.62, 0.05, 0.34, 0.72))
    F.hbar(axl, TYPES, [r[t][3] for t in TYPES], colors=TCOL, unit=" %", xmax=85, size=24)
    F.hbar(axr, TYPES, [r[t][5] for t in TYPES], colors=TCOL, unit="", xmax=1250, size=24, fmt="{:,.0f}")
    axr.set_yticklabels([])
    for lab, c in zip(axl.get_yticklabels(), TCOL):
        lab.set_color(c)
        lab.set_fontweight("bold")
    fig.text(0.20, 0.86, "水田の整備率", fontsize=26, fontweight="bold", color=F.INK, ha="left", va="bottom")
    fig.text(0.62, 0.86, "労働生産性（円/時間）", fontsize=26, fontweight="bold", color=F.INK, ha="left",
             va="bottom")
    F.save(fig, DECK, "09-21-fig")


def fig_23():
    items = D["図6.2"]["items"]
    names = [i[0].replace("，", "、") for i in items]
    vals = [rnd(i[1]) for i in items]
    fig, ax = F.new_chart("wide", left=0.40, right=0.95, bottom=0.03, top=0.98)
    F.hbar(ax, names, vals, colors=[F.SUB] * len(vals), highlight=[0], unit=" %", xmax=58, size=22, bar_h=0.66)
    F.save(fig, DECK, "09-23-fig")


def fig_33():
    items = D["図6.4"]["items"][:7]
    names = [i[0] for i in items]
    vals = [rnd(i[1]) for i in items]
    fig, ax = F.new_chart("wide", left=0.40, right=0.95, bottom=0.03, top=0.98)
    F.hbar(ax, names, vals, colors=[F.SUB] * len(vals), highlight=[0, 1, 2], unit=" %", xmax=62, size=24,
           bar_h=0.64)
    F.save(fig, DECK, "09-33-fig")


def fig_25():
    t = {r[0]: r for r in D["表6.1"]["rows"]}["高齢者人口率"]
    names = ["全国", "中間農業地域", "山間農業地域"]
    vals = [float(t[2].strip("%")), t[4], t[5]]
    fig, ax = F.new_chart("side", left=0.36, right=0.93, bottom=0.06, top=0.80)
    fig.text(0.04, 0.90, "高齢者の割合（1995 年）", fontsize=24, color=F.INK, ha="left", va="center")
    F.hbar(ax, names, vals, colors=[F.SUB, F.MID, F.MTN], unit=" %", xmax=36, size=26, fmt="{:.1f}", bar_h=0.56)
    for lab, c in zip(ax.get_yticklabels(), [F.SUB, F.MID, F.MTN]):
        lab.set_color(c)
        lab.set_fontweight("bold")
    F.save(fig, DECK, "09-25-fig")


def fig_31():
    """農村活性化のために今後重要と考える取組み（項目 × 地域類型の表を色の濃さで見せる）。"""
    rows = D["図6.3"]["rows"]
    rename = {"工業投入企業誘致等": "企業誘致など", "新規就農支援": "新規就農の支援", "販売促進": "販売の促進",
              "加工支援": "加工の支援", "共同活動支援": "共同活動の支援", "交流支援": "交流の支援",
              "公社設立": "公社の設立", "女性起業支援": "女性の起業支援"}
    items = list(rows.keys())[:5]          # 上位 5 項目だけ描く（残りはノートのメモへ）
    fig, ax = F.new_figure("wide", margins=(0.0, 0.0, 1.0, 1.0))
    ax.set_xlim(0, 12.1)
    ax.set_ylim(0, 4.9)
    x0, cw, top, rh = 3.55, 2.05, 4.22, 0.80
    for j, t in enumerate(TYPES):
        ax.add_patch(Rectangle((x0 + j * cw + 0.04, top + 0.04), cw - 0.08, 0.56, fc=F.TYPE_TINTS[t],
                               ec=F.TYPE_COLORS[t], lw=F.AUX))
        ax.text(x0 + j * cw + cw / 2, top + 0.32, t, ha="center", va="center", fontsize=20, fontweight="bold",
                color=F.TYPE_COLORS[t])
    vmax = 60.0
    for i, it in enumerate(items):
        y = top - (i + 1) * rh
        ax.text(x0 - 0.2, y + rh / 2, rename.get(it, it), ha="right", va="center", fontsize=24, color=F.INK)
        for j, v in enumerate(rows[it]):
            a = min(1.0, v / vmax)
            col = tuple(1 - a * (1 - c) for c in (0xC2 / 255, 0x25 / 255, 0x5C / 255))
            ax.add_patch(Rectangle((x0 + j * cw + 0.04, y + 0.03), cw - 0.08, rh - 0.06, fc=col, ec="none"))
            ax.text(x0 + j * cw + cw / 2, y + rh / 2, f"{rnd(v)} %", ha="center", va="center", fontsize=24,
                    fontweight="bold", color=F.WHITE if a > 0.62 else F.INK)
    F.save(fig, DECK, "09-31-fig")


if __name__ == "__main__":
    which = sys.argv[1:] or ["15", "17", "20", "21", "22", "23", "25", "27", "31", "33"]
    for w in which:
        globals()[f"fig_{w}"]()
        print("ok", w)
