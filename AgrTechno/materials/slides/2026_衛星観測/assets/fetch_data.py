"""2 つの時系列データを取得して CSV とメタデータに保存する（図は作らない）。

- MODIS MOD13Q1 の NDVI（ORNL DAAC の MODIS subset API）
- NASA POWER の日積算・地表面下向き短波放射量（POWER Daily API）

CSV がすでにあるデータは取得し直さない。取り直すときは、その CSV を消してから動かす。
図と動画は make_figures_c2.py が CSV から作る。
"""
import csv
import json
from pathlib import Path

import requests

OUT = Path(__file__).resolve().parent
LAT, LON = 43.2, 141.8  # 岩見沢周辺の概略点


def fetch_modis():
    csv_path = OUT / "mod13q1_iwamizawa_2024.csv"
    if csv_path.exists():
        print("あり（取得しない）:", csv_path.name)
        return
    base = "https://modis.ornl.gov/rst/api/v1/MOD13Q1/subset"
    # MOD13Q1 は 16 日合成。API の 1 回あたりの上限を避け、9 期間ずつ取得する。
    period_starts = list(range(1, 366, 16))
    records = {}
    for i in range(0, len(period_starts), 9):
        first = period_starts[i]
        last = min(period_starts[i + 9] - 1 if i + 9 < len(period_starts) else 366, 366)
        params = {"latitude": LAT, "longitude": LON, "startDate": f"A2024{first:03d}",
                  "endDate": f"A2024{last:03d}", "kmAboveBelow": 0, "kmLeftRight": 0}
        response = requests.get(base, params=params, timeout=60)
        response.raise_for_status()
        for item in response.json()["subset"]:
            if item["band"] in ("250m_16_days_NDVI", "250m_16_days_pixel_reliability"):
                records.setdefault(item["calendar_date"], {})[item["band"]] = item["data"][0]
    rows = []
    for date, item in sorted(records.items()):
        if len(item) < 2:
            continue
        raw, reliability = item["250m_16_days_NDVI"], item["250m_16_days_pixel_reliability"]
        valid = -2000 <= raw <= 10000
        # NDVI は格納値 × 0.0001。品質（pixel_reliability）が 0・1 の期間だけを採用する。
        rows.append([date, raw if valid else -30000, raw * 0.0001 if valid else None,
                     reliability, valid and reliability in (0, 1)])
    with csv_path.open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["合成期間開始日", "NDVI_raw", "NDVI", "pixel_reliability", "採用（0=良好,1=やや不良）"])
        w.writerows(rows)
    meta = {
        "データ": "MODIS MOD13Q1 Vegetation Indices 16-Day L3 Global 250m",
        "提供元": "NASA LP DAAC / ORNL DAAC MODIS subset service",
        "地点": {"緯度": LAT, "経度": LON, "説明": "北海道岩見沢周辺の概略点"},
        "観測期間": "2024-01-01〜2024-12-18（16日合成。日付は合成期間の開始日）",
        "指標": "250m_16_days_NDVI",
        "単位": "無次元（格納整数値×0.0001）",
        "1つの値": "250 m 四方の 1 画素・16 日間。16 日間の観測から条件のよい 1 つを選んだ値（平均ではない）",
        "品質": "250m_16_days_pixel_reliability：0=良好、1=やや不良を採用。2以上は図の線から除外。",
        "取得API": base,
        "注意": "元データの画像ではなく、API から取得した数値を描いている。冬は積雪などで品質が下がる。",
    }
    (OUT / "ndvi_series_metadata.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    print("保存:", csv_path.name)


def fetch_power():
    csv_path = OUT / "nasa_power_iwamizawa_2024.csv"
    if csv_path.exists():
        print("あり（取得しない）:", csv_path.name)
        return
    url = ("https://power.larc.nasa.gov/api/temporal/daily/point"
           f"?parameters=ALLSKY_SFC_SW_DWN&community=AG&longitude={LON}&latitude={LAT}"
           "&start=20240101&end=20241231&time-standard=LST&format=JSON")
    series = requests.get(url, timeout=60).json()["properties"]["parameter"]["ALLSKY_SFC_SW_DWN"]
    rows = sorted((f"{k[:4]}-{k[4:6]}-{k[6:]}", float(v)) for k, v in series.items() if v is not None and v > -900)
    with csv_path.open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["観測日", "ALLSKY_SFC_SW_DWN (MJ/m²/day)"])
        w.writerows(rows)
    meta = {
        "データ": "NASA POWER Daily API",
        "パラメータ": "ALLSKY_SFC_SW_DWN（全天候・地表面下向き短波放射量）",
        "単位": "MJ/m²/day（community=AG）",
        "地点": {"緯度": LAT, "経度": LON, "説明": "北海道岩見沢周辺の概略点"},
        "観測期間": "2024-01-01〜2024-12-31",
        "1つの値": "緯度 1 度 × 経度 1 度の格子（約 100 km 四方）・1 日",
        "時刻基準": "LST（地方太陽時）",
        "取得URL": url,
        "注記": "衛星観測などから計算した推定値。NDVI とは意味・単位・広さ・期間が違う。",
    }
    (OUT / "radiation_series_metadata.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    print("保存:", csv_path.name)


if __name__ == "__main__":
    fetch_modis()
    fetch_power()
