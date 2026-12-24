# job02 グラフ 6 点と式 2 点

作業ディレクトリは、Lecture リポジトリの `RegionEnvPlan/10th_ミティゲーション/`。
講義スライドに置くグラフと式の画像を、仕様（JSON）の依頼どおりに作ってください。

## 読むもの

1. `notes/02_指針.md` の §1（見た目）と §4（色の意味）
2. `scripts/figstyle.py`（色・メイリオの登録・`new_figure(width_cm, height_cm)`・`save`）と `scripts/render_formula.py`
3. 下の表の仕様ファイル。`figure.request`（何をどう描くか）、`figure.data`（値）、`figure.labels`（図の中に書く文字の全部）、`formula.tex` を読む

## 作るもの

| 仕様 | 出力 | 種類 | 置き場（cm） |
|---|---|---|---|
| `specs/n01.json` | `figures/n01_primary_forest_loss.png` | 縦棒 | 14.3 × 13.6 |
| `specs/n02.json` | `figures/n02_lpi_decline.png` | 横棒 | 14.3 × 13.6 |
| `specs/n03.json` | `figures/n03_30by30_gap.png` | 棒と目標線 | 14.3 × 13.6 |
| `specs/n09.json` | `figures/n09_toki_population.png` | 折れ線 | 14.3 × 13.6 |
| `specs/n13.json` | `figures/n13_japan_30by30.png` | 棒と目標線 | 14.3 × 13.6 |
| `specs/n21.json` | `figures/n21_wetland_recovery.png` | 棒 | 14.3 × 13.6 |
| `specs/n22.json` | `figures/n22_hep.png` | 式 | 29.8 × 4.2 |
| `specs/n23.json` | `figures/n23_bng.png` | 式 | 29.8 × 4.2 |

- グラフは 1 点ごとに `scripts/figs/<出力名>.py` を書き、`python -I scripts/figs/<出力名>.py` で描く（あとで値を直して描き直せるように、スクリプトを残す）。`figstyle.py` を使う。
- 画像は置き場と同じ縦横比（`new_figure(14.3, 13.6)`）。地は F2F2F2（スライドの地と同じ）。
- **図の中の文字は、置いた大きさで 18 pt 以上**（`figstyle` の既定が 18 pt。これより小さくしない。値のラベルは 20〜24 pt）。書体はメイリオ。
- 図の中に書く文字は `labels` にあるものだけ（軸の目盛りの数字は可）。**題・出典・URL・凡例は入れない**。`labels` にあるのに入らない文字があれば、小さくせずに配置を工夫する（2 行に折る、棒の外に出す）。
- 値は `data` のとおり。`request` と `data` が食い違うときは `data` を正とし、報告に書く。
- 色は `request` の指定どおり（`figstyle` の定数を使う）。指定の無い所は灰 A5A5A5 と文字色 292929。
- 文字どうし・文字と棒や線が重ならない。文字が画像の端で切れない。上と右の枠線は消す。目盛り線は薄い灰。
- n03 と n13 は同じ内容（30% の目標と現状）を別の枚で見せる。**目標線の色・太さ・「目標 30%」の書き方を 2 点でそろえる**。
- n09 の折れ線は、`data` の年を全部打つ（2008〜2025 年）。横軸の目盛りは 3〜4 年おきでよい。
- 式は `scripts/render_formula.py` で描く。`tex` の `\textcolor{#RRGGBB}{…}` の色が出ること（出ない実装なら `render_formula.py` を直す）。地は透明。式は画像の中央、高さいっぱいに近い大きさ（置いたときに記号が 40 pt 以上に見える）。`\mathrm` の立体が出ること。
- 最後に、8 点を 1 枚に並べた確認用の画像 `build/job02_sheet.png` を作る（各図の下にファイル名。Pillow を使う）。**自分でその画像を見て**、重なり・切れ・小さい字を直してから終える。

## 書いてよい場所

`figures/n*.png`、`scripts/figs/*.py`、`scripts/render_formula.py`（色・立体の修正が要るときだけ）、`build/job02_sheet.png`。

## 禁止

- git の操作（add・commit・push・checkout・reset など）。
- PowerPoint などのアプリの起動・操作、COM。
- ネットワークからの取得、パッケージのインストール。
- `specs/` と `notes/` の変更、`.pptm` の変更、上に書いていないファイルの変更・削除。

## 報告（最後の返答）

- 作ったファイルの一覧（画像の大きさ px）。
- 図ごとに、`labels` の文字を全部入れたか、入れられなかった文字。
- `request` と `data` の食い違い、自分で決めたこと（1 点 1 行）。
- 並べた画像を見て直した点。
