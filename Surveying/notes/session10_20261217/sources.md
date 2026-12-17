# 第10回の出典と適用範囲

講義例・演習の座標、距離、標高、道路、地名は学習用に設定した。地図は実在する農地の測量成果ではない。図は幾何条件または説明用の地表モデルから新規作図した。

| 枚 | 確認内容 | 資料 |
|---|---|---|
| 2・3 | 第9回で与えた標高・環閉合の数値 | [第9回演習](../../materials/exercises/第09回_GNSS測量/exercise.md) と [解答](../../materials/exercises/第09回_GNSS測量/exercise_answers.md) |
| 6〜11、36 | 現地測量と基図データ。縮小編集では目的の縮尺に近い大縮尺図を使う。基図は同等の地図情報レベルも可 | 国土地理院 [作業規程の準則](https://www.gsi.go.jp/common/000258734.pdf#page=100) 第332条ほか。後方交会の点数は平面幾何上の条件で、作業規程の最低観測数を指さない |
| 13〜23 | ２万５千分１の等高線の標高間隔、線種 | 国土地理院 [地図についてのQ&A](https://www.gsi.go.jp/kohokocho/FAQ3.html)、[計曲線](https://www.gsi.go.jp/KIDS/map-sign-tizukigou-2022-keikyokusen.htm)、[補助曲線](https://www.gsi.go.jp/KIDS/map-sign-tizukigou-2022-hojokyokusen.htm) |
| 25〜31 | 距離を保って交点を移し、縦横の倍率を区別する | [ワシントン大学実習](https://pita.ess.washington.edu/wp-content/uploads/sites/9/2018/09/Lab-1-GeotechniquesMar.2018-1.pdf#page=9)、[ペンシルベニア州立大学実習](https://www.geosc.psu.edu/~dbice/Geosc001/labs/MapLab.pdf#page=5) |
| 38・51・57 | 転位の条件と表示位置の優先順位。電子地形図25000で道路と建物を比べる例 | 国土地理院 [電子地形図25000図式（表示基準）](https://www.gsi.go.jp/common/000257764.pdf#page=7) 第8条 |
| 39・40 | 田の記号、中心位置と高さの情報 | 国土地理院 [地図記号](https://www.gsi.go.jp/common/000248794.pdf#page=2)、[地理院地図の表示値](https://maps.gsi.go.jp/help/howtouse.html)、[地理院地図](https://maps.gsi.go.jp/) |
| 42〜44 | 日本の平面直角座標系、帯広市の該当区域 | 国土地理院 [平面直角座標系](https://www.gsi.go.jp/LAW/heimencho)、[日本の測地系](https://www.gsi.go.jp/sokuchikijun/datum-main)、[UTM座標の図郭](https://www.gsi.go.jp/chirijoho/chirijoho40115.html) |
| 45〜48 | DEMの格子間隔と高さ精度の区別。5 m、10 mは概数。DEM5Bの値は元の測量の精度であり、個別の標高値や高低差の誤差限界を表さない | 国土地理院 [基盤地図情報FAQ](https://www.gsi.go.jp/kiban/faq.html) Q.4-8、[ダウンロードサービスの説明](https://service.gsi.go.jp/kiban/app/help/) |
| 47 | 標高プロファイルに使うラスタの標高設定 | [QGIS 3.44 ラスタプロパティ](https://docs.qgis.org/3.44/en/docs/user_manual/working_with_raster/raster_properties.html#elevation-properties) |

計算・作図では、水平距離を用い、測線をたどって標高が増す向きを正とした。勾配の符号は設計分野の別の取り方と混同しない。講義例と演習の等高線間隔は 1 m。２万５千分１地形図の線種を学ぶ例とは分けて扱う。