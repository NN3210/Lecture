# job07 画像の差し替えの道具、写真の説明の直し、図 3 点のラベル直し

作業ディレクトリは、Lecture リポジトリの `RegionEnvPlan/10th_ミティゲーション/`。
一次資料との照合で見つかった直しのうち、図と道具の分です。4 つあります。

## 読むもの

1. `notes/02_指針.md` の §1（見た目）と §4（色の意味）
2. `notes/03_仕様の書式.md` の §4（去年の枚を直す op）
3. `scripts/build_deck.py`、`scripts/check_specs.py`、`scripts/figstyle.py`
4. `specs/k12.json`、`specs/n09.json`、`specs/n14.json`、`specs/n21.json`（`figure` の欄は直してある）
5. いまの図の写し `build/before_job07/`

## A. 道具：去年の枚の画像を差し替える op

`specs/kNN.json` の `ops` に、次の op を書けるようにする。

```json
{"op": "replace_image", "shape": 6, "file": "figures/k12_forest_left_fixed.png"}
```

- `shape` の数え方は、ほかの op（`replace_text` など）と同じ。
- その図形（写真）の **画像の中身だけ** を `file` の画像に替える。図形の id・名前・位置・大きさ・切り抜き・重なりの順・アニメーション（`p:timing`）は変えない。
- `scripts/build_deck.py`：op を実装する。指した図形が写真でないとき、`file` が無いとき、元の画像と縦横比が 1% を超えて違うときは、`--strict` でエラーにする。
- `scripts/check_specs.py`：op を受け付ける（`shape` は整数、`file` は存在する画像）。知らない op を止めるいまの検査は残す。

## B. k12 の左の写真の説明を直した画像

元の pptm（`261224_ミティゲーション.pptm`、読むだけ）の 12 枚目の左の写真（図形の名前「図 7」、荒れた杉林の写真）は、写真の下の説明が「十分に管理の行き届いた森林」になっている。同じ写真の吹き出し（枝打ちされていない、下草が生えない、根が露出）と逆なので、説明だけを直す。

- 元の画像を pptm から取り出し、下の説明の文字だけを **「管理が行き届いていない森林」** に書き換えた画像を `figures/k12_forest_left_fixed.png` に保存する。
- 画素数は元と同じ。説明の帯（画像の下端の、文字のある横長の部分）の外は 1 画素も変えない。
- 文字は、元の説明と同じ色（元の文字から拾う）、同じくらいの大きさ、ゴシック体（メイリオ）、左右の中央。地は元の帯の地の色で塗り、元の文字が透けて残らないようにする。
- `specs/k12.json` の `ops` に、上の `replace_image` を 1 つ足す（`shape` は、左の写真「図 7」の番号を自分で確かめる）。**k12.json のほかの欄（ノートなど）は変えない。**

## C. 図 3 点のラベル直し

仕様の `figure.labels`・`figure.request` を直してある。いまのスクリプト `scripts/figs/<出力名>.py` を直して `python -I scripts/figs/<出力名>.py` で描き直す。**直すのはラベルの文字だけ**で、値・色・線・配置・置き場の縦横比・地の色は変えない（文字が長くなって重なるときだけ、その文字の位置を最小限ずらす）。

| 仕様 | 出力（上書き） | 直すこと |
|---|---|---|
| `specs/n09.json` | `figures/n09_toki_population.png` | 縦軸の上の見出しを、仕様の labels のとおり（「野生下のトキの推定個体数（羽）」）に |
| `specs/n14.json` | `figures/n14_river_network.png` | 「大型の水鳥が指標」を、仕様の labels のとおり（「大型の水鳥を指標にする例」）に |
| `specs/n21.json` | `figures/n21_wetland_recovery.png` | 「元の湿地＝100」を、仕様の labels のとおり（「自然の湿地＝100」）に |

- 仕様の labels が上の括弧の文字と少し違っていたら、**仕様の labels のほうを正**とする。
- 図の中の文字は、置いた大きさで 18 pt 以上、メイリオ。`labels` にある文字だけを書く。題・出典・URL は入れない。

## D. 確かめ

1. `python -I scripts/check_specs.py --strict` が通る（「OK 85 枚」）。
2. `python -I scripts/build_deck.py --strict` で pptm が出来る。
3. 出来た pptm の 13 枚目（k12）で、左の写真の図形の id が元と同じ、`p:timing` が元の 12 枚目と同じ、画像が差し替わっている（画像のハッシュが新しい画像と同じ）ことを、python-pptx で確かめる。
4. 直す前（`build/before_job07/`）と直した後を左右に並べた画像 `build/job07_sheet.png`（k12 の写真 1 組、図 3 組）を作り、自分で見て、文字の重なり・切れ・直し残しが無いか確かめる。あれば直す。

## 書いてよい場所

`scripts/build_deck.py`、`scripts/check_specs.py`、`figures/k12_forest_left_fixed.png`、`figures/n09_toki_population.png`、`figures/n14_river_network.png`、`figures/n21_wetland_recovery.png`、対応する `scripts/figs/*.py`、`scripts/figs/job07.py`（任意）、`specs/k12.json`（`ops` に 1 つ足すだけ）、`build/` の下、出力の `261224_ミティゲーション_改1.pptm`（build_deck.py が書く）。

## 禁止

- git の操作。PowerPoint などのアプリの起動・操作、COM。
- ネットワーク取得、パッケージのインストール。
- 元の `261224_ミティゲーション.pptm` の変更。`notes/` と、上に書いていない `specs/` の変更。上に書いていないファイルの変更・削除。

## 報告（最後の返答）

- A：op の仕様（数え方、エラーにする条件）と、変えた関数。
- B：元の画像の画素数、書き換えた帯の範囲、帯の外に差が無いことの確かめ。
- C：図ごとに何を直したか。
- D：1〜4 の結果。
