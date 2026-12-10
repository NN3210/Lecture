# 昨年度スライド出典2ページ（北海道電力ネットワーク「電磁波の種類」表／エコロガ「電磁波って何？」）の説明内容と表の数値の正確さ
## 結論（教材に書いてよい表現）
- 北海道電力ネットワークの表は、電磁波を「放射線（ガンマ線・X線）」「光（紫外線・可視光線・赤外線）」「電波（サブミリ波〜超長波の9行）」「電磁界（超低周波、50 Hz、6,000 km）」の4分類・15行で並べ、周波数・波長・利用例を載せる。注記は「周波数、波長は各種類における概数値」。
- 電波の行（超長波〜ミリ波）の値は、総務省の周波数帯の図の各帯の下端（3 kHz=100 km、30 kHz=10 km、300 kHz=1 km、3 MHz=100 m、30 MHz=10 m、300 MHz=1 m、3 GHz=10 cm、30 GHz=1 cm、300 GHz=1 mm）と一致する。表の値は「範囲」でなく「帯の下端の目安」。
- 不正確な行は「可視光線」。表は 3×10^13 Hz・0.01 mm（=10 µm）だが、可視光は波長 約380〜780 nm（0.00038〜0.00078 mm）、周波数 約3.8〜7.9×10^14 Hz（c/λ の計算）。表の値は熱赤外域に当たり、約1桁以上ずれる。可視光線の値は表から写さない。
- 50 Hz の波長は c/f=3×10^8/50=6×10^6 m=6,000 km（60 Hz なら5,000 km）。計算は正しい。
- 「波として扱わない」の正しい言い方：波でなくなるのではない。波長（6,000 km）に比べて十分近い距離では、電界と磁界はほぼ独立に扱え（準静的）、遠くへ伝わる放射成分は無視できる。
- 電界は電圧で、磁界は電流で生じる（WHO・エコロガとも一致）。電磁波（放射）は電界と磁界が互いに生み出しながら進む波。

## 根拠
1. 北海道電力ネットワーク https://www.hepco.co.jp/network/stable_supply/electromagnetic/difference.html（開いた。取得は要約経由で2回、表の値は一致）
   - 表の可視光線の行は「周波数3×10^13 Hz、波長0.01 mm、利用例：工学機器」（「光学機器」の誤記と思われる、推測）。ページに可視光の範囲の記載はない。
   - 電磁界の説明は、電力設備の電磁波は周波数50 Hzと極めて低く波長が約6,000 kmにもなるため「波」として考える必要がなく「電磁界」と呼ぶ、という趣旨。さらに、エネルギーが小さく遺伝子を傷つけたり物を温めたりせず、電界と磁界が互いに作用しながら遠くへ伝わる性質はなく、発生源から離れると急激に小さくなる、とも述べる。
   - 図はなく、表のみ（画像は装飾）。
2. エコロガ https://www.ecologa.co.jp/info/what（開いた。電磁波対策製品を扱う民間企業のサイト）
   - 「電磁波は、電気の影響が及ぶ範囲の電界（電場）と磁気の影響が及ぶ範囲の磁界（磁場）が相互に組み合わさって作用しながら、空間を流れる「波」のことです。」
   - 電界は電圧がかかるだけで生じる（コンセントに差した電気コードだけでも発生）。「磁界」は電流の大きさに比例して発生し、ほとんどの物質を透過する。
   - 「この時に「磁界」が発生、次に「電界」が発生、交互に…」と、低周波の電気製品の説明として書く。波長の数値や単位（V/m、T）の記載はない。
3. WHO 環境保健クライテリア238（ELF）https://inchem.org:443/documents/ehc/ehc/ehc238.pdf（PDFを保存して文字抽出）
   - 「At extremely low frequencies the radiating field of a source is negligible.」「Radiation only becomes dominant at distances that are large compared to the wavelength.」
   - 「At 50 Hz, the wavelength is very long, 6000 km (60 Hz: 5000 km).」「The electric and magnetic fields are effectively decoupled, since quasi-static conditions can be assumed」
4. WHO ファクトシート322 https://www.bpa.gov/-/media/Aep/lands/EMF_WHO_EMF-Fact-Sheet-2007a1.pdf（保存して文字抽出）
   - 「Electric fields arise from electric charges, are measured in volts per metre (V/m)」「Magnetic fields arise from the motion of electric charges (i.e. a current), are expressed in tesla (T)」。50・60 Hz の場を ELF と呼ぶ。
5. NASA https://science.nasa.gov/ems/09_visiblelight ：「Typically, the human eye can detect wavelengths from 380 to 700 nanometers.」周波数の記載はない。
6. ICNIRP https://www.icnirp.org/en/frequencies/visible/index.html ：「The wavelength range where optical radiation is visible does not have sharp borders. Here, the wavelength band of 380 nm to 780 nm is used.」
7. 総務省 情報通信白書 平成30年版 https://www.soumu.go.jp/johotsusintokei/whitepaper/ja/h30/pdf/n5300000.pdf（保存して文字抽出。日本語は抜けたが軸の数値と VLF〜EHF の記号は読めた）：100 km=3 kHz … 1 mm=300 GHz、0.1 mm=3000 GHz。

## 確認できなかったこと・資料によって値が違うこと
- 可視光の端点は資料で違う：NASA 380〜700 nm、ICNIRP 380〜780 nm（検索結果の要約では他に380〜750 nm もあるが、そのページは開いていない）。周波数の公的な値は、今回開いたページに記載なし（上の周波数は計算）。
- エコロガの図（電圧・電流・交互に発生）は画像に説明文がなく、中身は確認できなかった。
- 総務省の電波利用ポータル、NASA Earthdata は403で開けなかった。電波法の「電波は3 THz以下」は検索結果の要約のみ（未確認）。
- ガンマ線とX線の境は波長でなく発生源で区別され重なる、ITU分類では50 Hz は ELF（3〜30 Hz）でなく SLF（30〜300 Hz）に入る：どちらも未確認（記憶）。WHO は50・60 Hz の場を ELF と呼ぶ。
- 表の「サブミリ波・マイクロ波」の行は、マイクロ波（約0.3〜300 GHz）の位置としては不自然。利用例「光通信システム」も一般的でない（光ファイバー通信は近赤外）。電子レンジ（2.45 GHz）は総務省の図で UHF（300 MHz〜3 GHz）側に載り、表の「センチ波」行とは位置がずれる（図の文字抽出に基づく）。

## 教材に書くときの注意（初学者が誤解しやすい点）
- 表を写すなら可視光線は「約0.38〜0.78 µm（380〜780 nm）、約4〜8×10^14 Hz」に直す。リモートセンシングでは可視・近赤外・熱赤外を µm で書き、周波数との換算は λ=c/f（逆比例）と添える。
- 表の値は各帯の下端の目安であり、帯の範囲ではないと明記する。
- 「50 Hz は波ではない」とは書かない。「波長6,000 kmに比べ近い距離では、電界と磁界を別々に扱える。遠くへ伝わる成分は無視できる」と書く。
- 電界＝電圧、磁界＝電流は低周波の場の説明。電磁波（放射）は、変化する電界と磁界が互いに生み出しながら進む波として分けて説明する。
- エコロガは製品販売サイトで、公的な一次資料ではない。公開版の図は自作する（Web の図は転載しない）。
