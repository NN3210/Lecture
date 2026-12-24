from pathlib import Path
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import job02 as job
from job02 import fs

fig, ax, data, labels, path = job.chart("n01")
fig.subplots_adjust(left=.155, right=.985, bottom=.115, top=.935)
ax.set(xlim=(-.56, 2.57), ylim=(0, 750))
ax.set_xticks(range(3), labels[:3])
ax.set_yticks(range(0, 751, 250))
job.grid(ax)
values = [v for year, v in data]
ax.bar(range(3), values, width=.56, color=[fs.GRAY, fs.RED, fs.GRAY])
for i, value in enumerate(values):
    # 右端の値は矢印の右に収める。
    ax.annotate(labels[i+3], (i, value), xytext=(12 if i == 2 else 0, 5),
                textcoords="offset points", ha="center", va="bottom",
                fontsize=20, weight="bold" if i == 1 else "normal")
ax.annotate("", (1.73, values[2]), xytext=(1.31, values[1]),
            arrowprops=dict(arrowstyle="->", connectionstyle="arc3,rad=.19",
                            color=fs.INK, lw=1.5, shrinkA=3, shrinkB=3))
ax.text(1.53, values[1]-72, labels[6], ha="left", va="center", fontsize=20)
job.finish(fig, ax, labels, path)
