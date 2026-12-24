**見本2枚の描き直しと新規7枚、計9枚が完成しました。**

### 作成した図

| 区分 | 図ID |
|---|---|
| 描き直し | 11-15-fig、11-19-fig |
| 新規 | 11-07a-fig、11-07b-fig、11-11-fig、11-12-fig、11-14-fig、11-16-fig、11-20-fig |

[PNG保存先](materials/slides/第11回_写真測量・UAV・点群/assets/figures/) ／ [作図スクリプト](scripts/deck_v2/figures/fig_photo_job02.py)

### 追加した部品

[parts_photo.py](scripts/deck_v2/figures/parts_photo.py) に以下を追加しました。

- `draw_relief_photo` — 11-15・16共通の写真図
- `draw_stereo_photo` — 11-19・20共通の写真図
- `TREE_FRACTION`、`STEREO_GAP` — 模式図の誇張率と撮影位置の間隔

### 目視して直した点

- **11-07** — 木の高さと光線の間隔を調整。
- **11-12** — 高度の数値と機体の間に余白を確保。
- **11-15・16** — 木と光線の重なりを解消し、寸法線とラベルを整理。
- **11-19・20** — 4本の光線を見分けやすくし、視差の差を示す太線の位置を調整。

全9枚を個別に開いて確認し、200 dpi・白背景・指定寸法・全ラベル24 pt・外周余白4%以上の検査にも合格しました。

依頼どおりに描けなかった点はありません。Gitのcommit・push、PowerPointの操作は行っていません。