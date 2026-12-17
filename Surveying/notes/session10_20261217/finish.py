"""演習とその解答、試験の確認問題を改訂する。"""
from refine import edit,root
from astra_revision import revise
revise()
import json
def read(i):
    return json.loads((root/f'10-{i:02}.json').read_text(encoding='utf8'))
def diagram(n,box,brief):
    return dict(id=f'10-{n:02}-fig',box=box,kind='diagram',brief=brief+'図に解答は入れず、学生が自分で位置関係を判断する時間を取る。板書でなぞれる太さの線にし、形を読み取るのに必要な文字だけを置く。寸法と標高の区別が曖昧にならないよう、図と本文の表記を合わせる。')
edit(49,lead='三角形の内部は一様な斜面とする。標高は P が 96 m、Q が 104 m、R が 100 m。',given=[dict(label='水平距離',value='PQ 40 m、PR 30 m、QR 50 m')],figure=diagram(49,'half','直角三角形の左下を P、右下を Q、左上を R とする。辺の長さの比は４対３対５。'),questions=['辺 PQ で 97 m と 102 m の点を P からの距離で示せ','Q からも距離を求め、合計で検算せよ','三角形の中に 102 m の等高線を引け'])
edit(50,lead='プリントの測線 CD を C から D へたどり、等高線との交点と標高点を拾う。',given=[dict(label='横軸',value='１目盛 5 m（水平距離）'),dict(label='縦軸',value='１目盛 0.1 m（標高）')],questions=['表に記入して縦断図を描け','全体と上り区間の勾配を百分率で求めよ','地表の高さだけで水路の流れを決められるか。理由も述べよ'])
edit(51,lead='正誤を判定し、誤りには理由を添える。転位は電子地形図25000の図式で考える。',questions=['総描では川の細かい曲がりを簡略化できる','道路と建物が重なる場合、建物の位置を優先して道路をずらす','縮尺分母が２倍なら、同じ図上面積の実面積も２倍になる'],bridge_out='地図を回しても、谷と尾根を区別できるか')
d=read(52)
d.pop('table')
d.update(layout='figure_side',title='試験対策　この張り出しは谷か、尾根か',bullets=['高いのは左右のどちらか','線はどちらに張り出すか','根拠を一言で説明する'],figure=diagram(52,'side','茶色の等高線が右へ張り出す。左から順に 90、100、110 m。矢印を描かない。'),notes='図を見て、谷か尾根か、手元に書いてください。隣の人に理由を一言で伝えてみましょう。まず、左から右へ標高を読んでみます。90、100、110 m と増えますから、高いのは右です。等高線の中央は、その高い方へ張り出していますね。したがって答えは谷です。図の上と下から中央へ向かうと、同じ左右位置でも標高が下がります。'+d['notes'])
(root/'10-52.json').write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
edit(55,title='演習１　P から 5 m と 30 m に印を付ける',result=dict(text='102 m の線は P から 30 m の点と QR の中点を結ぶ'),formulas=[dict(size='M',tex=t) for t in [r'x_{97}=40\U{m}\times\dfrac{97-96}{104-96}=5\U{m}',r'x_{102}=40\U{m}\times\dfrac{102-96}{104-96}=30\U{m}',r'(5+35)\U{m}=(30+10)\U{m}=40\U{m}']])
edit(56,title='演習２　上り区間は 50〜75 m',lead='全体は −2 %、50〜75 m は ＋2.4 %。流れの判定には水路底高や水位が必要')
edit(57,title='演習３　道路と建物では道路の位置を優先する',table=dict(columns=['設問','正誤','理由'],rows=[['総描','正','細部を簡略化'],['転位','誤','道路の位置を優先'],['面積','誤','実面積は４倍']],align=['c']*3))
edit(56,notes=read(56)['notes']+'横軸でそれぞれの区間の長さを読み直して、分母に使った距離を確かめましょう。')
edit(46,bullets=['基盤地図情報の 5 m・10 m 格子','高さの精度は作成方法による','小さな逆勾配は現地で測る'])
for i in range(2,58):
    edit(i,bridge_in=read(i-1)['bridge_out'])

d=read(49)
for key in ['questions','lead','given']:
    del d[key]
d.update(layout='figure_side',bullets=['PQ 上の 97 m と 102 m を内挿','P と Q の両側から距離を検算','面内に 102 m の等高線を引く'])
d['figure'].update(box='side',brief='P が 96 m、Q が 104 m、R が 100 m。水平距離は PQ 40 m、PR 30 m、QR 50 m。P を直角とし、標高は青、辺の長さは黒で示す。学生の作図用に頂点と辺だけを描く。三角形内は平面を仮定し、等高線を引かせる。比較する２点の標高と水平距離を読み取れる位置に置く。')
(root/'10-49.json').write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
edit(38,bullets=['電子基準点と三角点が最優先','道路、建物、行政界の順に優先','建物を道路の同じ側でずらす'])
edit(25,lead='緑の測線を A から B へたどる。図をクリックすると中央部を拡大')
edit(51,given=[dict(label='判定の根拠',value='形・位置関係・面積の倍率')])
