# 衛星観測と農業：図・動画・データ

書式は `scripts/figures/rs_style.py`。図の左上の札は、「観測データ」（データから描いた図）と「模式図」（しくみを説明する絵。数値は例）の 2 種類。

| スクリプト | 作るもの |
| --- | --- |
| `make_figures_c1.py` | `optical_sensing.png`、`pixel_band.png`、`leaf_section.png`、`spectral_curves.png`、`ndvi_equation.png`、`ndvi_compare.png`、`pixel_250m.png`（すべて模式図） |
| `make_figures_c2.py` | `ndvi_series.gif`、`ndvi_series_read.png`、`radiation_series.gif`（観測データ）、`sar_active.png`、`sar_synthetic.png`、`sar_water.png`（模式図） |

データの取得は `fetch_data.py`（CSV がすでにあれば取得しない）。

## データ

| ファイル | 中身 | 1 つの値が表す広さ・期間 |
| --- | --- | --- |
| `mod13q1_iwamizawa_2024.csv` | MODIS（Terra）の植生指数 MOD13Q1 の NDVI。岩見沢周辺の 1 画素、2024 年の 23 期間。取得の条件は `ndvi_series_metadata.json` | 250 m 四方・16 日間。16 日間の観測から条件のよい 1 つを選んだ値（平均ではない）。日付は合成期間の開始日 |
| `nasa_power_iwamizawa_2024.csv` | NASA POWER の日積算の地表面下向き短波放射量（ALLSKY_SFC_SW_DWN）、2024 年の 366 日。取得の条件は `radiation_series_metadata.json` | 緯度 1 度 × 経度 1 度の格子（約 100 km 四方）・1 日。衛星観測などから計算した推定値。単位 MJ/m²/日 |

## 図の決まり

- NDVI は、品質（pixel_reliability）が 0・1 の 14 期間だけを描き、雲・雪で除いた 9 期間は灰色の帯で示して、線をつながない。
- NDVI と日射量は、意味・単位・広さ・期間が違うので、同じ図に重ねない。
- 1 画素（約 6 ha）には何枚もの畑が入る。この値から、個別の畑の作物名や生育の原因は決められない。
- 模式図の反射率（植生：赤 0.05・近赤外 0.45、土：0.25・0.30、水：0.03・0.02）は説明用の例で、観測値ではない。
