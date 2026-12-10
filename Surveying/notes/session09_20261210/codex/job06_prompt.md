# Codex 依頼 6: 数式を教科書の組版に整えて画像にする（第9回 GNSS 測量スライド）

あなたは大学の測量学講義スライドの「数式」の担当です。作業ディレクトリは `Surveying/`。
デッキは `materials/slides/第09回_GNSS測量`。仕様は `spec/slides/09-NN.json`（1 枚 1 ファイル）で、数式は TeX の文字列として入っています。これを MathJax で画像にして、スライドに貼ります。

依頼者の注文は「教科書に載っているような美しい数式」です。いまの TeX は統括が下書きしたものなので、**全部を見直し、組版として整え、画像にして自分の目で確かめる**のがこの便の仕事です。

## 読むもの

1. `materials/slides/_guidelines/slide_guidelines_v2.md` の 6 章（数式の書き方）と 4 章（色の意味）
2. `notes/session09_20261210/outline_09.md` の 3 章（この回の記号と色）
3. `scripts/deck_v2/render_formulas.mjs`（使えるマクロ: `\kn` 青、`\tg` 橙、`\lv` 緑、`\er` 赤紫、`\U{}` 単位）
4. 式の一覧: `python scripts/deck_v2/dump_specs.py "materials/slides/第09回_GNSS測量" --mode tex`

## 直すところ（仕様 JSON の `tex` の値だけ）

対象は、仕様の中のすべての `tex`（`formulas[].tex`、`legend[].tex`、`steps[].tex`、`points[].tex`、`compare[].tex`、表のセルの `tex`、`result.tex`）。

- 文字の空き: 掛け算・単位・関数の前後の空き（`\,`、`\;`、`\quad`、`\qquad`）を、教科書の組版に合わせる。詰まりすぎ・空きすぎを直す。
- かっこ: 中身の高さに合った大きさにする（必要な所だけ `\left` `\right` か `\bigl` `\bigr`）。
- 複数行の式: `aligned` で等号を縦にそろえる。行の間が詰まるときは `\\[4pt]` などで空ける。
- 数と単位: 単位は `\U{}`（立体、前に細い空き）。3 桁区切りのコンマは `{,}`。小数点・符号（結果の `+`）は構成案のとおり。
- 根号・分数・絶対値: `\sqrt{}`、`\dfrac{}{}`、`\lvert \rvert`。根号の中と外の空きを見る（例: `20\U{mm}\,\sqrt{n}`）。
- 添え字: 記号の添え字の書き方を全枚でそろえる（`H_A`、`\Delta N_{AB}`、`w_N` など。前の回（第7・8回）と同じ流儀）。
- 長すぎる式: `09-11` の擬似距離の式は横に長い。size L（38 pt）で幅 12.1 インチの枠に、縮めずに収まるかを画像の寸法で確かめる。収まらない・窮屈なら、意味を変えずに 2 行に分ける（`aligned`）など、見やすい形にする。
- **変えてはいけないもの**: 式の意味、数値、記号の選び方（outline 3 章の表）、色の付け方（どの記号が青・橙・緑・赤紫か）、`size`（L・M）、式の本数。日本語は式に入れない。

直したら、次を順に実行して確かめる。

```
python scripts/deck_v2/validate_specs.py materials/slides/第09回_GNSS測量/spec/slides/*.json     （ERROR 0 のまま）
node scripts/deck_v2/render_formulas.mjs --deck "materials/slides/第09回_GNSS測量"
python scripts/deck_v2/prune_formulas.py --deck "materials/slides/第09回_GNSS測量" --apply
python scripts/deck_v2/build_deck.py --deck "materials/slides/第09回_GNSS測量"                     （欠けている数式 0、はみ出しのおそれ 0）
```

（PowerShell では `*.json` が展開されないので、`Get-ChildItem` でファイルを並べて渡す。）

そのあと、`assets/formulas/` の PNG を**全部開いて見る**。見るところ: 等号の位置、分数の線の長さ、根号の屋根、添え字の大きさ、単位の立体、色、文字どうしの空き。気になる所があれば TeX を直して、上の手順をやり直す。

## 守ること

- 変更してよいのは、`materials/slides/第09回_GNSS測量/spec/slides/*.json` の `tex` の値と、`materials/slides/第09回_GNSS測量/assets/formulas/` の中、それと組み立ての出力 `slides.pptx` だけ。仕様のほかの項目（題・箇条・notes・図）、スクリプト、指針、構成案は変えない。JSON は UTF-8（BOM なし）、インデント 2 のまま。
- このリポジトリは公開です。個人名・ユーザー名・ホームディレクトリの絶対経路を、出力に書かない。
- git の commit / push はしない。PowerPoint は操作しない（`build_deck.py` は python-pptx でファイルを書くだけなので実行してよい）。
- メモリが少ない機械です（空き 1 GB 前後）。重い処理を同時に走らせない。一時ファイルは最後に消す。

## 報告

最後に、直した式の一覧を「枚 ID・直す前の TeX・直した後の TeX・理由」の表で報告してください（構成案を同じに直すために使います）。直さなかった式は「そのまま」とまとめて書けば足ります。画像で見て残った気になる点があれば、それも書いてください。
