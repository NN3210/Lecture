# 道具の改修の報告（カンペ指針 v1 への対応、2026-12-24）

## 変えたもの（`scripts/deck_v2/`）

- `validate_specs.py`: `chk_kanpe`（1 枚の検査）、`kanpe_yomi`（読み）、`kanpe_table`（節ごとの時間）などを追加。`load_rules` は、soft か hard の片方だけの上書きも受ける。`session` に 11 を追加（無いと第11回は全枚 ERROR になるため）。
- `build_deck.py`: `setup_kanpe_pages`・`place_notes_frames`・`write_kanpe` を追加。`write_notes` は、配列が来ても改行でつないで落ちないようにした。
- `kanpe_pdf.py`: 新規。
- `dump_specs.py`・`check_merged.py`・`check_session10.py`: `notes` が配列でも落ちないようにした。

依頼に無い細部: ノートのヘッダー・日付・フッター・ページ番号の枠は、A4 で本文に重なるため上下の余白へ移した。ノート本文の枠の内側の余白は 0。

## 足した rules と既定値（`notes_kanpe` が true の回だけ使う）

| 名前 | 既定値 | 意味 |
|---|---|---|
| `notes_kanpe` / `yomi` | false / {} | カンペの検査と組み立て / `{"標定": "ひょうてい"}` |
| `kanpe_line` / `kanpe_label` | [28, 32] / [28, 34] | 読む行 / 【 】の後ろの字数 [WARN, ERROR] |
| `kanpe_spoken_lines` | soft [8, 16]・hard [6, 18] | 読む行の数。`{"soft": …, "hard": …}` の形 |
| `kanpe_spoken_chars` | soft [180, 400]・hard [140, 460] | 読む字数 |
| `kanpe_short_layouts` | cover, section, exercise, answer | 短い型 |
| `kanpe_spoken_lines_short` | soft [5, 12]・hard [4, 14] | 短い型の行数 |
| `kanpe_spoken_chars_short` | soft [100, 300]・hard [70, 360] | 短い型の字数 |
| `kanpe_total_lines` / `kanpe_stage_max` | 22 / 4 | 全体の行（ERROR）/ ト書き（WARN） |
| `kanpe_blocks`・`kanpe_blocks_max` | [3, 6]・7 | かたまり。外は WARN、7 を超えると ERROR |
| `kanpe_block_lines` | [5, 6] | 1 かたまりの読む行 [WARN, ERROR] |
| `kanpe_bold`・`kanpe_bold_max` | [1, 3]・5 | 太字。外は WARN、5 を超えると ERROR |

## 確かめた結果

1. 5 つの検査の出力: 改修の前後で差なし（5 本とも）。`check_merged.py` と `check_session10.py` の出力も、改修の前後で同じ。
2. 試しの枚: 正しい枚（記入例に 4 行足したもの）は ERROR 0・WARN 0。依頼の 11 項目は、正しい枚を 1 か所ずつ壊して、すべて検出。ERROR は 3 行の文・ねらいなし・▶なし・知らない【 】・空行 2 連続・けども・行数超過・文字列の notes、WARN は 28 字超（32 字を超えると ERROR）・ここが・太字なし。読みの抜け、句点なし、箇条書き、別のタグなども検出。
3. 試しの 3 枚を組み立て、python-pptx で開き直した: 段落の数は配列の行数と同じ（各 21）、太字・字の大きさ・色は指定どおり、ノートは 7560000×10692000、枠は重ならない。PowerPoint での見え方と印刷は確かめていない。
4. `kanpe_pdf.py`: 3 ページのうち 2 ページ（ふつうの枚と、21 行・32 字の行を含む枚）を画像にして見た。重なり・はみ出しなし、書体は BIZ UDPGothic の標準と太字。文書情報は空。縮小、下限でも収まらないとき（終了コード 1）、画像なし（終了コード 1）、`--allow-missing` も動いた。本物のスライド画像では試していない。
5. 第9回を一時フォルダへ組み立てた: 改修前の `build_deck.py` の出力と、pptx の中の全ファイルが一致。ノートの文字は、commit 済みの `slides.pptx`（54 枚）と全枚同じ。作業フォルダの `slides.pptx` は手直し済みの 55 枚（26・27 枚目が 3 枚に差し替わっている）で、違いはその 3 枚だけ。ほかの回は組み立てて比べていない。

## 使い方

```
python scripts/deck_v2/validate_specs.py "<回のフォルダ>/spec/slides"
python scripts/deck_v2/build_deck.py --deck "<回のフォルダ>"
python scripts/deck_v2/kanpe_pdf.py --deck "<回のフォルダ>"
```

## 気づいた問題

- **指針 1 章の記入例は、そのままだと ERROR**。読む字数が 119.5 字で、下限 140 字に届かない。書き手がまねると短くなるので、例を延ばすか下限を下げるかを決めてほしい（どちらも変えていない）。
- 指針 3 章の型 12・13 の「ここまでが」「ここまで、」は、依頼どおりの検査では WARN になる。場所を指す意味でなければ、そのままでよい。
- 行頭の「1.5 cm」「-3」は、既存の `NOTE_BULLET` では箇条書き扱いになる。指針の例にある書き方なので、カンペの検査では除いた。
- 第9回で `build_deck.py` を `--out` なしで動かすと、手直し済みの `slides.pptx` を上書きする。
