# RegionEnvPlan

講義「農村環境と資源の循環利用」関連の資料を置くプロジェクトです。

## 構成

- `materials/slides/有機性資源の利活用/`
  - `カンペ_有機性資源の利活用.md` — 既存スライド 2 枚（物質循環と農業、表 5.2 有機性資源の利活用法）と先端研究スライド 1 枚の発言内容、根拠、出典
  - `先端研究_バイオ炭.pptx` — 先端研究の紹介スライド 1 枚（16:9、発表者ノート付き）
  - `先端研究_バイオ炭_preview.png` — 上記の確認用画像（LibreOffice で描画。フォントは実機と異なる）
- `scripts/build_biochar_slide.js` — pptx の生成スクリプト（pptxgenjs）
- `notes/worklog.md` — 作業ログ

## pptx の作り直し

`pptxgenjs` と、pptx スキルの `scripts/apply_theme.js` が必要です。リポジトリ直下で実行します。

```bash
PPTX_SKILL_DIR=<pptx スキルのディレクトリ> node RegionEnvPlan/scripts/build_biochar_slide.js
```

## 注意

- 既存スライド 2 枚の原本と、表 5.2 の画像（書籍からの転載と思われる）はリポジトリに入れていません。
- 表 5.2 の出典は未確認です。
