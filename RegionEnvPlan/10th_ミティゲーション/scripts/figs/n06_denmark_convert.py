"""転換先を並べ、両方にかかる基金を下に置く。"""
from pathlib import Path
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from job03 import Diagram, fs

d = Diagram('n06')
L = d.labels
d.box(3.66,.52,6.98,2.45,fs.GRAY)
d.text(7.15,1.745,L[0],26,True)
for i, color in enumerate((fs.GREEN,fs.BLUE)):
    x = 3.65+7*i
    side = 1 if i==0 else -1
    # 農地の下端から二方向に枝分かれする太い矢印。
    d.path([(2.6,2.94),(2.6,4.08),(2.6,4.34,2.34,4.34),
            (.18,4.34),(.18,5.13),(.68,5.13),(0,5.87),(-.68,5.13),
            (-.18,5.13),(-.18,4.22),(-.18,3.98,.06,3.98),(2.24,3.98),
            (2.24,2.94)],fs.GRAY,origin=(x,0),scale=(side,1))
    d.box(x-3.29,6.04,6.58,3.88,color)
    kind, area = L[i+1].split()
    d.text(x,7.25,kind,24,True,fs.WHITE)
    d.text(x,8.72,area,26,True,fs.WHITE)
d.box(.36,10.62,13.58,2.46,fs.TABLE_BLUE)
d.text(7.15,11.85,L[3],24,True,fs.WHITE)
d.finish()
