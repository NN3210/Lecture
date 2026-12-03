# 第07回 水準測量 I — レベルと野帳

測量学（学部向け、90 分）の第7回。授業計画は [lecture_plan_13.md](../../lecture_plan_13.md)。2026 年 12 月 3 日に制作。

**この回の筋**: 高さは「水平な視線からの読みの差」で測る。視線が水平でない分が誤差になり、それを消す手順が作業の形を決める。

## 授業で使うファイル

| ファイル | 用途 |
|---|---|
| [slides.pptx](slides.pptx) | 投影・編集用。56 枚。全枚の発表者ノートに、話す内容を書いてある |
| [slides.pdf](slides.pdf) | 配布・確認用の PDF（56 枚） |
| [preview/](preview/) | 各枚の画像（`slide_001.png` 〜 `slide_056.png`） |
| [演習プリント](../../exercises/第07回_水準測量I/exercise.md) | 授業内 25 分・2 問 |
| [演習の解答](../../exercises/第07回_水準測量I/exercise_answers.md) | 途中式と、採点で見るところ |

演習の答えは、この回のスライドには入れていない。第8回の冒頭 2 枚（08-02、08-03）で解説する。
第6回のスライドがまだ無いため、この回の冒頭に「前回の演習の答え」の枚は無い。

## 進行

| 時間の目安 | 節 | 枚 | 節の問い |
|---|---|---|---|
| 0–5 分 | 導入 | 1–5 | X と Y は決まった。残る高さ H をどう決めるか |
| 5–12 分 | 1 高さの基準 | 6–11 | 高さ 0 m はどこにあるか |
| 12–24 分 | 2 原理と道具 | 12–21 | 高低差はどうやって測るか |
| 24–40 分 | 3 つなぐ・野帳 | 22–33 | 遠い点まで、どうつないで記録するか |
| 40–60 分 | 4 誤差を消す | 34–50 | 読みに入る誤差を、どう消すか |
| 60–85 分 | 演習 | 51–53 | 問 1 器高式の野帳、問 2 標尺補正 |
| 85–90 分 | まとめ | 54–56 | 今日の 3 点、試験の型、次回の問い |

時間は設計値で、実際の授業では測っていない。

## 教え方の約束

- 1 枚に言うことは 1 つ。題がその枚の結論で、本文は 28 pt 以上、式の説明と表は 24 pt、最小 20 pt。
- 各枚の下の帯に「次の枚へ渡す問い」を置き、次の枚の題がその答えになるようにして、枚と枚のつながりを画面に出している。帯に出すのは問いの形のものだけで、演習・まとめの枚には帯がない。前の枚から受ける問いは発表者ノートの末尾にある。
- 色の意味は全枚で同じ。青 = 既知の側（後視 BS）、橙 = 求める側（前視 FS）、緑 = 水平な基準（視準線・器高 HI）、赤紫 = 誤差・補正。
- 「許容範囲を超えたら再測。観測値は書き換えない」は第7回・第8回で同じ言い回しにしている（50 枚目）。

## 通して使う数値

| 場面 | 値 |
|---|---|
| 例題（3 回の据付、A → B） | H_A = 10.000 m。BS 1.582 / 1.763 / 0.854、FS 0.947 / 0.628 / 1.492、中間点 P の IS 1.210 |
| 例題の結果 | ΣBS 4.199、ΣFS 3.067、TP1 10.635、TP2 11.770、P 11.188、B 11.132 m |
| 視準線誤差 | ε = 20″、d = 50 m で 4.8 mm |
| 杭打ち法 | 中央 0.253 m、端 0.241 m、e = 0.012 m（30 m 分）、正しい読み 1.167 m |
| 標尺補正の計算例 | C₀ = +6.0 μm/m、25 ℃、ΔH = +20.0000 m → +0.0002 m |
| 往復観測 | 往 +2.531 m、復 −2.527 m、較差 4 mm（合否は第8回の最初の問い） |
| 演習 問 1 | H_A = 25.318 m → B 25.667 m（ΣBS 6.150、ΣFS 5.801） |
| 演習 問 2 | C₀ = −5.0 μm/m、12 ℃、ΔH = +30.0000 m → ΔC = −0.0004 m、補正後 29.9996 m |

## 図と数式

- 線画の図は Codex（GPT-6.2 Astra）が matplotlib で描いた。描画スクリプトは [scripts/deck_v2/figures/](../../../scripts/deck_v2/figures/)、共通の部品と色は `scripts/deck_v2/figlib.py`。
- 図の中の文字は、スライドに置いた大きさで 24 pt を目安にそろえている。日本語・点名・BS などの略号・数値は BIZ UDPゴシックの立体、量の記号だけ斜体。
- 表紙（1 枚目）と節の扉（22 枚目）の絵は、Codex の画像生成で作った。文字は入れていない。指示文は `assets/figures/生成プロンプト.md`。
- 数式は TeX で書き、MathJax で組んで画像にしている（`assets/formulas/`、一覧は `manifest.json`）。量の記号は斜体、BS・FS・IS・HI と単位は立体。

## 出典（事実の確認に使った一次資料）

- 国土地理院「標高成果の改定（測地成果2024）」 https://www.gsi.go.jp/keikaku/hyoko2024rev-data.html
- 国土地理院 報道発表「全国の標高成果を改定」 https://www.gsi.go.jp/WNEW/PRESS-RELEASE/keikaku61003_00001.html
- 国土地理院「作業規程の準則」 https://www.gsi.go.jp/gijyutukanri/gijyutukanri41032.html

## 作り直し方

`Surveying/` で実行する。1 枚の中身は `spec/slides/<枚 ID>.json`、枚の順は `spec/deck.json` にある。

```
python scripts/deck_v2/validate_specs.py "materials/slides/第07回_水準測量I/spec/slides"
node scripts/deck_v2/render_formulas.mjs --deck "materials/slides/第07回_水準測量I"
python scripts/deck_v2/build_deck.py --deck "materials/slides/第07回_水準測量I" --strict
powershell -ExecutionPolicy Bypass -File scripts/deck_v2/pptx_export_safe.ps1 -Pptx "materials/slides/第07回_水準測量I/slides.pptx"
```

2 行目（数式の画像化）は、式を変えたときだけ要る。式を書き直したあとは `python scripts/deck_v2/prune_formulas.py --deck "<この回のフォルダ>" --apply` で、使わなくなった数式画像を消す。Node.js の `mathjax-full` と `sharp` の場所は、制作の記録の「仕組み」に書いてある。

書き方の決まりは [slide_guidelines_v2.md](../_guidelines/slide_guidelines_v2.md)、制作の記録は [notes/session07_08_20261203/](../../../notes/session07_08_20261203/)。
