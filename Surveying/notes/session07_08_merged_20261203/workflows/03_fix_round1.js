export const meta = {
  name: 'merge-leveling-fix-round1',
  description: '統合版の全数点検で採った直しを仕様へ入れ（Sonnet 4 体）、作り直して書き出す（Opus 1 体）',
  phases: [
    { title: 'Fix', detail: '仕分けの表 A の直しを、枚の範囲ごとに仕様へ入れる' },
    { title: 'Build', detail: '検査・数式画像・pptx・PDF・PNG・並べ画像' },
  ],
}

const DECK = 'materials/slides/第07-08回_水準測量_統合90分'
const REC = 'notes/session07_08_merged_20261203/review_round1.md'
const OUTLINE = 'notes/session07_08_merged_20261203/outline_78.md'
const GUIDE = 'materials/slides/_guidelines/slide_guidelines_v2.md'

const SETS = [
  { k: 'F1', ids: ['78-01', '78-03', '78-04', '78-08', '78-09', '78-11', '78-12', '78-13', '78-14', '78-15', '78-17'] },
  { k: 'F2', ids: ['78-27', '78-31', '78-35', '78-39', '78-40', '78-41'] },
  { k: 'F3', ids: ['78-45', '78-46', '78-47', '78-48', '78-54', '78-57', '78-59'] },
  { k: 'F4', ids: ['78-61', '78-64', '78-67', '78-68', '78-69', '78-73', '78-77'] },
]
const files = ids => ids.map(id => '"' + DECK + '/spec/slides/' + id + '.json"').join(' ')

const fixPrompt = S => `あなたは測量学「水準測量（第7回・第8回を 90 分 1 コマにまとめた統合版）」のスライド仕様の直し係です。担当は ${S.ids.join('、')} の ${S.ids.length} 枚。
作業ディレクトリは Surveying/（今の作業ディレクトリ。経路はここからの相対）。git の操作はしない。pptx の組み立てもしない。変えてよいのは担当の仕様ファイル（${DECK}/spec/slides/78-NN.json）だけ。人名・利用者名を含む絶対経路を、ファイルにも返答にも書かない。

## 読むもの
1. ${REC} の「A. 採った直し」の表と、その上の「決まり」。担当の枚の行が、あなたへの指示。
2. 指針 ${GUIDE}（字数、書かない言葉、notes の決まり、TeX のマクロ）。
3. 担当の仕様ファイル。構成案 ${OUTLINE} の担当の項（題・受・渡・面の変更は、もう直しを反映してある。仕様をこれに合わせる）。

## すること
- 表 A の担当の行を、書いてあるとおりに Edit で仕様へ入れる。「面」の文字列は一字も変えずに入れる（JSON の中の TeX のバックスラッシュは 2 つ重ねる）。
- notes の直しは、表に書いた中身が入るよう自然な話し言葉（です・ます）で直す。notes の最初の 1 文は bridge_in、最後の 1 文は bridge_out に合わせたままにする（bridge を変える枚は、notes の該当の 1 文も合わせる）。150〜350 字（半角は 0.5 字）に収める。
- 表に無い項目・表に無い枚は変えない。新しい数値や主張を足さない。

## 確かめ（ERROR 0 になるまで直す）
python scripts/deck_v2/validate_specs.py ${files(S.ids)}
python scripts/deck_v2/check_merged.py --only ${S.ids.join(',')}
check_merged.py は、構成案の題・受・渡と仕様が同じか、種別 S の枚の面が元の仕様と同じか（対応表で「変えてよい」とした項目を除く）を見る。表 A どおりに入れて ERROR が出たら、表と構成案のどちらと食い違うかを返答に書く（自分の判断で別の文にしない）。

## 返答
最後のメッセージは 1〜4 行。「${S.k} ok」と、直した枚の数、残した WARN と理由、表 A どおりに入れられなかった点（あれば）。`

const buildPrompt = `あなたは測量学「水準測量（第7回・第8回を 90 分 1 コマにまとめた統合版）」のスライドの組み立て係です。全数点検で採った直しが、直し係の手で仕様（77 枚の JSON）へ入ったところです。あなたは検査し、数式画像を足し、pptx を組み立て直し、PDF と PNG に書き出します。
作業ディレクトリは Surveying/（今の作業ディレクトリ。経路はここからの相対）。git の操作はしない。人名・利用者名を含む絶対経路を、ファイルにも返答にも書かない。開いている PowerPoint を終了させない。PowerPoint を手で操作しない。

- デッキ: ${DECK}/（spec/deck.json、spec/slides/、assets/）
- 直しの記録: ${REC}（「A. 採った直し」の表と、その下の「組み立てたあとに確かめること」を読む）
- 構成案: ${OUTLINE}、対応表: notes/session07_08_merged_20261203/base_map.json、指針: ${GUIDE}
- 道具: scripts/deck_v2/（validate_specs.py、check_merged.py、check_session07_08.py、render_formulas.mjs、prune_formulas.py、build_deck.py、pptx_export_safe.ps1）。使い方は各ファイルの冒頭と ${DECK}/README.md の「作り直し方」。

## 手順
1. 表 A の直しが仕様に入っているかを、枚ごとに突き合わせる（面の文字列は表と一字違わないこと）。入っていない・違っている所は、表のとおりに自分で直す。
2. 検査: python scripts/deck_v2/validate_specs.py "${DECK}/spec/slides"、python scripts/deck_v2/check_merged.py、python scripts/deck_v2/check_session07_08.py。ERROR 0・FAIL 0 にする。
3. 数式画像: node scripts/deck_v2/render_formulas.mjs --deck "${DECK}"、続けて python scripts/deck_v2/prune_formulas.py --deck "${DECK}" --apply。
4. 組み立て: python scripts/deck_v2/build_deck.py --deck "${DECK}" --strict。77 枚、欠け 0、「文字あふれ・はみ出しのおそれ」0 にする。
5. 記録の「組み立てたあとに確かめること」の 4 項目を確かめ、書いてあるとおりに対処する。
   - 78-46 の主役の式の縮尺は、build_deck.py の formula の組み方（縮尺を決めている所）を読んで、小さな確認コードをその場で実行して数値で出す（ファイルには残さない）。0.85 に届かなければ bullets の 1 行目を外し、base_map.json の 78-46 の changed を ["legend", "bullets"] にする。
   - 78-64 の lead、78-68 の表のセルを元に戻したときは、構成案の該当の「面の変更」の行を消し、base_map.json の changed からその項目を外す（78-64 は []、78-68 は []）。
   - 対処で仕様を変えたら、2〜4 をやり直す。
6. 書き出し: 先に空きメモリ（PowerShell: (Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1MB）を見て報告に書く。次を前面で実行する（バックグラウンドにしない）。
   powershell -ExecutionPolicy Bypass -File scripts/deck_v2/pptx_export_safe.ps1 -Pptx "${DECK}/slides.pptx"
   slides.pdf が 77 ページ、preview/slide_001.png〜slide_077.png の 77 枚が、今回の時刻で出来ていることを確かめる。失敗したら原因を見て 1 回だけやり直し、だめなら止めて報告する。
7. 並べ画像: ../.claude/skills/spec-driven-production/scripts/contact_sheet.py で、preview の 77 枚を 2×2 に並べ、notes/session07_08_merged_20261203/sheets/ を作り直す（古い sheet_*.png は置き換える）。
8. 直した枚の画像（preview の該当の PNG を 1 枚ずつ Read）を見て確かめる: 78-01、78-04、78-08、78-09、78-11、78-12、78-31、78-39、78-41、78-46、78-48、78-54、78-57、78-59、78-64、78-68、78-69、78-73。文字の切れ・重なり・語の途中の折り返し・極端に小さい字・帯との重なりが無いこと。78-68 に「次の問い」の帯が出ていること。問題があれば仕様を直して 2〜7 をやり直す（種別 S の枚は base_map.json の changed に挙がった項目だけ変えられる）。

## 返答
箇条書きで短く: (1) 検査の結果（ERROR・WARN・FAIL の件数）、(2) 新しく作った数式画像・消した画像の数、(3) 組み立ての結果と、5・8 で自分が変えた点（枚・項目・理由）、78-46 の式の縮尺、(4) 書き出しの結果（PDF のページ数、PNG の枚数、空きメモリ、pptx の大きさ）、(5) 画像で見て気づいた点、(6) 直せなかった点。`

phase('Fix')
const fixed = await parallel(SETS.map(S => () =>
  agent(fixPrompt(S), { label: 'fix:' + S.k + ' ' + S.ids[0] + '〜' + S.ids[S.ids.length - 1], phase: 'Fix', model: 'sonnet' })))
log('直し係 ' + fixed.filter(Boolean).length + '/' + SETS.length + ' が完了。組み立てへ')

phase('Build')
const build = await agent(buildPrompt, { label: 'build:作り直しと書き出し', phase: 'Build', model: 'opus' })
return { fixed: SETS.map((S, i) => ({ k: S.k, result: fixed[i] })), build }
