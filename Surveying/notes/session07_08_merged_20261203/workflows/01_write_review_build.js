export const meta = {
  name: 'merge-leveling-deck-78',
  description: '第7・8回 水準測量スライドを 90 分 1 コマの統合版に組み直す（仕様の仕上げ → 節ごとの査読 → 組み立てと書き出し）',
  phases: [
    { title: 'Write', detail: '2〜4 枚ごとに仕様を仕上げる（Sonnet / Opus 27 体）と演習プリント（Sonnet 1 体）' },
    { title: 'Review', detail: '節のまとまりごとに通して査読して直す（Opus 6 体）' },
    { title: 'Build', detail: '数式画像・pptx・PDF・PNG・並べ画像（Opus 1 体）' },
  ],
}

const DECK = 'materials/slides/第07-08回_水準測量_統合90分'
const OUTLINE = 'notes/session07_08_merged_20261203/outline_78.md'
const GUIDE = 'materials/slides/_guidelines/slide_guidelines_v2.md'
const BASE07 = 'materials/slides/第07回_水準測量I/spec/slides'
const BASE08 = 'materials/slides/第08回_水準測量IIと間接水準測量/spec/slides'

const GROUPS = [
  { g: 'G01', ids: ['78-01', '78-02', '78-03'], model: 'sonnet' },
  { g: 'G02', ids: ['78-04', '78-05'], model: 'opus' },
  { g: 'G03', ids: ['78-06', '78-07', '78-08'], model: 'opus' },
  { g: 'G04', ids: ['78-09', '78-10'], model: 'opus' },
  { g: 'G05', ids: ['78-11', '78-12'], model: 'opus' },
  { g: 'G06', ids: ['78-13', '78-14', '78-15'], model: 'sonnet' },
  { g: 'G07', ids: ['78-16', '78-17', '78-18'], model: 'sonnet' },
  { g: 'G08', ids: ['78-19', '78-20', '78-21'], model: 'sonnet' },
  { g: 'G09', ids: ['78-22', '78-23', '78-24'], model: 'sonnet' },
  { g: 'G10', ids: ['78-25', '78-26', '78-27'], model: 'sonnet' },
  { g: 'G11', ids: ['78-28', '78-29', '78-30'], model: 'sonnet' },
  { g: 'G12', ids: ['78-31', '78-32'], model: 'opus' },
  { g: 'G13', ids: ['78-33', '78-34', '78-35', '78-36'], model: 'sonnet' },
  { g: 'G14', ids: ['78-37', '78-38', '78-39'], model: 'opus' },
  { g: 'G15', ids: ['78-40', '78-41', '78-42'], model: 'sonnet' },
  { g: 'G16', ids: ['78-43', '78-44', '78-45'], model: 'sonnet' },
  { g: 'G17', ids: ['78-46', '78-47', '78-48'], model: 'sonnet' },
  { g: 'G18', ids: ['78-49', '78-50'], model: 'opus' },
  { g: 'G19', ids: ['78-51', '78-52', '78-53'], model: 'sonnet' },
  { g: 'G20', ids: ['78-54', '78-55', '78-56'], model: 'opus' },
  { g: 'G21', ids: ['78-57', '78-58', '78-59'], model: 'opus' },
  { g: 'G22', ids: ['78-60', '78-61', '78-62'], model: 'sonnet' },
  { g: 'G23', ids: ['78-63', '78-64', '78-65'], model: 'sonnet' },
  { g: 'G24', ids: ['78-66', '78-67', '78-68'], model: 'opus' },
  { g: 'G25', ids: ['78-69', '78-70'], model: 'opus' },
  { g: 'G26', ids: ['78-71', '78-72', '78-73'], model: 'sonnet' },
  { g: 'G27', ids: ['78-74', '78-75', '78-76', '78-77'], model: 'sonnet' },
]

const range = (a, b) => { const out = []; for (let i = a; i <= b; i++) out.push('78-' + String(i).padStart(2, '0')); return out }
const BLOCKS = [
  { r: 'R1', ids: range(1, 12), name: '導入と 1 節（基準と原理）' },
  { r: 'R2', ids: range(13, 23), name: '2 節（つなぐ・野帳）と演習 1' },
  { r: 'R3', ids: range(24, 36), name: '3 節（誤差を消す）' },
  { r: 'R4', ids: range(37, 50), name: '4 節（検査と配分）と演習 2' },
  { r: 'R5', ids: range(51, 62), name: '5 節（両差と三角水準）' },
  { r: 'R6', ids: range(63, 77), name: '6 節（標高とジオイド）・まとめ・宿題・付録' },
]

const files = ids => ids.map(id => '"' + DECK + '/spec/slides/' + id + '.json"').join(' ')

const COMMON = `作業ディレクトリは Surveying/（今の作業ディレクトリ。以下の経路はここからの相対）。
- 指針: ${GUIDE}
- 構成案: ${OUTLINE}（1〜3 章が全体の決まり。4 章が枚ごとの項で、見出しは「### 78-NN | layout | 種別 | 元」）
- 統合版の仕様: ${DECK}/spec/slides/78-NN.json
- 元の仕様: 07-NN は ${BASE07}/、08-NN は ${BASE08}/（読むだけ。変えない）
git の操作（add / commit / push / checkout / stash など）はしない。pptx の組み立てもしない。人名・連絡先・利用者名を含む絶対経路を、ファイルにも返答にも書かない。`

const writerPrompt = G => `あなたは測量学「水準測量（第7回・第8回を 90 分 1 コマにまとめた統合版）」のスライド仕様を仕上げる担当です。担当は ${G.ids.join('、')} の ${G.ids.length} 枚。
出来上がりの pptx は、別の担当が仕様 JSON から機械で作ります。あなたが変えてよいのは、担当の仕様ファイルだけです。

${COMMON}

## 読むもの
1. 指針を全部。
2. 構成案の 1〜3 章（特に 3 章「統合版だけの決まり」）と、4 章のうち担当の項、その直前と直後の項 1 つずつ（つながりを知るため）。
3. 担当の項の「元」に挙がった元の仕様を全部。
4. 担当の仕様ファイル。種別 S の枚には、主の元を機械で写した「骨組み」が既に置いてある（id・session・section_no・図・bridge_in・bridge_out は直してある。面と notes は元のまま）。種別 M・N の枚はファイルがまだ無い。

## すること
- 種別 S の枚: 骨組みを Edit で直す。
  (a) 項の「面の変更」に書いてある項目を、書いてあるとおりに変える（新しく足す lead は title のすぐ後ろに置く）。
  (b) notes を、3 章の決まり 5 と項の「notes:」の指定どおりに直す。最初の 1 文は bridge_in を話し言葉にしたもの、最後の 1 文は bridge_out を投げかける文（bridge_out が問いの形でない枚は、次へ進む合図でよい）。「書き直す」とある項は、指定の中身で全体を書き直す。
  (c) それ以外の面の項目・図・bridge_in・bridge_out は一字も変えない。項に指定が無く、notes にも直す所が無い枚は、読んで確かめたうえでそのままにする。
- 種別 M・N の枚: 項に書いた題・部品・式のとおりに、Write で新しく書く（UTF-8、インデント 2、日本語はそのまま）。キーの順は id, session, section_no, layout, title, （lead などの面の部品）, bridge_in, bridge_out, notes。session は 78、section_no は構成案 2 章の表（項に section_no の指定があればそれ）。式の TeX・数値・言葉は元の仕様から写す（JSON の中のバックスラッシュは 2 つ重ねる）。図は {"id", "box", "reuse": true} の 3 項目だけ。
- notes は 150〜350 字、話し言葉（です・ます）。削った枚の話を足すときは、元のその枚の notes を読んで要点だけ 1〜3 文で入れ、長くなる分は元の文を削る。
- 構成案や元の仕様にない数値・主張を足さない。面の言葉は指針の字数と「書かない言葉」を守る。

## 確かめ（どちらも ERROR 0 になるまで直す。WARN は理由があれば残してよい）
python scripts/deck_v2/validate_specs.py ${files(G.ids)}
python scripts/deck_v2/check_merged.py --only ${G.ids.join(',')}
check_merged.py が隣の枚（担当でない枚）とのつながりの食い違いを出したときは、自分の枚が構成案どおりかだけを確かめる。隣の枚は変えない（隣が構成案と違っていたら返答に書く）。notes の「前回」「次回」の WARN は、3 章の決まり 5 に照らして残してよいものか自分で判断する。

## 返答
最後のメッセージは 1〜4 行だけ。「${G.g} ok」と、残した WARN とその理由、解決できなかった点、構成案の矛盾に気づいた点（あれば）。`

const reviewPrompt = B => `あなたは測量学「水準測量（第7回・第8回を 90 分 1 コマにまとめた統合版）」のスライド仕様の査読者です。担当は ${B.name}、${B.ids[0]}〜${B.ids[B.ids.length - 1]} の ${B.ids.length} 枚。
各枚は別々の書き手が仕上げたので、枚どうしのつながり・数値・言い回しを、あなたが通して確かめて直します。変えてよいのは担当の仕様ファイルだけです。

${COMMON}

## 読むもの
1. 指針を全部。
2. 構成案の 1〜3 章と、4 章のうち担当の項、担当範囲の直前・直後の項 1 つずつ。5 章（削った枚と行き先）。
3. 担当の仕様すべて。直前・直後の枚の仕様も読むが、変えない。
4. 構成案の項の「元」に挙がった元の仕様（M・N の枚と、notes に話を移した枚は必ず。S の枚は notes を比べるとき）。

## 確かめること（問題があれば、担当分を Edit で直す）
a. 構成案の項どおりか: 題、面の変更、部品、式、bridge_in・bridge_out。M・N の枚は、項に書いた部品が過不足なく入っているか。
b. notes: 最初の 1 文が bridge_in からの橋渡し、最後の 1 文が bridge_out の投げかけになっているか。「前回」「次回」「第7回」「第8回」など、2 回に分かれていたときの言い方が残っていないか（残してよいのは、演習・宿題の「答え合わせは次回の最初」、78-01・78-02 の「前回までに」、78-73 の次回の予告、ほかの回（第2・3・4・5・6・9回）への参照）。同じ授業の中の参照（「2 節で」「さきほど」「このあと 5 節で」）が、統合版の並び（構成案 2 章の表）で正しいか。削った枚の話を notes に移すと項に書いてある枚で、その話が入っているか。まだ出てきていない言葉を、説明なしに使っていないか（統合で順番が変わった所）。150〜350 字か。
c. 数値と式を自分で検算する（野帳の和と差、杭打ち法、標尺補正、許容範囲、配分、両差、三角水準、H = h − N のうち担当範囲にあるもの）。元の仕様と桁・符号・単位が同じか。
d. 面の文字: 指針の字数・書かない言葉・文体。呼び名（演習 1・2、宿題 1・2。「問 1」「問 2」は使わない）。色の意味（指針 4.1）。
e. 題だけを担当範囲で順に読んで、筋が通るか。bridge_out の問いに、次の枚の題が答えているか。
好みの言い換えはしない。直すのは、誤り・決まり違反・つながりの切れ・表記の食い違いだけ。種別 S の枚の面は、構成案が「面の変更」とした項目以外は変えない（変えると check_merged.py が ERROR を出す）。bridge_in・bridge_out は構成案の文のまま（構成案の文そのものに問題があると考えたら、直さずに返答に書く）。

## 確かめのコマンド（直したあと、担当分が ERROR 0 になること）
python scripts/deck_v2/validate_specs.py ${files(B.ids)}
python scripts/deck_v2/check_merged.py --only ${B.ids.join(',')}
python scripts/deck_v2/dump_specs.py "${DECK}" --mode face --from ${B.ids[0]} --to ${B.ids[B.ids.length - 1]}
（3 つ目は、題と面を通して読むための一覧。--mode notes で notes の全文も出せる）

## 返答
箇条書きで短く: (1) 直した点（id ごとに 1 行）、(2) 直せなかった点・統括に判断してほしい点（構成案そのものの問題を含む）、(3) 残した WARN と理由。問題がなければ「問題なし」。`

const printPrompt = `あなたは測量学「水準測量（第7回・第8回を 90 分 1 コマにまとめた統合版）」の演習プリントを組み直す担当です。
作業ディレクトリは Surveying/（今の作業ディレクトリ。以下の経路はここからの相対）。git の操作はしない。人名・連絡先・利用者名を含む絶対経路を書かない。

## 背景
元は 2 回分のプリント（各回 2 問、25 分）がある。統合版の授業では、講義の途中に演習を 2 回（各 9 分）はさみ、残る 2 問を宿題にする。
- 演習 1 = 第7回の問1（器高式の野帳）。授業内 9 分。
- 演習 2 = 第8回の問 1（環閉合差を配分する）。授業内 9 分。
- 宿題 1 = 第7回の問2（標尺補正）。
- 宿題 2 = 第8回の問 2（高低角から標高を求める）。
構成は notes/session07_08_merged_20261203/outline_78.md の 1〜2 章を読んで確かめる。

## 読むもの
materials/exercises/第07回_水準測量I/exercise.md と exercise_answers.md、materials/exercises/第08回_水準測量IIと間接水準測量/exercise.md と exercise_answers.md。

## 書くもの（この 2 ファイルだけ）
1. materials/exercises/第07-08回_水準測量_統合90分/exercise.md — 題は「水準測量（第7・8回 統合 90 分）— 演習と宿題」。冒頭に、演習 1・2 は授業内に各 9 分、宿題 1・2 は持ち帰りで答え合わせは次回の最初、関数電卓を使う、桁の書き方（元の 2 枚の指定をまとめる）を短く書く。順は 演習 1、演習 2、（改ページ）、宿題 1、宿題 2。演習 1 と演習 2 の間、宿題 1 と宿題 2 の間にも、元と同じ書き方の改ページを入れる。
2. materials/exercises/第07-08回_水準測量_統合90分/exercise_answers.md — 同じ順で 4 問の解答。

## 決まり
- 問題文・与える値・表・解答欄・式・解答の途中式・採点で見るところは、元のまま写す。新しい数値や設問を作らない。数値を 1 つも変えない。
- 変えるのは、見出しと呼び名（問1 → 演習 1、問 2 → 宿題 2 など。本文や解答の中で「問1」「問 2」と呼んでいる所も直す）、冒頭の案内、改ページの位置だけ。設問の番号 (1)(2) はそのまま。
- 「第7回」「第8回」「前回」と呼んでいる所があれば、統合版の呼び名に直す。
- 書式（数式の書き方、表、改ページの HTML）は元のファイルに合わせる。

## 確かめ
書いたあと、元の 4 ファイルに出てくる数値（小数や度分秒を含む数字の並び）が、新しい 2 ファイルに全部そのまま残っていることを、短い確認コードをその場で実行して確かめる（確認コードはファイルに残さない）。

## 返答
最後のメッセージは 2〜5 行。書いたファイル、数値の確認の結果、元のプリントで気づいた問題（あれば）。`

const buildPrompt = `あなたは測量学「水準測量（第7回・第8回を 90 分 1 コマにまとめた統合版）」のスライドの組み立て係です。仕様 JSON（77 枚）は書き手と査読者が仕上げてあります。あなたは数式画像を作り、pptx を組み立て、PDF と PNG に書き出します。

${COMMON.replace('pptx の組み立てもしない。', '')}
- デッキ: ${DECK}/（spec/deck.json、spec/slides/、assets/figures/、assets/formulas/）
- 道具: scripts/deck_v2/（validate_specs.py、check_merged.py、check_session07_08.py、render_formulas.mjs、prune_formulas.py、build_deck.py、pptx_export_safe.ps1）。使い方は各ファイルの冒頭と、materials/slides/第07回_水準測量I/README.md の「作り直し方」、notes/session07_08_20261203/README.md の「仕組み」を読む。

## 手順（順に。止まったら原因を調べて直す）
1. 検査: python scripts/deck_v2/validate_specs.py "${DECK}/spec/slides" と python scripts/deck_v2/check_merged.py と python scripts/deck_v2/check_session07_08.py。ERROR 0・FAIL 0 を確かめる（残っていたら、構成案 ${OUTLINE} の項に照らして仕様を直す）。WARN は一覧を報告に書く。
2. 数式画像: node scripts/deck_v2/render_formulas.mjs --deck "${DECK}"（元の 2 回から写した画像と manifest が既に assets/formulas/ にある。新しい式・変えた式の分が作られることを確かめる）。続けて python scripts/deck_v2/prune_formulas.py --deck "${DECK}" --apply で、使わない画像を消す。
3. 組み立て: python scripts/deck_v2/build_deck.py --deck "${DECK}" --strict。77 枚、欠けている図 0、欠けている数式 0、「文字あふれ・はみ出しのおそれ」0 になるまで直す。
   - おそれが出た枚は仕様を直す。直し方の優先順: (1) lead を notes へ移す、(2) 凡例の行を減らす・短くする、(3) 長い式を等号の位置で 2 行に組む、(4) bullets を減らす。面から削った話は notes に残す。
   - 種別 S の枚（notes/session07_08_merged_20261203/base_map.json）は、changed に挙がった項目だけ変えてよい。それで収まらないときは、直さずに報告する。
   - 直したら手順 1 の検査をやり直す。直した枚と内容を報告に書く。
4. 書き出し: 先に空きメモリを見る（PowerShell で (Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1MB）。数値を報告に書く。次を前面で実行する（バックグラウンドにしない）。
   powershell -ExecutionPolicy Bypass -File scripts/deck_v2/pptx_export_safe.ps1 -Pptx "${DECK}/slides.pptx"
   出来上がり: ${DECK}/slides.pdf と ${DECK}/preview/slide_001.png〜slide_077.png。失敗したら原因を見て 1 回だけやり直し、それでもだめなら止めて報告する。開いている PowerPoint を終了させない。PowerPoint を手で操作しない。
5. 並べ画像: ../.claude/skills/spec-driven-production/scripts/contact_sheet.py（冒頭の使い方を読む）で、preview の 77 枚を 2×2（4 枚ずつ）に並べた確認用の画像を notes/session07_08_merged_20261203/sheets/ に作る。
6. 自分でも、並べ画像を 5 枚ほど（表・式と図が並ぶ枚・合わせた枚 78-31、78-49、78-54、78-59、78-66、78-67 を含むもの）Read で見て、切れ・重なり・極端に小さい字が無いかを確かめる。見つけたら手順 3 に戻って直す。

## 返答
箇条書きで短く: (1) 検査の結果（ERROR・WARN・FAIL の件数と WARN の中身）、(2) 新しく作った数式画像の数と、消した画像の数、(3) 組み立ての結果（枚数、欠け、おそれ）と、仕様を直した枚・内容、(4) 書き出しの結果（PDF の枚数、PNG の枚数、空きメモリ、pptx の大きさ）、(5) 並べ画像で気づいた点、(6) 直せなかった点。`

phase('Write')
const writeThunks = GROUPS.map(G => () =>
  agent(writerPrompt(G), { label: 'write:' + G.g + ' ' + G.ids[0] + '〜', phase: 'Write', model: G.model }))
writeThunks.push(() => agent(printPrompt, { label: 'print:演習プリント', phase: 'Write', model: 'sonnet' }))
const written = await parallel(writeThunks)
const nOk = written.slice(0, GROUPS.length).filter(Boolean).length
log('書き手 ' + nOk + '/' + GROUPS.length + ' 組が完了。査読へ')

phase('Review')
const reviews = await parallel(BLOCKS.map(B => () =>
  agent(reviewPrompt(B), { label: 'review:' + B.r + ' ' + B.ids[0] + '〜' + B.ids[B.ids.length - 1], phase: 'Review', model: 'opus' })))
log('査読 ' + reviews.filter(Boolean).length + '/' + BLOCKS.length + ' が完了。組み立てへ')

phase('Build')
const build = await agent(buildPrompt, { label: 'build:組み立てと書き出し', phase: 'Build', model: 'opus' })

return {
  writers: GROUPS.map((G, i) => ({ g: G.g, ids: G.ids, model: G.model, result: written[i] })),
  print: written[GROUPS.length],
  reviews: BLOCKS.map((B, i) => ({ r: B.r, range: B.ids[0] + '〜' + B.ids[B.ids.length - 1], result: reviews[i] })),
  build,
}
