# 第11回 写真測量・UAV・点群 — 演習 解答と採点で見るところ

- 数値は `scripts/deck_v2/check_session11.py` で検算する。
- $H$ は対地高度（地面からカメラまでの高さ）。海面からの撮影高度は $H_c$。

## 演習 1　撮影計画を立てる

焦点距離 $12\,\mathrm{mm}$、画素寸法 $0.003\,\mathrm{mm}$、画素数 $5000 \times 4000$、対地高度 $36\,\mathrm{m}$、重複度は進む向き $80\,\%$、隣のコース $60\,\%$。短い辺（4000 画素）が進む向き。

### (1) 写真縮尺の分母と地上画素寸法

$f = 12\,\mathrm{mm} = 0.012\,\mathrm{m}$ とそろえる。

$$
\begin{aligned}
M &= \dfrac{H}{f} = \dfrac{36\,\mathrm{m}}{0.012\,\mathrm{m}} = 3000 \\
G &= \delta \times \dfrac{H}{f} = 0.003\,\mathrm{mm} \times 3000 = 9\,\mathrm{mm} = 0.9\,\mathrm{cm}
\end{aligned}
$$

答：$M = 3000$（写真縮尺 $1/3000$）、地上画素寸法 $0.9\,\mathrm{cm}$

### (2) 撮影基線長とコース間隔

先に写る範囲を出す。

$$
\begin{aligned}
\text{進む向き：}\quad S_1 &= 4000 \times 0.9\,\mathrm{cm} = 36\,\mathrm{m} \\
\text{横の向き：}\quad S_2 &= 5000 \times 0.9\,\mathrm{cm} = 45\,\mathrm{m}
\end{aligned}
$$

写る範囲は $45\,\mathrm{m} \times 36\,\mathrm{m}$。重ならない分だけ進む。

$$
\begin{aligned}
B &= S_1(1 - \mathrm{OL}) = 36\,\mathrm{m} \times (1 - 0.80) = 7.2\,\mathrm{m} \\
C &= S_2(1 - \mathrm{SL}) = 45\,\mathrm{m} \times (1 - 0.60) = 18\,\mathrm{m}
\end{aligned}
$$

答：撮影基線長 $7.2\,\mathrm{m}$、コース間隔 $18\,\mathrm{m}$

### (3) 標準の判定

$$
0.9\,\mathrm{cm} = 0.009\,\mathrm{m} \le 0.01\,\mathrm{m}
$$

答：満たす

模範の文：地上画素寸法 0.9 cm は 0.01 m（1 cm）以内なので、位置精度 0.05 m 用の地上画素寸法の標準を満たす。位置精度そのものは、撮影のあとに検証点で確かめる。

## 演習 2　海面からの撮影高度を求める

焦点距離 $100\,\mathrm{mm}$、画素寸法 $0.005\,\mathrm{mm}$、地上画素寸法 $10\,\mathrm{cm}$、撮影基準面の標高 $200\,\mathrm{m}$、画素数 $12{,}000 \times 8{,}000$、進む向きの重複度 $60\,\%$。短い辺（8000 画素）が進む向き。

### (1) 対地高度

$G = 10\,\mathrm{cm} = 100\,\mathrm{mm}$ とそろえる。$G = \delta \times H / f$ を $H$ について解く。

$$
\begin{aligned}
H &= \dfrac{G}{\delta} \times f \\
\dfrac{G}{\delta} &= \dfrac{100\,\mathrm{mm}}{0.005\,\mathrm{mm}} = 20000 \\
H &= 20000 \times 100\,\mathrm{mm} = 2000000\,\mathrm{mm} = 2000\,\mathrm{m}
\end{aligned}
$$

答：対地高度 $2{,}000\,\mathrm{m}$

### (2) 海面からの撮影高度

$$
H_c = H + z = 2000\,\mathrm{m} + 200\,\mathrm{m} = 2200\,\mathrm{m}
$$

答：海面からの撮影高度 $2{,}200\,\mathrm{m}$

模範の文：対地高度 2,000 m は地面からの高さ。聞かれているのは海面からの高さなので、撮影基準面の標高 200 m を足して 2,200 m。

### (3) 撮影基線長

$$
\begin{aligned}
S_1 &= 8000 \times 0.10\,\mathrm{m} = 800\,\mathrm{m} \\
B &= S_1(1 - \mathrm{OL}) = 800\,\mathrm{m} \times (1 - 0.60) = 320\,\mathrm{m}
\end{aligned}
$$

答：撮影基線長 $320\,\mathrm{m}$

## 演習 3　視差差から倉庫の高さを求める

対地高度 $36\,\mathrm{m}$、地面の視差 $b = 800$ 画素、屋根の視差 $900$ 画素。

### (1) 視差差

$$
\Delta p = 900 - 800 = 100 \text{ 画素}
$$

答：$100$ 画素

### (2) 倉庫の高さ

$$
\begin{aligned}
h &= \dfrac{H\,\Delta p}{b + \Delta p} \\
&= \dfrac{36\,\mathrm{m} \times 100}{800 + 100} \\
&= \dfrac{3600\,\mathrm{m}}{900} = 4.0\,\mathrm{m}
\end{aligned}
$$

答：$4.0\,\mathrm{m}$

### (3) 1 画素の読みの影響

屋根を $901$ 画素と読むと、$\Delta p = 101$ 画素。

$$
\begin{aligned}
h' &= \dfrac{36\,\mathrm{m} \times 101}{800 + 101} \approx 4.036\,\mathrm{m} \\
h' - h &= 4.036 - 4.0 = 0.036\,\mathrm{m} = 3.6\,\mathrm{cm}
\end{aligned}
$$

答：約 $3.6\,\mathrm{cm}$ 高くなる

模範の文：901 画素と読むと高さは 4.036 m で、約 3.6 cm 高くなる。水平の 1 画素（0.9 cm）の約 4 倍。写真測量は、高さが水平より粗い。

## 採点で見るところ

- 単位をそろえているか（mm と m、cm と m）。演習 1 の $f$ は $0.012\,\mathrm{m}$、演習 2 の $G$ は $100\,\mathrm{mm}$ に直しているか。
- 短い辺（演習 1 は 4000 画素、演習 2 は 8000 画素）を進む向きに使っているか。
- $(1 - \text{重複度})$ を掛けているか。重複度そのものを掛けていないか。
- 対地高度と撮影高度を区別しているか。演習 2 (2) で標高 $200\,\mathrm{m}$ を足しているか。
- 視差差の式の分母に $\Delta p$ を足しているか。足さないと演習 3 (2) は $4.5\,\mathrm{m}$ になる。
- 有効数字はよいか。演習 3 (2) の高さは $0.1\,\mathrm{m}$ まで（$4.0\,\mathrm{m}$）。(3) は差を見るので $4.036\,\mathrm{m}$ まで計算する。
- 演習 1 (3) は、数値（$0.9\,\mathrm{cm}$）と「満たす」の両方があるか。
