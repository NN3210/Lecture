#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""第11回 写真測量・UAV・点群: 構成案 2.1〜2.7 の数値を式から検算し、仕様 JSON に同じ値が載っているかを確かめる。

使い方（Surveying/ で）:
  python scripts/deck_v2/check_session11.py
終了コード: 食い違いがあれば 1。
"""
import json
import re
import sys
import unicodedata
from fractions import Fraction as F
from math import ceil, hypot
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

ROOT = Path(__file__).resolve().parents[2]
DECK = ROOT / "materials/slides/第11回_写真測量・UAV・点群"
count = {"OK": 0, "NG": 0}


def ok(name, cond, detail=""):
    mark = "OK" if cond else "NG"
    count[mark] += 1
    print(f"{mark:<5}{name}" + (f" … {detail}" if detail else ""))


def eq(name, got, want):
    """分数どうしの厳密な比較。want は構成案の値（文字列か整数）。"""
    ok(f"{name} = {want}", got == F(want), f"計算値 {float(got):g}")


# ---- 2.1 講義のカメラと現場（長さは m）
f = F("0.012")
d = F("0.000003")
nx, ny = 5000, 4000
H = F(60)
M = H / f
G = d * M
S2, S1 = nx * G, ny * G
eq("2.1 縮尺の分母 M", M, 5000)
eq("2.1 地上画素寸法 G (cm)", G * 100, "1.5")
eq("2.1 写る範囲の横 (m)", S2, 75)
eq("2.1 写る範囲の進む向き (m)", S1, 60)
G120 = d * F(120) / f
eq("2.1 対地高度 120 m の G (cm)", G120 * 100, 3)
eq("2.1 120 m の横 (m)", nx * G120, 150)
eq("2.1 120 m の進む向き (m)", ny * G120, 120)
eq("2.1 120 m の面積の倍率", (nx * G120) * (ny * G120) / (S1 * S2), 4)
eq("2.1 G を 1 cm にする高さ (m)", F("0.01") / d * f, 40)
H_hill = F(80) - F(32)
eq("2.1 丘の対地高度 (m)", H_hill, 48)
eq("2.1 畑の対地高度 (m)", F(80) - F(20), 60)
eq("2.1 丘の縮尺の分母", H_hill / f, 4000)
eq("2.1 丘の G (cm)", d * H_hill / f * 100, "1.2")

# ---- 2.2 比高による像のずれ
h_tree = F(10)
dr = 1200 * h_tree / H
eq("2.2 像のずれ Δr (画素)", dr, 200)
eq("2.2 Δr を地面の長さに (m)", dr * G, 3)
root_px = F(1000)
eq("2.2 根元の中心からの距離 (m)", root_px * G, 15)
top_ground = root_px * G * H / (H - h_tree)
eq("2.2 てっぺんが地面に写る位置 (m)", top_ground, 18)
eq("2.2 てっぺんの中心からの画素", top_ground / G, 1200)
eq("2.2 根元との差 (画素)", top_ground / G - root_px, 200)

# ---- 2.3 視差
B = F(12)
b = B / G
eq("2.3 地面の視差 b (画素) = B ÷ G", b, 800)
eq("2.3 地面の視差 b (画素) = f B / H ÷ δ", f * B / H / d, 800)
eq("2.3 地面の視差 b (画素) = 4000 × 0.20", ny * F("0.20"), 800)
p_top = f * B / (H - h_tree) / d
eq("2.3 てっぺんの視差 (画素)", p_top, 960)
dp = p_top - b
eq("2.3 視差差 Δp (画素)", dp, 160)
eq("2.3 高さ h (m)", H * dp / (b + dp), 10)
eq("2.3 近似式 H Δp ÷ b (m)", H * dp / b, 12)
eq("2.3 近似式との差 (m)", H * dp / b - H * dp / (b + dp), 2)
px_h = H / b
eq("2.3 視差 1 画素あたりの高さ (cm)", px_h * 100, "7.5")
step = H * 1 / (b + 1) - H * 0 / (b + 0)
ok("2.3 Δp を 0 → 1 にした h の変化が 7.5 cm に 0.1 cm 以内",
   abs(step * 100 - F("7.5")) <= F("0.1"), f"{float(step * 100):.3f} cm")
eq("2.3 水平の 1 画素に対する倍率", px_h / G, 5)
eq("2.3 H ÷ B", H / B, 5)

# ---- 2.4 重複度と撮影計画
OL, SL = F("0.80"), F("0.60")
B4 = S1 * (1 - OL)
C = S2 * (1 - SL)
eq("2.4 撮影基線長 B (m)", B4, 12)
eq("2.4 コース間隔 C (m)", C, 30)
courses = ceil(F(150) / C) + 1
photos = ceil(F(200) / B4) + 1
eq("2.4 コース数", F(courses), 6)
eq("2.4 1 コースの枚数", F(photos), 18)
eq("2.4 全部の枚数", F(courses * photos), 108)
along, across = 1 / (1 - OL), 1 / (1 - SL)
eq("2.4 進む向きに写る枚数", along, 5)
eq("2.4 隣を含むコース数", across, "2.5")
eq("2.4 合わせた枚数", along * across, "12.5")
B_far = (along - 1) * B4
eq("2.4 5 枚の両端の間隔 (m)", B_far, 48)
b_far = B_far / G
eq("2.4 48 m のときの地面の視差 (画素)", b_far, 3200)
px_far = H / b_far * 100
eq("2.4 48 m のときの 1 画素の高さ (cm)", px_far, "1.875")
ok("2.4 約 1.9 cm", f"{float(px_far):.1f}" == "1.9", f"{float(px_far):.3f} cm")

# ---- 2.5 標定点・検証点
check_points = {
    "V1": (12, -8, 21),
    "V2": (-15, 10, -34),
    "V3": (9, 14, 28),
    "V4": (-7, -11, -62),
    "V5": (18, -6, 39),
    "V6": (11, 7, -25),
}
over = [(name, axis) for name, values in check_points.items()
        for axis, value in zip("XYZ", values) if abs(value) > 50]
ok("2.5 50 mm を超えるのは V4 の ΔZ だけ", over == [("V4", "Z")], str(over))
# 外側標定点は畑（200 m × 150 m）の約 5 m 外に置く。長い辺を 3 つ、短い辺を 2 つに分ける。
margin = 5
long_side, short_side = 200 + 2 * margin, 150 + 2 * margin
outer, inner = 4 + 2 * (3 - 1) + 2 * (2 - 1), 1
eq("2.5 外側標定点の数", F(outer), 10)
eq("2.5 標定点の総数", F(outer + inner), 11)
eq("2.5 検証点の最少数（半数の切り上げ）", F(ceil(F(outer + inner, 2))), 6)
ok("2.5 作例の検証点の数が最少数以上", len(check_points) >= ceil(F(outer + inner, 2)), str(len(check_points)))
long_gap, short_gap = F(long_side, 3), F(short_side, 2)
eq("2.5 長い辺の外側標定点の間隔 (m)", long_gap, 70)
eq("2.5 短い辺の外側標定点の間隔 (m)", short_gap, 80)
ok("2.5 外側の間隔はどちらも 100 m 以内", max(long_gap, short_gap) <= 100)
ok("2.5 長い辺を 2 つに分けると 100 m を超える（8 点では足りない）", F(long_side, 2) > 100)
corner = hypot(long_side / 2, short_side / 2)
ok("2.5 中央の内側標定点から四隅まで約 132 m（200 m 以内）",
   abs(corner - 132.0) < 0.05 and corner <= 200, f"{corner:g} m")
eq("2.5 対空標識 15 画素の大きさ (cm)", 15 * G * 100, "22.5")

# ---- 2.6 点群の利用
eq("2.6 防風林の高さ DSM − DTM (m)", F(30) - F(20), 10)

# ---- 2.7 演習 1
H1 = F(36)
M1 = H1 / f
G1 = d * M1
B1 = ny * G1 * (1 - OL)
C1 = nx * G1 * (1 - SL)
eq("2.7 演習1 縮尺の分母 M", M1, 3000)
eq("2.7 演習1 地上画素寸法 (cm)", G1 * 100, "0.9")
eq("2.7 演習1 写る範囲の横 (m)", nx * G1, 45)
eq("2.7 演習1 写る範囲の進む向き (m)", ny * G1, 36)
eq("2.7 演習1 撮影基線長 (m)", B1, "7.2")
eq("2.7 演習1 コース間隔 (m)", C1, 18)
ok("2.7 演習1 判定: G が 0.01 m 以内（満たす）", G1 <= F("0.01"), f"{float(G1):g} m")

# ---- 2.7 演習 2
f2, d2, G2 = F("0.100"), F("0.000005"), F("0.10")
H2 = G2 / d2 * f2
eq("2.7 演習2 対地高度 (m)", H2, 2000)
eq("2.7 演習2 海面からの撮影高度 (m)", H2 + 200, 2200)
eq("2.7 演習2 撮影基線長 (m)", 8000 * G2 * (1 - F("0.60")), 320)

# ---- 2.7 演習 3
b3 = F(800)
dp3 = F(900) - b3


def height(delta):
    return H1 * delta / (b3 + delta)


eq("2.7 演習3 視差差 (画素)", dp3, 100)
eq("2.7 演習3 高さ (m)", height(dp3), 4)
h901 = height(dp3 + 1)
ok("2.7 演習3 901 画素と読むと 4.036 m", f"{float(h901):.3f}" == "4.036", f"{float(h901):.5f} m")
diff = (h901 - height(dp3)) * 100
ok("2.7 演習3 高さの差が約 3.6 cm", f"{float(diff):.1f}" == "3.6", f"{float(diff):.3f} cm")
ratio = diff / (G1 * 100)
ok("2.7 演習3 水平の 1 画素の約 4 倍", round(float(ratio)) == 4, f"{float(ratio):.2f} 倍")
eq("2.7 演習3 近似式だと (m)", H1 * dp3 / b3, "4.5")


# ---- 仕様 JSON（面に出る文字だけ。発表者ノートと図の指示は見ない）
FIELDS = ("title", "lead", "bullets", "formulas", "table", "given", "questions", "result", "big")


def strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for item in value.values():
            yield from strings(item)
    elif isinstance(value, list):
        for item in value:
            yield from strings(item)


def normalized(text):
    text = re.sub(r"\\U\{([^{}]*)\}", r"\1", text)
    text = unicodedata.normalize("NFKC", text).replace("−", "-")
    text = re.sub(r"(?<=\d),(?=\d{3})", "", text)
    return re.sub(r"\s+", "", text)


def has(sid, *needles):
    path = DECK / "spec/slides" / f"{sid}.json"
    if not path.exists():
        ok(f"{sid} の仕様がある", False)
        return
    spec = json.loads(path.read_text(encoding="utf-8-sig"))
    # 項目の境目をまたいで一致しないように改行でつなぐ。
    text = "\n".join(normalized(s) for key in FIELDS for s in strings(spec.get(key, [])))
    for needle in needles:
        want = normalized(needle)
        # 数値の途中（例: 13 cm の 3 cm）には一致させない。
        head = r"(?<![\d.])" if want[0].isdigit() else ""
        tail = r"(?!\.?\d)" if want[-1].isdigit() else ""
        ok(f"{sid} に「{needle}」", re.search(head + re.escape(want) + tail, text) is not None)


has("11-09", r"\dfrac{1}{5000}", r"\dfrac{0.012\U{m}}{60\U{m}}")
has("11-10", r"0.003\U{mm}", r"15\U{mm}", r"1.5\U{cm}")
has("11-11", r"5000\times 1.5\U{cm}", r"75\U{m}", r"4000\times 1.5\U{cm}", r"60\U{m}")
has("11-12", "60 m: 1 画素 1.5 cm", "120 m: 1 画素 3 cm", "枚数は約 4 分の 1")
has("11-13", r"10\U{mm}", r"12\U{mm}", r"40000\U{mm}", r"40\U{m}")
has("11-14", "60 m で、1/5000", "48 m で、1/4000")
has("11-16", r"1200\U{px}", r"10\U{m}", r"60\U{m}", r"200\U{px}")
has("11-20", "800 画素", "960 画素", "160 画素", r"12\U{m}", r"1.5\U{cm}", r"800\U{px}")
has("11-22", r"(960 - 800)\U{px} = 160\U{px}", r"60\U{m}\times 160", r"800 + 160", r"10\U{m}")
has("11-23", "7.5", "cm", "5 倍", "1.5 cm")
has("11-25", "60 %", "30 %", "80 % 以上", "60 % 以上")
has("11-26", r"60\U{m}\times(1 - 0.80)", r"12\U{m}")
has("11-27", "コース 6 本", "18 枚", "108 枚", r"75\U{m}\times(1 - 0.60)", r"30\U{m}")
has("11-28", "5 枚", "2〜3 本", "12 枚前後")
has("11-37", "外側 10 点", "内側 1 点", "0.05 m 以内", "0.01 m 以内", "100 m 以内", "200 m 以内")
has("11-40", "半数以上")
has("11-41", "50 mm", "62 mm", "-62")
for name, values in check_points.items():
    spec = json.loads((DECK / "spec/slides/11-41.json").read_text(encoding="utf-8-sig"))
    rows = [[normalized(c["text"] if isinstance(c, dict) else c) for c in row] for row in spec["table"]["rows"]]
    ok(f"11-41 の表の {name} の行が構成案と一致", [name] + [f"{v:+d}" for v in values] in rows)
has("11-46", r"30 m − 20 m = 10 m")
has("11-50", "±50 mm")
has("11-51", "36 m", "12 mm", "0.003 mm", "5000 × 4000 画素", "進む向き 80 %、隣のコース 60 %", "0.01 m")
has("11-52", "10 cm", "200 m", "100 mm", "0.005 mm", "12,000 × 8,000 画素", "60 %")
has("11-53", "36 m", "800 画素", "900 画素", "901 画素", "0.1 m")
has("11-57", r"36\U{m}", "3000", r"9\U{mm}", r"0.9\U{cm}", r"7.2\U{m}", r"18\U{m}",
    "B = 7.2 m、C = 18 m。0.9 cm は 1 cm 以内の条件を満たす")
has("11-58", r"2000\U{m}", r"200\U{m}", r"2200\U{m}", r"320\U{m}", "2,200 m", "320 m")
has("11-59", r"100\U{px}", r"36\U{m}", r"4.0\U{m}", r"4.036\U{m}", "3.6 cm")

print()
print(f"OK {count['OK']} 件 / NG {count['NG']} 件")
sys.exit(1 if count["NG"] else 0)
