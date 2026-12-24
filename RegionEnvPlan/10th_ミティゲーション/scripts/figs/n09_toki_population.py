from pathlib import Path
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import job02 as job
from job02 import fs

fig, ax, data, labels, path = job.chart("n09")
fig.patch.set_facecolor("none")
ax.set_facecolor("none")
fig.subplots_adjust(left=.155, right=.928, bottom=.127, top=.87)
ax.tick_params(axis="x", pad=15)
ax.set(xlim=(2007.6, 2025.65), ylim=(0, 700))
ax.set_xticks([2008, 2012, 2016, 2020, 2025])
ax.set_yticks(range(0, 701, 200))
job.grid(ax)
# 0の基線の両端も、ほかの目盛線と同じ位置で止める。
ax.spines["bottom"].set_capstyle("butt")
years, counts = zip(*data)
# 最初の9羽は丸の下端が基線をまたぐ。基線の手前に丸全体を描く。
ax.plot(years, counts, color=fs.GREEN, lw=3.6, marker="o", ms=8,
        clip_on=False, zorder=3)
ax.plot(years[-1], counts[-1], color=fs.GREEN, marker="o", ms=13, zorder=3)
axis_label, last_label, peak_label = labels
fig.text(.025, .97, axis_label, ha="left", va="top")
ax.annotate(peak_label, data[-2], xytext=(6, 16), textcoords="offset points",
            ha="right", va="bottom", fontsize=21)
# 最終年の注記は400の目盛線の下に収め、背景で線を隠さない。
ax.annotate(last_label.replace("（", "\n（"), data[-1], xytext=(23, -39),
            textcoords="offset points", ha="right", va="top", fontsize=20,
            linespacing=1.15)
job.finish(fig, ax, labels, path)
