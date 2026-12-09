# RegionEnvPlan

講義「地域環境計画学」で使う資料を置くプロジェクト。

## 構成

- `materials/slides/河川生態系と考え方/` — 第7・8回 補足資料「河川生態系と考え方・いくつかの概念」
  - `河川生態系と考え方_16x9.pptx` — 旧 4:3 の .ppt（48枚）を 16:9・49枚に作り直したもの。全スライドに発表者ノート付き
  - `ノート_河川生態系と考え方.md` — 発表者ノートの一覧（pptx のノート欄と同じ文面）
  - `preview_sheet*.png` — 確認用の一覧画像（LibreOffice で描画。フォントは代替）
- `scripts/build_river_ecosystem_deck.py` — 上記 pptx とノート一覧を生成するスクリプト（python-pptx）
- `notes/worklog.md` — 作業ログ

## 作り直し方

元の .ppt はリポジトリに入れていない。手元の .ppt を LibreOffice で .pptx に変換してから実行する。

```bash
soffice --headless --convert-to pptx 元ファイル.ppt
```

```bash
python3 scripts/build_river_ecosystem_deck.py 元ファイル.pptx 出力.pptx ノート.md
```

文言・配置・ノートを変えるときはスクリプトを直して作り直す。PowerPoint で直接直した場合、その変更はスクリプトには反映されない。
