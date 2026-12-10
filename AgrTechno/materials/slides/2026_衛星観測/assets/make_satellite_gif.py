import csv
import datetime as dt
import json
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.animation import PillowWriter
import requests


OUT = Path(__file__).resolve().parent
lat, lon = 43.2, 141.8  # 岩見沢周辺（概略点、個人情報ではない）
start, end = "20240101", "20241231"
url = (
    "https://power.larc.nasa.gov/api/temporal/daily/point"
    f"?parameters=ALLSKY_SFC_SW_DWN&community=AG&longitude={lon}&latitude={lat}"
    f"&start={start}&end={end}&time-standard=LST&format=JSON"
)
csv_path = OUT / "nasa_power_iwamizawa_2024.csv"
if csv_path.exists():
    series = {}
    with csv_path.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            series[row["観測日"].replace("-", "")] = float(row["ALLSKY_SFC_SW_DWN (MJ/m²/day)"])
else:
    data = requests.get(url, timeout=60).json()
    series = data["properties"]["parameter"]["ALLSKY_SFC_SW_DWN"]
rows = []
for key, value in series.items():
    if value is None or value < -900:
        continue
    d = dt.datetime.strptime(key, "%Y%m%d").date()
    rows.append((d, float(value)))
rows.sort()

with (OUT / "nasa_power_iwamizawa_2024.csv").open("w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["観測日", "ALLSKY_SFC_SW_DWN (MJ/m²/day)"])
    w.writerows([[d.isoformat(), v] for d, v in rows])

meta = {
    "データ": "NASA POWER Daily API",
    "パラメータ": "ALLSKY_SFC_SW_DWN（全天候・地表面下向き短波放射量）",
    "単位": "MJ/m²/day（community=AG）",
    "地点": {"緯度": lat, "経度": lon, "説明": "北海道岩見沢周辺の概略点"},
    "観測期間": "2024-01-01〜2024-12-31",
    "時刻基準": "LST（地方太陽時）",
    "取得URL": url,
    "注記": "NASA POWERは衛星観測等を統合した解析用データ。NDVIではなく、農地の光・熱環境の時系列教材として使用。",
}
(OUT / "satellite_series_metadata.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")

font_candidates = ["Meiryo", "Yu Gothic", "Noto Sans CJK JP", "DejaVu Sans"]
for name in font_candidates:
    if any(name.lower() in (f.name or "").lower() for f in font_manager.fontManager.ttflist):
        plt.rcParams["font.family"] = name
        break

fig, ax = plt.subplots(figsize=(16, 8), facecolor="#fbfaf5")
fig.subplots_adjust(left=0.11, right=0.97, top=0.84, bottom=0.17)
fig.patch.set_facecolor("#fbfaf5")
ax.set_facecolor("#fbfaf5")
dates = [d for d, _ in rows]
values = [v for _, v in rows]
months = ["1月", "2月", "3月", "4月", "5月", "6月", "7月", "8月", "9月", "10月", "11月", "12月"]
for frame_month in range(1, 13):
    ax.clear()
    ax.set_facecolor("#fbfaf5")
    ax.plot(dates, values, color="#cdd3ce", lw=1.2, zorder=1)
    upto = [i for i, d in enumerate(dates) if d.month <= frame_month]
    if upto:
        end_i = upto[-1] + 1
        ax.plot(dates[:end_i], values[:end_i], color="#197a72", lw=2.2)
        ax.scatter(dates[end_i - 1], values[end_i - 1], color="#d45d3c", s=38, zorder=3)
    ax.set_xlim(dt.date(2024, 1, 1), dt.date(2024, 12, 31))
    ax.set_ylim(0, max(values) * 1.12)
    ax.grid(axis="y", color="#d9ddd5", lw=0.8)
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_title(f"2024年 {months[frame_month-1]}まで", loc="left", fontsize=26, weight="bold", color="#23332f", pad=22)
    ax.set_xlabel("観測日", fontsize=24)
    ax.set_ylabel("日積算短波放射量（MJ/m²/day）", fontsize=24)
    ax.tick_params(axis="both", labelsize=19)
    plt.setp(ax.get_xticklabels(), rotation=20, ha="right")
    fig.canvas.draw()
    rgba = fig.canvas.buffer_rgba()
    import PIL.Image
    image = PIL.Image.frombuffer("RGBA", fig.canvas.get_width_height(), rgba, "raw", "RGBA", 0, 1).convert("RGB")
    if frame_month == 1:
        writer = PillowWriter(fps=1)
        writer.setup(fig, str(OUT / "satellite_series.gif"), dpi=100)
    writer.grab_frame(facecolor="#fbfaf5")
writer.finish()
plt.close(fig)
print(f"wrote {OUT / 'satellite_series.gif'} ({len(rows)} daily records)")
