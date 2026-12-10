# -*- coding: utf-8 -*-
"""検証 2 回目で採った指摘のうち、面（題・副題・カード・表・凡例・箇条・図の依頼文）と、
演習まわりの 3 つの文書を直す。話す原稿（notes）は触らない（書き手が直す）。

採否と理由は review/round2_triage.md。Surveying/ で 1 回だけ実行する:
    python notes/session09_20261210/fix_pass2.py
"""
import io
import json
import os
import sys

DECK = "materials/slides/第09回_GNSS測量"
SPEC = os.path.join(DECK, "spec", "slides")
EX = "materials/exercises/第09回_GNSS測量"


def load(sid):
    with io.open(os.path.join(SPEC, sid + ".json"), encoding="utf-8") as fh:
        return json.load(fh)


def save(sid, obj):
    with io.open(os.path.join(SPEC, sid + ".json"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(obj, ensure_ascii=False, indent=2) + "\n")


def expect(actual, old, where):
    if actual != old:
        sys.exit("想定と違う: %s\n  いま: %r\n  想定: %r" % (where, actual, old))


def text_replace(path, old, new, count=1):
    with io.open(path, encoding="utf-8") as fh:
        s = fh.read()
    if s.count(old) != count:
        sys.exit("想定と違う: %s に %r が %d か所（想定 %d）" % (path, old, s.count(old), count))
    with io.open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(s.replace(old, new))


done = []

# 09-03 副題: 何の 2 cm か、何の 2 万 km かを書く
o = load("09-03")
expect(o["lead"], "2 cm は、2 万 km の 10 億分の 1", "09-03 lead")
o["lead"] = "地上の位置の 2 cm は、衛星までの 2 万 km の 10 億分の 1"
save("09-03", o); done.append("09-03 lead")

# 09-04 カード 2: 消すのは共通の分
o = load("09-04")
expect(o["steps"][1]["body"], "誤差の正体を\n知り、差を\n取って消す", "09-04 steps[1].body")
o["steps"][1]["body"] = "誤差の正体を\n知り、共通の\n分を差で消す"
save("09-04", o); done.append("09-04 steps[1].body")

# 09-11 凡例 2 行目: 「放送される」をやめる
o = load("09-11")
expect(o["legend"][1]["text"], "衛星 i の位置（放送される）", "09-11 legend[1]")
o["legend"][1]["text"] = "衛星 i の位置（既知）"
save("09-11", o); done.append("09-11 legend[1]")

# 09-20 図 2 枚の依頼文: 灰色の線は重なりのまん中で出会って終わる
o = load("09-20")
old = "各衛星から、その衛星の帯のまん中へ、淡い灰色の細い半径の線を 1 本ずつ引く（どの衛星の帯かを示す）。"
new = ("各衛星から、赤紫の重なりのまん中まで、淡い灰色の細い線を 1 本ずつ引く"
       "（測った距離。2 本は重なりのまん中で出会って終わり、途中で交差しない）。")
n = 0
for f in o["figures"]:
    if old in f["brief"]:
        f["brief"] = f["brief"].replace(old, new); n += 1
expect(n, 2, "09-20 figures[].brief の置き換え数")
save("09-20", o); done.append("09-20 figures brief x2")

# 09-21 表: 「数 m 以内」は上限に読める
o = load("09-21")
expect(o["table"]["rows"][4][1], "数 m 以内", "09-21 rows[4][1]")
o["table"]["rows"][4][1] = "数 m"
save("09-21", o); done.append("09-21 table")

# 09-26 凡例 1 行目: 字が縮まない長さに
o = load("09-26")
expect(o["legend"][0]["text"], "波の数（整数。わからない）", "09-26 legend[0]")
o["legend"][0]["text"] = "波の数（未知の整数）"
save("09-26", o); done.append("09-26 legend[0]")

# 09-28 表の下の 1 行: 3 つの方式の中での話
o = load("09-28")
expect(o["bullets"], ["測量に使うのは干渉測位"], "09-28 bullets")
o["bullets"] = ["3 つのうち、測量に使うのは干渉測位"]
save("09-28", o); done.append("09-28 bullets")

# 09-30 図のラベル: 「同じ衛星」→「2 台で同じ衛星」
o = load("09-30")
labels = o["figure"]["labels"]
expect("同じ衛星" in labels, True, "09-30 labels")
o["figure"]["labels"] = ["2 台で同じ衛星" if x == "同じ衛星" else x for x in labels]
if "同じ衛星" in o["figure"]["brief"]:
    o["figure"]["brief"] = o["figure"]["brief"].replace("「同じ衛星」", "「2 台で同じ衛星」")
save("09-30", o); done.append("09-30 figure.labels")

# 09-41 箇条 3 行目: 範囲の数値をやめる
o = load("09-41")
expect(o["bullets"][2], "日本のジオイドは楕円体の約 20〜40 m 上", "09-41 bullets[2]")
o["bullets"][2] = "日本のジオイドは楕円体の数十 m 上"
save("09-41", o); done.append("09-41 bullets[2]")

# 09-45 題: アンテナの精度（2〜3 cm）と走った跡のずれ（数 cm）を混ぜない
o = load("09-45")
expect(o["title"], "RTK の 2〜3 cm で、トラクタは自動で直進する", "09-45 title")
o["title"] = "RTK で位置を知り、トラクタは自動で直進する"
save("09-45", o); done.append("09-45 title")

# 09-54 答えの帯: 比べたのは閉合差
o = load("09-54")
expect(o["result"]["text"], "高さ 65 mm が許容範囲 60 mm を超える。不合格、再測", "09-54 result.text")
o["result"]["text"] = "高さの閉合差 65 mm が許容範囲 60 mm を超える。再測"
save("09-54", o); done.append("09-54 result.text")

# 演習の解答: 原因の見当は加点（設問は「次に行うこと」だけを聞いている）
text_replace(
    os.path.join(EX, "exercise_answers.md"),
    "- 次にすることは再測か。観測値を書き換えて合格にしていないか。原因の見当（アンテナ高の測り間違い・入力の間違い、上空視界、反射）が 1 つでも書けているか。",
    "- 次にすることは再測か。観測値を書き換えて合格にしていないか。\n"
    "- 設問は「次に行うこと」だけを聞いている。原因の見当（アンテナ高の測り間違い・入力の間違い、上空視界、反射）まで書けていれば加点する。")
done.append("exercise_answers.md 採点欄")

# 配布資料: RTK 法の観測距離（どの 2 局の間か、標準か）と、点検の手順
text_replace(
    os.path.join(EX, "handout_観測方法と網平均.md"),
    "- RTK 法の観測距離は、直接観測法で 500 m 以内。間接観測法は、固定局と移動局の間が 10 km 以内。",
    "- RTK 法の観測距離は、直接観測法では、固定局と移動局の間を 500 m 以内とするのが標準。"
    "間接観測法では、固定局と移動局の間が 10 km 以内で、求める移動局どうしの間を 500 m 以内とするのが標準。")
text_replace(
    os.path.join(EX, "handout_観測方法と網平均.md"),
    "3. **点検**: 環閉合差と、重複する基線の較差を、許容範囲と比べる。",
    "3. **点検**: 環閉合差か、重複する基線の較差を、許容範囲と比べる（基本はどちらか一方。今回の演習は環閉合差）。")
done.append("handout 2 か所")

# 小レポートの課題文: 方式の名前は 5 つに限らない
text_replace(
    os.path.join(EX, "report_assignment.md"),
    "2. **どの測位方式か**: 単独測位、DGNSS、スタティック法、RTK 法、ネットワーク型 RTK 法のどれか。授業で学んだ名前を使う。",
    "2. **どの測位方式か**: 授業で学んだ名前を使う（単独測位、DGNSS、スタティック法、RTK 法、ネットワーク型 RTK 法など。"
    "短縮スタティック法やキネマティック法でもよい）。")
done.append("report_assignment.md")

print("%d items" % len(done))
for d in done:
    print(" -", d.encode("ascii", "backslashreplace").decode("ascii"))
