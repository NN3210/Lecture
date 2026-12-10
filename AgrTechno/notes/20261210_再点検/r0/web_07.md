# MODIS 植生指数プロダクト MOD13Q1（v061）の仕様
## 結論（教材に書いてよい表現）
- MOD13Q1 は Terra 衛星の MODIS センサによる植生指数（NDVI/EVI）の 16 日合成・全球・250 m・正弦曲線（SIN）グリッドのプロダクト。v061 は Collection 6.1（2019 年版ガイド Version 3.10）。
- 「250 m」は公称値。ORNL API が返すセル幅は 231.656 m（SIN グリッドの実寸）。
- 16 日合成とは、16 日間の観測から、画素ごとに「最良の観測 1 つ」を選んで代表値とする方法。平均ではない。選び方は CV-MVC（NDVI が高い上位 2 観測のうち、視野角が最も小さい=最も直下視に近い方を採用）。条件が悪いときは MVC（NDVI 最大の観測）に切り替える。
- 隣り合う画素が別の日の観測から選ばれることがある。選ばれた日は「composite day of the year」レイヤ（1〜366）に記録される。
- pixel reliability：0=良好（自信をもって使える）、1=限定的（使えるが他の QA を確認）、2=雪・氷、3=雲（対象が見えない）。-1=欠測・未処理（fill）。
- NDVI は整数（int16）で格納。実際の NDVI = 格納値 × 0.0001。有効範囲は格納値 -2000〜10000（NDVI -0.2〜1.0）、欠測値 -3000。
- ORNL の MODIS subset API の calendar_date は、modis_date（AYYYYDDD）を西暦の年月日に直したもの。MOD13Q1 では合成期間の開始日と読んでよい（実測で確認、下記）。
- バンド 1（赤）= 620〜670 nm、バンド 2（近赤外）= 841〜876 nm（ともに 250 m）。NDVI = (NIR − 赤)/(NIR + 赤)。

## 根拠
1. MOD13 ユーザーガイド Collection 6.1（Version 3.10, 2019 年 9 月）。https://LPDAAC.USGS.GOV/documents/621/MOD13_User_Guide_V61.pdf（PDF をローカルに取得して全文を確認）。
   - 「Constrained View angle - Maximum Value Composite (CV-MVC)」、「the observation with the smallest view angle, i.e. closest to nadir view, is chosen to represent the 16-day composite cycle」。
   - 表 1：NDVI は int16、有効範囲 -2000, 10000、fill -3000、scale 0.0001。pixel reliability は int8、0〜3、fill -1。composite day of the year は 1〜366。
   - 表 4：「0 Good Data／1 Marginal data／2 Snow/Ice／3 Cloudy」、-1 は Fill/No Data。
   - C61 再処理は「does not contain any change to the science algorithm」（較正・偏光補正の変更のみ）。
2. 旧版（C6, Version 3.00, 2015 年 6 月）ガイド https://lpdaac.usgs.gov/documents/103/MOD13_User_Guide_V6.pdf も取得し、同じ表（有効範囲・scale・pixel reliability）であることを確認。
3. ORNL DAAC MODIS Web Service。https://modis.ornl.gov/rst/api/v1/MOD13Q1/dates?latitude=43&longitude=141 ：A2000049→2000-02-18 から A2026305→2026-11-01 まで。modis_date と calendar_date の組が返る（A2024033→2024-02-02 など、通日を暦日に直した値）。
4. 同 API の subset（座標 43.1N, 141.3E、2024 年）：composite_day_of_the_year は modis_date A2024001→11、A2024017→19、A2024033→36、A2024049→59、A2024065→65。いずれも「その modis_date から 16 日以内」。年末は A2024353→365、次が A2025001→4 で、毎年 1 月 1 日で周期がリセットされる（最後の期間は 14 日）。
5. 同 API の bands：https://modis.ornl.gov/rst/api/v1/MOD13Q1/bands ：NDVI の scale_factor 0.0001、valid_range -2000 to 10000、fill -3000、pixel_reliability は 0 to 3 / fill -1。subset の応答には scale: "0.0001" の欄がある（data は整数のまま）。
6. バンド波長：NASA LAADS https://ladsweb.modaps.eosdis.nasa.gov/missions-and-measurements/modis/ の表で Band 1 = 620–670、Band 2 = 841–876（単位 nm は同ページの記述から）。「250m (bands 1-2)」。Terra の軌道は「705 km, 10:30am descending node」。
7. ガイド本文の一般記述：赤は 0.6〜0.7 µm、近赤外は 0.7〜1.1 µm 付近（植生反射の説明であり、MODIS の帯域幅の定義ではない）。

## 確認できなかったこと・資料によって値が違うこと
- calendar_date を「合成期間の開始日」と明記した公式文書は見つからなかった。ORNL の API 説明（https://modis.ornl.gov/data/modis_webservice.html）には calendar_date の定義がなく、入力の startDate が「Composite Date (AYYYYDDD)」と書かれているだけ。開始日という結論は、API の実測（composite day of the year が各 modis_date から 16 日以内）による推論。
- LP DAAC / Earthdata のカタログページ（lpdaac.usgs.gov/products/mod13q1v061/ → earthdata.nasa.gov/data/catalog/lpcloud-mod13q1-061）は 403 で開けなかった。ファイル名の日付が「Julian Date of Acquisition（AYYYYDDD）」とされる点は検索結果の要約で見ただけ（未確認）。
- ORNL API の応答に版（061）の欄はない。2024〜2026 年のデータがあること（v006 は 2023-07-31 に提供終了と検索要約にある）から v061 と推定。
- NASA の MODIS 仕様ページ（modis.gsfc.nasa.gov/about/specifications.php）は接続拒否で開けなかった。帯域中心波長（約 645 nm、約 859 nm）は未確認（記憶）。
- Terra の打ち上げ日：LAADS は「1999 年」としか書いていない。正確な日付は未確認（記憶）。観測データの開始は API で 2000 年 2 月（A2000049）まで確認。
- ORNL の band 一覧は NDVI を「16 day NDVI average」と説明するが、ユーザーガイドでは平均でなく選択された 1 観測。表記が食い違う。

## 教材に書くときの注意（初学者が誤解しやすい点）
- 「16 日合成」を 16 日間の平均と書かない。最良の 1 回を画素ごとに選ぶ。雲を避けるための仕組み。
- 「16 日ごとに撮る」とも書かない。観測自体はほぼ毎日。16 日は代表値を決める窓の長さ。
- calendar_date は「その値を撮った日」ではなく「窓の開始日」。実際の観測日は composite day of the year で別に分かる。
- API が返す NDVI は整数（例 -12）。× 0.0001 してから使う。-3000 は欠測として除外する。
- pixel reliability は 0 が最良、数字が大きいほど悪いわけではない（2 は雪、3 は雲）。1 を「雲」と誤読しない。
- 北海道の冬は雪（2）や雲（3）が多く、NDVI が負や 0 付近になる。冬の値を植物の勢いとして読まない。
- 「250 m」は公称。「赤と近赤外」は色名でなく帯域（620〜670 nm、841〜876 nm）で示すと正確。
