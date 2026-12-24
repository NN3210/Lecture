# 道具の改修の依頼（カンペ指針 v1 への対応）

作業フォルダ: `C:\Users\USER\Documents\Workplace\MISC\Lecture\Surveying`
読むもの: `materials/slides/_guidelines/kanpe_guidelines_v1.md`（決まりの正本）、`materials/slides/_guidelines/slide_guidelines_v2.md`、`scripts/deck_v2/validate_specs.py`、`scripts/deck_v2/build_deck.py`、`scripts/deck_v2/figlib.py`（書体の取り出し方）、`scripts/deck_v2/pptx_preview_pil.py`。

書いてよいファイル: `scripts/deck_v2/validate_specs.py`、`scripts/deck_v2/build_deck.py`、新規 `scripts/deck_v2/kanpe_pdf.py`、`scripts/deck_v2/` のほかの .py のうち `notes` を文字列と決めつけている所（配列でも落ちないようにするだけ）、報告 `notes/session11_20261224/tools_report.md`。それ以外は変えない。git の操作はしない。PowerPoint は起動しない。

## 大前提: これまでの回を壊さない

- `notes` が文字列の回（第7・8・78・9・10回）は、検査の出力も、組み立てた pptx の中身も、1 字も変わらないこと。
- 新しい動きは、deck.json の `rules` に `"notes_kanpe": true` があるときだけ。
- 着手の前に、次の 5 つの検査の出力を一時フォルダ（`C:/Users/USER/AppData/Local/Temp/claude/s11_tools/`）に保存し、改修のあとで同じ命令の出力と突き合わせて、差が無いことを確かめる。

  ```
  python scripts/deck_v2/validate_specs.py "materials/slides/第07回_水準測量I/spec/slides"
  python scripts/deck_v2/validate_specs.py "materials/slides/第08回_水準測量IIと間接水準測量/spec/slides"
  python scripts/deck_v2/validate_specs.py "materials/slides/第07-08回_水準測量_統合90分/spec/slides"
  python scripts/deck_v2/validate_specs.py "materials/slides/第09回_GNSS測量/spec/slides"
  python scripts/deck_v2/validate_specs.py "materials/slides/第10回_地形測量・地図編集・GIS/spec/slides"
  ```

## 1. validate_specs.py — カンペの検査

`rules["notes_kanpe"]` が true のとき:

- `notes` は文字列の配列でなければ ERROR。（false のときに配列なら ERROR。）
- 既定値（deck.json の rules で上書きできるようにする。名前は `kanpe_` で始める）:
  - `kanpe_line`: [28, 32]（読む行の字数。28 を超えると WARN、32 を超えると ERROR。全角 1・半角 0.5、`<b>` は数えない。既存の `width()` を使う）
  - `kanpe_spoken_lines`: soft [8, 16]・hard [6, 18]。`kanpe_short_layouts`（既定 cover, section, exercise, answer）は soft [5, 12]・hard [4, 14]
  - `kanpe_spoken_chars`: soft [180, 400]・hard [140, 460]。短い型は soft [100, 300]・hard [70, 360]
  - `kanpe_total_lines`: 22（超えると ERROR）
  - `kanpe_blocks`: [3, 6]（外れると WARN、8 以上は ERROR）。1 かたまりの読む行は 5 まで（6 で WARN、7 以上 ERROR）
  - `kanpe_bold`: [1, 3]（0 か 4〜5 は WARN、6 以上 ERROR）
  - `kanpe_stage_max`: 4（超えると WARN）
- 行の種類（指針 1.1）:
  - 1 行目は `【ねらい】` で始まる。`【ねらい】` の行は 1 つだけ。ラベルの後ろの字数は 28 まで（WARN）、34 を超えると ERROR。
  - ト書きの行は `【指す】` `【間】` `【板書】` `【実演】` `【問いかけ】` `【時間】` のどれかで始まる。行頭がそれ以外の `【…】` なら ERROR。字数は【ねらい】と同じ扱い。ト書きの行に `<b>` があれば ERROR。
  - 最後の行は `▶ ` で始まる。`▶ ` の後ろは読む文として数える。
  - 空行は続けて 2 つ置かない。先頭と末尾に置かない。【ねらい】の次は空行。▶ の前は空行。（どれも ERROR）
- 読む文（▶ の行を含む）:
  - 行末は `。` `？` `、` のどれか（`。」` `？」` も可）。それ以外は ERROR。
  - `、` で終わる行の次は読む文で、その行は `、` で終わらない（3 行にわたる文は ERROR）。`、` で終わる行の次が空行・ト書き・無いのも ERROR。
  - 書かない言葉: 行頭の「え、」「えー」「ま、」「まあ、」、`けども|けれども|んですが、|んですけど` → ERROR。`ここ(が|は|を|に|で|の|から|まで)|こちら|こっち` → WARN（場所は名前で指す）。
  - 行頭の箇条書き記号（既存の `NOTE_BULLET`。最後の行の `▶` は除く）→ ERROR。
  - `<b>` 以外のタグ → ERROR。
  - 文（`、` で折った 2 行は 1 文に戻す）のうち、です・ます体で終わるものが 6 割未満なら WARN（既存の `NOTE_POLITE_END` を使う）。
- 読みの検査（ディレクトリを渡したときだけ）: rules に `"yomi": {"標定": "ひょうてい", …}` があれば、deck.json の order の順に、その語が notes に初めて出る枚で、`語（読み）` の形になっているかを見る。なっていなければ WARN（枚 ID と語を出す）。
- ディレクトリを渡したときは最後に、節（section_no）ごとの「枚数・読む字数・320 字/分での分数」と合計を 1 つの表で出す（kanpe の回だけ）。
- 従来の `notes_soft` などの字数検査と `notes_script` の検査は、kanpe の回では行わない（上の検査に置きかわる）。

## 2. build_deck.py — 発表者ノートへの書き込み

`notes` が配列のとき（かつ rules.notes_kanpe が true）:

- 1 行を 1 段落にする。空行は空の段落。
- 書体は本文と同じ BIZ UDPGothic（東アジア・ラテンの両方に設定）。読む文は 16 pt。`<b>…</b>` は太字。
- `【…】` の行は 13 pt・灰色（#6B7280）。`▶` の行は 16 pt・太字。
- ノートのページを A4 縦にする（presentation.xml の `p:notesSz` を cx=7560000, cy=10692000）。各ノートページで、スライド画像の枠を上（左右の余白 0.45 in、上 0.40 in、幅いっぱい、縦は 16:9）に、本文の枠をその下（間 0.15 in、下の余白 0.40 in まで）に置く。ノートマスターの同じ枠も同じ位置にする。
- `bridge_lines`（問いの控え）は付けない。
- `notes` が文字列の回は、今までどおり（`write_notes` の今の動きを残す）。

## 3. kanpe_pdf.py（新規）— 印刷用のカンペ

```
python scripts/deck_v2/kanpe_pdf.py --deck "<回のフォルダ>" [--out <pdf>] [--font-pt 16] [--min-font-pt 13]
```

- PowerPoint を使わずに作る（PyMuPDF `fitz` が入っている）。`<回のフォルダ>/preview/slide_NNN.png`（deck.json の order の順）と、`spec/slides/<id>.json` の `notes`（配列）から、A4 縦 1 ページに「上にスライドの画像（幅いっぱい、枠線つき）、下にカンペ」を置く。
- 書体は BIZ UDPGothic の標準と太字（Windows の `C:\Windows\Fonts\BIZ-UDGothicR.ttc` / `BIZ-UDGothicB.ttc` に入っている。`figlib.py` と同じやり方で TTC から取り出したものを `scripts/deck_v2/_fontcache/` に置いて使う。公開しない置き場）。
- 行の見た目は pptx と同じ（読む文 16 pt、`<b>` 太字、【 】は 13 pt 灰色、▶ 太字、空行は半行ぶんの空き）。行間は字の 1.45 倍。
- 収まらないページだけ、字を 0.5 pt ずつ縮める（下限 `--min-font-pt`）。それでも収まらなければそのページを報告し、終了コード 1。
- ページの右下に小さく「<枚番号> / <全枚数>　<id>」。左下に回の名前（deck.json の footer）。
- 既定の出力は `<回のフォルダ>/カンペ.pdf`。文書情報（作成者など）は空にする。
- 画像が無い枚があれば、その枚を挙げて終了コード 1（`--allow-missing` で灰色の枠にして続行）。

## 4. 確かめ方（自分で行い、報告に書く）

1. 上の 5 つの検査の出力が、改修の前後で同じ。
2. 一時フォルダに、試しのデッキ（deck.json に `"notes_kanpe": true`、枚は 3 つ: 指針 1 章の記入例を使った正しい枚、わざと壊した枚を 2 つ）を作り、正しい枚は ERROR 0、壊した枚では、次のそれぞれで ERROR か WARN が出ることを 1 つずつ確かめる: 28 字超の行、3 行にわたる文、【ねらい】なし、▶ なし、知らない【 】、空行 2 連続、「けども」、「ここが」、太字なし、行数超過、文字列の notes。
3. 試しのデッキを `build_deck.py` で一時フォルダに組み立て（図や式の無い型だけにすれば部品は要らない）、python-pptx で開き直して、ノートの段落の数・太字・ページの大きさを確かめる。
4. `kanpe_pdf.py` を、試しのデッキ（画像は適当な 1600×900 の PNG を 3 枚作る）で動かし、PDF を画像にして自分で見る（字の重なり、はみ出し、書体）。
5. 第9回を `build_deck.py` で**一時フォルダへ**組み立てられるなら（出力先の指定があるか確かめる。既存の `slides.pptx` は上書きしない）、既存の pptx とノートの文字が同じことを確かめる。できなければ、できなかったと書く。

## 5. 報告（notes/session11_20261224/tools_report.md、60 行以内）

変えたファイルと関数、足した rules の名前と既定値、確かめた結果（上の 1〜5 を 1 行ずつ。確かめていないことは、そう書く）、使い方の例、気づいた問題。利用者名の入った絶対パスは書かない。最後の返答は 3 行以内。
