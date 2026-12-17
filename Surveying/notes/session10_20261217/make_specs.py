"""設計表と発表原稿を1枚ずつの仕様に変換する。査読後は spec が正本。"""
import json
from pathlib import Path
base = Path(__file__).parent
deck = Path('materials/slides/第10回_地形測量・地図編集・GIS')
out = deck / 'spec' / 'slides'
out.mkdir(parents=True, exist_ok=True)
def put(p,d):
    p.write_text(json.dumps(d,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
def eq(tex,size='M'):
    return dict(tex=tex,size=size)
def pair(a):
    return [dict(head=p.split(',')[0], body=p.split(',')[1]) for p in a.split(';')]
def fig(box,desc):
    ill=box in ('door','cover')
    brief=desc+'。地形測量を扱う農業農村工学の学部講義用。'+('地形と農地が静かに連続する構図で、白地に青・緑・橙・土色を使う。文字は入れない。' if ill else '前後の図と記号・配色をそろえる。地表の形、測点の位置、ラベルが指す対象が重ならず読み取れるように配置し、比較する量以外の装飾を省く。実地の地形と誤解されないよう、線と文字を使った模式図で示す。')
    return dict(id=sid+'-fig',box=box,kind='illustration' if ill else 'diagram',brief=brief)
layout=dict(C='cover',A='answer',T='table',S='statement',D='section',F='figure_side',M='formula',W='figure',E='exercise',R='summary',P='steps')
order=[]
prev=''
for row in (base/'outline.txt').read_text(encoding='utf8').splitlines():
    num,sec,title,q,k,a,b,c,*_= (row+'|||').split('|')
    sid='10-'+num
    order.append(sid)
    text=base/'text'/(num+'.txt')
    d=dict(id=sid,session=10,section_no=int(sec),layout=layout[k],title=title,bridge_out=q,notes=text.read_text(encoding='utf-8-sig').strip() if text.exists() else '')
    if prev:d['bridge_in']=prev
    prev=q
    if k=='C':d.update(subtitle=a+'\n測量学 第10回',figure=fig('cover','川と農地を横切る測線'))
    if k=='D':d.update(figure=fig('door',a))
    if k=='A':d.update(result=dict(text=a),formulas=[eq(t) for t in b.split(';')])
    if k=='T':
        h,*rs=[r.split(',') for r in a.split(';')]
        d.update(table=dict(columns=h,rows=rs,align=['c']*len(h)))
        if b:d['lead']=b
    if k=='S':d.update(lead=a,bullets=b.split(';'))
    if k=='F':d.update(figure=fig('side',b),bullets=a.split(';'))
    if k=='W':d.update(figure=fig('wide',b),lead=a)
    if k=='M':
        d['formulas']=[eq(t,'M' if ';' in a else 'L') for t in a.split(';')]
        if b:d['legend']=[dict(tex=p.rsplit(',',1)[0],text=p.rsplit(',',1)[1]) for p in b.split(';')]
        if c:d['lead']=c
    if k=='P':d.update(steps=pair(a))
    if k=='R':d.update(points=pair(a))
    if k=='E':d.update(lead=a,questions=b.split(';'))
    put(out/(sid+'.json'),d)
sections=[dict(no=i,name=n,chip=ch) for i,n,ch in [(0,'導入',None),(1,'地形測量','測る'),(2,'等高線','結ぶ'),(3,'縦断と横断','断面を描く'),(4,'地図編集','編集する'),(5,'投影と GIS','重ねる'),(90,'演習','演習'),(91,'まとめ',None),(99,'演習の答え',None)]]
put(out.parent/'deck.json',dict(session=10,title='地形測量・地図編集・GIS',subtitle='測量学 第10回',footer='測量学 第10回　地形測量・地図編集・GIS',sections=sections,order=order,rules=dict(notes_script=True,notes_bridge_lines=False,labels_max=6,notes_soft=[200,480],notes_hard=[130,640],notes_short_layouts=['section','cover','exercise','answer'],notes_short_soft=[130,360],notes_short_hard=[100,490])))
