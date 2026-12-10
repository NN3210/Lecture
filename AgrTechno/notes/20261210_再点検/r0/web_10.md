# 電磁波の区分と境界の波長・周波数の目安
## 結論（教材に書いてよい表現）
- 前提：境界は国際的に1つに固定された値ではなく、資料ごとに少し違う「目安」。波長λ＝c÷f（c≒3.0×10^8 m/s）。周波数が高いほど波長は短い。
- X線・γ線：波長は重なり、境界は明確でない。「γ線は原子核内から、X線は原子核外から」出る（環境省）。目安はX線 約0.01〜10 nm（国立天文台）。
- 紫外線：「約10〜400 nm」は妥当。国立天文台は極端紫外線10〜124 nm＋紫外線124〜380 nm、環境省はUV-A 315〜400／UV-B 280〜315／UV-C 200〜280 nm。
- 可視光：JIS Z 8120 では短波長端360〜400 nm・長波長端760〜830 nm。一般・測色では「約380〜780 nm」と書く（国立天文台は380〜770 nm）。
- 赤外線：可視光の長波長端〜約1 mm。近赤外＝太陽光の反射で観測（ひまわり 0.86／1.6／2.3 µm）、熱赤外＝地球の放射で観測（8〜15 µm＝NASA）。
- マイクロ波：広義には300 MHz〜300 GHz（波長1 m〜1 mm、IEEE）。ただし日本の総務省区分では「マイクロ波」は3〜30 GHz（1〜10 cm）。
- 電波：電波法で3 THz（300万MHz）以下＝波長0.1 mm以上。超低周波：0〜300 Hz。50 Hz＝波長6,000 km、60 Hz＝5,000 km。
- 携帯電話：700 MHz〜28 GHz 帯（波長 約43 cm〜約1.1 cm）。GNSS L1：1575.42 MHz（約19 cm）。電子レンジ：2.45 GHz（約12 cm）。
## 根拠
1. 電波の定義（電波法第2条第1号）：e-Gov 法令API https://laws.e-gov.go.jp/api/2/law_data/325AC0000000131?law_full_text_format=json&elm=MainProvision-Chapter_1-Article_2 「『電波』とは、三百万メガヘルツ以下の周波数の電磁波をいう。」（開いて確認）。環境省 https://www.env.go.jp/content/000203556.pdf 脚注10も同旨。
2. 周波数帯の区分：総務省 令和7年版情報通信白書 https://www.soumu.go.jp/johotsusintokei/whitepaper/ja/r07/pdf/n2140000.pdf p.83 図表II-1-4-1。極超短波10cm〜1m（300 MHz〜3 GHz）、マイクロ波1〜10 cm（3〜30 GHz）、ミリ波1〜10 mm、サブミリ波0.1〜1 mm（〜3 THz）。極超短波の欄に「携帯電話を初めとした…電子レンジ等に幅広く利用されている」。
3. マイクロ波の定義：IEEE https://technav.ieee.org/topic/microwave-frequencies/ "spanning approximately 300 MHz to 300 GHz, corresponding to free-space wavelengths from one meter down to one millimeter"。気象庁 https://www.data.jma.go.jp/mscweb/technotes/msctechrep49-7.pdf 「マイクロ波とは、一般に、周波数：3GHz～30GHz、波長：10cm～1cmの電磁波」。
4. 可視光：気象庁 https://www.data.jma.go.jp/mscweb/ja/prod/pdf/book/5-chapter1.pdf p.3「可視光の波長帯（おおよそ0.36-0.40 μm から0.76-0.83 μm）」。国立天文台 http://prc.nao.ac.jp/publication/pamph/naoj2017ja.pdf p.18「380nm（0.38μm）～770nm（0.77μm）の電磁波。肉眼が感じる光」。岩崎電気 https://www.iwasaki.co.jp/lighting/support/tech-data/pdf/1_01.pdf「一般に、可視放射の波長限界は380 nm から780 nm」。JIS値の二次引用 https://www.ccs-grp.com/guide/theory-light-color/03_visible-light.html（JIS Z 8120 の360-400／760-830 nm と、測色で380-780 nm が慣例、と記載）。
5. 紫外線・X線・γ線：国立天文台（同上PDF p.19〜21）紫外線124〜380 nm、極端紫外線10〜124 nm、X線0.01〜10 nm。環境省 https://www.env.go.jp/earth/ozone/qa/part3_chapter1_1-2.pdf「UV-A（315～400nm）、UV-B（280～315nm）、UV-C（200～280nm）」。環境省 https://www.env.go.jp/content/900411826.pdf p.17の図「X線・γ線（一般にγ線は原子核内から、X線は原子核外から）」。NASA https://science.nasa.gov/wp-content/uploads/2023/08/tour-of-the-ems-tagged-v7-0.pdf p.26 X線は"between 0.03 and 3 nanometers"。
6. 赤外線：岩崎電気（上記）「波長が可視放射よりも長く、1 mm 程度までの放射」（IR-A 780〜1,400 nm、IR-B 1.4〜3 µm、IR-C 3 µm〜1 mm）。JIS正誤票 https://webdesk.jsa.or.jp/preview/pre_jis_z_08120_000_000_2001_j_pr11_i4.pdf 01.01.06「…およそ1 mmより短い放射」（用語名は票に明記なし、赤外放射と推測）。NASA（上記PDF p.18）"The region from 8 to 15 microns (µm) is referred to by Earth scientists as thermal infrared"。気象庁（5-chapter1.pdf）近赤外バンド＝0.86／1.6／2.3 µm、3.9 µmは「赤外領域の短波長側」で「地球黒体放射と太陽放射の両方が寄与する」。JAXA https://earth.jaxa.jp/files/eo/EO_Basic_knowledge.pdf p.3 図2は近赤外線・中間赤外線・熱赤外線に区分（数値は目盛りのみ）。
7. 超低周波：環境省 https://www.env.go.jp/content/000203556.pdf p.5〜8「超低周波電磁界」は0 Hzより大きく300 Hzまで、家電・電力設備の50 Hz・60 Hzを含む、波長1000 km〜、電磁界は真空中で毎秒30万km。6,000／5,000 kmは300,000 km÷50、÷60の計算値（検算済み）。
8. 携帯電話：総務省 https://www.soumu.go.jp/main_content/001074316.pdf（2026年5月）700MHz帯、800MHz帯、900MHz帯、1.5／1.7／2GHz帯、3.4／3.5／3.7／4.5GHz帯、28GHz帯。波長は計算値。環境省「携帯電話基地局（700 MHz～数十 GHz）」。
9. GNSS L1：国土地理院 https://www.gsi.go.jp/common/000068239.pdf p.8 表3-3 GPS L1C/A「中心周波数 1575.42 MHz」、p.15 QZSS L1C/Aも1575.42 MHz。19 cmは計算値（0.1903 m）。
10. 電子レンジ：NASA https://science.nasa.gov/ems/06_microwaves/ "microwaves with wavelengths of about 12 centimeters"。日本機械学会 https://www.jsme.or.jp/mechalife/jp/student/mechaland/0306.pdf「電子レンジで使われるマイクロ波は，国際的に2450MHz…」。環境省「電子レンジ（2.45 GHz）」。12.2 cmは計算値。
## 確認できなかったこと・資料によって値が違うこと
- 国立天文台『理科年表』の区分表は開けず。国立天文台の講義ノート（miz.nao.ac.jp）は404。上記の国立天文台パンフレットの値は「観測波長memo」で天文観測向けの区切り（赤外線は1 µm〜0.1 mm）で、一般の区分とずれる。
- JIS Z 8120 本文は有料で開けず（開けたのは正誤票のみ）。360〜400／760〜830 nm は気象庁の記述と二次資料での確認。経済産業省・東京電力のページは403で開けず、50 Hz＝6,000 km の記述は検索結果の抜粋のみ（計算では一致）。
- 紫外線の下限（10／100／200 nm）、γ線とX線の境界、近赤外の上端（1.1／1.4／2.5／3 µm など）、熱赤外の範囲（8〜15 µm＝NASA、JAXA図は約8〜12 µm）は資料で異なる。ISO 21348 の紫外線区分は未確認（記憶）。
- NASAは可視光を約380〜700 nmと記載。マイクロ波の下限は300 MHz（IEEE）、3 GHz（総務省・気象庁）、環境省は高周波10 MHz〜300 GHzの中の短波長側と、3通り。
## 教材に書くときの注意（初学者が誤解しやすい点）
- 区分の境界は「約」を付け、出典（JIS、総務省、国立天文台など）で値が少し違うと添える。「約380〜780 nm」と「JIS 360〜400／760〜830」を混ぜない。
- 「マイクロ波」は定義が2通り。農業リモセンの話（300 MHz〜300 GHz 級、L〜Ku帯）と日本の電波行政（SHF 3〜30 GHz）を区別して書く。携帯電話・GNSS・電子レンジ（2.45 GHz）は総務省区分では極超短波（UHF）に入るが、慣用では「マイクロ波」と呼ばれる。28 GHz帯は総務省区分でマイクロ波〜ミリ波の境目。
- 電波は「通信用」ではなく3 THz以下の電磁波全体で、波長0.1 mmは赤外線の長波長側とも重なる。電波と赤外線の境界は法令上と天文・工学で一致しない。
- 近赤外と熱赤外は波長の数値だけでなく「太陽光の反射で見る／地球自身の放射で見る」で区別すると分かりやすい。3〜4 µm付近は両方が混ざる。
- 周波数・波長・エネルギーは同じ量の別表現（電波は周波数、赤外〜可視は波長、X・γ線はエネルギーで言うことが多い＝NASA）。50/60 Hz の波長が6,000/5,000 kmと地球規模であることは、波長＝c÷f の計算例にできる。
