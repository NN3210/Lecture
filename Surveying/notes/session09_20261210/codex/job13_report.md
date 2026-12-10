第9回「GNSS測量」の4枚を修正し、[スライド全54枚](materials/slides/第09回_GNSS測量/slides.pptx)を再生成しました。新しい数式PNGは凡例を含めて6点すべて開き、組版と色を確認しました。

**09-54では、文字を縮めず、許容範囲と判定を各セル内で2行にしました。** 各セルを1行で組むと、列間の余白をすべて除いても幅14.33インチになります。最終版は南北・東西・高さの3列を保ち、Mの自然幅とPPTX内の実測幅がともに**9.89インチ**で、本文枠の12.1インチに収まっています。[09-54の数式PNG](materials/slides/第09回_GNSS測量/assets/formulas/7c302759712d8592.png)

| 枚ID | 直す前のTeX | 直した後のTeX | 画像で確かめたこと |
|---|---|---|---|
| 09-26 主式 | `\lv{\rho} = (k + \varphi)\,\lambda` | `\lv{r} = (\er{k} + \lv{\varphi})\,\lambda` | 距離の `r` と端数の `φ` は緑、整数 `k` は赤紫。黒の `λ` と閉じ括弧の間に細い空きがある。[PNG](materials/slides/第09回_GNSS測量/assets/formulas/1afd1a423b33efe1.png) |
| 09-26 凡例 | `k`、`\varphi`、`\lambda` | `\er{k}`、`\lv{\varphi}`、`\lambda` | 3記号とも主式と同じ字形・色で、`λ` は黒。 |
| 09-37 第2式 | `n = 3{:}\; 20\U{mm}\times\sqrt{3} = 34.6\U{mm} \quad 30\U{mm}\times\sqrt{3} = 52.0\U{mm}` | `n = 3{:}\; 20\U{mm}\times\sqrt{3} \approx 34.6\U{mm} \quad 30\U{mm}\times\sqrt{3} \approx 52.0\U{mm}` | 丸めた2値の直前に `≈` が見える。両方の根号の屋根が `3` を覆い、`mm` は立体。[PNG](materials/slides/第09回_GNSS測量/assets/formulas/3a210eb092a9c1b8.png) |
| 09-53 第3式 | `13.686 - 12.830 = 0.856\U{m} = N_A - N_B` | `\begin{aligned} (h_A - h_B) - (H_A - H_B) &= 13.686 - 12.830 = 0.856\U{m} \\ N_A - N_B &= 32.195 - 31.339 = 0.856\U{m} \end{aligned}` | 最初の等号も、末尾の `= 0.856 m` も上下でそろう。黒の記号と立体の `m` で、2通りの計算を見比べられる。[PNG](materials/slides/第09回_GNSS測量/assets/formulas/2de5627494eb7baa.png) |
| 09-54 閉合差（統合式の上段） | `w_N = +23\U{mm} \qquad w_E = -33\U{mm} \qquad w_U = +65\U{mm}` | `\begin{array}{ccc} \er{w_N} = +23\U{mm} & \er{w_E} = -33\U{mm} & \er{w_U} = +65\U{mm} \\[0.5ex]` | 赤紫の `w` と添字で3列を識別できる。東西の `−33 mm` を中央列で読める。 |
| 09-54 許容範囲（中段） | `20\U{mm}\times\sqrt{4} = 40\U{mm} \qquad 30\U{mm}\times\sqrt{4} = 60\U{mm}` | `\begin{array}{c}20\U{mm}\times\sqrt{4}\\[-0.45ex]{}=40\U{mm}\end{array} & \begin{array}{c}20\U{mm}\times\sqrt{4}\\[-0.45ex]{}=40\U{mm}\end{array} & \begin{array}{c}30\U{mm}\times\sqrt{4}\\[-0.45ex]{}=60\U{mm}\end{array} \\[0.5ex]` | 各根号の屋根が `4` を覆い、その下に `= 40 mm`、`= 40 mm`、`= 60 mm` が横一列に並ぶ。 |
| 09-54 判定（下段） | `23 \le 40 \qquad 33 \le 40 \qquad 65 > 60` | `\begin{array}{c}\lvert\er{w_N}\rvert = 23\U{mm}\\[-0.45ex]{}\le 40\U{mm}\end{array} & \begin{array}{c}\lvert\er{w_E}\rvert = 33\U{mm}\\[-0.45ex]{}\le 40\U{mm}\end{array} & \begin{array}{c}\lvert\er{w_U}\rvert = 65\U{mm}\\[-0.45ex]{}>60\U{mm}\end{array} \end{array}` | 絶対値の縦線は添字まで届く。中央列では大きさの `33 mm` と上限を比較でき、高さの列だけが `> 60 mm` になる。 |

仕様検査は **ERROR 0 / WARN 8** で、警告8件はすべて対象外の枚です。数値検査は「すべて一致」、最終ビルドは欠けている図・数式ともに0件、文字あふれ・はみ出しのおそれも0件でした。