# 合成開口レーダ（SAR）：夜間観測・雲の透過・水面の暗さ・合成開口・Sentinel-1/ALOS-2 の波長
## 結論（教材に書いてよい表現）
- 夜間：SAR は自分でマイクロ波を出し、地表からの反射波（後方散乱）を受信する能動型センサ。太陽光を使わないので夜間も観測できる。
- 雲：マイクロ波の波長は数 cm〜数十 cm（Sentinel-1 約 5.5 cm、ALOS-2 約 24 cm）で、雲粒（約 0.01〜0.02 mm）の約 3,000〜2 万倍（計算）。粒が波長よりずっと小さいので電波はほとんど散乱されず、雲を通り抜ける。
- 雨：波長が短いほど雨で弱まる。JAXA の図は「X バンド（約 3 cm）は雲・雨で減衰、C バンドは雲・雨を通過、L バンドは雲・雨・葉・枝を通過」と整理している。
- 水面：穏やかな水面は鏡のように電波を斜め前方へ反射し、衛星へ戻る電波が少ないので暗く映る。風で波立つと戻る電波が増え、水と陸の差が小さくなる。
- 明るくなる例：大きな建物（壁と地面の二回反射）、植生（葉・枝・幹での散乱）、粗い地表。水田は水が張られた時期は暗く、稲穂が実り始めると明るい（MLIT 例）。
- 合成開口：衛星が進みながら何度も電波を送受信し、受信信号を合成処理して、大きなアンテナで観測したのと同等の画像を得る。高まるのは進行方向の分解能。
- Sentinel-1：C バンド 5.405 GHz、波長 約 5.55 cm（「約 5.6 cm」は四捨五入で可）。ALOS-2：L バンド（1.2 GHz 帯）、波長 約 23.3〜24.2 cm（「約 24 cm」で可）。
## 根拠
- 国土地理院「干渉SARの基本」 https://www.gsi.go.jp/uchusokuchi/sar_mechanism ：「衛星から電波を送信し地表面からの反射波を受信するため、太陽の反射光を必要としません。」「SARが用いている電波は雲を透過する性質があるので、天候に左右されることもありません。」
  同ページ：「海はほとんど衛星に向けては電波を反射しないので黒っぽく写ります。」「コンクリートの大きな建物は電波をよく衛星に向かって反射するので白っぽく写ります。」「人工的に「開口」を「合成」するのが「合成開口レーダー」と呼ばれる技術です。」（進行方向の分解能を高める、とも記載）。波長・雨・鏡面反射・風波・植生の記述はない。
- 国交省・JAXA「災害時の人工衛星活用ガイドブック 水害版・衛星基礎編」（平成30年3月） https://www.mlit.go.jp/common/001227724.pdf （PDF を開き全文テキストで確認）：p.7「自ら電波（マイクロ波）を出し、その反射波（後方散乱）を観測／マイクロ波の特性上、雲（小さな水滴）を透過する」。p.8「小さなアンテナを移動させながら観測することで、大きなアンテナでの観測と等価な画像を得られるようにしたもの」。
  p.6 の表：ALOS-2「Lバンド（23.5cm）」、TerraSAR-X「Xバンド（3.1cm）」、RADARSAT-2「Cバンド（5.7cm）」。p.10「合成開口ﾚｰﾀﾞ周波数 Lバンド（1.2GHz帯）」。p.20 水田の例：「水田に水が張られているので暗い」「稲穂が実り始めているので明るい」。
- JAXA「だいち2号」パンフレット https://fanfun.jaxa.jp/countdown/daichi2/files/daichi2.pdf （PDF を開いた）：図中に「波長が長い場合（Lバンド）雲・雨・葉・枝を通過して、幹・物体・地表面で反射」「波長が中間の場合（Cバンド）雲・雨を通過して、葉・枝で反射」「波長が短い場合（Xバンド）雲・雨で減衰、葉で反射」。
- JAXA Earth-graphy https://earth.jaxa.jp/ja/eo-knowledge/eosatellite-type/index.html ：「電波は雲を通過するため、昼夜天候に左右されずに観測できます。」SAR は電波を自ら放射する能動型と説明。波長の記述はない。
- 国土地理院 SAR 衛星 https://www.gsi.go.jp/uchusokuchi/sar_satellite.html ：ALOS-2「Lバンド（23.3cm～24.2cm）」。同 FAQ https://www.gsi.go.jp/uchusokuchi/gsi_sar_faq2.html ：X バンド約 3 cm、C バンド約 6 cm、L バンド約 24 cm。「Cバンドより短い波長では樹木などの植生の透過性が悪くなる」。
- ESA SentiWiki https://sentiwiki.copernicus.eu/web/s1-mission ：「5.405 GHz (corresponding to a wavelength of ~5.55 cm)」。「can observe the Earth's surface at any time of the day or night, regardless of weather and environmental conditions」。c/f の計算値は 5.547 cm で一致。ESA Facts and figures https://www.esa.int/Applications/Observing_the_Earth/Copernicus/Sentinel-1/Facts_and_figures は周波数 5.405 GHz のみ（波長なし）。
- ESA 研修スライド https://eo4society.esa.int/wp-content/uploads/2023/10/Clandillon-ESA-Training-Course-Croatia-Flooding.pdf （PDF を開いた）：p.9「the predominant specular or mirror‐like reflection (low backscatter) from smooth water」。p.13「In the presence of strong wind that roughens the water surface, the contrast between flooded and non‐flooded soil in SAR images can be significantly reduced.」p.14 冠水した植生では二回反射が主。
- ASF（NASA の SAR データ配信機関）HyP3 解説 https://hyp3-docs.asf.alaska.edu/guides/introduction_to_sar/ ：「The smoother the surface, the more reflection away from the sensor」「Double bounce returns, found mostly in urban areas, give the brightest return」「In vegetation, volumetric scattering occurs when signals bounce around inside the vegetation imaged」。X 約 3 cm・C 約 6 cm・L 約 23 cm と記載。
- 雲粒・雨粒の大きさ：NASA JPL https://www.jpl.nasa.gov/news/nasa-solves-a-drizzle-riddle/ 「A typical cloud droplet is around 0.02 mm」「A typical raindrop is about 2 mm」。ペンシルベニア州立大の講義 https://courses.ems.psu.edu/meteo300/book/export/html/525 は雲粒の半径約 5 µm（直径約 10 µm）、雨粒の半径約 500 µm。
- 波長と粒径・雨の減衰：NOAA PSL（BAMS 1998、雲レーダ。SAR ではない） https://psl.noaa.gov/technology/instruments/mmcr/mmcr.bams.1998.pdf ：粒径 D が波長 λ より十分小さい（D << λ）と、エコー強度は波長の 4 乗に反比例。「Attenuation by rain at these wavelengths is severe」（35・94 GHz）。X バンド SAR：NHESS 2009 https://nhess.copernicus.org/articles/9/77/2009/nhess-9-77-2009.pdf 「the signal from the underlying surface is reduced by attenuation of radiation due to the rain.」
- 進行方向の分解能の説明（補助）：Sandia https://www.sandia.gov/radar/what-is-sar/ 「The distance the aircraft flies in synthesizing the antenna is known as the synthetic aperture.」
## 確認できなかったこと・資料によって値が違うこと
- NASA Earthdata の SAR 解説・画像の見方は 403 で開けなかった。ESA 技術ガイド（sentinel.esa.int）は名前解決できず開けなかった。JAXA EORC の ALOS-2 概要は「unavailable」、earth.jaxa.jp と satnavi の ALOS-2 ページは 404。NRCan のレーダ解説は本文が空で読めなかった。
- JAXA パンフ PDF は数字が文字化けし、「約 24 cm」は検索結果の要約経由（未確認）。ただし GSI（23.3〜24.2 cm）と MLIT（23.5 cm）で裏づけた。ESA 技術ガイドの「分解能は実アンテナ長の約 1/2」、eoPortal の PALSAR-2「1257.5 MHz」（c/f は 23.8 cm、計算）は検索要約のみで未確認。
- 値の違い：L バンドは 23.3〜24.2（GSI）、23.5（MLIT）、約 23（ASF）、約 24（GSI FAQ・JAXA）。C バンドは Sentinel-1 5.55、RADARSAT-2 5.7（MLIT）、約 6（GSI・ASF）。X バンドは 3.1（MLIT）、約 3。雲粒は JPL 約 0.02 mm、PSU 直径約 10 µm（0.01 mm）。
- 「波長が粒より大きいから雲を通る」を SAR について直接述べた公的ページは見つからず、上の説明は D<<λ の物理（NOAA）からの推論。雨で減衰し始める波長の目安を SAR で明記した資料、C・L バンドの雨の影響の大きさは未確認（記憶：小さい）。風波で明るい点は ESA スライド（コントラスト低下）で確認。NASA ARSET Q&A の「風で後方散乱が増える」は検索要約のみ。
## 教材に書くときの注意（初学者が誤解しやすい点）
- 「雲を透過」の理由は、雲粒が波長よりはるかに小さいから。光（約 0.5 µm）は雲粒（約 10 µm）より小さく雲で散乱される、という対比にすると分かりやすい（光の波長は記憶）。
- 「天候によらない」は言い過ぎになりうる。強い雨は X バンド以下の短波長で信号を弱める。C・L バンドでは影響が小さい、と範囲を限定する。
- 「暗い＝水」と短絡させない。レーダ影（衛星と反対向きの斜面）や滑らかな舗装面も暗い（ESA スライド p.13・15）。逆に風波や、水面から出た稲・建物の二回反射では水があっても明るい。
- 合成開口は実際に大きなアンテナを積むのではない。移動しながら受信した多数の信号を処理して作る仮想の開口で、向上するのは進行方向の分解能。
- 「夜間に撮れる」は光が要らないこと。衛星が夜に上空を通るかは軌道による（ALOS-2 は昼 12 時頃と夜 0 時頃、MLIT p.5）。
- C バンドの値は衛星で違う（Sentinel-1 5.55 cm、RADARSAT-2 5.7 cm）。スライドでは「Sentinel-1：約 5.5 cm」と書くのが公式値に近い。
