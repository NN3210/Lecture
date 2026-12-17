"""初稿を読んで判明した改行・組版・講義上の課題を仕様へ反映する。"""
import json
from pathlib import Path
root=Path("materials/slides/第10回_地形測量・地図編集・GIS/spec/slides")
def edit(n,**kw):
    p=root/f'10-{n:02}.json'
    d=json.loads(p.read_text(encoding="utf8"))
    d.update(kw)
    p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n', encoding='utf8')
edit(1,title="地形測量\n地図編集・GIS")
edit(5,title="地形を表すには\nどこを測るか")
edit(12,title="高さが同じ場所を\nどう結ぶか")
edit(24,title="測線に沿う起伏を\nどう描くか")
edit(32,title="図から実際の距離を\nどう求めるか")
edit(41,title="緯度・経度を\n平面へどう移すか")
edit(19,bullets=['２万５千分１地形図の例','主曲線は 10 m ごと','太い計曲線は 50 m ごと'])
edit(25,lead='緑の測線を A から B へたどる。図をクリックすると中央部を拡大')
edit(28,lead='縦方向を拡大した縦断図。傾きは目盛から計算する')
edit(33,lead='縮尺 2,500 分の 1 の図で長さ 4 cm を測った場合')
edit(34,formulas=[dict(size='L',tex=r'1\U{cm}^{2}\times 2\,500^{2}=6\,250\,000\U{cm}^{2}=625\U{m}^{2}')])
edit(43,table=dict(columns=['座標系','区域の分け方','帯広の例'],rows=[['UTM','経度６度ごと','第54帯（北半球）'],['平面直角','国内19系','第XIII系']],align=['c']*3))
edit(51,questions=['総描では川の細かい曲がりを簡略化できる','転位では建物を道路の反対側へ移してよい','縮尺分母が２倍なら同じ図上面積の実面積も２倍だ'])
