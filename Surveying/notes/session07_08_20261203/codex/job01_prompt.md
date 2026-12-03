# Codex 依頼 1: 数式レンダラと作図ライブラリ（第7回・第8回 水準測量スライド）

あなたは大学の測量学講義スライドの「数式」と「図」を描く担当です。作業ディレクトリは `Surveying/`（このリポジトリのサブディレクトリ）。
スライド 1 枚ごとの仕様 JSON が `materials/slides/第07回_水準測量I/spec/slides/*.json` と `materials/slides/第08回_水準測量IIと間接水準測量/spec/slides/*.json` に（別の担当によって、いままさに）書かれています。
仕様の決まりは `materials/slides/_guidelines/slide_guidelines_v2.md`（必ず全部読む。とくに 4 章の色、5 章の図、6 章の数式、9 章の組み立て）。

今回作るのは次の 3 つです。日本語のコメントで書いてください。

## A. 数式レンダラ `scripts/deck_v2/render_formulas.mjs`（Node.js）

- 使い方: `node scripts/deck_v2/render_formulas.mjs --deck "<デッキのディレクトリ>"`（例: `materials/slides/第07回_水準測量I`）。
- `<deck>/spec/slides/*.json` を全部読み、JSON の中の **キー名が `tex` の文字列すべて**（formulas[].tex、legend[].tex、table のセル {tex}、steps[].tex、compare[].tex、points[].tex、given[].tex、result.tex。入れ子を再帰的にたどる）を集める。
- 各 tex を MathJax（TeX → SVG）で display スタイルで描き、sharp で透過 PNG にして `<deck>/assets/formulas/<hash>.png` に保存する。`<hash>` は tex 文字列（UTF-8）の SHA-1 の先頭 16 桁（16 進小文字）。SVG も `<hash>.svg` として残す。
- 解像度: 1 ex = 60 px（MathJax の SVG は width/height が ex 単位）。余白は上下左右 4 px 程度に切り詰める（sharp の trim を使ってよいが、寸法は trim 後の実寸から ex に換算し直す）。
- `<deck>/assets/formulas/manifest.json` を書く。形:
  `{"<hash>": {"tex": "...", "file": "<hash>.png", "width_ex": 12.34, "height_ex": 2.51, "px_per_ex": 60}, ...}`
  （width_ex, height_ex は PNG の実寸 ÷ 60。組み立て側は「幅 = width_ex × 0.5 × フォントサイズ pt ÷ 72 インチ」で貼る。1 ex = 0.5 em の前提）
- マクロ（MathJax の macros と color パッケージで定義）:
  - `\BS` → `\textcolor{#0B5FA5}{\mathrm{BS}}`、`\FS` → `\textcolor{#D9480F}{\mathrm{FS}}`、`\IS` → `\textcolor{#D9480F}{\mathrm{IS}}`、`\HI` → `\textcolor{#2B8A3E}{\mathrm{HI}}`
  - `\kn{x}` 青 #0B5FA5、`\tg{x}` 橙 #D9480F、`\lv{x}` 緑 #2B8A3E、`\er{x}` 赤紫 #C2255C
  - `\U{m}` → `\,\mathrm{m}`（単位。前に細い空白、立体）
- 既定の文字色は #1F2933。
- すでに同じ hash の PNG があり manifest にもあれば描き直さない（`--force` で全部描き直す）。使われなくなった PNG は消さない。
- TeX のエラー（MathJax が merror を返す）は、その tex とファイル名を標準エラーに出し、終了コード 1 にする（ほかの式は描き続ける）。
- Node のモジュールは次の場所にある（インストールはしない。`createRequire` でこの絶対経路から読む。経路はスクリプトの先頭の定数にし、環境変数 `DECK_V2_NODE_MODULES_MATHJAX` / `DECK_V2_NODE_MODULES_SHARP` で上書きできるようにする。ホームディレクトリは `os.homedir()` で組み立て、ユーザー名をスクリプトに直書きしない）:
  - `mathjax-full`: `~/AppData/Local/npm-cache/_npx/2f4ce326162343e3/node_modules/`
  - `sharp`: `~/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/`
- 見た目の質が目的です。「数式がダサい」という講師の不満への対応なので、分数（\dfrac）、根号、aligned の等号そろえ、単位の空き、色がきれいに出ることを、実際に PNG を開いて確かめてください。

確かめ: 両方のデッキに対して実行し、エラーが 0 であること。存在する仕様ファイルの数と、描いた式の数を報告する（仕様ファイルは増えていく途中なので、その時点の分でよい）。

## B. 作図ライブラリ `scripts/deck_v2/figlib.py`（Python、matplotlib）

水準測量の説明図を、同じ部品・同じ色・同じ書体で描くための関数群。あとで 70 枚ほどの図をこのライブラリで描きます（図 1 枚 = `scripts/deck_v2/figures/fig_<図ID>.py` 1 本、または複数の図をまとめた 1 本）。

- `new_figure(box)` → `(fig, ax)`。box は `wide` 12.1×4.9、`side` 7.4×4.9、`half` 5.6×4.9、`col2` 5.7×2.8、`col3` 3.7×2.4（インチ）。figsize はこの寸法そのまま、背景は白、軸は消す、縦横比は図ごとに選べる（equal / auto）。
- `save(fig, deck_dir, fig_id)` → `<deck>/assets/figures/<fig_id>.png` に 200 dpi で保存（寸法は box のまま。bbox_inches="tight" は使わない＝縦横比を変えない）。
- 色の定数: 青 KN #0B5FA5、橙 TG #D9480F、緑 LV #2B8A3E、赤紫 ER #C2255C、文字 INK #1F2933、補助 SUB #6B7280、地面の線 #8D6E63、地面の塗り #EFE7DD。
- 書体: 日本語は BIZ UDGothic（`C:/Windows/Fonts/BIZ-UDGothicR.ttc`、太字は `BIZ-UDGothicB.ttc`。font_manager.fontManager.addfont で登録）。数式の記号は mathtext（`mathtext.fontset = "cm"`）で、スライドの数式（MathJax）と同じ雰囲気にする。
- 文字の大きさ: スライドに box の寸法そのままで貼るので、図の中の文字は 18 pt 以上（既定 20 pt）。
- 部品の関数（引数は自由に設計してよい）:
  - `draw_ground(ax, xs, ys)`: 地面の断面（茶の線＋下側を淡い茶で塗る）
  - `draw_point(ax, x, y, kind)`: 地面の点（known = 青、target = 橙、tp = 灰）
  - `draw_staff(ax, x, y_base, height, ...)`: 標尺（細長い縦の長方形、交互の目盛）
  - `draw_level(ax, x, y_ground, y_sight, ...)`: レベル（三脚＋望遠鏡の簡単な形、濃い灰）
  - `draw_total_station(ax, x, y_ground, height, ...)`: トータルステーション（三脚＋本体）
  - `draw_target(ax, x, y_ground, height, ...)`: 目標（ポール＋プリズム）
  - `sight_line(ax, x0, x1, y, ...)`: 水平な視準線（緑の破線）。傾いた視準線（赤紫の実線）も描けること
  - `dim_arrow(ax, p0, p1, text, color, ...)`: 両矢印の寸法線＋数値
  - `angle_arc(ax, center, r, theta0, theta1, text, ...)`: 角度の弧
  - `label(ax, x, y, text, ...)`: 文字（白い縁取りつきで線に重なっても読める）
  - `right_angle(ax, corner, d1, d2, size)`: 直角の記号
- 線の太さは、スライドに貼ったときに細すぎないこと（主な線 2.2 pt 以上、補助線 1.4 pt 以上）。

## C. 見本の図 3 枚

figlib を使って次の 3 枚を描き、PNG を保存してください（スクリプトは `scripts/deck_v2/figures/` に置く）。仕様 JSON がすでにあればその brief と labels に従い、なければ下の説明で描く。

1. `07-13-fig`（box wide、第7回デッキ）: 地面の断面。左に既知点 A（低い）、右に求点 B（A より 0.635 m 高い）。両点に標尺を鉛直に立て、中央にレベル。レベルから左右へ水平な視準線（緑の破線）。A の標尺の読み 1.582（青）、B の標尺の読み 0.947（橙）を、視準線と標尺の交点から標尺の下端までの寸法線で示す。
2. `07-23-fig`（box wide、第7回デッキ）: A から B まで、据付 3 回でつなぐ水準測量の断面。点は A、TP1、TP2、B。標高は 10.000、10.635、11.770、11.132 m（縦を誇張）。各据付で後視（青）と前視（橙）の視準線。もりかえ点 TP1、TP2 は灰の丸。
3. `08-43-fig`（box half、第8回デッキ）: 地表（茶）・ジオイド（橙のゆるやかな波線）・楕円体（青のなめらかな曲線）の 3 本の線。地表の点から楕円体まで h（青の矢印）、楕円体からジオイドまで N（橙の矢印）、ジオイドから地表まで H（緑の矢印）。h = N + H が見て取れる配置。

出来た PNG を自分で開いて見て、文字の重なり・はみ出し・小さすぎる文字がないことを確かめ、直してください。

## 守ること

- 変更・作成してよいのは `scripts/deck_v2/` と、両デッキの `assets/` の下だけ。仕様 JSON（spec/）と指針・構成案は読むだけで、変えない。
- このリポジトリは公開です。個人名・ユーザー名・ホームディレクトリの絶対経路を、スクリプトや出力に書かない。
- git の commit / push はしない（統括が行う）。
- PowerPoint は操作しない。
- メモリが少ない機械です（空き 2 GB 前後）。重い処理を同時に走らせない。

## 報告

最後に、作ったファイルの一覧、実行結果（描いた式の数、エラーの有無）、見本の図を自分で見て直した点、残っている問題を、日本語で簡潔に報告してください。
