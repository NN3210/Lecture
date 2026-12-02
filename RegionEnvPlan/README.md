# RegionEnvPlan

講義「RegionEnvPlan」で使う資料を置くディレクトリ。

## 構成

- `ogawa_freshwater_fishes_GBIF_v2.pptx` — 論文紹介スライド（改訂版、全15枚）。Ogawa et al. (2026) Biological Conservation 313, 111644 を紹介する。元の `ogawa_freshwater_fishes_GBIF.pptx`（11枚）は上書きしていない
- `scripts/extract_ogawa_assets.py` — 元の pptx から図版と発表者ノートを取り出す
- `scripts/build_ogawa_deck.js` — 取り出した図版から改訂版の pptx を組み立てる
- `scripts/assets_ogawa/` — 取り出した図版と元のノート
- `notes/worklog.md` — 作業ログ
- `notes/ogawa_v2_preview.jpg` — 改訂版の一覧画像（LibreOffice で描画。文字は代替フォント）

## 作り直し方

```bash
npm install pptxgenjs react react-dom react-icons sharp
```

```bash
node scripts/build_ogawa_deck.js ogawa_freshwater_fishes_GBIF_v2.pptx
```

スライドの文言や配置を変えるときは `scripts/build_ogawa_deck.js` を直して作り直す。PowerPoint で直接直した場合、その変更はスクリプトには反映されない。
