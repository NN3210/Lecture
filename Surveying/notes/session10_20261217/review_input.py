"""完成したスライドと対になる１枚仕様から匿名の査読用テキストを抽出する。"""
from zipfile import ZipFile
from pathlib import Path
import json
from lxml import etree
base=Path(__file__).parent
deck=Path('materials/slides/第10回_地形測量・地図編集・GIS')
out=['''大学農業農村工学の測量学担当として、日本語で次の第10回初稿の批判的な査読をしてください。専門的な必要十分性、授業で初学者が自力で問題を解けるか、誤概念や抜け、削る箇所を優先。細かな見栄えの批判は不要です。講義90分は導入5分、講義55分、演習25分、まとめ5分。第9回の答え合わせを冒頭に置き、今回の解答は次回に投影。前回までに座標・TS・水準測量・GNSSを履修済みです。具体的な修正を優先順に、スライド番号、指摘の根拠と改善案、最後に総合判定を2000字以内で。人名や個人情報は書かないでください。
以下は本番PowerPointの投影テキスト・数式・図の説明です。画像の細かな配置は対象外。扉の後の問いは次のページで答えます。読み上げ原稿は別途作成中なので、画面の構成と演習を中心に判定してください。
25〜28は測線上で標高104,103,102.5,103,103.5mと変化し、20,60m地点で同じ103m等高線と交差。演習２の配布用図は距離0,20,40,60,80,100m の順に標高102.5,102,101.25,101.75,101,100.5m。102,101は等高線で他は標高点。25→26はズーム。
授業計画''', Path('materials/lecture_plan_13.md').read_text(encoding='utf8').split('### 第 10 回')[1].split('### 第 11 回')[0]]
with ZipFile(deck/'slides.pptx') as z:
 for i in range(1,58):
    tree=etree.fromstring(z.read('ppt/slides/slide%d.xml'%i))
    txt=' '.join(tree.xpath('//*[local-name()="t"]/text()'))
    d=json.loads((deck/'spec/slides'/f'10-{i:02}.json').read_text(encoding='utf8'))
    out.append(f'{i:02} '+txt+' '+d.get('figure',{}).get('brief','').split('。')[0]+' '+' '.join(m['tex'] for m in d.get('formulas',[])))
(base/'scratch'/'review_input.txt').write_text('\n'.join(out),encoding='utf8')
