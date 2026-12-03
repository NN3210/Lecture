#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""第7回・第8回（水準測量）の構成案に書いた数値を計算で確かめる。

使い方: python scripts/deck_v2/check_session07_08.py
すべて OK なら終了コード 0。
"""
import math
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

fails = 0


def ok(name, got, want, tol=5e-5):
    global fails
    good = abs(got - want) <= tol
    if not good:
        fails += 1
    print(f"{'OK  ' if good else 'FAIL'} {name}: 計算 {got:.6f} / 構成案 {want}")


def r(x, n):
    """四捨五入（浮動小数の端数に強い形）。"""
    q = 10 ** n
    return math.floor(x * q + 0.5 + 1e-9) / q


print("== 第7回 ==")
ok("07-03 勾配 1/1000 × 100 m (m)", 100 / 1000, 0.10)
BS = [1.582, 1.763, 0.854]
FS = [0.947, 0.628, 1.492]
dh = [b - f for b, f in zip(BS, FS)]
for got, want, nm in zip(dh, [0.635, 1.135, -0.638], ["据付1", "据付2", "据付3"]):
    ok(f"例題 高低差 {nm}", got, want)
ok("例題 ΣBS", sum(BS), 4.199)
ok("例題 ΣFS", sum(FS), 3.067)
ok("例題 ΣBS − ΣFS", sum(BS) - sum(FS), 1.132)
ok("例題 Σ昇", sum(x for x in dh if x > 0), 1.770)
ok("例題 Σ降", -sum(x for x in dh if x < 0), 0.638)
H = [10.000]
for x in dh:
    H.append(H[-1] + x)
for got, want, nm in zip(H[1:], [10.635, 11.770, 11.132], ["TP1", "TP2", "B"]):
    ok(f"例題 標高 {nm}", got, want)
HI = [H[i] + BS[i] for i in range(3)]
for got, want, nm in zip(HI, [11.582, 12.398, 12.624], ["HI1", "HI2", "HI3"]):
    ok(f"例題 器高 {nm}", got, want)
ok("例題 中間点 P", HI[1] - 1.210, 11.188)
ok("器高式 TP1 = HI1 − FS", HI[0] - FS[0], 10.635)
ok("器高式 TP2 = HI2 − FS", HI[1] - FS[1], 11.770)
ok("器高式 B = HI3 − FS", HI[2] - FS[2], 11.132)
ok("07-35 視準線誤差 50 m × 20″ (mm)", r(50 * 20 / 206265 * 1000, 1), 4.8)
a1, b1, a2, b2 = 1.537, 1.284, 1.421, 1.180
ok("杭打ち法 a1 − b1", a1 - b1, 0.253)
ok("杭打ち法 a2 − b2", a2 - b2, 0.241)
e = (a1 - b1) - (a2 - b2)
ok("杭打ち法 e", e, 0.012)
ok("杭打ち法 B の正しい読み", r(b2 - 33 / 30 * e, 3), 1.167)
# 検算: 位置 2 で A まで 3 m、B まで 33 m。視準線の傾きによる読みの増分は距離に比例。
eps_per_m = e / 30
ok("杭打ち法 検算（補正後の a2' − b2' = 0.253）", (a2 - 3 * eps_per_m) - (b2 - 33 * eps_per_m), 0.253)
dC = (6.0 + (25 - 20) * 1.0) * 1e-6 * 20.0
ok("07-45 標尺補正 ΔC (m)", dC, 0.00022, 1e-9)
ok("07-45 標尺補正 丸め", r(dC, 4), 0.0002)
ok("07-45 補正後", r(20.0 + dC, 4), 20.0002)
ok("07-49 往復の較差 (m)", 2.531 - 2.527, 0.004)
ok("07-49 平均", (2.531 + 2.527) / 2, 2.529)

print("== 第7回 演習 ==")
BS = [1.325, 0.964, 2.214, 1.647]
FS = [1.872, 2.105, 0.786, 1.038]
H = [25.318]
HI = []
for b, f in zip(BS, FS):
    HI.append(H[-1] + b)
    H.append(HI[-1] - f)
for got, want, nm in zip(HI, [26.643, 25.735, 25.844, 26.705], ["HI1", "HI2", "HI3", "HI4"]):
    ok(f"問1 {nm}", got, want)
for got, want, nm in zip(H[1:], [24.771, 23.630, 25.058, 25.667], ["TP1", "TP2", "TP3", "B"]):
    ok(f"問1 標高 {nm}", got, want)
ok("問1 No.1", HI[1] - 1.530, 24.205)
ok("問1 No.2", HI[3] - 1.254, 25.451)
ok("問1 ΣBS", sum(BS), 6.150)
ok("問1 ΣFS", sum(FS), 5.801)
ok("問1 ΣBS − ΣFS", sum(BS) - sum(FS), 0.349)
ok("問1 検算", 25.318 + sum(BS) - sum(FS), 25.667)
dC = (-5.0 + (12 - 20) * 1.0) * 1e-6 * 30.0
ok("問2 ΔC", dC, -0.00039, 1e-9)
ok("問2 ΔC 丸め", r(dC, 4), -0.0004)
ok("問2 補正後", r(30.0 + dC, 4), 29.9996)

print("== 第8回 ==")
ok("08-11 3 級 1.0 km の許容範囲 (mm)", 10 * math.sqrt(1.0), 10)
ok("08-09 10√4 (mm)", 10 * math.sqrt(4.0), 20)
for S, d_, lim, judge in [(0.36, 5, 6.0, True), (0.64, 9, 8.0, False), (1.00, 7, 10.0, True)]:
    ok(f"08-12 許容範囲 S={S}", 10 * math.sqrt(S), lim)
    if (d_ <= lim) != judge:
        fails += 1
        print(f"FAIL 08-12 判定 S={S}")
S = [0.6, 0.8, 0.6]
dH = [1.482, 0.935, 0.843]
ok("08-19 ΣΔH", sum(dH), 3.260)
w = sum(dH) - (13.250 - 10.000)
ok("08-20 閉合差 w (m)", w, 0.010)
ok("08-20 許容範囲 15√2.0 (mm)", r(15 * math.sqrt(2.0), 0), 21)
v = [-w * s / sum(S) for s in S]
for got, want, nm in zip(v, [-0.003, -0.004, -0.003], ["v1", "v2", "v3"]):
    ok(f"08-21 補正量 {nm} (m)", got, want)
cor = [a + b for a, b in zip(dH, v)]
for got, want, nm in zip(cor, [1.479, 0.931, 0.840], ["1", "2", "3"]):
    ok(f"08-21 補正後 区間{nm}", got, want)
H = [10.000]
for x in cor:
    H.append(H[-1] + x)
for got, want, nm in zip(H[1:], [11.479, 12.410, 13.250], ["点1", "点2", "B"]):
    ok(f"08-22 標高 {nm}", got, want)
k, R = 0.13, 6370000.0


def c_of(d):
    return (1 - k) * d * d / (2 * R)


for d_, want in [(50, 0.17), (100, 0.68), (500, 17.1), (1000, 68.3), (2000, 273)]:
    ok(f"08-28 両差 d={d_} m (mm)", c_of(d_) * 1000, want, 0.06 if want < 100 else 0.5)
ok("08-28 球差 1 km (mm)", 1000 ** 2 / (2 * R) * 1000, 78.5, 0.05)
ok("08-28 気差 1 km (mm)", k * 1000 ** 2 / (2 * R) * 1000, 10.2, 0.05)
s, al, i_, t_ = 1000.000, math.radians(2.0), 1.50, 1.80
ok("08-37 s sin α", r(s * math.sin(al), 4), 34.8995)
d_ = s * math.cos(al)
ok("08-37 d = s cos α", r(d_, 3), 999.391)
c = c_of(d_)
ok("08-38 両差 c", r(c, 4), 0.0682)
ok("08-38 ΔH", r(r(s * math.sin(al), 4) + i_ - t_ + r(c, 4), 3), 34.668)
ok("08-38 ΔH（丸めずに計算）", r(s * math.sin(al) + i_ - t_ + c, 3), 34.668)
ok("08-44 H = h − N", 52.341 - 31.287, 21.054)
# 相互観測で両差が消えること（両差なしの値どうしの (AB − BA)/2 が真値）
true_dh = 12.345
ab = true_dh - c
ba = -true_dh - c
ok("08-39 相互観測 (AB − BA)/2 = 真の高低差", (ab - ba) / 2, true_dh)

print("== 第8回 演習 ==")
S = [1.0, 1.5, 0.5, 1.0]
dH = [2.318, -1.046, 0.874, -2.130]
w = sum(dH)
ok("問1 環閉合差 w (m)", w, 0.016)
ok("問1 許容範囲 10√4.0 (mm)", 10 * math.sqrt(sum(S)), 20)
v = [-w * s / sum(S) for s in S]
for got, want, nm in zip(v, [-0.004, -0.006, -0.002, -0.004], ["v1", "v2", "v3", "v4"]):
    ok(f"問1 補正量 {nm}", got, want)
cor = [a + b for a, b in zip(dH, v)]
for got, want in zip(cor, [2.314, -1.052, 0.872, -2.134]):
    ok("問1 補正後", got, want)
H = [32.450]
for x in cor:
    H.append(H[-1] + x)
for got, want, nm in zip(H[1:], [34.764, 33.712, 34.584, 32.450], ["点1", "点2", "点3", "BM"]):
    ok(f"問1 標高 {nm}", got, want)
s, al, i_, t_, HA = 1500.000, math.radians(-1.5), 1.45, 2.00, 120.50
d_ = s * math.cos(al)
ok("問2 d", r(d_, 3), 1499.486)
c = c_of(d_)
ok("問2 c", r(c, 4), 0.1535)
ok("問2 s sin α", r(s * math.sin(al), 4), -39.2654, 5e-5)
dh_ = s * math.sin(al) + i_ - t_ + c
ok("問2 ΔH", r(dh_ * -1, 3) * -1, -39.662, 6e-4)
ok("問2 H_B", r(HA + dh_, 2), 80.84)

print(f"--- FAIL {fails}")
sys.exit(1 if fails else 0)
