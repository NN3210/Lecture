"""ミティゲーションの検討順。下辺と幅をそろえ、各段を等間隔で下げる。"""
from pathlib import Path
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from job03 import Diagram, fs

d = Diagram('n18')
L = d.labels
d.text(.38,.68,L[0],22,True,ha='left')
d.text(30.62,.68,L[1],22,True,ha='right')
d.axis(1.6,fs.GRAY)

left, gap, bottom = .30, .13, 12.22
width = (d.w - 2*left - 4*gap)/5
colors = (fs.GREEN, fs.CALLOUT, fs.BLUE, fs.TABLE_BLUE, fs.YELLOW)
for i, (label, color) in enumerate(zip(L[2:], colors)):
    x, y = left+i*(width+gap), 2.38+1.48*i
    d.box(x,y,width,bottom-y,color,r=.13)
    head, body = label.split('：')
    if i >= 3:
        cut = 6 if i==3 else 5
        body = body[:cut]+'\n'+body[cut:]
    ink = fs.WHITE if i==3 else fs.INK
    d.text(x+width/2,y+.85,head,26,True,ink)
    for j, line in enumerate(body.splitlines()):
        d.text(x+width/2,y+2.12+j*.95,line,20,False,ink)
d.finish()
