export const meta = {
  name: 'render-review-78',
  description: '統合版 77 枚の書き出し画像と仕様を、6 枚ずつ Sonnet 13 体で見比べて点検する（読むだけ。どのファイルも変えない）',
  phases: [{ title: 'Review', detail: '6 枚 1 組。画像・仕様・前後のつながりを見る' }],
}

const DECK = 'materials/slides/第07-08回_水準測量_統合90分'
const ids = []
for (let i = 1; i <= 77; i++) ids.push('78-' + String(i).padStart(2, '0'))
const unit = id => {
  const n = Number(id.slice(3))
  return { id, page: n, image: DECK + '/preview/slide_' + String(n).padStart(3, '0') + '.png', spec: DECK + '/spec/slides/' + id + '.json' }
}
const SIZE = 6
const chunks = []
for (let i = 0; i < ids.length; i += SIZE) {
  const part = ids.slice(i, i + SIZE)
  const c = { label: part[0] + '〜' + part[part.length - 1], units: part.map(unit) }
  if (i > 0) { const p = unit(ids[i - 1]); c.prev = { id: p.id, page: p.page, spec: p.spec } }
  if (i + SIZE < ids.length) { const x = unit(ids[i + SIZE]); c.next = { id: x.id, page: x.page, spec: x.spec } }
  chunks.push(c)
}

const A = {
  product: '学部向け測量学「水準測量」90 分 1 コマの講義スライド（第7回・第8回の 2 回分を 1 回にまとめた統合版、77 枚）',
  reader: '水準測量を初めて学ぶ学部生',
  unit_name: '枚',
  workdir: 'Surveying/（今の作業ディレクトリ）',
  guideline: 'materials/slides/_guidelines/slide_guidelines_v2.md',
  complaints: [
    '小さい字が羅列されていて読めない',
    '意味のない文（中身のない前置き・まとめ）がある',
    '枚と枚のつながりが分からない',
    '数式が小さい・ただの文字で見栄えが悪い',
  ],
  size_note: '画像は幅 1600 px（スライド 13.333 in。1 pt ≒ 1.67 px）。題 34 pt ≒ 57 px、本文 28 pt ≒ 47 px、最小 20 pt ≒ 33 px（節名タグ・フッター・ページ番号だけ 12〜14 pt）。図の中の文字は 18 pt ≒ 30 px 以上が目安。',
  not_findings: [
    'この統合版は、元の第7回・第8回の枚を写して並べ直したもの。図は元の回の図（PNG）をそのまま使い回していて、描き直さない。図の中の言葉づかいは指摘しない（読めないほど小さい・切れている・この枚の題や式と食い違う、のどれかなら挙げる）。',
    '演習と宿題の枚（78-23、78-50、78-71、78-72）と、まとめ（78-73）、付録（78-74〜78-77）には「次の問い」の帯が無いことがある（渡す言葉が問いの形でないとき、帯は出ない決まり）。',
    '付録（78-74〜78-77）は次回の授業の導入で使う答え。78-73 から 78-74 へは、つながりが切れていてよい。',
    '「答え合わせは次回の最初」は決めたこと。演習は授業内に 2 回（78-23、78-50）、宿題は 2 問（78-71、78-72）。',
    '表紙とフッターの「第7・8回」は仕様どおり。',
    '色の意味は指針 4.1 のとおり（青 = 既知・後視、橙 = 求める・前視、緑 = 水平な基準・器高、赤紫 = 誤差・補正）。ジオイドの節（78-63〜78-68）だけ h 青・N 橙・H 緑。',
    '78-46・78-54・78-59 に lead が無いのは、収まらないので話す原稿（notes）へ移したため。78-59 の凡例には、このあと「高低角（仰角 +、俯角 −）」を足す予定。',
    'notes（話す原稿）は画像に出ない。notes の言い回しの好みは挙げない（誤り・前後の枚と食い違う説明・まだ出てきていない言葉を説明なしに使っている、は挙げる）。',
    '78-35 の表のセル 2 つが 11 字（上限 10 字）なのは、元の枚のままなので可。1 行に収まっていなければ挙げる。',
  ],
  chunks,
  model: 'sonnet',
}

phase('Review')
const out = await workflow({ scriptPath: '~/.claude/skills/spec-driven-production/templates/workflow_render_review.js' }, A)
return out
