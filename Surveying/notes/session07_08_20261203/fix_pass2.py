#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""図の全体チェック（統括）で決めた修正を仕様 JSON に反映する。1 回だけ実行する記録用スクリプト。

- wide の図を half の枠に使い回すと文字が半分以下に縮む（20 pt → 9 pt）。half 用に同じ場面を描き直す。
- 標高 0 m の面は、どの図でも緑の水平な実線にそろえる。
- 絵（illustration）の画風の言い方をそろえる。

実行: python notes/session07_08_20261203/fix_pass2.py   （Surveying/ で）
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


def edit(sid, fn):
    p = path(sid)
    s = json.loads(p.read_text(encoding="utf-8"))
    before = json.dumps(s, ensure_ascii=False, sort_keys=True)
    fn(s)
    if before == json.dumps(s, ensure_ascii=False, sort_keys=True):
        print(f"-- {sid}: 変更なし")
    else:
        p.write_text(json.dumps(s, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"ok {sid}")


def f0714(s):
    s["figure"] = {
        "id": "07-14-fig",
        "box": "half",
        "kind": "diagram",
        "brief": (
            "07-13-fig と同じ場面を、half の枠に合わせて描き直す（縮小して貼らない）。地面の断面。"
            "左に既知点 A（青の丸）、右に求点 B（橙の丸、A より 0.635 m 高い）。両点の真上に標尺を鉛直に立て、"
            "中央にレベル（濃い灰、三脚つき）。レベルから左右へ水平な視準線（緑の破線）を標尺まで伸ばす。"
            "A の標尺の読みを青の寸法線、B の標尺の読みを橙の寸法線で、視準線との交点から標尺の下端まで示し、"
            "それぞれに BS 1.582（青）、FS 0.947（橙）と添える。3 つの部品の間隔を詰め、文字は 18 pt 以上。"
        ),
        "labels": ["A", "B", "BS 1.582", "FS 0.947"],
    }


def f0725(s):
    s["figure"] = {
        "id": "07-25-fig",
        "box": "half",
        "kind": "diagram",
        "brief": (
            "07-23-fig と同じ路線を、half の枠に合わせて描き直す（縮小して貼らない）。上り下りのある地面の断面。"
            "左から既知点 A（青の丸印）、TP1・TP2（灰の丸印、文字は付けない）、求点 B（橙の丸印）。"
            "各点に標尺を鉛直に立て、各区間の中央に小さなレベル（濃い灰）。各レベルから左右の標尺へ水平な視準線（緑の破線）。"
            "読みの位置に、後視は青の矢印、前視は橙の矢印を付ける（数値は入れない）。"
            "図の上の余白に凡例を 1 行: 青の矢印「後視」、橙の矢印「前視」。据付の番号は書かない。文字は 18 pt 以上。"
        ),
        "labels": ["A", "B", "後視", "前視"],
    }


def f0834(s):
    s["figure"] = {
        "id": "08-34-fig",
        "box": "half",
        "kind": "diagram",
        "brief": (
            "08-32-fig と同じ場面を、half の枠に合わせて描き直す（縮小して貼らない）。地面の断面（茶の線、下側を淡い茶で塗る）。"
            "左の低い地面に点 A（青の丸印）、右の高い地面に点 B（橙の丸印）。A の真上に三脚の器械（濃い灰）、B の真上に目標のポール。"
            "器械の中心から目標へ斜めの黒の実線 s、器械の中心を通る水平線（緑の破線）、その間の角 α の黒の円弧、"
            "目標から水平線へ下ろした鉛直の黒の寸法線 s sin α。A の地面から器械の中心まで青の寸法線 i、"
            "B の地面から目標まで橙の寸法線 t。A の地面の高さから灰の補助線を右へ引き、B の地面までを黒の寸法線 ΔH。"
            "A と B の間隔を詰め、縦を大きく使う。文字は 18 pt 以上。"
        ),
        "labels": ["A", "B", "i", "t", "ΔH", "s", "α", "s sin α"],
    }


def f0730(s):
    f = s["figure"]
    f["brief"] = (
        "左端の下に標高 0 m の面（緑の水平な実線）。その上に地面（茶の線、下側を淡い茶で塗る）、地面の上に既知点 A（青の丸印）。"
        "A の真上に標尺を鉛直に立て、右側にレベル（濃い灰）。標高 0 m の面から A の地面までを青の両矢印の寸法線で H_A = 10.000、"
        "A の地面から標尺の読みの位置までを青の寸法線で BS = 1.582。読みの位置を通ってレベルへ水平に延びる視準線（緑の破線）。"
        "図の左端に、標高 0 m の面から視準線までを緑の両矢印で HI = 11.582。縮尺は問わず、標高 0 m の面と地面の間は波線で省略してよい。"
    )
    f["labels"] = ["標高 0 m", "既知点 A", "H_A 10.000", "BS 1.582", "HI 11.582", "視準線", "レベル"]


STYLE = "平らな塗りとやさしい線の、明るく穏やかな絵。"


def style(old):
    def fn(s):
        b = s["figure"]["brief"]
        if old not in b:
            return
        s["figure"]["brief"] = b.replace(old, STYLE)
    return fn


edit("07-14", f0714)
edit("07-25", f0725)
edit("08-34", f0834)
edit("07-30", f0730)
edit("07-01", style("平らで明るい線画調の穏やかな絵。"))
edit("07-22", style("穏やかな昼の光で、柔らかい水彩調。"))
edit("08-01", style("平らで明るい線画調の配色、青空と緑の丘。"))
edit("08-30", style("空は淡い青、丘は緑と茶で穏やかな色調。"))
edit("08-40", style("穏やかな昼の空。人物は描かない。やさしい線とやわらかい色合いの絵。"))
