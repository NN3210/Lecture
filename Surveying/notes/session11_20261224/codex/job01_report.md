見本4枚と共通部品を作成しました。全図を1枚ずつ開いて確認し、修正済みです。

### 作成した図

| 図ID | 内容 |
|---|---|
| [11-08-fig](materials/slides/第11回_写真測量・UAV・点群/assets/figures/11-08-fig.png) | 撮像面と地面の相似三角形 |
| [11-15-fig](materials/slides/第11回_写真測量・UAV・点群/assets/figures/11-15-fig.png) | 木が写真の外側へ倒れて写る仕組み |
| [11-19-fig](materials/slides/第11回_写真測量・UAV・点群/assets/figures/11-19-fig.png) | 根元とてっぺんの視差の違い |
| [11-36-fig](materials/slides/第11回_写真測量・UAV・点群/assets/figures/11-36-fig.png) | 外側8点・内側1点の標定点配置 |

### 作成した部品

[parts_photo.py](scripts/deck_v2/figures/parts_photo.py) に、指定の14部品を実装しました。

- UAV（側面・平面）、レンズ、撮影範囲
- 木、倉庫、草、写真枠
- 標定点、検証点、点群
- 航空機、車、三脚スキャナ

後続の図で使う畑、標定点配置、投影位置の計算も共通化しました。

### 確認・修正した点

- 光線と文字の間隔、木の形、引き出し線、寸法線の位置を調整。
- 全図 **24 pt・200 dpi・1480×980 px**、白背景、四辺の余白4%以上を確認。
- 指定ラベルとの完全一致と一括再生成を確認。

**縮尺上の調整**として、11-19の上段は機体と光線を区別できるよう横方向を1.85倍に広げています。木と対地高度の比は1：6、下段の視差の比は1：1.2を維持しています。

再生成は [fig_photo_job01.py](scripts/deck_v2/figures/fig_photo_job01.py) から行えます。

```powershell
python scripts/deck_v2/figures/fig_photo_job01.py
```

指定の6ファイルのみ作成し、commit・push、PowerPoint操作は行っていません。