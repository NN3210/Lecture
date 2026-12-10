import csv
import datetime as dt
import json
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.animation import PillowWriter
import requests

OUT = Path(__file__).resolve().parent
lat, lon = 43.2, 141.8
product = "MOD13Q1"
base = "https://modis.ornl.gov/rst/api/v1/MOD13Q1/subset"

# MOD13Q1は16日合成。APIの1回あたり上限を避け、9合成ずつ取得する。
period_starts = list(range(1, 366, 16))
records = {}
for i in range(0, len(period_starts), 9):
    first = period_starts[i]
    last = min(period_starts[i + 9] - 1 if i + 9 < len(period_starts) else 366, 366)
    params = {
        "latitude": lat, "longitude": lon,
        "startDate": f"A2024{first:03d}",
        "endDate": f"A2024{last:03d}",
        "kmAboveBelow": 0, "kmLeftRight": 0,
    }
    response = requests.get(base, params=params, timeout=60)
    response.raise_for_status()
    for item in response.json()["subset"]:
        if item["band"] not in ("250m_16_days_NDVI", "250m_16_days_pixel_reliability"):
            continue
        date = item["calendar_date"]
        records.setdefault(date, {})[item["band"]] = item["data"][0]

rows = []
for date, item in sorted(records.items()):
    if "250m_16_days_NDVI" not in item or "250m_16_days_pixel_reliability" not in item:
        continue
    raw = item["250m_16_days_NDVI"]
    reliability = item["250m_16_days_pixel_reliability"]
    # MOD13Q1 NDVI scale factorは0.0001。pixel reliability 0/1のみを採用。
    valid = -2000 <= raw <= 10000
    rows.append((date, raw * 0.0001 if valid else None, reliability, valid and reliability in (0, 1)))

csv_path = OUT / "mod13q1_iwamizawa_2024.csv"
with csv_path.open("w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["合成期間開始日", "NDVI_raw", "NDVI", "pixel_reliability", "採用（0=良好,1=やや不良）"])
    w.writerows([[d, r, v, q, ok] for d, v, q, ok in rows for r in [round(v / 0.0001) if v is not None else -30000]])

meta = {
    "データ": "MODIS MOD13Q1 Vegetation Indices 16-Day L3 Global 250m",
    "提供元": "NASA LP DAAC / ORNL DAAC MODIS subset service",
    "地点": {"緯度": lat, "経度": lon, "説明": "北海道岩見沢周辺の概略点"},
    "観測期間": "2024-01-01〜2024-12-18（16日合成）",
    "指標": "250m_16_days_NDVI",
    "単位": "無次元（格納整数値×0.0001）",
    "品質": "250m_16_days_pixel_reliability：0=良好、1=やや不良を採用。2以上は図の線から除外。",
    "取得API": "https://modis.ornl.gov/rst/api/v1/MOD13Q1/subset",
    "注意": "元データのコピー画像ではなく、APIから取得した数値を再描画。冬季は積雪等で品質が低下しやすい。",
}
(OUT / "ndvi_series_metadata.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")

for name in ["Meiryo", "Yu Gothic", "Noto Sans CJK JP", "DejaVu Sans"]:
    if any(name.lower() in (f.name or "").lower() for f in font_manager.fontManager.ttflist):
        plt.rcParams["font.family"] = name
        break

good = [(dt.date.fromisoformat(d), v) for d, v, _, ok in rows if ok and v is not None]
all_dates = [dt.date.fromisoformat(d) for d, _, _, _ in rows]
fig, ax = plt.subplots(figsize=(16, 8), facecolor="#fbfaf5")
fig.subplots_adjust(left=0.11, right=0.97, top=0.84, bottom=0.17)
for frame in range(1, len(good) + 1):
    ax.clear(); ax.set_facecolor("#fbfaf5")
    ds, vs = zip(*good[:frame])
    all_ds, all_vs = zip(*good)
    ax.scatter(all_ds, all_vs, color="#cdd3ce", s=20, zorder=1)
    for d0, v0, d1, v1 in zip(ds[:-1], vs[:-1], ds[1:], vs[1:]):
        if (d1 - d0).days <= 20:  # 欠測（品質2以上）の間は線をつながない
            ax.plot([d0, d1], [v0, v1], color="#4b7f47", lw=2.5, zorder=2)
    ax.scatter(ds, vs, color="#4b7f47", s=28, zorder=3)
    ax.scatter(ds[-1], vs[-1], color="#d45d3c", s=55, zorder=3)
    ax.set_xlim(dt.date(2024, 1, 1), dt.date(2024, 12, 31)); ax.set_ylim(-0.1, 1.0)
    ax.grid(axis="y", color="#d9ddd5", lw=0.8); ax.spines[["top", "right"]].set_visible(False)
    ax.set_title(f"2024年 {ds[-1].strftime('%m月%d日')}まで", loc="left", fontsize=26, weight="bold", color="#23332f", pad=22)
    ax.set_xlabel("合成期間の開始日", fontsize=24); ax.set_ylabel("NDVI（無次元）", fontsize=24)
    ax.tick_params(axis="both", labelsize=19)
    plt.setp(ax.get_xticklabels(), rotation=20, ha="right")
    fig.canvas.draw()
    import PIL.Image
    image = PIL.Image.frombuffer("RGBA", fig.canvas.get_width_height(), fig.canvas.buffer_rgba(), "raw", "RGBA", 0, 1).convert("RGB")
    if frame == 1:
        writer = PillowWriter(fps=2); writer.setup(fig, str(OUT / "ndvi_series.gif"), dpi=100)
    writer.grab_frame(facecolor="#fbfaf5")
writer.finish(); plt.close(fig)
print(f"wrote {OUT / 'ndvi_series.gif'} ({len(rows)} composites, {len(good)} quality-filtered)")
