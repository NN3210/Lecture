# 当てはめの例: 講義スライド（deck_v2）

このスキルの元になった仕事（測量学 第7回・第8回 水準測量、各 56 枚・計 112 枚、2026-12-03）での具体的な値と命令。講義スライドを作るときは、ここから始める。ほかの成果物では、同じ欄を自分の値で埋めた「当てはめ」を 1 つ書いてから始めるとよい。

経路は Lecture リポジトリの `Surveying/` からの相対。ほかのプロジェクトで使うときは、道具（`scripts/deck_v2/`）と指針を写してから使う。

## 置き場所

| もの | 場所 |
|---|---|
| 指針（字数、書かない言葉、仕様の書式、色の意味） | `materials/slides/_guidelines/slide_guidelines_v2.md` |
| 道具（検査、数式の画像化、作図、組み立て、書き出し） | `scripts/deck_v2/` |
| 1 回分の成果物 | `materials/slides/第NN回_<題>/`（`spec/slides/<id>.json`、`spec/deck.json`、`assets/`、`slides.pptx`、`slides.pdf`、`preview/slide_NNN.png`、`README.md`） |
| 構成案、直しの記録、専門レーンの依頼と報告、制作の記録 | `notes/session07_08_20261203/`（`outline_0N.md`、`fix_pass*.py`、`codex/jobNN_prompt.md`・`jobNN_report.md`、`README.md`） |

## 単位と仕様

- 単位 = 枚。ID は `07-14`（回 − 通し番号）。型は 13 種（cover、section、statement、figure、figure_side、formula、table、steps、compare、number、exercise、answer、summary）。型ごとに使える部品が決まっている（指針 3.3）。
- つながりの項目は `bridge_in`（受ける問い）と `bridge_out`（渡す問い）。画面の下の帯「次の問い ▶」に出るのは、問いの形のものだけ。
- 面に出ない項目は `notes`（話す原稿、150〜350 字）。
- 図の依頼は `figure` の `id`・`box`（置き場の大きさ）・`kind`・`brief`（120〜300 字）・`labels`（8 個・各 10 字まで）。

## 決まりの値

| 決まり | 値 |
|---|---|
| 字の大きさ | 題 34 pt、本文 28 pt 以上、式の説明と表 24 pt、最小 20 pt（節の名前とページ番号だけ 12〜14 pt） |
| 字数（全角 1・半角 0.5） | 題 24 字（28 字まで）、lead 40 字、箇条 3 行・各 24 字、手順 2〜4 個、表 8 行・7 列・セル 10 字。上限超は WARN、1.2 倍超は ERROR |
| 面に書かない言葉 | 出典の断り、掛け声・評価語、つなぎ・前置き、中身のない対比、話題だけの題、感嘆符・注記 |
| 式 | TeX で書き、画像にして置く（主役 38 pt、計算の行 30 pt）。式に日本語を入れない。記号の説明を下に並べる |
| 色の意味 | 青 = 既知の側、橙 = 求める側、緑 = 水平な基準、赤紫 = 誤差・補正。飾りの色は付けない |
| 図の中の文字 | スライドに置いた大きさで 24 pt。日本語・点名・略号・数値は本文と同じ書体の立体、量の記号だけ斜体 |

## 命令（段階 3・7）

```
python scripts/deck_v2/validate_specs.py "<回のフォルダ>/spec/slides"          # 検査（1 ファイルも渡せる）
node scripts/deck_v2/render_formulas.mjs --deck "<回のフォルダ>"                 # 式を変えたときだけ
python scripts/deck_v2/prune_formulas.py --deck "<回のフォルダ>" --apply        # 使わなくなった数式画像を消す
python scripts/deck_v2/build_deck.py --deck "<回のフォルダ>" --strict           # 欠けた図・式、はみ出しのおそれで止まる
powershell -ExecutionPolicy Bypass -File scripts/deck_v2/pptx_export_safe.ps1 -Pptx "<回のフォルダ>/slides.pptx"
python scripts/deck_v2/check_session07_08.py                                    # 数値の検算（回ごとに書く）
```

- 検査は `validate_specs.py`（型ごとの部品表まで見る）を使う。`check_units.py` と `templates/rules.example.json` は、同じ指針を汎用の書式に起こしたもので、第7回・第8回の仕様に通る（ERROR 0）。
- 書き出しは `pptx_export_safe.ps1` だけを使う（開いている PowerPoint に相乗りし、自分のファイルだけ閉じる）。このスキルの `scripts/` に同じものがある。
- 書き出した画像は幅 1600 px（1 pt ≒ 1.67 px）。

## ワークフローに渡す値（段階 5・8）

書き手（`workflow_unit_writers.js`）:

- `unit_name: '枚'`、`check_cmd: 'python scripts/deck_v2/validate_specs.py'`、`outline_hint: '担当の項は「### <id>」の見出しで始まる。'`
- `writer_rules` の例:
  - title は構成案の「題」をそのまま使う。layout・section_no は構成案の見出しのとおり。
  - 構成案の「受」→ bridge_in、「渡」→ bridge_out。「核」はおもに notes に話し言葉で書き、面に写さない。
  - 数式は TeX。JSON の中ではバックスラッシュを 2 つ重ねる。指針 6 章のマクロで書く。数式に日本語を入れない。
  - 図は構成案の図 ID と box をそのまま使い、brief を 120〜300 字で書く（何が・どこに・どの色で・どの値で）。使い回しの図は `{"id", "box", "reuse": true}` だけ。
  - notes は 150〜350 字の話し言葉。1 文目は前の枚からの橋渡し、最後の 1 文で次の問いを投げる。
- `review_checks` の例: 色マクロは、同じ枚か直前の枚の図に同じ色の要素があるときだけ。複数行の式は等号をそろえる。図のラベルが式の記号と同じ表記か。

点検（`workflow_render_review.js`）:

- `product: '学部向け 90 分講義のスライド'`、`reader: '初めて学ぶ学部生'`、`unit_name: '枚'`
- `size_note: '画像は幅 1600 px（1 pt ≒ 1.67 px）。題 34 pt ≒ 55 px、本文 28 pt ≒ 45 px、式の説明と表 24 pt ≒ 38 px、最小 20 pt ≒ 32 px。図の中の文字は 24 pt が目安'`
- `not_findings`:
  - ページ下の小さい字（左の回の名前と右のページ番号、右上の節の名前）は目印で、本文ではない。
  - 下の帯「次の問い ▶ …」は、渡す問いが問いの形のときだけ出る。演習・まとめ・付録・表紙に帯が無いのは仕様どおり。
  - 出典は画面に書かない決まり（各回の README にある）。話し言葉は発表者ノートにあり、画像には出ない。
  - 表紙と節の扉の絵には文字を入れていない。
- 組は `make_review_chunks.py --order spec/deck.json --spec-dir spec/slides --image "preview/slide_{n:03d}.png" --size 4`（経路は回のフォルダを前に付ける）。

## このときの規模と結果（目安）

- 書き手のワークフロー 9 回・計 121 体、点検 28 体（4 枚 1 組）、専門レーンの依頼 21 本（道具と見本 1、図 5、絵 1、描き直し 14）。
- 図 53 点（うち絵 5 点）、数式画像 131 点。
- 点検の指摘は 高 1・中 54・低 134。統括が仕分け、仕様の直し 4 回分と図 31 点の描き直しにした。
- 描き直しの依頼 8〜14 は、書体の切り替えと「図の中の文字を置いた大きさで 24 pt」のやり直しだった。**この 2 つを最初の依頼文に入れていれば要らなかった。**
- 直しのスクリプトは当てた順の記録で、かけ直すと後の直しを巻き戻すものがあった（記録の README に確かめた結果がある）。次は「直す前の値を確かめてから置き換える」形で書く。

## ほかの講義スキルとの分担

| すること | 使うもの |
|---|---|
| 何をどの順で教えるかを、世界の資料から決める | `lecture-design-pipeline`（収集・構成抽出・順序の指針） |
| 既存の pptx の枚を並べ替える・差し込む。文字が中心の新規の回を Marp で手早く作る | `lecture-deck-build` |
| 図と式が多い回、見た目の決まりを全枚で守らせたい回を、新しく作る | このスキル（上の値で） |
| 出来たスライドの筋と思想を、講師用の解説にする | `lecture-storyline-guide` |

順序の指針（`03_順序の抽象化と理由.md`）があれば、このスキルの構成案はそれを入力にして書く。
