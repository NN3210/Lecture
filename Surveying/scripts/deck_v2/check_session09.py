#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""第9回 GNSS 測量: 講義の計算例・演習の数値を検算し、仕様 JSON と演習の文書に同じ値が載っているかを確かめる。

使い方（Surveying/ で）:
  python scripts/deck_v2/check_session09.py
終了コード: 食い違いがあれば 1。
"""
import json
import math
import sys
from decimal import Decimal as D
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

ROOT = Path(__file__).resolve().parents[2]
DECK = ROOT / "materials/slides/第09回_GNSS測量"
EXDIR = ROOT / "materials/exercises/第09回_GNSS測量"
bad = []


def ok(name, cond, detail=""):
    print(("OK   " if cond else "NG   ") + name + ((" … " + detail) if detail else ""))
    if not cond:
        bad.append(name)


def mm(x):
    """m（Decimal）を mm の整数に。"""
    return int((x * 1000).to_integral_value())


def spec_text(sid):
    return (DECK / "spec/slides" / (sid + ".json")).read_text(encoding="utf-8-sig")


def has(sid, *needles):
    t = spec_text(sid)
    for n in needles:
        ok(f"{sid} に「{n}」", n in t)


# ---- 1. 基本の数値
c = 299792.458  # km/s
t = 20200 / 299792
ok("電波が 20,200 km を進む時間 ≈ 0.067 s", abs(t - 0.067) < 0.0005, f"{t:.5f} s")
ok("100 万分の 1 秒で約 300 m", abs(c * 1e-6 * 1000 - 300) < 1, f"{c * 1e-6 * 1000:.1f} m")
ok("10 億分の 1 秒で約 30 cm", abs(c * 1e-9 * 1e5 - 30) < 0.1, f"{c * 1e-9 * 1e5:.2f} cm")
lam = 299792458 / 1575.42e6
ok("L1 の波長 ≈ 19 cm", abs(lam * 100 - 19.0) < 0.1, f"{lam * 100:.2f} cm")
ok("衛星までの波の数 ≈ 1 億個", 0.9e8 < 20200e3 / lam < 1.2e8, f"{20200e3 / lam:.3g}")
ok("2 cm ÷ 20,200 km ≈ 10 億分の 1", abs(0.02 / 20200e3 * 1e9 - 1) < 0.02, f"{0.02 / 20200e3:.3g}")
ok("400 km の 10 億分の 1 は 0.4 mm", abs(400e3 * 1e-9 * 1000 - 0.4) < 1e-9)
ok("20,200 km は地球の直径 12,740 km の約 1.6 倍", abs(20200 / 12740 - 1.6) < 0.03, f"{20200 / 12740:.2f}")
ok("時速 300 km で 3 日近く", 2.5 < 20200 / 300 / 24 < 3.0, f"{20200 / 300 / 24:.2f} 日")
has("09-07", "0.067")
has("09-09", "300")

# ---- 2. 講義の計算例（09-38）: 3 辺の環
ex = {
    "A→B": (D("812.346"), D("1254.118"), D("12.482")),
    "B→C": (D("-1530.207"), D("310.552"), D("-27.915")),
    "C→A": (D("717.873"), D("-1564.688"), D("15.461")),
}
w = [mm(sum(v[i] for v in ex.values())) for i in range(3)]
ok("例の環閉合差 = (+12, −18, +28) mm", w == [12, -18, 28], str(w))
tol_h, tol_u = 20 * math.sqrt(3), 30 * math.sqrt(3)
ok("例の許容範囲 = 34.6 mm / 52.0 mm", f"{tol_h:.1f}" == "34.6" and f"{tol_u:.1f}" == "52.0", f"{tol_h:.2f} / {tol_u:.2f}")
ok("例は 3 成分とも内側", abs(w[0]) <= tol_h and abs(w[1]) <= tol_h and abs(w[2]) <= tol_u)
has("09-38", "+812.346", "+1,254.118", "+12.482", "−1,530.207", "+310.552", "−27.915",
    "+717.873", "−1,564.688", "+15.461", "+12 mm", "−18 mm", "+28 mm", "34.6 mm", "52.0 mm")
has("09-37", "34.6", "52.0")

# ---- 3. 標高の計算例（09-42）
ok("H = 48.352 − 32.195 = 16.157", D("48.352") - D("32.195") == D("16.157"))
has("09-42", "48.352", "32.195", "16.157")

# ---- 4. 演習 1
pts = {"A": (D("57.812"), D("32.195")), "B": (D("44.126"), D("31.339")), "C": (D("39.404"), D("37.098"))}
H = {k: h - n for k, (h, n) in pts.items()}
ok("演習 1 の標高 = 25.617 / 12.787 / 2.306", [str(H[k]) for k in "ABC"] == ["25.617", "12.787", "2.306"], str(H))
dH, dh = H["A"] - H["B"], pts["A"][0] - pts["B"][0]
ok("標高差 12.830、楕円体高の差 13.686", str(dH) == "12.830" and str(dh) == "13.686", f"{dH} / {dh}")
ok("食い違い 0.856 = ジオイド高の差", dh - dH == D("0.856") == pts["A"][1] - pts["B"][1])
has("09-47", "57.812", "32.195", "44.126", "31.339", "39.404", "37.098")
has("09-53", "25.617", "12.787", "2.306", "12.830", "13.686", "0.856")

# ---- 5. 演習 2: 4 辺の環
ex2 = {
    "A→B": (D("1204.518"), D("356.207"), D("8.214")),
    "B→C": (D("-402.133"), D("1518.642"), D("-15.630")),
    "C→D": (D("-1310.774"), D("-211.095"), D("21.377")),
    "D→A": (D("508.412"), D("-1663.787"), D("-13.896")),
}
w2 = [mm(sum(v[i] for v in ex2.values())) for i in range(3)]
ok("演習 2 の環閉合差 = (+23, −33, +65) mm", w2 == [23, -33, 65], str(w2))
ok("演習 2 の許容範囲 = 40 mm / 60 mm", 20 * math.sqrt(4) == 40 and 30 * math.sqrt(4) == 60)
ok("演習 2 は高さだけ許容範囲を超える", abs(w2[0]) <= 40 and abs(w2[1]) <= 40 and abs(w2[2]) > 60)
has("09-48", "+1,204.518", "+356.207", "+8.214", "−402.133", "+1,518.642", "−15.630",
    "−1,310.774", "−211.095", "+21.377", "+508.412", "−1,663.787", "−13.896")
has("09-54", "+23", "-33", "+65", "40", "60")

# ---- 6. 演習の文書
for name, needles in {
    "exercise.md": ["57.812", "32.195", "44.126", "31.339", "39.404", "37.098",
                    "1,204.518", "356.207", "8.214", "402.133", "1,518.642", "15.630",
                    "1,310.774", "211.095", "21.377", "508.412", "1,663.787", "13.896"],
    "exercise_answers.md": ["25.617", "12.787", "2.306", "12.830", "13.686", "0.856", "23", "33", "65", "40", "60"],
}.items():
    p = EXDIR / name
    if not p.exists():
        ok(f"{name} がある", False)
        continue
    t = p.read_text(encoding="utf-8")
    for n in needles:
        ok(f"{name} に「{n}」", n in t)

# ---- 7. 枚順と図・式の素材
order = json.loads((DECK / "spec/deck.json").read_text(encoding="utf-8"))["order"]
ok("枚数 54", len(order) == 54, str(len(order)))

print()
if bad:
    print(f"NG {len(bad)} 件")
    sys.exit(1)
print("すべて一致")
