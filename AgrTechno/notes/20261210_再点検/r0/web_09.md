# 太陽の基準スペクトル ASTM G173-03
## 結論（教材に書いてよい表現を、数値・単位つきで箇条書き）
- ASTM G173-03 は、地上の太陽光スペクトルの「基準」を定めた規格。値は実測ではなく、NREL（現 NLR）が大気放射モデル SMARTS（v2.9.2）で計算した表。
- 配布表は波長 280〜4000 nm の 3 列。単位はどれも W m⁻² nm⁻¹（ファイル見出しは "W*m-2*nm-1"）。
  - Etr＝大気圏外（AM0）の太陽放射照度（大気の影響なし）。
  - Global tilt＝傾斜 37°（赤道向き）の面に入る全天（直達＋散乱）の放射照度。
  - Direct+circumsolar＝太陽に正対する面に入る直達光に、太陽のまわりの散乱光（circumsolar）を足したもの。
- AM1.5＝大気路程（エアマス）1.5＝太陽天頂角 48.19°（太陽高度 41.81°）。標準条件は「晴天・1 つだけ決めた大気」で、米国本土 48 州の年平均として妥当な値。
- 条件の数値：1976 年米国標準大気、田園型エアロゾル（Ångström 濁度 0.084、500 nm）、可降水量 1.42 cm、オゾン全量 0.34 cm（約 340 DU 相当）、地表は明るい土のアルベド。
- 積分値（配布ファイルから私が台形則で計算）：Global tilt 約 1000 W/m²、Direct+circumsolar 約 900 W/m²。「全天 約 1000 W/m²」は概数として書いてよい。
- 太陽定数（全太陽放射照度 TSI）は約 1361 W/m²（SORCE/TIM の測定値。それ以前は 1366 が使われた）。11 年周期で約 0.1% 変わる。
- 太陽の有効温度は 5772 K。教材では「約 5800 K（黒体とみなしたときの温度）」でよい。
- 地上スペクトルの谷：水蒸気 約 0.94・1.1・1.4（1.38）・1.9（1.87）µm、酸素 約 0.76 µm（A 帯）、オゾンは紫外域で強く吸収（波長 0.3 µm より短い側は地上でほぼ 0）。

## 根拠
1. 列の定義・AM1.5 条件・SMARTS：NLR（旧 NREL）「Reference Air Mass 1.5 Spectra」
   - https://www.nlr.gov/grid/solar-resource/spectra-am1.5 （開いて確認。旧 www.nrel.gov / rredc.nrel.gov は DNS エラーで開けなかった）
   - 引用："under one and only one set of specified atmospheric conditions"／"a reasonable average for the 48 contiguous U.S. states over a period of one year"。1976 年米国標準大気・絶対エアマス 1.5（天頂角 48.19°）・濁度 0.084・水蒸気 1.42 cm・オゾン 0.34 cm・SMARTS2 v2.9.2（Gueymard）を記載。
   - 同ページの Etr は Gueymard の AM0 で、ASTM E490-99 の AM0 とは別物（帯域幅・分解能のわずかな差）と明記。
2. 3 列の列名と単位：上記ページの zip（https://www.nlr.gov/media/docs/libraries/grid/zip/astmg173.zip?sfvrsn=1ef05e45_5）を取得。1 行目 "ASTM G173-03 Reference Spectra Derived from SMARTS v. 2.9.2"、2 行目 "Wvlgth nm, Etr W*m-2*nm-1, Global tilt W*m-2*nm-1, Direct+circumsolar W*m-2*nm-1"。2002 行、280.0〜4000.0 nm。
3. 太陽定数 1361 W/m²：LASP SORCE/TIM https://lasp.colorado.edu/sorce/instruments/tim/science/ 引用："The TIM's measurement of the total solar irradiance arriving at the top of the Earth's atmosphere is 1361 W/m2"。変動は 11 年周期で約 0.1%（同ページ）。
   - IAU 2015 決議 B3 の公称値も 1361 W m⁻²（https://ar5iv.labs.arxiv.org/html/1510.07674 で確認）。"These nominal values should be understood as conversion factors only"。
4. 有効温度 5772 K：NASA Sun Fact Sheet https://nssdc.gsfc.nasa.gov/planetary/factsheet/sunfact.html "Effective temperature: 5772 K"。IAU 2015 B3（上記 ar5iv）も公称値 5772 K。
5. 水蒸気の吸収帯：ウィスコンシン大 https://profhorn.aos.wisc.edu/wxwise/satmet/lesson2/spectroscopy.html "the important water vapor absorption bands in the solar spectrum are centered at 0.94, 1.1, 1.38, 1.87, 2.7, and 3.2 mm"（原文は mm と書くが µm の誤記）。同ページ："Solar radiation in the Hartley spectral band (0.2-0.3 mm) is absorbed in the upper stratosphere and mesosphere by ozone"（これも µm の誤記）。
6. 酸素 0.76 µm：NASA/JPL OCO-2 https://ocov2.jpl.nasa.gov/science/measurement-approach/ "The O2 A-band wavelength channel, in the vicinity of 0.76 µm, provides the required absorption spectra."
7. 配布ファイルでの確認（私の計算）：Global tilt の極小は 761 nm、934 nm、1135 nm、1368 nm、1870 nm 付近。300 nm で Etr 0.46 に対し Global 0.001、290 nm 以下はほぼ 0（W m⁻² nm⁻¹）。Etr の最大は 451 nm（2.14）、Global の最大は 495 nm（1.65）。
8. 整合の確認（私の計算）：σT⁴(R/d)²＝5.670×10⁻⁸×5772⁴×(6.957×10⁸ m／1.496×10¹¹ m)²≒1361 W/m²。太陽定数と有効温度は互いに整合する。

## 確認できなかったこと・資料によって値が違うこと
- NLR ページ本文には circumsolar の説明がない。G173-03 の直達が見込む半角 2.9°（全角 5.8°）は、検索結果の抜粋でのみ確認（ページ本文は未確認）。改訂版 G173-23（SMARTS 2.9.9）は太陽中心から 2.5° 以内で定義（ASTM 販売ページ https://store.astm.org/g0173-23.html で確認）。Direct の積分値は 900.1 → 約 897 W/m²（改訂版の値は検索抜粋のみ）。
- Etr の積分値は、配布範囲（280〜4000 nm）で約 1347.9 W/m²（私の計算）。全波長の総量が約 1361〜1366 W/m² かどうかは未確認（記憶）。
- 太陽定数は 1361（SORCE/TIM、TSIS-1 は 1361.6±0.3 と検索抜粋にあるが未開封）と、旧値 1366・1368 が混在する。NASA の古い記事は 1368 のままのものがある。
- 水蒸気 1.1 µm は資料により 1.1／1.125 µm、1.4 µm は 1.38／1.4 µm と書き方が違う。酸素は 0.76／0.765 µm の両方がある。
- Gueymard の SMARTS の正式名称の英語表記は資料で揺れる（略称 SMARTS で書けば安全）。
- 米国の NASA 公式ページで「オゾンの地上スペクトル遮断が約 0.3 µm」と明記した文は見つけていない（上記 5 と 7 からの読み取り）。

## 教材に書くときの注意（初学者が誤解しやすい点）
- AM1.5 は「ある日の実際の空」ではなく、計算で決めた標準条件（晴天、米国の年平均、傾斜 37° の面）。日本の水田の天気とは一致しない。
- 「1000 W/m²」は地上の標準条件の全天値、「1361 W/m²」は大気圏外の値。両者を同じ量として並べない（地上の値は、大気での吸収・散乱と、太陽の高さ・面の向きの影響を受けた値）。
- 3 列は同じ量ではない。Etr は大気なし、Global は傾斜面の全天（直達＋散乱）、Direct は太陽方向の直達（約 900 W/m²）。
- 5800 K の黒体曲線のピークは約 500 nm だが、実際の太陽スペクトル（単位波長あたり）の最大は約 450 nm。黒体は近似だと添える。
- 5772 K は「有効温度」（同じ全放射を出す黒体の温度）で、太陽の表面の実測温度そのものではない。
- 谷の波長は大気の気体分子が決める：谷＝その波長の光が地上に届かない。リモートセンシングはこの谷を避けた「大気の窓」で観測する。
- 水蒸気は天気・季節で変わるので、谷の深さは日によって変わる。酸素の谷（0.76 µm）は、酸素が一定の割合で混ざっているので、毎日ほぼ同じ深さになる。
