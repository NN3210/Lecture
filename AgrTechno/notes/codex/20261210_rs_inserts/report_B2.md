修正しました。保存後のPNG全6枚とGIF全5コマを開き、重なり・切れを確認済みです。

更新ファイル（`materials/slides/` 以下）：

- `2026_GNSS/assets/`：`make_figures.py`、`single_relative.png`、`code_carrier.png`、`static_rtk.png`
- `2026_GIS洪水/assets/`：`make_figures.py`、`flood_section.png`、`layer_stack.png`、`flood_layers.gif`、`flood_answer.png`
- `2026_GIS洪水/build/gifcheck/`：`frame_01.png`〜`frame_05.png`

目視確認で、衛星と時計、断面図の注記と地面、凡例と避難所注記の干渉を調整しました。長い凡例は文言を維持して2行にしています。

GIFの表示時間 **3・4・4・8・10秒**、無限ループ、地図位置の固定、凡例色の維持を検証済みです。`flood_layers_new.gif` は作成していません。共通ルールに従い、commit・pushは行っていません。