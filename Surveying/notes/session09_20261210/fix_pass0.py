#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""直し 0（見本の図を見て）: 09-10 の図を「円 6 つの重ね描き」から「左右 2 つ・円弧だけ」に変える。

見本の 09-10-fig は、破線の円 3 つと実線の円 3 つが重なって読み取れなかった（依頼文の側の問題）。
仕様の brief・labels・notes と、構成案の同じ箇所を直す。直す前の値が違っていたら止まる。
"""
import io
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SPEC = ROOT / "materials/slides/第09回_GNSS測量/spec/slides/09-10.json"
OUTLINE = ROOT / "notes/session09_20261210/outline_09.md"

OLD_BRIEF = "平面で考えた図。衛星 3 つ（青の点）を上の方に離して置く。各衛星を中心に、測った距離の円を赤紫の破線で描く。3 つの破線の円は 1 点で交わらず、まん中に小さな三角形のすき間ができる。各円を同じ量だけ小さくした円を緑の実線で描くと、3 つが 1 点で交わる。その点に橙の点。破線の円と実線の円の間隔（どの円でも同じ幅）を 1 か所だけ赤紫の両矢印で示す。"
NEW_BRIEF = "平面で考えた図を、左右に 2 つ並べる。どちらも上の方に衛星 3 つ（青の点）を離して置き、円は受信機の近くを通る短い円弧だけを描く（円の全周は描かない）。左の図: 測った距離の円弧 3 本（赤紫の破線）が 1 点で交わらず、まん中に小さな三角形のすき間ができる。すき間を淡い赤紫で塗る。右の図: 3 本を同じ量だけ縮めた円弧（緑の実線）が 1 点で交わり、そこに橙の点。右の図にだけ、縮める前の破線の円弧を 1 本残し、実線との間隔を赤紫の両矢印で示す。"
OLD_LABELS = ["測った距離の円", "同じ量だけ縮める", "位置", "時計のずれの分"]
NEW_LABELS = ["測った距離の円", "すき間", "同じ量だけ縮める", "位置", "時計のずれの分"]
NEW_NOTES = (
    "時計がずれていても、位置は決められます。そのしくみを、左右 2 つの図で見ていきましょう。まず左の図です。受信機の時計が 100 万分の 1 秒進んでいたとします。すると、どの衛星までの距離も、同じ 300 m だけ長く測られてしまいます。赤紫の破線が、その長く測られた距離で描いた円の一部です。3 本の破線は 1 点で交わらず、まん中に小さな三角形のすき間ができています。\n"
    "ここで大事なのは、どの円も同じ量だけ大きくなっている、ということです。そこで右の図のように、3 つの円を同じ量だけ縮めていき、ちょうど 1 点で交わるところを探します。緑の実線がその円で、交わった橙の点が受信機の位置です。縮めた量、つまり赤紫の両矢印の幅が、時計のずれの分にあたります。\n"
    "こうして、知りたいものは、位置に時計のずれを加えたものになりました。この図は平面ですが、本当は立体なので、位置は縦・横・高さの 3 つです。時計のずれと合わせて、知りたいものは 4 つになります。連立方程式、つまりいくつかの知りたい数を同時に求める計算では、知りたい数と同じ数だけ式が要ります。衛星 1 機から式が 1 本できますから、衛星は 4 機要るのです。では、この考えを式で書くと、どうなるのでしょうか。"
)

spec = json.loads(SPEC.read_text(encoding="utf-8"))
assert spec["figure"]["brief"] == OLD_BRIEF, "09-10 の brief が想定と違う"
assert spec["figure"]["labels"] == OLD_LABELS, "09-10 の labels が想定と違う"
spec["figure"]["brief"] = NEW_BRIEF
spec["figure"]["labels"] = NEW_LABELS
spec["notes"] = NEW_NOTES
SPEC.write_text(json.dumps(spec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

out = io.open(OUTLINE, encoding="utf-8").read()
old = "brief: " + OLD_BRIEF + "｜labels: " + json.dumps(OLD_LABELS, ensure_ascii=False)
new = "brief: " + NEW_BRIEF + "｜labels: " + json.dumps(NEW_LABELS, ensure_ascii=False)
assert out.count(old) == 1, "構成案の 09-10 の図の行が想定と違う"
io.open(OUTLINE, "w", encoding="utf-8", newline="\n").write(out.replace(old, new))
print("09-10 を直した")
