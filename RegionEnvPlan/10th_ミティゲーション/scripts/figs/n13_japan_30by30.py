from pathlib import Path
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import job02 as job
from job02 import fs

fig, ax, data, labels, path = job.chart("n13")
fig.subplots_adjust(left=.045, right=.955, bottom=.115, top=.97)
ax.set(xlim=(-.55, 1.55), ylim=(0, 35), yticks=[])
ax.set_xticks([0, 1], labels[:2], fontsize=20)
for i, (name, value, goal, gap) in enumerate(data):
    ax.bar(i, gap, bottom=value, width=.77, facecolor="none",
           edgecolor=fs.GRAY, linewidth=2, linestyle=":")
    ax.bar(i, value, width=.77, color=fs.GREEN)
    ax.text(i, value/2, labels[2+i], ha="center", va="center", fontsize=23, weight="bold")
    ax.text(i, value+gap/2, labels[5+i].replace(" ポイント", "\nポイント"),
            ha="center", va="center", fontsize=20, linespacing=1.12)
job.target(ax, data[0][2], labels[4])
job.finish(fig, ax, labels, path)
