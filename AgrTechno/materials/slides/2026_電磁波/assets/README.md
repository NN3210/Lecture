# 電磁波と放射：図と動画

書式は `scripts/figures/rs_style.py`。すべて自作の図（matplotlib）。

| スクリプト | 作るもの | 使う枚 |
| --- | --- | --- |
| `make_figures_a1.py` | `em_wave.gif`（24 コマ）、`em_wave.png`、`water_wave.png`、`wavelength_frequency.png`、`eq_wave.png`、`em_bands.png`、`thermal_glow.png`、`stefan_boltzmann.png`、`absorb_emit.png` | 1〜4、7、9〜11 |
| `make_figures_a2.py` | `planck_reading.png`、`planck_temperatures.png`、`wien_shift.png`、`three_laws.png`、`sun_earth_peaks.png`、`solar_three_curves.png`、`solar_absorption.png` | 12〜18 |

## 図の決まり

- 黒体の曲線はプランクの法則で計算している。縦軸は、太陽と同じ大きさの黒体が太陽と同じ距離にあるとしたときに、地球の位置で受ける強さ（W m⁻² nm⁻¹）。5,800 K の全波長の合計が 1,361 W/m²（太陽定数）になるように換算しているので、昨年度の図と同じく 5,800 K の山頂が約 1.8 になる。
- ウィーンの法則は λmax（µm）＝ 2898 ÷ T（K）、ステファン・ボルツマン定数は 5.670×10⁻⁸ W m⁻² K⁻⁴。スクリプトの中で、山頂の位置と 4 乗の比を計算して確かめている。
- 可視光線の範囲は、教材全体で「約 400〜800 nm」にそろえた（昨年度のノートの値。380〜780 nm と書く資料も多い）。
- 太陽スペクトルの 2 本（大気圏外、地上の直達光）は `ASTMG173.csv`（米国の標準スペクトル ASTM G-173。米国再生可能エネルギー研究所が公開している表）の 2 列目と 4 列目。地上の線は、決められた大気の条件で計算した標準の値で、ある日ある場所の観測そのものではない。
