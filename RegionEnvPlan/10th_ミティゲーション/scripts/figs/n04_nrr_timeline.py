"""自然再生規則の全体目標・農地指標・泥炭地の割合を同じ年位置で読む。"""
from pathlib import Path
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from job03 import Diagram, fs

d = Diagram('n04')
L = d.labels
years = (8,17,26)
axis = 3.42
d.axis(axis,fs.BLUE)
d.box(1,8.25,29,3.93,fs.WHITE,fs.TABLE_BLUE,2)
for i,x in enumerate(years):
    year, _, detail = L[i].partition(' ')
    d.year(x,axis,1.00,year,fs.BLUE,fs.BLUE)
    if i==0:
        d.emphasis(x,2.26,detail,'20%',21,28,center=True)
    elif detail:
        d.text(x,2.26,detail,21)
    for start,end in [(3.91,4.31),(7.71,8.13)]:
        d.line([(x,start),(x,end)],fs.GRAY,2,':')

# 農地指標の帯と、草地のチョウ・土壌断面・生垣と水路。
d.path([(1,4.55),(1,4.37,1.18,4.37),(28.55,4.37),(30,6),
        (28.55,7.63),(1.18,7.63),(1,7.63,1,7.45)],fs.LIGHT_GREEN)
d.emphasis(1.55,6,L[3],'2つ以上',22,22)
butterfly, soil, hedge = 14.85, 20.35, 25.85
for side in (-1,1):
    transform = dict(origin=(butterfly,5.31),scale=(side,1))
    d.path([(0,.08),(.26,-.54,1.18,-.95,.91,-.27),
            (.83,-.03,.62,.12,.4,.12),(.87,.38,.33,.87,0,.25)],fs.INK,**transform)
    d.path([(0,-.06),(.10,-.66,.34,-.74)],edge=fs.INK,lw=2,**transform)
d.box(butterfly-.08,5.1,.16,.78,fs.INK,r=.08)
for dx,h in [(-1.15,.78),(-.62,.5),(.09,.44),(.70,.57),(1.15,.86)]:
    d.grass(butterfly+dx,6.53,h)

d.box(soil-1.54,5.22,3.08,1.28,fs.GRAY,r=.06)
d.box(soil-1.54,5.22,3.08,.43,fs.INK,r=.04)
for x in (soil-.97,soil,soil+.97):
    d.grass(x,5.32,.69)
    d.line([(x,5.59),(x-.1,5.94),(x+.07,6.29)],fs.WHITE)
    d.line([(x-.1,5.94),(x+.19,5.83)],fs.WHITE)
for i,h in enumerate((.37,.51,.44,.52,.4)):
    d.dot(hedge+(i-2)*.72,5.3,h,fs.GREEN)
d.box(hedge-1.78,5.28,3.56,.46,fs.GREEN,r=.08)
d.path([(-1.89,5.96),(-.59,6.24,.51,5.71,1.90,5.98),
        (1.90,6.42),(.51,6.15,-.59,6.68,-1.89,6.4)],fs.BLUE,origin=(hedge,0))
for x,label in zip((butterfly,soil,hedge),L[4:7]):
    d.text(x,7.10,label,19)

d.text(1.55,8.96,L[7],21,ha='left')
for i,x in enumerate(years):
    value = d.info['data'][i+1][2]
    height = value*.049
    top = 11.85-height
    d.line([(x,9.53 if i==0 else 8.44),(x,top)],fs.GRAY,2,':')
    d.box(x-.85,top,1.7,height,fs.GREEN,r=.05)
    d.text(x+1.11,top+.56,L[8+i],28,True,fs.PURPLE,'left')
d.finish()
