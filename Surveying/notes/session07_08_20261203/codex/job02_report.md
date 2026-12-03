第7回「水準測量I」の図10枚を作成しました。全PNGを1枚ずつ目視し、指定寸法・200 dpi・白背景を確認しました。[図の保存先](<C:/Users/USER/Documents/Workplace/MISC/Lecture/Surveying/materials/slides/第07回_水準測量I/assets/figures>)

| 枠 | 作成した図ID |
|---|---|
| wide | `07-02-fig`、`07-07-fig`、`07-09-fig`、`07-16-fig` |
| half | `07-03-fig`、`07-08-fig`、`07-11-fig`、`07-14-fig` |
| col2 | `07-15a-fig`、`07-15b-fig` |

目視後、`07-02-fig` は座標ラベルを地面の外周線から離し、`07-08-fig` は平均海面のラベルを基準線の下の白地に移しました。`07-11-fig` は \(H_B\) を下げ、高低差の補助線との重なりを解消しました。

作図にはMatplotlibが動作する既存のPython仮想環境を使用しました。個別生成と一括生成で、10枚すべてのPNGがバイト単位で一致しました。[再生成スクリプト](<C:/Users/USER/Documents/Workplace/MISC/Lecture/Surveying/scripts/deck_v2/figures/fig_job02.py>)