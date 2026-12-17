# 第10回　地形測量・地図編集・GIS

農業農村工学系の学部向け、90分。「排水路の予定線は、終点が低ければ途中もずっと下りか」を、測点の選択、等高線の内挿、縦断図、地図編集と GIS の順に考える。

## 授業で使うファイル

- [投影用PowerPoint](slides.pptx) は本編54枚と解答３枚。全57枚の発表者ノートに話す原稿を収録した。25枚目の図をクリックすると26枚目で中央部にズームする。順にページを進めても同じ図を見られる。
- [学生配布用PDF](配布用_解答なし.pdf) は54ページ。当日の演習の答えを除いてある。前回の答えは冒頭に含む。
- [演習プリント](../../exercises/第10回_地形測量・地図編集・GIS/演習プリント.pdf) はA4・２ページ。１ページ目と２ページ目を並べるため、片面印刷が便利。定規、鉛筆、電卓を用意する。
- 教員用の [全ページPDF](slides.pdf)、[演習解答](../../exercises/第10回_地形測量・地図編集・GIS/演習解答.pdf)、[投影画像](preview/) も用意した。第11回の冒頭で55〜57枚目を使う。

## 進め方

予定時間は、発話に加えて図を指す時間、手元の作業、問いへの応答を含む。実際の授業での計測値はない。

| 分 | 枚 | 内容 |
|---|---|---|
| 0〜5 | 1〜4 | 前回の標高差と環閉合差を確かめ、地表の起伏を予想する |
| 5〜14 | 5〜11 | 法肩・法尻の測点、放射法と後方交会、GNSS・UAV |
| 14〜30 | 12〜23 | 一定勾配を仮定した内挿から三角形内の作図へ。主曲線・計曲線・補助曲線、谷と尾根 |
| 30〜43 | 24〜31 | 平面図を拡大して交点と標高点を表に移し、縦断図、区間勾配、横断図を読む |
| 43〜52 | 32〜40 | 縮尺と面積、基図、取捨選択、総描、転位、地図記号、座標 |
| 52〜60 | 41〜48 | 投影、帯広の座標系、ベクタとラスタ、標高モデルの限界 |
| 60〜85 | 49〜51 | 内挿と等高線の作図８分、縦断図と勾配14分、編集と縮尺の正誤３分 |
| 85〜90 | 52〜54 | 横向きの地形図で谷を判定する。演習を回収し、写真測量を予告する |

時間が押した場合は40枚目と47枚目の操作を各自の復習に回す。47枚目は標高ラスタに変換済みのDEMを想定する。画面操作を実演する場合は [地理院地図](https://maps.gsi.go.jp/) を開き、QGISには対象のDEMと測線を読み込んでおく。ネット接続や実演がなくてもスライドだけで進められる。

## 指導上の要点

- 19枚目は２万５千分１の例。25枚目以降の演習用の地形は架空で、表示している高さと距離の単位はいずれも m。地図の表示サイズから実距離を測らず、図中の値を使う。
- A→B は 80 m で 0.5 m 下がり、平均勾配は −0.625 %。40〜80 m は 1 m 上がり、＋2.5 %。20 m と 60 m の両方で標高 103 m の等高線を横切る。間の標高点を落とさない。
- 演習 C→D は 100 m で 2 m 下がり、50〜75 m は 0.6 m 上がる。全体 −2 %、上り ＋2.4 %。水路底や水位の追加観測が必要な理由まで聞く。
- 52枚目は右が高く、等高線が高い方に張り出すため谷。図の上下に頼らず、標高から判定できるかを確認する。

## 仕様と作り直し

[第8・9回と共通の指針](../_guidelines/slide_guidelines_v2.md) に従う。本文とノートは spec/slides の各JSON、順番は spec/deck.json を編集する。数式はTeXをMathJaxで組み、図は scripts/deck_v2/figures/topo_*.py から生成する。PowerPointでの式と図は画像として配置している。図の修正時は該当スクリプトを実行してから組み立てる。

Surveying から、前回と同じ Windows、PowerPoint、BIZ UDPゴシック、Python、Node.js の環境で実行する。

```powershell
$deck = "materials/slides/第10回_地形測量・地図編集・GIS"
python scripts/deck_v2/validate_specs.py "$deck/spec/slides"
node scripts/deck_v2/render_formulas.mjs --deck "$deck"
python scripts/deck_v2/build_deck.py --deck "$deck" --strict
python scripts/deck_v2/topo_zoom.py "$deck/slides.pptx"
python scripts/deck_v2/topo_exercise.py
python scripts/deck_v2/check_session10.py
powershell -ExecutionPolicy Bypass -File scripts/deck_v2/pptx_export_safe.ps1 -Pptx "$deck/slides.pptx"
python scripts/deck_v2/topo_publish.py
```

[授業設計と査読の採否](../../../notes/session10_20261217/README.md) ／ [出典と適用範囲](../../../notes/session10_20261217/sources.md) ／ [授業計画](../../lecture_plan_13.md)
