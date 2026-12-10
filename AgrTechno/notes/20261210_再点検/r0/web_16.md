# Sentinel-2 MSI の B4/B8、MODIS のバンド1/2、NDVI の定義と目安、赤・近赤外の反射率の目安
## 結論（教材に書いてよい表現）
- Sentinel-2 MSI の B4（赤）：中心波長 約665 nm（2A 664.6／2B 664.9／2C 666.5）、帯域幅 約31 nm、分解能 10 m。
- Sentinel-2 MSI の B8（近赤外）：中心波長 約833 nm（832.8／832.9／834.6）、帯域幅 約115 nm（118／115／114）、分解能 10 m。
- MSI は全13バンド。10 m は4バンド（B2・B3・B4・B8）、20 m が6バンド、60 m が3バンド。観測幅 290 km。
- 再訪：衛星1機で10日、2機体制で赤道で5日（ESA は "5-day revisit time"）。現在の2機は 2B と 2C（2C が 2025-01-21 から 2A に代わって運用）。
- MODIS バンド1（赤）620〜670 nm、バンド2（近赤外）841〜876 nm、ともに 250 m。MODIS 全体は36バンド、観測幅 約2,330 km、全球を 1〜2 日に1回観測。
- NDVI = (NIR − R) ÷ (NIR + R)。Sentinel-2 では (B8 − B4) ÷ (B8 + B4)。値は −1〜+1。
- NDVI の目安：密な植生 約0.6〜0.9／低木・草地 約0.2〜0.5／裸地・岩・砂 約0.1 以下（0 付近）／水 負／雪 0 付近〜負／雲 0 付近か負。
- 反射率の目安（下の実測を丸めた値。波長は B4≒0.665 µm、B8≒0.833 µm）：
  緑の葉 赤 3〜6%・近赤外 45〜70%（「約50%前後」と書ける）／乾いた土・砂 赤 約25%・近赤外 約30%（差が小さい）／水 赤・近赤外とも 約2%。
## 根拠
1. Sentinel-2 のバンド：https://sentiwiki.copernicus.eu/web/s2-mission（ESA/Copernicus）。表は B4 664.6/664.9/666.5 nm・31 nm・10 m、B8 832.8/832.9/834.6 nm・118/115/114 nm・10 m。"four bands at 10 m, six bands at 20 m and three bands at 60 m"／"The revisit frequency of each single Sentinel-2 satellite is 10 days."／"a high revisit frequency of 5 days at the Equator"／"The orbital swath width is 290 km."
2. ESA の概要：https://www.esa.int/Applications/Observing_the_Earth/Copernicus/Sentinel-2 に "5-day revisit time"、"10 m resolution"、"13 spectral bands"、"290 km swath"。https://www.esa.int/Applications/Observing_the_Earth/Copernicus/Sentinel-2/Instrument に "four visible and near-infrared bands at 10 m resolution"。
3. MODIS のバンド：https://developers.google.com/earth-engine/datasets/catalog/MODIS_061_MOD09GQ（NASA プロダクト MOD09GQ の Earth Engine 目録）に sur_refl_b01 620–670 nm、sur_refl_b02 841–876 nm、"Pixel size: 250 meters (all bands)."
4. MODIS の NDVI 製品：https://developers.google.com/earth-engine/datasets/catalog/MODIS_061_MOD13Q1（提供元 NASA LP DAAC / USGS EROS）。赤 sur_refl_b01 645 nm、近赤外 sur_refl_b02 858 nm（バンドの中心）、250 m。
5. MODIS の観測：https://terra.nasa.gov/about/terra-instruments/modis（NASA）。"every point on our world every 1-2 days in 36 discrete spectral bands"、"2,330-km-wide viewing swath"。
6. NDVI の式と範囲：https://www.usgs.gov/landsat-missions/landsat-normalized-difference-vegetation-index に "(NIR - R) / (NIR + R)"（Landsat 8-9 は (Band 5 – Band 4)/(Band 5 + Band 4)）。https://science.nasa.gov/earth/earth-observatory/measuring-vegetation-ndvi-evi に "always result in a number that ranges from minus one (-1) to plus one (+1)."
7. NDVI の目安（USGS）：https://www.usgs.gov/special-topics/remote-sensing-phenology/science/ndvi-foundation-remote-sensing-phenology に "High NDVI values (approximately 0.6 to 0.9) correspond to dense vegetation."、低木・草地・枯れゆく作物は約0.2〜0.5、"Areas of barren rock, sand, or snow usually show very low NDVI values (for example, 0.1 or less)."、"NDVI does tend to saturate over dense vegetation and is sensitive to underlying soil color."
8. NDVI の目安（NASA）：上の NASA 地球観測所ページに "Very low values of NDVI (0.1 and below) correspond to barren areas of rock, sand, or snow."、低木・草地 0.2〜0.3、熱帯・温帯の森林 0.6〜0.8、"healthy vegetation absorbs most of the visible light ... and reflects a large portion of the near-infrared light"。
9. 水・雪・雲の負値（製品文書。公的機関ではない）：https://custom-scripts.sentinel-hub.com/sentinel-2/ndvi/ に NDVI := Index(B8,B4)、"Negative values of NDVI (values approaching -1) correspond to water."、"Values close to zero (-0.1 to 0.1) generally correspond to barren areas of rock, sand, or snow."。https://pro.arcgis.com/en/pro-app/3.4/help/analysis/raster-functions/ndvi-function.htm に負の値は雲・水・雪（"Extremely low or negative values represent areas with no vegetation at all."）。
10. 反射率の数値：USGS Spectral Library Version 7 の Sentinel-2 バンド換算版（ASCIIdata_splib07b_rsSentinel2.zip、1.4 MB）を ScienceBase から取得して B4・B8 の値を読んだ。https://www.sciencebase.gov/catalog/item/586e8c88e4b0f5ce109fccae（一覧は API で確認、ページ本体は開いていない）。B4／B8：芝 0.041／0.701、カエデ葉 0.038／0.642、アスペン葉 0.037／0.461、乾いた草 0.233／0.307、乾いた砂 0.256／0.291 と 0.273／0.303、湿った砂 0.130／0.143、乾いた泥（プラヤ）0.485／0.533、海水 0.021／0.020 と 0.025／0.020、融けかけの雪 0.819／0.759。これらから出した NDVI：芝 0.89、乾いた草 0.14、砂 0.05〜0.06、海水 −0.02〜−0.11、雪 −0.04〜−0.12。
11. 近赤外が約半分：https://courses.ems.psu.edu/natureofgeoinfo/web/node/1906（大学教材）に "About half of the incoming near-infrared radiation is reflected"、"Water absorbs most incoming radiation across the entire range of wavelengths."
## 確認できなかったこと・資料によって値が違うこと
- NASA の MODIS 公式ページ（modis.gsfc.nasa.gov）は接続できず開けなかった。LP DAAC／Earthdata の製品ページは 403 で開けなかった。MODIS の波長・250 m は Earth Engine 目録（NASA 製品の説明を載せた Google のページ）で確認。「バンド3〜7 が 500 m、8〜36 が 1 km」は未確認（検索結果の要約のみ）。
- NASA ARSET の Q&A PDF（裸地は 0.1〜0.2、水・雲・雪は負）は、PDF が別ページへ転送されて開けなかった。検索結果の抜粋で見ただけなので未確認。
- 雲の NDVI の値を書いた公的機関のページは見つからなかった。実測ライブラリに雲はない（雪が 0 付近〜負という結果から、白い雲も 0 付近と推測。これは推測）。
- 資料による差：低木・草地は USGS 0.2〜0.5、NASA 0.2〜0.3、Sentinel Hub 0.2〜0.4。密な植生は USGS 0.6〜0.9、NASA の熱帯・温帯林 0.6〜0.8。USGS Landsat ページは植生のない所を "values near -1" と書くが、同じ USGS の別ページ（0.1 以下）と実測（0 付近）に合わない。
- 2機体制の中緯度での再訪（2〜3日と聞く）は開いたページに書かれておらず未確認（記憶）。
- 反射率の数値は、1サンプルずつの実験室・現地測定を Sentinel-2 のバンドに換算したもの。0.65・0.85 µm ちょうどではなく 0.665・0.833 µm。畑の群落全体の値ではない。ESA の Eduspace の分光特性ページは 404、NASA 技術報告は画像 PDF で読めなかった。
## 教材に書くときの注意
- 「赤 0.65 µm・近赤外 0.85 µm」は「約」を付ける。B4 は約665 nm、B8 は約833 nm、MODIS は 620〜670 nm と 841〜876 nm と、範囲がセンサーごとに違う。B8 の帯域は約115 nm と広く、MODIS バンド2 は約35 nm。
- 「10 m」は1画素が地上 10 m 四方、MODIS の 250 m は 1画素が 6.25 ha（250 m×250 m）。
- 再訪 5 日は理想の値。雲があれば使える画像は減る（未確認・記憶）。衛星は 2A・2B・2C と入れ替わるので、「2機体制」と書く。
- 裸地は −1 ではなく 0 付近。負になるのは主に水。雪・雲も 0 付近で、見かけは白でも植生とは区別される。
- 密な植生は 0.6〜0.9 で頭打ち（飽和）になり、土の色にも影響される。目安であって境界線ではない、と添える。
- 葉の近赤外が高いのは葉の内部構造で光が散乱するため、赤が低いのは葉緑素が吸収するため。乾いた土は赤も近赤外も 25〜30% で差が小さいので NDVI が小さい。
