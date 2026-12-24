from pathlib import Path
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import job02 as job
from job02 import fs

fig, ax, data, labels, path = job.chart("n02")
fig.subplots_adjust(left=.165, right=.95, bottom=.04, top=.96)
ax.set(xlim=(0, 100), ylim=(3.5, -.5))
ax.set_xticks([])
ax.set_yticks(range(4), labels[:4], fontsize=20)
values = [v for name, v in data]
ax.barh(range(4), values, height=.57, color=[fs.GRAY, fs.RED, fs.GRAY, fs.GRAY])
for i, value in enumerate(values):
    ax.annotate(labels[4+i], (value, i), xytext=(7, 0), textcoords="offset points",
                ha="left", va="center", fontsize=22)
job.finish(fig, ax, labels, path)
