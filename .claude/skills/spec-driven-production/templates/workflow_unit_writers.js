export const meta = {
  name: 'unit-spec-writers',
  description: '1 単位 1 エージェントで仕様ファイルを書き、組ごとに査読者 1 人が通して確かめて直す',
  whenToUse: '構成案・指針・検査が先に出来ていて、単位ごとの仕様を並列で量産するとき（spec-driven-production の段階 5）',
  phases: [
    { title: 'Write', detail: '1 単位 1 エージェント。自分の 1 ファイルだけを書き、検査を通す' },
    { title: 'Review', detail: '組を通して、つながりと表記のそろいを確かめて直す' },
  ],
}

// 使い方: Workflow({ scriptPath: '<このファイル>', args: { ... } })。1 回の実行 = 1 組（6〜8 単位が目安）。
// args（* は必須）
//   product *    何を作っているか。例 '学部向け講義（第7回 水準測量）のスライド'
//   unit_name    単位の呼び名。例 '枚' '節' '問'（既定 '単位'）
//   workdir      作業ディレクトリの呼び名（相対経路の基準）。例 'Surveying/'（既定 '今の作業ディレクトリ'）
//   guideline *  指針の経路
//   outline *    構成案の経路
//   outline_hint 構成案の中で担当の項を見つける方法。例 '担当の項は「### <id>」の見出しで始まる'
//   spec_dir *   仕様ファイルを置くディレクトリ
//   spec_ext     仕様ファイルの拡張子（既定 'json'）
//   check_cmd *  検査のコマンド（後ろに仕様ファイルの経路を付けて実行する）
//   group *      組の名前。例 'A'
//   units *      [{ id, model? }]。model は難しい単位だけ上の機種にするときに書く
//   context      前後いくつの項を読ませるか（既定 2）
//   writer_rules   その成果物に固有の書き手の決まり（文字列の配列）
//   review_checks  その成果物に固有の査読の観点（文字列の配列）
//   writer_model / writer_effort / reviewer_model / reviewer_effort   省くと統括と同じ
//   skip_review  true なら査読を省く

const A = typeof args === 'string' ? JSON.parse(args) : (args || {})
const lack = ['product', 'guideline', 'outline', 'spec_dir', 'check_cmd', 'group', 'units']
  .filter(k => A[k] === undefined || A[k] === null || A[k] === '')
if (lack.length) throw new Error(`args に足りない項目: ${lack.join(', ')}`)
if (!Array.isArray(A.units) || !A.units.length) throw new Error('args.units は [{ id, model? }] の配列にする')

const unit = A.unit_name || '単位'
const workdir = A.workdir || '今の作業ディレクトリ'
const ext = A.spec_ext || 'json'
const ctx = A.context === undefined ? 2 : A.context
const units = A.units.map(u => (typeof u === 'string' ? { id: u } : u))
const ids = units.map(u => u.id)
const bullets = list => (list || []).map(x => `- ${x}`).join('\n')
const file = id => `${A.spec_dir}/${id}.${ext}`

const writerPrompt = u => `あなたは「${A.product}」の${unit} 1 つ分の仕様ファイルを書く担当です。担当は ${u.id} です。
出来上がりそのものは、別の担当が仕様ファイルから機械で作ります。あなたが作るのは仕様ファイル 1 つだけです。

作業ディレクトリ: ${workdir}（以下の経路はここからの相対）

## 読むもの（これだけ）
1. 指針: ${A.guideline} を全部読む。
2. 構成案: ${A.outline} のうち、(a) 全体に共通する節（使う数値・記号・用語の一覧）、(b) 担当 ${u.id} の項、(c) その前 ${ctx} つ・後 ${ctx} つの項（つながりを知るため）。${A.outline_hint || ''}

## 書くもの
${file(u.id)} を Write で作る。作るのはこの 1 ファイルだけ。ほかのファイルは作らない・変えない。

## 決まり
- 構成案に書いてある題・型・数値・記号・ID はそのまま使う。構成案にない数値・主張・項目を足さない。
- 人の目に触れる面には、指針の字数の上限と「書かない言葉」を守って書く。説明や理由は、指針が決めた置き場所（話す原稿・注など）に書き、面に文章として写さない。
- 前後のつながりの項目は構成案の言葉をそのまま使う（前の${unit}が渡す問いと、この${unit}が受ける問いは同じ文）。
- 図・絵・数式など別の担当が作る部品は、それだけ読んで作れる依頼にする（何が・どこに・どの色で・どの値で）。
- 個人名・連絡先・ホームディレクトリを含む絶対経路は書かない。
${bullets(A.writer_rules)}

## 確かめ
書いたら必ず次を実行し、ERROR が 0 になるまで仕様を直す（WARN は理由があれば残してよい）。
${A.check_cmd} "${file(u.id)}"

## 返答
最後のメッセージは 1〜3 行だけ。「${u.id} ok」、または解決できなかった点・構成案や指針の矛盾に気づいた点を書く。`

const reviewPrompt = `あなたは「${A.product}」の仕様ファイルの査読者です。担当の組は ${A.group}（${ids[0]} 〜 ${ids[ids.length - 1]} の ${ids.length} ${unit}）。
各${unit}の仕様は別々の書き手が書いたので、${unit}どうしのつながりと表記のそろいを、あなたが通して確かめて直します。

作業ディレクトリ: ${workdir}（以下の経路はここからの相対）

## 読むもの
1. 指針: ${A.guideline}（全部）
2. 構成案: ${A.outline} の全体に共通する節と、担当の項（＋担当範囲の直前・直後の 1 つの項）。${A.outline_hint || ''}
3. 仕様: ${A.spec_dir}/<id>.${ext} を担当分すべて（${ids.join(', ')}）。担当範囲の直前・直後のファイルがあれば読むが、それは変更しない。

## 確かめること（問題があれば、担当分の仕様を Edit で直す）
a. つながり: 各${unit}が受ける問いが、直前の${unit}が渡す問いと同じ文か。題がその問いに答えているか。
b. 題・型・数値・記号・ID が構成案どおりか。構成案にない数値・主張・項目が足されていれば削る。
c. 指針の字数・書かない言葉・文体。面に「説明の文章」が残っていれば、指針が決めた置き場所へ移す。
d. 数値と式は自分で検算する。記号・単位・符号・桁が指針どおりか。
e. 別の担当へ渡す部品（図・絵・数式）の依頼が、それだけ読んで作れるか。同じものを指す言葉や色が${unit}によって違っていないか。使い回す部品の ID が一致しているか。
f. 仕様ファイルが欠けている${unit}があれば、構成案から自分で書く。
${bullets(A.review_checks)}

好みの言い換えはしない。直すのは、誤り・決まり違反・つながりの切れ・表記の食い違いだけ。
直したあと、担当分の各ファイルに次を実行して ERROR 0 を確かめる。
${A.check_cmd} "${A.spec_dir}/<id>.${ext}"

## 返答
箇条書きで、(1) 直した点（id ごとに 1 行）、(2) 直せなかった点、構成案や指針そのものに問題があると考える点（あれば）。問題がなければ「問題なし」。`

const opts = (base, model, effort) => {
  const o = { ...base }
  if (model) o.model = model
  if (effort) o.effort = effort
  return o
}

// 査読は組の全員が書き終わってから通して読むので、ここは parallel（全員の完了を待つ）が正しい。
const written = await parallel(units.map(u => () =>
  agent(writerPrompt(u), opts({ label: `write:${u.id}`, phase: 'Write' }, u.model || A.writer_model, A.writer_effort))))
log(`${A.group}: ${written.filter(Boolean).length}/${units.length} ${unit}の書き手が完了`)

const review = A.skip_review ? null : await agent(reviewPrompt,
  opts({ label: `review:${A.group}`, phase: 'Review' }, A.reviewer_model, A.reviewer_effort))

return {
  group: A.group,
  writers: units.map((u, i) => ({ id: u.id, result: written[i] })),
  review,
}
