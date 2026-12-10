指定のスクリプト2本を修正し、以下を同名で上書きしました。

- `optical_sensing.png`、`pixel_band.png`、`ndvi_compare.png`、`spectral_curves.png`、`pixel_250m.png`
- `ndvi_series_read.png`、`sar_synthetic.png`、`sar_water.png`
- `ndvi_series.gif`、`radiation_series.gif`

全図と動画の最初・途中・最後を開いて確認しました。重なり防止のため、NDVI比較図の余白・文字サイズと10月の注記位置も調整しました。

PILで、NDVIは24コマ（600 ms×23＋最後10秒）、日射は12コマ（800 ms×11＋最後8秒）、両方とも無限ループを確認済みです。CSV 2本は変更していません。

未対応事項はありません。共通ルールに従い、commit／pushはしていません。