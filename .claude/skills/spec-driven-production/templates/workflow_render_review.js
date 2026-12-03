export const meta = {
  name: 'render-review',
  description: '書き出した出来上がりの画像と仕様を、数単位ずつ見比べて点検する（読むだけ。どのファイルも変えない）',
  whenToUse: '全部を書き出したあと、全数を画像で点検するとき（spec-driven-production の段階 8）',
  phases: [{ title: 'Review', detail: '数単位 1 組。画像・仕様・前後のつながりを見る' }],
}

// 使い方: Workflow({ scriptPath: '<このファイル>', args: { ... } })。
// args（* は必須）
//   product *     何を点検するか。例 '学部向け 90 分講義のスライド'
//   reader        読み手。例 '初めて学ぶ学部生'（既定 '初めて読む人'）
//   unit_name     単位の呼び名（既定 '単位'）
//   workdir       作業ディレクトリの呼び名（既定 '今の作業ディレクトリ'）
//   guideline *   指針の経路
//   complaints    作り手の反省点（文字列の配列）。これを直すための成果物だと点検役に伝える
//   viewpoints    見るところ [{ key, text }]。省くと下の既定（A〜G）
//   size_note     画像の縮尺と字の大きさの目安。例 '画像は幅 1600 px（1 pt ≒ 1.67 px）。本文 28 pt ≒ 45 px …'
//   not_findings  仕様どおりなので指摘しないもの（文字列の配列）
//   chunks *      [{ label?, units: [{ id, page?, image, spec? }], prev?: { id, title?, spec? }, next?: { id, title?, spec? } }]
//                 scripts/make_review_chunks.py で作れる
//   model / effort  省くと統括と同じ（点検は 1 つ下の機種で足りることが多い）

const A = typeof args === 'string' ? JSON.parse(args) : (Array.isArray(args) ? { chunks: args } : (args || {}))
const lack = ['product', 'guideline', 'chunks'].filter(k => A[k] === undefined || A[k] === null || A[k] === '')
if (lack.length) throw new Error(`args に足りない項目: ${lack.join(', ')}`)
if (!Array.isArray(A.chunks) || !A.chunks.length) throw new Error('args.chunks は組の配列にする')

const unit = A.unit_name || '単位'
const reader = A.reader || '初めて読む人'
const workdir = A.workdir || '今の作業ディレクトリ'

const VIEWPOINTS = A.viewpoints || [
  { key: 'A', text: '崩れ: 文字や図が枠・ページからはみ出す、重なる、切れる。図の中の文字どうし・文字と線の重なりも見る。' },
  { key: 'B', text: '字の大きさ: 本文や図の中の文字が、指針の最小より明らかに小さい。' },
  { key: 'C', text: '式・数値: 出来上がりの式や数値が仕様と同じか。検算して合うか。記号・添え字・単位の誤りがないか。' },
  { key: 'D', text: '図: 仕様の依頼文・ラベルと合っているか。色の意味が指針どおりか。' },
  { key: 'E', text: '言葉: 意味のない文、指針の「書かない言葉」、誤字、単位の抜け、同じ組の中での数値・記号・言い回しの食い違い。' },
  { key: 'F', text: `つながり: 題がその${unit}の結論になっているか。前の${unit}が渡した問いに答えているか。次へ渡す問いに、次の${unit}の題が答えているか。` },
  { key: 'G', text: `分かりやすさ: 詰め込みすぎ、説明の飛び、大きな空き。${reader}が、その${unit}だけ見て言いたいことが分かるか。` },
]
const KEYS = VIEWPOINTS.map(v => v.key)

const SCHEMA = {
  type: 'object',
  properties: {
    units: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          id: { type: 'string' },
          ok: { type: 'boolean' },
          findings: {
            type: 'array',
            items: {
              type: 'object',
              properties: {
                severity: { type: 'string', enum: ['high', 'mid', 'low'] },
                category: { type: 'string', enum: KEYS },
                what: { type: 'string' },
                fix: { type: 'string' },
              },
              required: ['severity', 'category', 'what', 'fix'],
            },
          },
        },
        required: ['id', 'ok', 'findings'],
      },
    },
  },
  required: ['units'],
}

const bullets = list => (list || []).map(x => `- ${x}`).join('\n')
const section = (title, body) => (body ? `\n## ${title}\n\n${body}\n` : '')
const where = u => (u.page === undefined ? '' : `（${u.page} 番目）`)

function neighbor(n, word, what) {
  if (!n) return `${word}の${unit}は無い。`
  const title = n.title ? `、題「${n.title}」` : ''
  const read = n.spec ? `仕様 \`${n.spec}\` の${what}だけ読む。` : ''
  return `${word}の${unit}は ${n.id}${where(n)}${title}。${read}`
}

function buildPrompt(c) {
  const lines = c.units.map(u =>
    `- ${u.id}${where(u)}: 画像 \`${u.image}\`${u.spec ? `、仕様 \`${u.spec}\`` : ''}`).join('\n')
  return `あなたは「${A.product}」の出来上がりを点検する係です。作業ディレクトリは ${workdir}（経路はここからの相対）。**読むだけで、どのファイルも書き換えない・作らない。**

## 点検する ${c.units.length} ${unit}

${lines}

${neighbor(c.prev, '前', '題と、次へ渡す問い')}
${neighbor(c.next, '次', '題')}

## 先に読むもの

- 指針 \`${A.guideline}\`（字数の上限、書かない言葉、色の意味、つながりの決まり）
- 各${unit}の画像（Read で開いて実際に見る）と仕様
${section('作り手の反省点（これを直すための成果物）', (A.complaints || []).map((x, i) => `${i + 1}. ${x}`).join('\n'))}
## 見るところ

${VIEWPOINTS.map(v => `- ${v.key} ${v.text}`).join('\n')}
${A.size_note ? `\n字の大きさの目安: ${A.size_note}\n` : ''}${section('仕様どおりなので、指摘しないもの', bullets(A.not_findings))}
## 報告の決まり

- ${c.units.length} ${unit}すべてについて 1 件ずつ返す。問題が無ければ ok: true、findings は空。
- 好みの言い換えは挙げない。直さないと${reader}が誤解する・読めない・つながりが切れるものだけ挙げる。
- severity: high = 誤り（数値・式・事実の間違い、文字の切れ・重なりで読めない）、mid = 分かりにくい・つながりが切れている・字が明らかに小さい、low = 直すとよくなる小さな点。
- category は ${KEYS.join('・')} のどれか 1 つ。
- what は、どこの何がどうなっているかを具体的に（例:「図の右上の『0.947 m』が線に重なって読めない」）。
- fix は、仕様のどの項目をどう直すか、または部品をどう作り直すかを具体的に。
- 実際に画像を見て確かめたことだけを書く。推測で挙げない。`
}

const label = c => c.label || `${c.units[0].id}〜${c.units[c.units.length - 1].id}`
const opts = c => {
  const o = { label: `review ${label(c)}`, phase: 'Review', schema: SCHEMA }
  if (A.model) o.model = A.model
  if (A.effort) o.effort = A.effort
  return o
}

phase('Review')
const results = await pipeline(A.chunks, c => agent(buildPrompt(c), opts(c)))

const missing = A.chunks.filter((c, i) => !results[i]).map(label)
if (missing.length) log(`結果が返らなかった組（点検できていない）: ${missing.join(' / ')}`)
const flat = results.filter(Boolean).flatMap(r => r.units || [])
const withFindings = flat.filter(u => u.findings && u.findings.length)
const counts = { high: 0, mid: 0, low: 0 }
for (const u of withFindings) for (const f of u.findings) counts[f.severity] = (counts[f.severity] || 0) + 1
log(`点検 ${flat.length} ${unit}、指摘あり ${withFindings.length} ${unit}（高 ${counts.high}・中 ${counts.mid}・低 ${counts.low}）`)
return { reviewed: flat.length, missing, counts, units: withFindings }
