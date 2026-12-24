from pathlib import Path
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import job02 as job
from job02 import fs

fig, ax, data, labels, path = job.chart("n21")
fig.subplots_adjust(left=.045, right=.955, bottom=.115, top=.86)
ax.set(xlim=(-.55, 1.55), ylim=(0, 100), yticks=[])
ax.set_xticks([0, 1], labels[:2])
with fs.mpl.rc_context({"hatch.linewidth": 1.7}):
    for i, (name, value, gap) in enumerate(data):
        ax.bar(i, value, width=.77, color=fs.BLUE)
        ax.bar(i, gap, bottom=value, width=.77, facecolor="none",
               edgecolor=fs.RED, linewidth=0, hatch="///")
        ax.text(i, value/2, labels[2+i], ha="center", va="center",
                color=fs.WHITE, fontsize=24, weight="bold")
        ax.text(i, value+gap/2, labels[4+i], ha="center", va="center", fontsize=20,
                bbox=dict(facecolor=fs.WHITE, edgecolor="none", pad=3))
ax.axhline(100, color=fs.GRAY, linewidth=2, linestyle=":", clip_on=False)
reference_label = labels[6]
ax.annotate(reference_label, (.5, 100), xytext=(0, 8), textcoords="offset points",
            ha="center", va="bottom", fontsize=20)
job.finish(fig, ax, labels, path)
