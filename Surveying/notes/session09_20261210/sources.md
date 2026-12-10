# 第9回 GNSS 測量 — 事実の確認に使った資料

第9回スライド（`notes/session09_20261210/outline_09.md` の「## 2. 共通の数値」）の事実を確かめた資料の一覧。README に載せる出典の元にする。

- 作り方: 調査メモ `notes/session09_20261210/research/F01.md`〜`F30.md`（2026-12-10 に実施した事実確認。教え方の調査 `S01`〜`S20` は使っていない）に書かれた URL だけを写した。推測で作った URL や書き換えた URL はない。
- この表の作成時に URL は開き直していない。公開前に生存確認が要る。
- 載せたのは国や公的機関（国土地理院、内閣府 みちびき、gps.gov、ESA、NASA、IGS、NIST、北海道庁、国土交通省など）の資料だけ。Wikipedia、個人のサイト・ブログ・動画、企業の製品ページは調査メモにあっても載せていない。
- 行の順は outline の表と同じ。「—」は URL がないこと。

## 表 1 数値と出典

| 項目 | スライドで使う値 | 出典（機関名と資料名） | URL | 調査メモ |
|---|---|---|---|---|
| GPS 衛星の高度 | 約 20,200 km（6 つの軌道面、基本 24 機、現在は 30 機以上、約 12 時間で 1 周） | gps.gov「Space Segment」（高度、6 軌道面、1 面 4 スロット、運用 31 機〔2023-07-03 時点〕）／gps.gov「GPS」（基本の構成は運用衛星 24 機）／ESA Navipedia「GPS Space Segment」（周期 11 時間 58 分 2 秒、傾斜角 55 度）／米宇宙軍の発表記事（2026-04-21 の打上げ後に運用 32 機） | http://www.gps.gov/space-segment<br>https://www.gps.gov/gps<br>https://gssc.esa.int/navipedia/index.php/GPS_Space_Segment<br>https://www.dvidshub.net/news/563203/us-space-force-delivers-final-gps-iii-orbit-advancing-its-most-resilient-constellation-military-civil-capabilities | F01 |
| 地球の半径 | 約 6,370 km（第8回と同じ） | — | — | メモに URL なし（outline の確かめ先も「—」） |
| 光速 | c = 299,792,458 m/s（約 30 万 km/s） | NIST（光速の値のページ、CODATA 2022、厳密値）／BIPM「メートルの定義」 | https://physics.nist.gov/cuu/Constants/Value/c.html<br>https://bipm.org/en/si-base-units/metre | F12 |
| 電波が 20,200 km を進む時間 | 約 0.067 秒 | 計算（scripts/deck_v2/check_session09.py） | — | メモに URL なし（計算） |
| 時計のずれと距離 | 100 万分の 1 秒（1 マイクロ秒）で約 300 m、10 億分の 1 秒（1 ナノ秒）で約 30 cm | 計算（scripts/deck_v2/check_session09.py）／ESA Navipedia「Clock Modelling」（脚注に 1 ns = 30 cm） | https://gssc.esa.int/navipedia/index.php/Clock_Modelling | F12、F09 |
| 2 cm ÷ 20,200 km | 10 億分の 1（東京〜大阪 400 km を 0.4 mm の誤差で測る割合） | 計算（scripts/deck_v2/check_session09.py） | — | メモに URL なし（計算） |
| 各国の GNSS | GPS（米国、約 20,200 km）、GLONASS（ロシア、約 19,100 km）、Galileo（欧州連合、約 23,200 km）、BeiDou（中国、約 21,500 km）、みちびき（日本、準天頂軌道） | ESA「Galileo satellites」（高度 23,222 km）／ESA Navipedia「GLONASS Space Segment」（19,100 km、表では 19,140 km）／NASA ILRS（GLONASS、19,140 km）／ESA eoPortal（BeiDou の MEO 約 21,500 km）／内閣府 みちびき「準天頂軌道」／GPS は上の行 | https://www.esa.int/Applications/Satellite_navigation/Galileo/Galileo_satellites<br>https://gssc.esa.int/navipedia/index.php/GLONASS_Space_Segment<br>https://ilrs.gsfc.nasa.gov/missions/satellite_missions/current_missions/g125_general.html<br>https://www.eoportal.org/satellite-missions/cnss<br>https://qzss.go.jp/overview/services/tech01_orbit.html | F02、F03、F01 |
| みちびき | 2026 年 12 月時点で 5 機を運用、7 機体制を目指している。1 機が東京から見て仰角 70 度以上に約 8 時間とどまる | 内閣府 みちびき（談話「現在運用中の5機」2025-12-25、7 号機の打上げ 2026-08-11、準静止軌道への投入、サービス開始予定）／同「7 機体制」の説明／同「準天頂軌道」（8 の字、仰角 70 度以上が約 8 時間） | https://qzss.go.jp/info/information/qzs-5_251225.html<br>https://qzss.go.jp/info/information/qzs-7_260811.html<br>https://qzss.go.jp/info/information/qzs7_260822.html<br>https://qzss.go.jp/info/information/qzs7_261113.html<br>https://qzss.go.jp/overview/services/seven-satellite.html<br>https://qzss.go.jp/overview/services/tech01_orbit.html | F03 |
| 単独測位の精度 | 約 10 m（空の開けた場所のスマートフォンで約 5 m） | 国土地理院「GNSS測位とは」（約 10 m）／gps.gov「GPS Accuracy」（開けた空のスマートフォンで半径 4.9 m 以内） | https://www.gsi.go.jp/denshi/denshi_aboutGNSS.html<br>http://www.gps.gov/gps-accuracy | F10、F16 |
| DGNSS の精度 | 約 1 m 〜 数 m | 国土地理院「GNSS測位とは」（数 m）／国土地理院 電子基準点の解説ページ（DGPS は数 m）／内閣府 みちびき「サブメータ級測位補強サービス」（誤差 1 m） | https://www.gsi.go.jp/denshi/denshi_aboutGNSS.html<br>https://www.gsi.go.jp/denshi/denshi45009.html<br>https://qzss.go.jp/overview/services/sv05_slas.html | F10 |
| 干渉測位の精度 | 数 mm 〜 数 cm。スタティックは 10 km で 1 cm（100 万分の 1）。RTK は水平 2〜3 cm・高さ 3〜4 cm | 国土地理院「GNSS測位とは」（相対測位は 100 万分の 1、10 km で 1 cm。RTK は数 cm）／国土交通省 九州地方整備局（RTK-GNSS は水平 2〜3 cm・鉛直 3〜4 cm）／ESA Navipedia「Carrier Phase Ambiguity Fixing」（整数値バイアスを決めたあとは数 mm） | https://www.gsi.go.jp/denshi/denshi_aboutGNSS.html<br>https://www.qsr.mlit.go.jp/ict/technology/jitsugen_3.html<br>https://gssc.esa.int/navipedia/index.php/Carrier_Phase_Ambiguity_Fixing | F10、F18、F11 |
| 誤差の大きさ（距離に直した目安） | 衛星の時計 約 1.5 m、軌道情報 約 1 m、電離層 数 m 〜 数十 m、対流圏 真上で約 2.3 m・低い衛星で約 10 m、マルチパス 2〜3 m 未満（コード） | IGS「Products」（放送クロック 約 5 ns RMS、放送暦の軌道 約 100 cm）／ESA Navipedia「Clock Modelling」「Ionospheric Delay」「Tropospheric Delay」（静水圧成分が天頂 約 2.3 m・低仰角 約 10 m）「Multipath」 | https://igs.org/products/<br>https://gssc.esa.int/navipedia/index.php/Clock_Modelling<br>https://gssc.esa.int/navipedia/index.php/Ionospheric_Delay<br>https://gssc.esa.int/navipedia/index.php/Tropospheric_Delay<br>https://gssc.esa.int/navipedia/index.php/Multipath | F09、F28 |
| 搬送波 L1 | 周波数 1575.42 MHz（1 秒間に約 16 億回の振動）、波長 約 19 cm。衛星から受信機まで波は約 1 億個 | ESA Navipedia「GPS Signal Plan」（L1 = 1575.42 MHz）／gps.gov 民生用の新信号の解説（旧版）／計算（scripts/deck_v2/check_session09.py。波長 約 19.03 cm、波の数） | https://gssc.esa.int/navipedia/index.php/GPS_Signal_Plan<br>https://archive.gps.gov/systems/gps/modernization/civilsignals/ | F11 |
| コードの 1 目盛 | 約 300 m（読める細かさ 約 1 m）。搬送波で読める細かさは数 mm | ESA Navipedia「GPS Signal Plan」（C/A コード 1.023 Mchip/s）／内閣府 みちびきのコラム（コード 1 チップ 約 293 m）／ESA Navipedia「GNSS Basic Observables」（搬送波位相はコードより約 2 桁精密）「Carrier Phase Ambiguity Fixing」（数 mm） | https://gssc.esa.int/navipedia/index.php/GPS_Signal_Plan<br>https://qzss.go.jp/overview/column/cdma_170326.html<br>https://qzss.go.jp/column/cdma_170326.html<br>https://gssc.esa.int/navipedia/index.php/GNSS_Basic_Observables<br>https://gssc.esa.int/navipedia/index.php/Carrier_Phase_Ambiguity_Fixing | F11、F12、F23（メモの値は約 293 m。「約 1 m」は機関の資料で未確認） |
| 準則の観測方法 | スタティック 60 分以上（10 km 以上は 120 分以上）・1〜4 級、短縮スタティック 20 分以上・3〜4 級、キネマティック 10 秒以上・3〜4 級、RTK とネットワーク型 RTK は固定解を得てから 10 秒以上・3〜4 級 | 国土地理院「作業規程の準則」第2編 第37条（令和6年度改正の新旧対照表の「現行」欄と「改正案」欄で確認）／同 準則のページ（全文 PDF へのリンク） | https://www.gsi.go.jp/common/000258763.pdf<br>https://www.gsi.go.jp/gijyutukanri/gijyutukanri41018.html<br>https://www.gsi.go.jp/common/000258734.pdf | F27（F05 は数値を未確認と記す） |
| 衛星の数と高度角 | スタティック 4 機以上、ほかは 5 機以上（GPS・みちびきの場合）。最低高度角 15 度。片寄った配置は避ける | 国土地理院「作業規程の準則」第2編 第37条（使用衛星数、最低高度角 15 度）／国土地理院 測量士補試験 令和7年の問題と解答（「片寄った衛星配置を避ける」が正しい選択肢） | https://www.gsi.go.jp/common/000258763.pdf<br>https://www.gsi.go.jp/common/000270177.pdf<br>https://www.gsi.go.jp/common/000270180.pdf | F27、F19（「片寄った配置」は F13 で裏が取れていない） |
| 基線解析 | 結果は固定解（FIX）とする。10 km 以上は 2 周波。気象の補正は標準大気 | 国土地理院「作業規程の準則」第2編 第37条（10 km 以上は 2 周波）・第38条（基線解析の結果は FIX 解）。第41条（標準大気）に当たるメモなし | https://www.gsi.go.jp/common/000258763.pdf | F27、F21（第41条は該当メモなし） |
| 点検の許容範囲 | 環閉合差: 水平 20 mm√n、高さ 30 mm√n（n は辺の数。準則は N と書く）。重複する基線の較差: 水平 20 mm、高さ 30 mm。超えたら再測 | 国土地理院「作業規程の準則」第2編 第42条（全文、令和8年12月3日一部改正までを反映） | https://www.gsi.go.jp/common/000258734.pdf<br>https://www.gsi.go.jp/gijyutukanri/gijyutukanri41018.html | F06 |
| RTK の距離 | 基準局から 10 km 以内が目安 | 国土地理院「作業規程の準則」第2編 第37条（間接観測法は固定局と移動局の間 10 km 以内、直接観測法は 500 m 以内）／ESA Navipedia「RTK Fundamentals」（基準局 1 局の受け持ちは約 10〜20 km） | https://www.gsi.go.jp/common/000258763.pdf<br>https://gssc.esa.int/navipedia/index.php/RTK_Fundamentals | F27、F14 |
| 電子基準点 | 全国 約 1,300 点、約 20 km 間隔、高さ約 5 m のステンレス製の柱、24 時間連続観測（GEONET、1996 年から） | 国土地理院「電子基準点」の概要（約 1,300 か所、ピラーの外観）／同「GEONET」の解説（1996 年運用開始）／同 中部地方測量部の基準点の解説（約 20 km 間隔）／同 電子基準点の紹介（24 時間 365 日） | https://www.gsi.go.jp/denshi/denshi_about_GEONET-CORS.html<br>https://www.gsi.go.jp/denshi/denshi_38136.html<br>https://www.gsi.go.jp/chubu/profile-kijunten-kijunten.html<br>https://www.gsi.go.jp/eiseisokuchi/eiseisokuchi41012.html | F04、F15 |
| ジオイド 2024 | 「ジオイド 2024 日本とその周辺」。精度 約 3 cm。日本の陸地のジオイド高は約 20〜40 m。2025 年 4 月 1 日から（測地成果 2024） | 国土地理院「標高成果の改定」（2025-04-01、測地成果 2024）／同「ジオイド 2024 日本とその周辺」（精度 約 3 cm）／同 ジオイド高計算サービス（代表地点の値から約 20〜40 m に丸めた） | https://www.gsi.go.jp/sokuchikijun/hyoko2024rev.html<br>https://www.gsi.go.jp/buturisokuchi/grageo_geoidmodeling.html<br>https://www.gsi.go.jp/buturisokuchi/grageo_reference.html<br>https://vldb.gsi.go.jp/sokuchi/surveycalc/geoid/calcgh/calcframe.html | F08、F26 |
| 講義の計算例（5 節） | h = 48.352 m、N = 32.195 m（札幌市内）→ H = 16.157 m | 国土地理院 測量計算サイト「ジオイド高計算」（札幌の概略座標で N = 32.1950 m）／国土地理院「標高成果の改定」（標高 = 楕円体高 − ジオイド高） | https://vldb.gsi.go.jp/sokuchi/surveycalc/geoid/calcgh/cgi/geoidcalc.pl?outputType=json&latitude=43.0620&longitude=141.3544<br>https://www.gsi.go.jp/sokuchikijun/hyoko2024rev.html | F26（h の値に当たるメモなし） |
| GNSS 標高測量 | 2025 年 4 月から 3 級水準測量に使える（スタティック法で 5 時間以上） | 国土地理院「作業規程の準則」第2編第4章（準則の一部改正の公表、別紙「GNSS標高測量について」、改正の主な内容、国土地理院時報 No.140） | https://www.gsi.go.jp/gijyutukanri/gijyutukanri61018.html<br>https://www.gsi.go.jp/common/000268700.pdf<br>https://www.gsi.go.jp/common/000264057.pdf<br>https://www.gsi.go.jp/common/000276723.pdf<br>https://www.gsi.go.jp/common/000258734.pdf | F07 |
| 自動操舵の出荷 | 2008〜2025 年度の累計で全国 約 48,000 台、うち北海道 約 27,000 台 | 北海道庁 農政部「スマート農業」の出荷台数の表（令和7年度。累計は全国 48,350 台、北海道向け 26,800 台） | https://www.pref.hokkaido.lg.jp/ns/gjf/a0007/b0003/smart_guidance.html | F17 |

行数 24、URL が「—」の行 3（地球の半径、電波が 20,200 km を進む時間、2 cm ÷ 20,200 km）。

## 表 2 README に載せる主な一次資料

| 機関・資料名 | URL | 何の根拠か |
|---|---|---|
| 国土地理院「GNSS測位とは」 | https://www.gsi.go.jp/denshi/denshi_aboutGNSS.html | 単独測位 約 10 m、相対測位 100 万分の 1（10 km で 1 cm）、RTK・DGNSS の精度、4 機以上の観測 |
| 国土地理院 電子基準点・GEONET の解説 | https://www.gsi.go.jp/denshi/denshi_about_GEONET-CORS.html<br>https://www.gsi.go.jp/denshi/denshi_38136.html | 電子基準点 約 1,300 点、高さ約 5 m のピラー、24 時間連続観測、GEONET（1996 年運用開始） |
| 国土地理院「作業規程の準則」（全文 PDF、令和8年12月3日一部改正まで） | https://www.gsi.go.jp/common/000258734.pdf | 第42条の許容範囲（環閉合差 水平 20 mm√N・高さ 30 mm√N、重複基線の較差）、GNSS 標高測量（第2編第4章） |
| 国土地理院 準則 第2編 新旧対照表（令和6年度改正） | https://www.gsi.go.jp/common/000258763.pdf | 第37条の GNSS 観測方法（観測時間、使用衛星数、最低高度角 15 度、RTK の距離）、第38条の固定解 |
| 国土地理院 別紙「GNSS標高測量について」 | https://www.gsi.go.jp/common/000268700.pdf | 2025 年 4 月から 3 級水準測量に GNSS 標高測量が使える、スタティック法で 5 時間以上 |
| 国土地理院 標高成果の改定・ジオイド 2024・ジオイド高計算 | https://www.gsi.go.jp/sokuchikijun/hyoko2024rev.html<br>https://www.gsi.go.jp/buturisokuchi/grageo_geoidmodeling.html<br>https://vldb.gsi.go.jp/sokuchi/surveycalc/geoid/calcgh/calcframe.html | 測地成果 2024（2025-04-01）、ジオイド 2024 の精度 約 3 cm、標高 = 楕円体高 − ジオイド高、講義の計算例の N |
| 内閣府 みちびき（準天頂衛星システム） | https://qzss.go.jp/overview/services/tech01_orbit.html<br>https://qzss.go.jp/info/information/qzs-7_260811.html | 8 の字の準天頂軌道と仰角 70 度以上に約 8 時間とどまること、運用中 5 機・7 機体制の方針 |
| gps.gov「Space Segment」「GPS Accuracy」 | http://www.gps.gov/space-segment<br>http://www.gps.gov/gps-accuracy | GPS の高度 約 20,200 km・6 軌道面・24 スロット、スマートフォンの測位 半径 4.9 m 以内 |
| ESA Navipedia（GPS の軌道と信号） | https://gssc.esa.int/navipedia/index.php/GPS_Space_Segment<br>https://gssc.esa.int/navipedia/index.php/GPS_Signal_Plan | 周期 11 時間 58 分、傾斜角 55 度、L1 = 1575.42 MHz、C/A コードの速さ |
| ESA Navipedia（誤差要因と時計） | https://gssc.esa.int/navipedia/index.php/Clock_Modelling<br>https://gssc.esa.int/navipedia/index.php/Ionospheric_Delay<br>https://gssc.esa.int/navipedia/index.php/Tropospheric_Delay<br>https://gssc.esa.int/navipedia/index.php/Multipath | 1 ns = 30 cm、電離層の遅れ、対流圏の静水圧成分（天頂 約 2.3 m・低仰角 約 10 m）、マルチパス 2〜3 m 未満 |
| IGS「Products」 | https://igs.org/products/ | 衛星時計（放送クロック 約 5 ns RMS）と放送暦の軌道（約 100 cm）の誤差 |
| NIST 光速の値のページ | https://physics.nist.gov/cuu/Constants/Value/c.html | c = 299,792,458 m/s（厳密値） |
| ESA「Galileo satellites」、NASA ILRS（GLONASS）、ESA eoPortal（BeiDou） | https://www.esa.int/Applications/Satellite_navigation/Galileo/Galileo_satellites<br>https://ilrs.gsfc.nasa.gov/missions/satellite_missions/current_missions/g125_general.html<br>https://www.eoportal.org/satellite-missions/cnss | 各国の GNSS の軌道高度（Galileo 23,222 km、GLONASS 19,140 km、BeiDou の MEO 約 21,500 km） |
| 北海道庁 農政部「スマート農業」の出荷台数 | https://www.pref.hokkaido.lg.jp/ns/gjf/a0007/b0003/smart_guidance.html | 自動操舵の出荷台数（累計 全国 48,350 台、北海道向け 26,800 台） |
| 国土交通省 九州地方整備局「ICT 施工」のページ | https://www.qsr.mlit.go.jp/ict/technology/jitsugen_3.html<br>https://www.qsr.mlit.go.jp/ict/technology/shiken_2.html | RTK-GNSS の精度（水平 2〜3 cm・鉛直 3〜4 cm）、マシンガイダンス・マシンコントロールの定義 |

農林水産省の資料は載せていない。調査メモ F17・F18 によると、農林水産省のページは 403 で開けず、農研機構などの PDF は本文を読めなかった。

## 確かめきれていないこと

調査メモが「未確認」「要確認」「裏が取れていない」などと書いている事項のうち、outline の表の値に関わるもの。括弧は調査メモの番号と行（`cat -n` の行番号）。

1. 地球の半径（約 6,370 km）: F01〜F30 のどのメモにも、この値も出典もない。outline の確かめ先も「—」。
2. GPS の運用機数と周期: gps.gov の宇宙部分のページは 2023-07-03 時点（31 機）のまま。2026 年の 32 機は米宇宙軍の発表記事でしか確認できず、gps.gov 側の更新は未確認（F01 21行目）。ブロック別の機数の合計が 31 機と合わない点は原文未確認（F01 22行目）。周期 約 12 時間（11 時間 58 分）は gps.gov に記載がなく、ESA Navipedia による（F01 24行目）。
3. 各国の GNSS: BeiDou の公式サイトは開けず、約 21,500 km は ESA eoPortal と二次資料による（F02 24行目）。GLONASS の公称高度は 19,100 km と 19,140 km の 2 通りあり、公式の現況表は取得できていない（F02 26行目）。Galileo の運用主体（欧州連合・EUSPA・ESA の役割分担）を書いたページは未確認（F02 27行目）。
4. みちびきの機数: 2026 年 12 月時点の機数を示す公式の一覧は見つからず、7 号機が運用に入ったかは 2026-11-13 の告知（サービス開始は 2027 年 2 月下旬の予定）までしか確認できていない（F03 28行目）。運用中 5 機の内訳は引き算による推定（F03 3行目）。
5. 単独測位の精度: 国土地理院は約 10 m、gps.gov は開けた空のスマートフォンで 4.9 m、高品質な単一周波受信機で 1.82 m（95 %）と書き、条件と確率の取り方が違う（F10 27行目）。
6. DGNSS「約 1 m」: 国土地理院は「数 m」。約 1 m は みちびき SLAS の値で、方式が違う（F10 26行目）。
7. 干渉測位の精度: RTK「水平 2〜3 cm・高さ 3〜4 cm」は九州地方整備局のページ 1 つだけが出典で、年の記載がない（F18 6行目、26行目）。国土地理院の記載は「数 cm」（F10 28行目）。「5 mm + 1 ppm」の形のスタティック精度は公的資料で確認できていない（F10 24行目。outline の「10 km で 1 cm」は国土地理院の記載）。
8. 誤差の大きさ: 国土地理院・みちびき・gps.gov の資料だけで 6 要因そろった m 単位の表は読めず、IGS と ESA Navipedia に頼っている（F09 23行目）。衛星の時計（IGS 約 1.5 m、教科書的な表 2 m）と軌道（IGS 約 1 m、教科書的な表 2.5 m）で出典間に差がある（F09 25行目）。電離層は Navipedia が「十数 m〜数十 m」（補正なしの 1 周波）と書くのに対し、outline は「数 m 〜 数十 m」（F09 26行目）。原文の "several teens of meters" を「数十 m」と読み替えている（F28 25行目）。
9. 搬送波とコード: 信号仕様書（IS-GPS-200）は 404 で開けず、周波数とチップレートは ESA と gps.gov の解説ページで確認した（F11 24行目）。1 チップ 約 293 m を直接書いた資料は F11 では Wikipedia のみ（F11 25行目。F12 27行目・F23 20行目にみちびきのコラムの記載がある）。「位相は波長の 1/100 程度」の一次資料はなく、Navipedia の「約 2 桁」「数 mm」が近い（F11 26行目）。コードの「読める細かさ 約 1 m」を機関の資料で確かめたメモはない（F14 10行目に Wikipedia 日本語版の記述があるのみ）。
10. 準則 第37条（観測方法・衛星数・高度角）: F05 は数値をすべて未確認と書く（F05 3行目、15〜16行目）。F27 の値は新旧対照表（令和6年度改正の案と「現行」欄。現行は令和5年3月31日一部改正）で読んだもので、現在施行中の版の第37条そのものは未確認（F27 23行目）。outline の「全文で確認」に当たる記録は、第37・38・41条についてはメモにない（第42条は F06、第74〜76条などは F07 が全文で確認している）。
11. スタティックの使用衛星数: F27 17行目は「スタティック法 4 衛星以上」で 10 km による区別を書いていない。F19 11行目は、測量士補試験 令和8年 No.8 で「スタティック法 10 km 以上で GPS のみなら 5 衛星以上」が正しい文として扱われているように読める。この 2 つが合うかは未確認。
12. 「片寄った配置は避ける」: 検索結果の要約だけで本文は未開封、裏が取れていない（F13 25行目）。測量士補試験 令和7年 No.8 の正しい選択肢に同じ文言がある（F19 10行目）。
13. 基線解析（第38・41条）: 「気象の補正は標準大気」（第41条）に当たるメモはない。F21 14行目は準則の文言（FIX 解、10 km 以上は 2 周波）を検索結果の引用として【未確認】とするが、同じ内容を F27 15行目・17行目が新旧対照表で確認している。
14. 点検の許容範囲（第42条）: 全文 PDF から文字を取り出せず、ブラウザで目で読んで転記した（F06 18行目）。令和7年3月31日以前の版との比較はしていない（F06 19行目）。N の数え方の解説書での確認もない（F06 20行目）。F21 14行目の検索要約「水平 20 mm、高さ 40 mm」は F06 の高さ 30 mm と合わず、原本は未確認（F07 10行目の GNSS 標高測量の基線ベクトル較差 ΔU 40 mm と同じ値）。
15. RTK の距離: F14 26行目は「国内の公的な上限値は未確認」と書く。その後 F27 16行目が新旧対照表（第37条）で「固定局と移動局の間 10 km 以内」を確認したが、施行中の全文では未確認（F27 23行目）。
16. 電子基準点の間隔: 「約 20 km」は中部地方測量部の解説（F04 4行目）と国土地理院の英語ページ（F15 6行目）にある。F04 27行目は「平均 20〜25 km」を開いた国土地理院のページで見つけられなかったと書く。一方 F20 7行目は、国土地理院の semidyna.html が電子基準点間の平均間隔を約 25 km としており、20 km と食い違う。正確な点数（1,3xx 点）はどのページにも書かれていない（F04 30行目）。
17. ジオイド 2024: 日本全国のジオイド高の最小・最大の公式な数値はなく、「約 20〜40 m」は代表地点の計算結果からの丸め（F08 10行目、23行目）。式「標高 = 楕円体高 − ジオイド高」は、F08 24行目では取得したページの本文から直接確認できないとされ、F26 3行目は同じ標高改定ページに明記されているとする。メモ間で食い違う。
18. 講義の計算例（5 節）: N = 32.195 m は札幌の概略座標（43.0620, 141.3544）で計算サービスを呼んだ値で、公式の代表点ではない（F26 29行目、31行目）。h = 48.352 m に当たるメモはない（F26 19行目の計算例は別の値）。
19. GNSS 標高測量: 令和8年12月3日改正の新旧対照表（第1編のみ掲載）では第2編第4章の変更が見当たらないが、第2編以降の対照表が別にあるかは未確認。令和7年4月施行時点の本文との字句比較もしていない（F07 26行目）。
20. 自動操舵の出荷台数: 出荷台数は調査対象の取扱業者の販売実績で、稼働台数や普及率ではない（F17 23行目）。農林水産省・農研機構の資料は読めておらず、農林水産省の出典はない（F17 21行目）。

## 統括による追記（2026-12-10）: 準則の全文で確かめ直したこと

上の「確かめきれていないこと」のうち 10〜15 番は、調査メモの段階では未確認だったが、統括が国土地理院の公開している『作業規程の準則（全文）』の PDF（189 ページ。https://www.gsi.go.jp/common/000258734.pdf ）から文字を取り出し、条文を読んで確かめた。

| 番号 | 確かめた内容（条文の文言） |
|---|---|
| 10 | 第37条の表: スタティック法 120 分以上・30 秒以下（1〜3 級、10 km 以上）、60 分以上・30 秒以下（1〜3 級 10 km 未満、4 級）。短縮スタティック法 20 分以上・15 秒以下（3〜4 級。電子基準点のみを既知点とする場合には適用しない）。キネマティック法 10 秒以上（10 エポック以上）・5 秒以下。RTK 法とネットワーク型 RTK 法 10 秒以上（FIX 解を得てから 10 エポック以上）・1 秒。最低高度角は 15 度を標準 |
| 11 | 使用衛星数: GPS・準天頂衛星はスタティック法 4 衛星以上・そのほか 5 衛星以上。GLONASS を併用する場合は 5 衛星以上・6 衛星以上。スタティック法でも 10 km 以上の観測は 5 衛星以上（併用は 6 衛星以上）。F27 と F19 は食い違っていない（10 km で分かれる） |
| 12 | 「GNSS 衛星の稼働状態、飛来情報等を考慮し、片寄った配置の使用は避けるものとする」（第37条） |
| 13 | 「GNSS 観測による基線解析の結果は FIX 解とする」（第38条）。軌道情報は放送暦を標準、スタティック法・短縮スタティック法は原則 PCV 補正、気象要素の補正は標準大気、基線長 10 km 以上は 2 周波、基線ベクトル成分は 0.001 m 位（第41条） |
| 14 | 環閉合差の許容範囲 水平（ΔN、ΔE）20 mm√N・高さ（ΔU）30 mm√N（N は辺数）。重複する基線ベクトルの較差 水平 20 mm・高さ 30 mm。許容範囲を超えた場合は「再測を行う等適切な措置を講ずる」（第42条）。F21 の「高さ 40 mm」は GNSS 標高測量（第2編第4章）の値で、基準点測量の値ではない |
| 15 | RTK 法: 直接観測法の観測距離は 500 m 以内を標準。間接観測法は固定局と移動局の間が 10 km 以内（第37条） |

GNSS 標高測量（19 番）も同じ PDF で、第74条「3 級水準測量に区分する」、観測時間「5 時間以上」を読んだ。
この PDF が「いま施行中の最新版」と一字一句同じかどうかは、条文ごとの改正履歴までは追っていない（2026-12-03 の改正は第1編第6条だけ、と調査メモ F07・F15 にある）。

残りの番号（1〜9、16〜18、20）は、スライドの面と原稿では「約」「目安」を付けた丸めた値で扱い、言い切らない形にしてある。
