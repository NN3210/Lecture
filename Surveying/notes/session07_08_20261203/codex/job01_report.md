第7回・第8回の仕様 **112枚**を処理し、数式 **119種**と見本図 **3枚**を生成しました。両デッキともエラーは0件です。

| デッキ | 仕様 JSON | `tex` の出現数 | 重複を除いて描画した式 |
|---|---:|---:|---:|
| 第7回 | 56枚 | 62件 | 49種 |
| 第8回 | 56枚 | 89件 | 70種 |

**作成したファイル**

- [数式レンダラ](scripts/deck_v2/render_formulas.mjs)、[作図ライブラリ](scripts/deck_v2/figlib.py)、[見本3図の生成スクリプト](scripts/deck_v2/figures/fig_leveling_examples.py)
- 各式の透過PNG・SVGと寸法を記録したマニフェスト。[第7回](materials/slides/第07回_水準測量I/assets/formulas/manifest.json) ／ [第8回](materials/slides/第08回_水準測量IIと間接水準測量/assets/formulas/manifest.json)
- 見本図 [07-13 標尺の読み](materials/slides/第07回_水準測量I/assets/figures/07-13-fig.png) ／ [07-23 据付3回の水準測量](materials/slides/第07回_水準測量I/assets/figures/07-23-fig.png) ／ [08-43 楕円体高・ジオイド高・標高](materials/slides/第08回_水準測量IIと間接水準測量/assets/figures/08-43-fig.png)

数式PNGを開き、分数線、根号、複数行の等号そろえ、単位の空き、後視・前視の配色を確認しました。全119種で四辺の透過余白は各4 px、マニフェストの寸法はPNGの実寸と一致しています。通常の再実行では全件がキャッシュに命中しました。

見本図は、斜面に三脚の各脚先が接するように直し、器械名と望遠鏡、面のラベルと曲線の間隔を広げました。修正後の3枚を開いて、文字の重なり・はみ出しがないことと、指定寸法・200 dpiであることを確認しました。

今回の範囲で残っている問題はありません。集計は最終実行時点の仕様に基づき、途中の仕様更新で使われなくなった画像も指定どおり保持しています。