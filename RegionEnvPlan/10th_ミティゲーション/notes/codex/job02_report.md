**グラフ6点・式2点の作成が完了しました。** 一覧画像も目視確認し、修正後に再確認しました。

[確認用画像 job02_sheet.png を開く](build/job02_sheet.png)（1896 × 1982 px）

## 作成ファイル

| 画像 | 大きさ（px） | labels |
|---|---:|---:|
| [n01_primary_forest_loss.png](figures/n01_primary_forest_loss.png) | 1125 × 1070 | 全7件 |
| [n02_lpi_decline.png](figures/n02_lpi_decline.png) | 1125 × 1070 | 全8件 |
| [n03_30by30_gap.png](figures/n03_30by30_gap.png) | 1125 × 1070 | 全5件 |
| [n09_toki_population.png](figures/n09_toki_population.png) | 1125 × 1070 | 全3件 |
| [n13_japan_30by30.png](figures/n13_japan_30by30.png) | 1125 × 1070 | 全7件 |
| [n21_wetland_recovery.png](figures/n21_wetland_recovery.png) | 1125 × 1070 | 全7件 |
| [n22_hep.png](figures/n22_hep.png) | 2346 × 331 | TeX全文 |
| [n23_bng.png](figures/n23_bng.png) | 2346 × 331 | TeX全文 |

**入れられなかった文字はありません。** グラフはメイリオ18 pt以上、値は20〜24 ptです。式は透明背景で、指定色と立体を確認しました。

再描画用に `scripts/figs/` に各グラフと同名の `.py` 6本、および共通処理・式・一覧画像用の [job02.py](scripts/figs/job02.py) を作成しました。

## 仕様との差異・判断

`request` と `data` の数値の食い違いはありませんでした。

| 図 | 判断したこと |
|---|---|
| n01 | 減少を示す矢印を緩い曲線にした。 |
| n02 | 値を各棒の右外側に配置した。 |
| n03 | 世界と日本の間隔を広げ、目標線を紫2.8 pt、目標文字を21 pt太字にした。 |
| n09 | 共通指定を優先して背景をF2F2F2とし、全18年を描画。最終値は2行にした。 |
| n13 | n03と目標線・文字を統一し、不足分を点線枠内の2行にした。 |
| n21 | 不足分の文字に白地を敷き、赤い斜線と区別した。 |
| n22 | 式を120 pt相当まで拡大した。 |
| n23 | 式の横幅に合わせて92 pt相当まで拡大した。 |

## 一覧画像を見て直した点

- **n01**　「36%減」を矢印に近づけ、「430万ha」と矢印の間隔を調整。
- **n09**　2008年と2025年の丸印の切れを解消し、2020年の丸印に注記の背景が重ならないよう修正。

既存の `render_formula.py` は変更していません。git操作、仕様・ノート・PowerPointファイルの変更も行っていません。