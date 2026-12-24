# job01 組み立ての道具・検査・見本（最初の 1 本）

作業ディレクトリは、Lecture リポジトリの `RegionEnvPlan/10th_ミティゲーション/`。
去年の講義スライド `261224_ミティゲーション.pptm`（60 枚、マクロ付き）を手本に、同じ見た目のまま内容を更新した版を、仕様（JSON）から機械で組み立てる道具を作ってください。

## 読むもの（この順に）

1. `notes/02_指針.md`（見た目の値、書き方、色の意味）
2. `notes/03_仕様の書式.md`（仕様の書式。**この書式どおりに読む道具を作る**）
3. `notes/改0_見た目の抽出.md`（元デッキのレイアウト・各枚の図形の位置・字の大きさ・色。`shape#N` が仕様の `shape` 番号）
4. `notes/改0_全枚の内容抽出.md`（各枚の文字とノート）
5. `scripts/dump_style.py`（3 を作ったスクリプト。python-pptx 1.0.2 が入っている）
6. 参考（読むだけ・変更しない）：`../../Surveying/scripts/deck_v2/render_formulas.mjs`（TeX を MathJax で SVG→PNG にする既存の道具。MathJax と sharp の置き場の見つけ方が書いてある）、`../../Surveying/scripts/deck_v2/figlib.py`（matplotlib で日本語書体を登録するやり方）

## 作るもの

### 1. `scripts/build_deck.py`

```
python -I scripts/build_deck.py [--deck specs/deck.json] [--out <path>] [--strict]
```

- `specs/deck.json` の並びどおりに、元デッキの枚を並べ替え・削除し、`specs/kNN.json` の直しを当て、`specs/nNN.json` の新しい枚を元デッキのレイアウト（`1_basic`・`3_basic`・`セクション見出し`・`白紙`）から作って差し込む。
- 出力は `.pptm`（マクロ `vbaProject.bin` と content type を保つ。元ファイルは読むだけで、書き換えない）。
- 新しい枚の置き場・字の大きさ・色は `notes/03_仕様の書式.md` §3 の表と `notes/02_指針.md` §1 のとおり。**手本の枚（表の右端の列）と並べて見分けがつかない見た目**にすること。具体的には:
  - 題・本文・右上の欄は、レイアウトのプレースホルダー（題 idx 0、本文 idx 13、右上 idx 15）に入れる。プレースホルダーの位置と大きさは型ごとの置き場に合わせて上書きする。使わないプレースホルダー（`3_basic` の idx 14 など）は枚から取り除く（「テキストを入力」の枠を残さない）。
  - `1_basic` の本文：1 段目は ●（レイアウトの既定の行頭記号）、既定 24 pt。2 段目は 20 pt を明示する（レイアウト既定の 18 pt は使わない）。
  - `3_basic` の本文：lead は 1 段目 32 pt。body は 2 段目（行頭「•」、手本 22・24 枚と同じ字下げ）で既定 24 pt。
  - 強調 `**…**`：`1_basic` は 339CDE の太字、`3_basic` は 533594 の太字。`!!…!!` は EA5548 の太字。`__…__` は強調色の太字＋下線。表のセルの中の `**…**` は FFF9A8 の太字。
  - 表：手本 53・60 枚の表と同じ作り（その表の XML を複製して行・列を作り直すのが確実）。見出し行は黒地に白の太字。`header` が 1 つなら全列結合。行の高さは文字に合わせ、表の下端が 17.6 cm を超えないこと。
  - 吹き出し：手本 19 枚の「吹き出し: 四角形」と同じ（99C7FF、24 pt）。
  - `section`：手本 18 枚と同じ（題 60 pt、副題は青の太字。18 枚の副題の文字の書式を写す）。
  - 図（`figure.file`）：置き場の中に縦横比を保って収め、置き場の中央に置く。
  - `3_basic` のページ番号（右下の紫の箱）は、レイアウトのスライド番号プレースホルダーを枚に置いて、手本と同じく番号が出るようにする（番号はフィールド。固定の数字を書かない）。`1_basic` の手本の枚にはページ番号が無いので、付けない。
  - ノート：`notes` をノートに書く。
- 去年の枚の直し（`ops`）は §4 のとおり。`set_paragraphs` は、元の段落の書式（段・行頭記号・字下げ・書体・色）を、同じ段の最初の段落から引き継ぐ。`notes_append` は元のノートの後ろに空行を 1 つ入れて足す。
- 非表示（`hidden`）は `<p:sld show="0">` で切り替える。
- 外した枚は、その枚の部品（slide の XML、関係、ノート）を出力に残さない（ファイルを軽くする）。
- 仕様の誤り（無い枚番号、同じ `src` の重複、仕様の無い新しい枚、無い `shape`、`find` が見つからない）は、どの仕様のどの欄かを言って止まる。
- `--strict` のとき、図のファイルが無ければ止まる。`--strict` でなければ、図の置き場に灰色の枠と「図：<file>」の字を仮に置く。
- 最後に、出力を読み直して、枚数・各枚の id・レイアウト名・非表示かどうか・題を `build/build_report.md` に表で書く。新しい枚と直した枚は、文字の箱ごとの「見積もり行数／入る行数」も書き、あふれそうな箱に `OVERFLOW?` と付ける（メイリオ・Segoe UI の字幅の見積もりでよい。全角 1、半角 0.5 で数え、行間はレイアウトの 120% と段落後 6 pt を使う）。

### 2. `scripts/check_specs.py`

`notes/03_仕様の書式.md` §5 の検査。`python -I scripts/check_specs.py [--deck specs/deck.json] [--strict]`。
ERROR／WARN を「仕様 ID・欄・内容・上限と実際の値」で 1 行ずつ出し、ERROR があれば終了コード 1。
面に書かない言葉と使わない語の一覧は、`scripts/check_rules.json` に分けて置く（統括があとで足せるように）。初期値は指針 §2-3 と §3 の「使わない語」。

### 3. `scripts/render_formula.py`（または `.mjs`）

TeX の式を、透明な地の PNG にする。`python -I scripts/render_formula.py --tex "<TeX>" --out figures/xxx.png [--width-cm 29.8 --height-cm 4.2]`。
- 置いた大きさで、式の本文の字の高さが 32 pt 相当以上になること。地は透明、字は 292929。
- 色の指定（`\textcolor{#533594}{…}` など）が使えること。
- 既存の `render_formulas.mjs` の MathJax＋sharp の置き場がこの PC にあればそれを使い、無ければ matplotlib の mathtext で描く（どちらを使ったかを報告に書く）。

### 4. `scripts/figstyle.py`

図を描くときの共通部品（あとの依頼で使う）。
- メイリオを matplotlib に登録（`C:/Windows/Fonts/meiryo.ttc`。TTC から取り出す必要があれば `scripts/_fontcache/` に置き、`.gitignore` に入れる）。
- 指針 §1・§4 の色を名前で持つ。
- `new_figure(width_cm, height_cm)`：置き場の大きさどおりの図枠（200 dpi、地は F2F2F2 か透明を選べる）。字の大きさは pt で指定すればそのまま置いた大きさになること。
- 保存の関数（余白を勝手に切り詰めない。指定の縦横比を保つ）。

### 5. 見本（`specs/_samples/` に置く。本番の `specs/` には何も書かない）

`specs/_samples/deck.json` と仕様を作り、`python -I scripts/build_deck.py --deck specs/_samples/deck.json --out build/sample.pptm` で組み立てる。並びは:

1. 去年の 20 枚目（そのまま。`1_basic` の手本）
2. 新しい枚 `s1`（`bullets`）：題「EU の最新事情（2026 年）」、1 段目 2 行（28 pt）と 2 段目 4 行。`**…**` と `!!…!!` を 1 つずつ使う。右上の欄あり。
3. 新しい枚 `s2`（`bullets_fig`）：本文 4 行＋図（`figstyle.py` で仮の棒グラフを 1 つ描いて `figures/_sample_bar.png` に置く）＋吹き出し。
4. 去年の 22 枚目（そのまま。`3_basic` の手本）
5. 新しい枚 `s3`（`lead_bullets`）：lead 1 行＋body 5 行。
6. 新しい枚 `s4`（`lead_fig`）：lead 1 行＋図（仮の折れ線 `figures/_sample_line.png`）。
7. 去年の 60 枚目（そのまま。表の手本）
8. 新しい枚 `s5`（`table`）：lead 1 行＋ 3 列 × 4 行の表（見出し行あり、セルに `**…**` を 1 つ）。
9. 新しい枚 `s6`（`formula`）：lead 1 行＋式 `HU = HSI \times A`（`render_formula.py` で `figures/_sample_formula.png`）＋ body 3 行。
10. 新しい枚 `s7`（`figure_full`）：仮の図 1 つ。
11. 去年の 18 枚目（そのまま。節の扉の手本）
12. 新しい枚 `s8`（`section`）：題「エコロジカル・ネットワーク」、副題「生きものの場所をつなぐ」。
13. 去年の 55 枚目を直した枚 `k55`：`replace_text` で「（2018～）」を「（1995 年の指針、2008 年の規則）」に、`set_source` で「米国工兵隊・EPA 2008」、`notes_append` を 1 文。
14. 去年の 16 枚目を直した枚 `k16`：`set_paragraphs` で本文を 5 行に入れ替え（1 段目 4 行・2 段目 1 行）。

見本の文は仮でよいが、字数の上限いっぱいの行を 1 つずつ入れて、あふれないことを確かめる。
検査をわざと失敗させる仕様（字数超過、`pt` 18、無い `shape`、使わない語「ミチゲーション」）を `specs/_samples/bad/` に置き、`check_specs.py` が ERROR で止まることを確かめて、出力を報告に貼る。

## 書いてよいファイル

`scripts/build_deck.py`、`scripts/check_specs.py`、`scripts/check_rules.json`、`scripts/render_formula.py`（または `.mjs`）、`scripts/figstyle.py`、`scripts/_fontcache/`、`specs/_samples/**`、`figures/_sample_*.png`、`build/**`、`.gitignore`（このフォルダ直下に新しく作る。`build/` と `scripts/_fontcache/` と `scripts/__pycache__/` を入れる）、`notes/codex/job01_*`。
それ以外は作らない・変えない。**元の `261224_ミティゲーション.pptm` は読むだけ**。`../../Surveying/` も読むだけ。

## してはいけないこと

- git の操作（add・commit・push・checkout・stash・reset）。
- PowerPoint などのアプリの操作（COM を含む）。画像への書き出しは統括がする。
- ネットワークからの取得、パッケージのインストール（入っているもので作る。足りないものは報告に書く）。
- 依頼にないファイルの削除。

## 確かめ方

- `build/sample.pptm` を python-pptx で開き直せること。zip の中に `ppt/vbaProject.bin` があり、`[Content_Types].xml` がマクロ付きの型のままであること。
- 外した枚の XML が出力に残っていないこと（`ppt/slides/` の数 = 並びの数）。
- 見本の各枚について、文字の箱の下端が 19.05 cm を超えないこと、図が置き場からはみ出さないことを、座標で確かめる。
- 作った図 PNG は自分で開いて見る（字の重なり・切れ）。
- 元デッキを全枚そのまま並べた `deck.json`（60 枚）でも組み立てて、開き直せること（`build/roundtrip.pptm`）。

## 報告（最後の返答。`notes/codex/job01_report.md` に残る）

1. 作ったファイルの一覧。
2. 書式どおりにできなかった点、書式のほうに問題があると考える点（直すならどう直すか）。
3. 見本 14 枚の `build_report.md` の表。
4. わざと壊した仕様での `check_specs.py` の出力。
5. 式の画像化に何を使ったか。使えなかった道具。
6. 統括が PowerPoint で見るときに、特に見てほしい箇所。
