#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""全体の整合チェック（統括）で決めた修正を仕様 JSON に反映する。1 回だけ実行する記録用スクリプト。

実行: python notes/session07_08_20261203/fix_pass1.py   （Surveying/ で）
"""
import json
import sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

ROOT = Path(__file__).resolve().parents[2]
D7 = ROOT / "materials/slides/第07回_水準測量I/spec/slides"
D8 = ROOT / "materials/slides/第08回_水準測量IIと間接水準測量/spec/slides"


def path(sid):
    return (D7 if sid.startswith("07") else D8) / f"{sid}.json"


def load(sid):
    return json.loads(path(sid).read_text(encoding="utf-8"))


def save(sid, s):
    path(sid).write_text(json.dumps(s, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def edit(sid, fn):
    s = load(sid)
    before = json.dumps(s, ensure_ascii=False, sort_keys=True)
    fn(s)
    after = json.dumps(s, ensure_ascii=False, sort_keys=True)
    if before == after:
        print(f"-- {sid}: 変更なし（すでに反映済みか、対象が見つからない）")
    else:
        save(sid, s)
        print(f"ok {sid}")


def sub_tex(o, old, new, hits):
    """入れ子をたどり、キー tex の文字列の old を new に置き換える。"""
    if isinstance(o, dict):
        for k, v in list(o.items()):
            if k == "tex" and isinstance(v, str):
                if new in v:
                    continue
                if old in v:
                    o[k] = v.replace(old, new)
                    hits.append(1)
            else:
                sub_tex(v, old, new, hits)
    elif isinstance(o, list):
        for v in o:
            sub_tex(v, old, new, hits)


def tex(sid, old, new):
    def fn(s):
        hits = []
        sub_tex(s, old, new, hits)
    edit(sid, fn)


def setk(sid, **kv):
    def fn(s):
        for k, v in kv.items():
            if v is None:
                s.pop(k, None)
            else:
                s[k] = v
    edit(sid, fn)


def colors(sid, cols):
    def fn(s):
        for c, col in zip(s["compare"], cols):
            c["color"] = col
    edit(sid, fn)


# ---------- 色: 構成案が指定した誤差・補正の色を戻す（指針 4.1 を「意味で色を付ける」に改めたため） ----------
tex("07-45", "\\Delta C &=", "\\er{\\Delta C} &=")
tex("07-49", "= 4\\U{mm}", "= \\er{4\\U{mm}}")
tex("07-53", "\\Delta C = ", "\\er{\\Delta C} = ")
tex("07-54", "\\Delta C = ", "\\er{\\Delta C} = ")
tex("08-03", "\\Delta C &=", "\\er{\\Delta C} &=")
tex("08-11", "4\\U{mm} < 10\\U{mm}", "\\er{4\\U{mm}} < 10\\U{mm}")
tex("08-55", "w = +0.016", "\\er{w} = +0.016")
tex("08-56", " c &=", " \\er{c} &=")

# 同じ量は同じ色: 凡例・まとめの式を本文の式と同じ色にする
tex("07-11", "H_A", "\\kn{H_A}")
tex("07-11", "H_B", "\\tg{H_B}")
tex("08-04", "H = h - N", "\\lv{H} = \\kn{h} - \\tg{N}")
tex("08-47", "H = h - N", "\\lv{H} = \\kn{h} - \\tg{N}")
tex("08-52", "H = h - N", "\\lv{H} = \\kn{h} - \\tg{N}")
tex("08-52", "s\\sin\\alpha + i - t + c", "s\\sin\\alpha + \\kn{i} - \\tg{t} + \\er{c}")
tex("08-37", "i = 1.50", "\\kn{i} = 1.50")
tex("08-37", "t = 1.80", "\\tg{t} = 1.80")


def f0847(s):
    s["steps"][0]["body"] = "GNSS で楕円体高 <k><i>h</i></k> を測る"
    s["steps"][1]["body"] = "ジオイド・モデルから <t><i>N</i></t> を求める"
    # 事実の確かめ: 2025 年 4 月施行の準則改正で GNSS 標高測量（3 級水準測量）が導入された。
    # 「旧称」とは書かない（改称と確かめられなかったため）。
    s["lead"] = "2025 年 4 月から、公共測量の 3 級水準測量に使える"
    s["notes"] = s["notes"].replace(
        "この方法は以前は GNSS 水準測量と呼ばれていましたが、いまは GNSS 標高測量といい、2025 年の準則改正で 3 級水準測量に使えるようになりました。",
        "この方法を GNSS 標高測量といいます。2025 年 4 月の作業規程の準則の改正で、公共測量の 3 級水準測量に使えるようになりました。",
    )


edit("08-47", f0847)

# ---------- 列の色: 色の意味に当てはまらない並置は灰にそろえる ----------
colors("07-10", ["g", "g"])
colors("07-17", ["g", "g", "g"])
colors("07-33", ["g", "g"])
colors("08-29", ["g", "g"])
colors("08-36", ["g", "g"])


# ---------- 面の文字 ----------
def f0710(s):
    s["compare"][1]["items"][0] = "衛星測位の高さ − ジオイド高"


edit("07-10", f0710)


def f0705(s):
    s["steps"][2]["body"] = "遠い点まで、どうつないで記録するか"
    s["steps"][3]["body"] = "視線が完全に水平でなかったら？"


edit("07-05", f0705)


def f0805(s):
    s["steps"][1]["body"] = "許容範囲内の差は、どう片づけるか"


edit("08-05", f0805)

# 07-37: 「次回に計算する」は面から外す（ノートにある）
setk("07-37", lead=None)


# 07-46: 巻尺の式を、標尺の式と同じ形（1 m あたりの誤差 × 測った長さ）で見せる
def f0746(s):
    a, b = s["compare"]
    a["items"] = ["<i>δ</i>/<i>ℓ</i>: 1 m あたりの尺定数", "測った距離 <i>L</i> に比例"]
    a["tex"] = "\\left\\{\\dfrac{\\delta}{\\ell} + (T - T_0)\\,\\alpha\\right\\} L"
    b["items"] = ["<i>C</i><sub>0</sub>: 1 m あたりの標尺改正数", "測った高低差 Δ<i>H</i> に比例"]
    b["tex"] = "\\{C_0 + (T - T_0)\\,\\alpha\\}\\,\\Delta H"
    add = "巻尺の式の δ は尺定数、ℓ は巻尺の全長で、δ/ℓ が目盛 1 m あたりの誤差です。"
    if add not in s["notes"]:
        s["notes"] = s["notes"].replace(
            "標尺も同じで、", add + "標尺も同じで、", 1
        )


edit("07-46", f0746)


# 08-26: 水平な視準線は他の図と同じ緑の破線、曲がった実際の視線は黒の実線
def f0826(s):
    s["figure"]["brief"] = (
        "08-24-fig と同じ構図を小さく描く。丸みを誇張した地表（茶の線、下側を淡い茶で塗る）。"
        "左にレベル（濃い灰）、右の遠くに標尺を鉛直に立てる。レベルの高さを通る水準面を緑の曲線（地表と同じ丸み）で描く。"
        "レベルから右へまっすぐ伸びる水平な視準線（光がまっすぐ進んだ場合）を緑の破線、"
        "下向きに少し曲がった実際の視線を黒の実線で描く。"
        "標尺の位置で、緑の破線と黒の実線の差（緑の破線が上）を赤紫の寸法線（気差）、"
        "黒の実線と水準面の残りの差を赤紫の寸法線（両差）で示す。気差は両差より短く描く。"
    )


edit("08-26", f0826)

# ---------- つなぎの問い: 渡した問いと受けた問いを同じ文にする ----------
setk("07-12", bridge_in=load("07-11")["bridge_out"])
setk("07-52", bridge_in=load("07-51")["bridge_out"])
setk("08-06", bridge_in=load("08-05")["bridge_out"])
setk("08-13", bridge_out="許容範囲の内側に残った差は、どう片づけるか")
setk("08-14", bridge_in="許容範囲の内側に残った差は、どう片づけるか")
setk("08-22", bridge_out="遠くを見るとき、視線は水平なままか")
setk("08-39", bridge_out="角度と距離のほかに、高さを測る方法はあるか")
setk("08-40", bridge_in="角度と距離のほかに、高さを測る方法はあるか")
setk("08-50", bridge_in=load("08-49")["bridge_out"])


def n0839(s):
    s["notes"] = s["notes"].replace(
        "さて、角度と距離のほかに、高さを測る方法はもう 1 つあります。何でしょうか。",
        "さて、角度と距離のほかに、高さを測る方法はあるでしょうか。",
    )


edit("08-39", n0839)


def n0840(s):
    s["notes"] = s["notes"].replace(
        "ここまでは、角度と距離を測って高低差を出す方法でした。高さを測る方法はもう 1 つあります。衛星測位、GNSS です。",
        "角度と距離のほかに、高さを測る方法はあるでしょうか。あります。衛星測位、GNSS です。",
    )


edit("08-40", n0840)


def n0814(s):
    s["notes"] = s["notes"].replace(
        "では、許容範囲の内側に残った差はどうするか。これが次の節です。",
        "では、許容範囲の内側に残った差は、どう片づけるのでしょうか。これがこの節の問いです。",
    )


edit("08-14", n0814)
