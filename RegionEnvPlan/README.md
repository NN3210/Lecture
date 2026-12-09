# RegionEnvPlan（地域環境計画学）

講義「地域環境計画学」のスライドを、回ごとのディレクトリで管理する。

## 構成

- `9th_HillyMountain_中山間地域の現状と課題/` — 第9回。成果物の PowerPoint（16:9）、1 枚 1 仕様の JSON、図、教科書の図表から書き起こした値
- `scripts/deck_v2/` — 仕様から pptx を組み立てる道具（`Surveying/scripts/deck_v2/` の写し）と、図の共通ライブラリ `figlib.py`
- `scripts/figures/` — 図を描くスクリプト（matplotlib）
- `notes/` — 作業ログ、調査メモ、サブエージェントへの依頼文

## 作り直し方

```bash
cd RegionEnvPlan
python3 scripts/figures/fig_charts.py            # グラフ（data/textbook_data.json から）
python3 scripts/figures/fig_09_04.py             # 概念図は 1 本ずつ
python3 scripts/deck_v2/build_deck.py --deck "9th_HillyMountain_中山間地域の現状と課題" --no-bridge \
  --out "9th_HillyMountain_中山間地域の現状と課題/地域環境計画学_第09回_中山間地域の現状と課題.pptx"
```

面の文字・発表者ノートを直すときは `spec/slides/<枚の ID>.json` を直して組み立て直す（pptx を手で直すと次の組み立てで消える）。
枚の順は `spec/deck.json` の `order` で決まる。枚の ID（09-NN）は作った順の番号で、スライド番号とは一致しない（例: ID 09-05 は 18 枚目）。
書体は BIZ UDPゴシック。図を描き直す機械にも同じ書体が要る。

## 公開リポジトリとしての注意

元の ppt（教科書の図表のスキャンを含む）と個人名はここに置かない。教科書の図表は数値だけを書き起こし、図は描き直している。
