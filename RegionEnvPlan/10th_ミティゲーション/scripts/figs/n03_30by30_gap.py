from pathlib import Path
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import job02 as job
from job02 import fs

fig, ax, data, labels, path = job.chart("n03")
fig.subplots_adjust(left=.045, right=.945, bottom=.045, top=.87)
ax.set(xlim=(0, 35), ylim=(-.36, 4.05), xticks=[], yticks=[])
positions = [3.30, 2.30, 1, 0]
ax.barh(positions, [v for name, v in data], height=.46,
        color=[fs.GRAY, fs.GRAY, fs.GREEN, fs.GREEN])
for y, label in zip(positions, labels):
    ax.text(0, y+.28, label, fontsize=20, ha="left", va="bottom")
job.target(ax, 30, labels[4], vertical=True)
job.finish(fig, ax, labels, path)
