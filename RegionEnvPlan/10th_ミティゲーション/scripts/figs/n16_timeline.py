"""環境配慮の年表。横位置は時間に比例させず、順番に等間隔で配置。"""
from pathlib import Path
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from job03 import Diagram, fs

d = Diagram('n16')
L = d.labels
axis = 6.25
d.axis(axis,fs.GRAY)
for i, label in enumerate(L):
    x = 4.25+4.5*i
    y = 1.04 if i%2==0 else 7.72
    special, future = i in (0,4), i==5
    color = fs.PURPLE if special else fs.BLUE
    ink = fs.WHITE if special else fs.INK
    d.line([(x,axis),(x,y+1.87)],color,2.6)
    d.box(x-3.77,y,7.54,3.74,color if special else fs.WHITE,
          color,2.6,.2,(0,(5,3)) if future else '-')
    year, event = label.split(' ',1)
    d.year(x,axis,y+1.12,year,color,ink,future)
    d.text(x,y+2.63,event,22,special,ink)
d.finish()
