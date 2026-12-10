# -*- coding: utf-8 -*-
"""検証 2 回目の原稿の直し（書き手 42 体）を統括が読み通して見つけた、言い回しの直し。
notes だけを直す。Surveying/ で実行する（適用済みの行は飛ばす）:
    python notes/session09_20261210/fix_pass2b.py
"""
import io
import json
import os
import sys

SPEC = "materials/slides/第09回_GNSS測量/spec/slides"

EDITS = [
    # 09-07: 「光は 1 秒に…」のすぐあとに「受信機が測るのは時間」が来て唐突。順を入れ替える
    ("09-07", "光は 1 秒に約 30 万 km 進みます。受信機が実際に測るのは、時間 t のほうです。下の式は、逆に、",
              "受信機が実際に測るのは、時間 t のほうです。光は 1 秒に約 30 万 km 進みます。下の式は、逆に、"),
    # 09-11: 橙 = 求めるもの、を言う句が字数合わせで落ちた。戻す
    ("09-11", "橙の小文字の x、y、z が受信機の位置です。", "橙の小文字の x、y、z が受信機の位置で、知りたいものです。"),
    # 09-18: です・ますの中に「効かない。」が混じった
    ("09-18", "対流圏の遅れには効かない。この区別は、", "対流圏の遅れには効きません。この区別は、"),
    # 09-33: 「決まり」だけでは何の決まりかわからない
    ("09-33", "この表は、決まりを簡単にしたものです。", "この表は、測量の決まりを簡単にしたものです。"),
    # 09-54: 検査の目安（答えの枚は 360 字）に収める
    ("09-54", "符号を外した大きさ 33 mm を 40 mm と比べます。", "符号を外した 33 mm を 40 mm と比べます。"),
    ("09-54", "これが画面の右上の値です。", "画面の右上の値です。"),
    # 09-48: 題と同じ文を削って、検査の目安（演習の枚は 360 字）に収める
    ("09-48", "点の名前が同じでも別の点です。環閉合差で観測の良否を判定します。", "点の名前が同じでも別の点です。"),
]

for sid, old, new in EDITS:
    path = os.path.join(SPEC, sid + ".json")
    with io.open(path, encoding="utf-8") as fh:
        obj = json.load(fh)
    if old not in obj["notes"] and new in obj["notes"]:
        print(sid, "(適用済み)")
        continue
    if obj["notes"].count(old) != 1:
        sys.exit("想定と違う: %s に置き換え元が %d か所" % (sid, obj["notes"].count(old)))
    obj["notes"] = obj["notes"].replace(old, new)
    with io.open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(obj, ensure_ascii=False, indent=2) + "\n")
    print(sid, len(obj["notes"]))
