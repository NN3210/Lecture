# -*- coding: utf-8 -*-
"""全数点検の仕分け（2 回目）を、構成案 outline_78.md と対応表 base_map.json に入れる（1 回かぎり）。
使い方: python notes/session07_08_merged_20261203/apply_round2_records.py .   （Surveying/ で実行）"""
import json
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
root = Path(sys.argv[1])
N = root / "notes/session07_08_merged_20261203"

p = N / "outline_78.md"
s = p.read_text(encoding="utf-8")
nl = "\r\n" if "\r\n" in s else "\n"
lines = s.split(nl)


def sec_range(sid):
    a = next(i for i, l in enumerate(lines) if l.startswith(f"### {sid} "))
    b = next((i for i in range(a + 1, len(lines)) if lines[i].startswith("### ") or lines[i].startswith("## ")
              or lines[i].startswith("---")), len(lines))
    return a, b


def set_line(sid, prefix, new):
    a, b = sec_range(sid)
    hit = [i for i in range(a, b) if lines[i].startswith(prefix)]
    assert len(hit) == 1, (sid, prefix, hit)
    lines[hit[0]] = new


def add_after_head(sid, new):
    a, _ = sec_range(sid)
    assert not lines[a + 1].startswith("面の変更"), (sid, lines[a + 1])
    lines.insert(a + 1, new)


def append_to(sid, prefix, tail):
    a, b = sec_range(sid)
    hit = [i for i in range(a, b) if lines[i].startswith(prefix)]
    assert len(hit) == 1, (sid, prefix, hit)
    lines[hit[0]] = lines[hit[0]] + tail


B1 = "平均海面は海の上にしかない。陸の上で 0 m をどう固定するのか"
B2 = "区間が合格しても、路線全体にはずれが残る。どう定義するか"

set_line("78-04", "lead:", "lead: 1・2 節で測り、3 節で消し、4 節で確かめ、5・6 節で広げる（4 つの箱の番号と節の番号が合わないので、対応を面に出す。演習 2 回の予告は notes で言う）")
set_line("78-06", "渡:", "渡: " + B1)
set_line("78-07", "受:", "受: " + B1)
append_to("78-23", "面の変更:", "。questions の (1) を「(1) プリントの野帳の HI と標高の欄を埋めよ」にする（配るプリントは、読みを書き入れた野帳の HI と標高を埋める形。元の第7回の枚は「野帳を作り」で、プリントと合っていなかった）")
add_after_head("78-28", "面の変更: title「傾き <i>ε</i> そのものは、杭打ち法で調べる」（78-25 の題と同じく ε を斜体にする）")
set_line("78-43", "渡:", "渡: " + B2)
set_line("78-44", "受:", "受: " + B2)
append_to("78-46", "面の変更:", "。bullets の 1 行目「符号は閉合差の逆」も外す（収めるための縮小で本文が約 21 pt になっていた。式の負号と notes で言う）")
append_to("78-48", "面の変更:", r"。legend の `S` の説明を「路線の全長 (km)」にする（78-46 の「路線の全長」と呼び名をそろえる）")
set_line("78-51", "面の変更:", "面の変更: lead「3 節で「等視距で消える」とした球差と気差の、しくみと大きさ」（原因は 78-27 で一言ふれている。この節で扱うのは、しくみと大きさ）")
add_after_head("78-56", "面の変更: compare の 1 列目の 2 行目を「前後を等視距にして両差を消す」にする（題と 3 節の言い方「等視距」にそろえ、何を消すかを書く）")
add_after_head("78-63", "面の変更: lead「高さは、どの面を基準にするかで値が変わる」（「どの面から測るかで 3 種類」は、3 種類の高さと 3 つの面を取り違えやすい）")
append_to("78-68", "面の変更:", "。columns の 2 つ目を「使う量」にする（ジオイド高は現場で測る量ではない）")
set_line("78-69", "4. 広げる", r"4. 広げる ｜ 三角水準は両差を加える。衛星からは標高 = 楕円体高 − ジオイド高 ｜ `H = h - N`（色なし。この枚の青・橙は後視・前視の意味で使っている）")
set_line("78-70", "3. 許容範囲と配分", "3. 許容範囲と配分 ｜ 超えた区間は再測。内側の閉合差は距離に比例して配る")
append_to("78-75", "面の変更:", "。table の「補正量 (mm)」の次に「補正後 (m)」の列を足す（+2.314、−1.052、+0.872、−2.134、計 0.000。プリントの表にこの欄がある）")

t = nl.join(lines)
for old, new in [("（答えは付録の 78-74）", "（答えは付録の 74 枚目。話す原稿では言わない）")]:
    assert t.count(old) == 1, old
    t = t.replace(old, new)
p.write_text(t, encoding="utf-8", newline="")
print("outline ok")

p = N / "base_map.json"
t = p.read_text(encoding="utf-8")
CH = {
    "78-23": ["title", "questions"], "78-28": ["title"], "78-46": ["legend", "bullets"],
    "78-48": ["formulas", "legend"], "78-56": ["compare"], "78-63": ["lead"], "78-75": ["title", "table"],
}
for sid, ch in CH.items():
    pat = re.compile(r'("%s": \{.*?"changed": )\[[^\]]*\]' % re.escape(sid))
    assert len(pat.findall(t)) == 1, sid
    t = pat.sub(lambda m: m.group(1) + json.dumps(ch, ensure_ascii=False), t)
json.loads(t)
p.write_text(t, encoding="utf-8", newline="")
print("base_map ok")
