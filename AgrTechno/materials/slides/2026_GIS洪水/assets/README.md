# 洪水ハザードマップのレイヤー読み取りGIF

`flood_layers.gif` は架空地域の模式図です。同じ場所に川・道路、住宅・施設、想定浸水深を順に重ねます。

1. 川・道路を載せた固定地図
2. 住宅A・学校・避難所を読む
3. 想定最大規模の浸水深（凡例：0.0 m以上–0.5 m未満 / 0.5 m以上–3.0 m未満 / 3.0 m以上–5.0 m未満 / 5.0 m以上–10.0 m未満）
4. 住宅A（3.0–5.0 m未満）と避難所（0.5–3.0 m未満）、学校（区域外・無彩色）を比較

スクリプトは3地点をポリゴン判定し、期待する浸水深帯と一致しない場合は生成を停止します。

各フレームは**同じ地図へ情報を重ねる状態**であり、洪水の時刻推移・浸水範囲の拡大を表しません。GIFは各状態で停止する長めの表示時間を設定しています。

## 公式出典（2026-12-10確認）

- 国土地理院「ハザードマップポータルサイト／重ねるハザードマップ」
  https://disaportal.gsi.go.jp/hazardmap/
- 国土地理院「浸水深の凡例の違いについて」
  https://disaportal.gsi.go.jp/hazardmapportal/hazardmap/faq/legend.pdf
- 国土交通省「洪水浸水想定区域図・洪水ハザードマップ」
  https://www.mlit.go.jp/river/bousai/main/saigai/tisiki/syozaiti/index.html?theme=9
- 国土数値情報「洪水浸水想定区域データ」
  https://nlftp.mlit.go.jp/ksj/gml/datalist/KsjTmplt-A31a-2025.html

実データの代替物ではありません。実際の地域のリスク確認には、自治体・河川管理者・国土地理院の最新情報を使ってください。

## 再生成

```powershell
python make_flood_layers_gif.py
```

同じディレクトリにGIFを、教材の `build/flood_frames/` に各フレームのPNGを書き出します。
