# NASA POWER 日別パラメータ ALLSKY_SFC_SW_DWN（定義・単位・元データ・解像度・点の値の意味）
## 結論（教材に書いてよい表現）
- 定義：水平面に入る全天条件（all sky：晴れも曇りも含む）の地表面への下向き日射量。直達光と散乱光の和で、全天日射量 / GHI（Global Horizontal Irradiance）と同じ量。日別値は1日の積算量。
- 単位：POWER の AG コミュニティで MJ/m²/day。RE コミュニティでは同じ量が kW-hr/m²/day（1 kWh = 3.6 MJ。実測の応答で 9.68 MJ ≒ 2.69 kWh を確認）。
- 元データ：2001年以降は CERES SYN1deg（Ed4.2）が主。直近約3〜4か月は低遅延の CERES FLASHFlux（V4A）で埋める。1984〜2000年は GEWEX SRB R4-IP。
- 空間解像度：日射は 1°×1° の緯度経度格子。1°は緯度方向で約111 km、経度方向は日本付近で約80〜95 km（北海道で約80 km、九州で約95 km）。日本では「約80〜110 km 四方の格子」。
  - 0.5°×0.625°（約55×50 km）は日射ではなく、気温・風などに使う MERRA-2 / GEOS の気象データの格子。
- 1地点を指定したときの値：その地点を含む 1° 格子の値がそのまま返る（補間ではない）。実測で確認（下記）。
- 性質：衛星観測そのものではなく、衛星観測（雲・エアロゾル・放射）をもとに放射伝達モデルで地表面の日射を推定した値。地上の日射計の測定値ではない。
## 根拠
1. パラメータの定義（POWER API 応答。power.larc.nasa.gov/api/system/manager/parameters/ALLSKY_SFC_SW_DWN?community=ag&format=json を実際に取得）
   - 名称 "All Sky Surface Shortwave Downward Irradiance"、AG/HY/RE/SB の4コミュニティ、calculated: false。
   - 引用："The total solar irradiance incident (direct plus diffuse) on a horizontal plane at the surface of the earth under all sky conditions."
2. 単位と元データ（日別点データ API を2024年7月・2026年11月の北海道中部の点で実行）
   - AG の応答：units "MJ/m^2/day"。RE の応答：units "kW-hr/m^2/day"。
   - 応答ヘッダ："title": "NASA/POWER Source Native Resolution Daily Data"、2024年は "sources": ["SYN1DEG"]、2026年11月下旬は ["FLASHFLUX"]。
3. 元データと解像度（https://power.larc.nasa.gov/docs/methodology/data/sources_fluxes/ 開いて確認。内容は WebFetch の要約経由）
   - "CERES SYN1deg is the primary global product used for POWER solar fluxes"／"primary solar resolution is a global 1° latitude by 1° longitude grid"
   - FLASHFlux："the dedicated low-latency CERES stream"。SRB は1984〜2000年。SYN1deg と SRB の接続（2001年1月1日）は段差を生みうるので、長期トレンド解析に注意と書かれている。
   - https://power.larc.nasa.gov/docs/methodology/ でも「放射データは 1.0°×1.0°、気象データは ½°×⅝°」と確認。
   - https://power.larc.nasa.gov/docs/methodology/data/sources_meteorology/ ："Values from MERRA-2 are on a ½° x ⅝° global grid."
   - CERES 側 https://ceres.larc.nasa.gov/data/ ：SYN1deg は 1°×1° 格子で、Fu-Liou 放射伝達モデルによる地表面フラックス（CERES が観測した大気上端フラックスと整合させたもの）。
4. 衛星観測とモデルからの推定（https://power.larc.nasa.gov/docs/faqs/data/ と sources_fluxes ページ）
   - FAQ："The POWER solar data is inferred via radiative transfer models from satellite observations."
   - sources_fluxes："This satellite-plus-radiative-transfer approach underpins both the GEWEX SRB and CERES surface flux products that supply POWER."
   - 同ページは BSRN などの地上観測を「検証の基準」としてだけ使っている。
5. 1地点の値は格子の値（API の実験。私が実行）
   - 2024年7月1〜3日、community=ag。緯度43〜44°N・経度141〜142°E の枠内の5点（43.05/141.05、43.20/141.80、43.45/141.55、43.55/141.50、43.95/141.95）は、3日分とも完全に同じ値（9.68、23.79、20.15 MJ/m²/day）。
   - 枠の外の隣（42.95/141.50、43.2/140.95）は違う値。境界は整数度（43.0°N、141.0°E）にあり、格子の中心は x.5°。2026年11月の FLASHFlux 期間でも同じ挙動で、FLASHFlux も 1° 格子。
   - 同じ格子でも応答の標高（座標の3番目の値）は点ごとに違うが、日射の値は同じ。日射に標高補正はかかっていない。
   - docs の記述："The data are available in their original source spatial resolution."（FAQ）。点の取り出し方（最近傍か補間か）を明記した文章は docs では見つけられなかった。
## 確認できなかったこと・資料によって値が違うこと
- 解像度の食い違い：https://power.larc.nasa.gov/docs/faqs/solar/ に "SRB/FLASHFlux has a resolution of ½x½" とあるが（要約経由で逐語は未確認）、methodology・CERES・API の実測はいずれも 1°×1°。古い記述とみなし、教材は 1°×1° を採る。
- 「補間でなく格子の値」を明記した公式文は見つからず、上の実験結果が根拠（docs は「元の解像度のまま提供」と書くのみ）。
- Parameter Dictionary の HTML ページ（https://power.larc.nasa.gov/parameters/）は本文が読めなかった（動的表示）。代わりに API の JSON を使った。
- docs の methodology/energy-fluxes/ と methodology/data/sources/ は 404（開けなかった）。同内容は methodology/ と data/sources_fluxes/ で確認。
- 精度の数値（米国での検証では観測より平均 1.1 MJ/m²/day 低い、という検索結果の要約）は論文本文を開いていないので、教材に書くなら未確認（検索要約のみ）。
- FLASHFlux の遅れ：docs に「約4日」（sources_fluxes）と「約5〜7日」（要約の別表現）があり、日数は書かない方がよい。実際、取得日（2026-12-10）では 12/6〜12/8 は欠測（-999）だった。
## 教材に書くときの注意（初学者が誤解しやすい点）
- 「POWER の値は衛星が測った日射」と書かない。「衛星観測から放射伝達モデルで推定した値」。圃場の日射計の値と一致するとは限らない。
- 「その地点の値」ではなく「その地点を含む約 80〜110 km 四方の格子の平均的な値」。隣の圃場・隣の町でも同じ値が返る。局地的な雲や山の影は反映されない。
- 緯度経度を細かく指定しても精度は上がらない（格子内で同じ値）。標高が表示されても日射は標高補正されない。
- 単位に注意。AG は MJ/m²/day、RE は kW-hr/m²/day で、Excel に貼るときは 3.6 倍の違い。W/m²（瞬間値）とも別物。
- 欠測値は -999。最新の数日は未提供のことがある。2001年1月1日を境に元データが変わる（SRB から SYN1deg）。
- 気象（気温・風）は 0.5°×0.625°、日射は 1°×1°。同じ API で取れても格子の大きさが違う。
