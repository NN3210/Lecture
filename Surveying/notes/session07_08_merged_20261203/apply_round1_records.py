# -*- coding: utf-8 -*-
"""全数点検の仕分け（1 回目）を、構成案 outline_78.md・対応表 base_map.json・deck.json に入れる。"""
import json
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
root = Path(sys.argv[1])
N = root / "notes/session07_08_merged_20261203"
D = root / "materials/slides/第07-08回_水準測量_統合90分"

# ---------------------------------------------------------------- outline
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


def sub_once(old, new):
    global lines
    t = nl.join(lines)
    assert t.count(old) == 1, (old, t.count(old))
    lines = t.replace(old, new).split(nl)


sub_once("78-33（標尺補正の計算例。宿題 1 の答えで代える）、78-42（区間ごとの再測の判定）、78-53（球差の導出。結果は 78-54 に出る）、78-58（器械高と器高）、78-62（相互観測）。",
         "78-33（標尺補正の計算例。宿題 1 の答えで代える）、78-53（球差の導出。結果は 78-54 に出る）、78-58（器械高と器高）、78-62（相互観測）。78-42（区間ごとの再測の判定）は、次の 78-43 が「区間②だけが超えた」ことを受けて始まるので飛ばさない。")

set_line("78-01", "面の変更:", "面の変更: title「水準測量 — 測る・消す・確かめる・広げる」、subtitle「測量学 第7・8回（90 分）」")

set_line("78-04", "1. 測る", "1. 測る ｜ 読みの差から標高を出す")
set_line("78-04", "2. 消す", "2. 消す ｜ 手順と補正で誤差を消す")
set_line("78-04", "3. 確かめる", "3. 確かめる ｜ 残った差を検査して配る")
set_line("78-04", "4. 広げる", "4. 広げる ｜ 遠くは角度と衛星で測る")

set_line("78-08", "面の変更:", "面の変更: title「現場では、近くの水準点の標高に高低差を足す」、lead「水準点: 標高の分かった既知点。主な道路沿いに約 2 km ごと」")
add_after_head("78-09", "面の変更: lead「標尺（目盛のついた棒）の読みは、視線から地面の点までの高さ」（標尺の説明が面に無かったため）")
add_after_head("78-11", "面の変更: lead「円形気泡管を見ながら、整準ねじで器械をほぼ水平にする」（次の枚の「振り子が自動で保つ」と食い違わない言い方にする）")
add_after_head("78-12", "面の変更: title「誰が水平にし、誰が読むかで、レベルは 3 種類」")
set_line("78-14", "notes:", "notes: 元 07-24 の話を足す（もりかえ点の標尺は、前視と後視の 2 回を読み終えるまでその場から動かさない。標尺が動くと前後のつながりが切れる）。最後の 1 文を渡に合わせる。")

set_line("78-31", "題:", "題: ③ 十字線を、正しい読み 1.167 m に合わせる")
set_line("78-31", "legend", r"legend（1 行）: `\er{e}` ｜ 30 m 分の読みのずれ（`b_2` の説明は前の枚 78-30 の凡例にある）")
sub_once("第3回の巻尺の補正（1 m あたりの誤差 × 測った長さ）", "距離測量の巻尺の補正（1 m あたりの誤差 × 測った長さ）")

set_line("78-39", "面の変更:", r"面の変更: title「誤差は √<i>n</i> でたまり、許容範囲は √<i>S</i> に比例する」。legend の 3・4 行目を `\sigma` ｜ 据付 1 回の誤差、`m\sqrt{S}` ｜ 許容範囲（<i>m</i> は係数）にする（08-08 を合わせたので、σ の説明が面から消えていた）")
add_after_head("78-41", "面の変更: bullets の 1 行目を「大きさの平均 +2.529 m を採用する」にする（78-36 の「大きさの平均」と言い方をそろえる）")

set_line("78-46", "面の変更:", r"面の変更: legend から `\er{w}` ｜ 閉合差 の行を外す（78-44・78-45 で説明済み。主役の式を大きく見せる）。「長い区間ほど据付が多く、誤差も多く入る」は面に収まらないので notes で話す")
set_line("78-46", "渡:", "渡: 実際の路線で確かめる。観測高低差の合計はいくつか")
set_line("78-47", "受:", "受: 実際の路線で確かめる。観測高低差の合計はいくつか")
add_after_head("78-48", r"面の変更: formulas の 1 本目の (H_B − H_A) を `(\kn{H_B} - \kn{H_A})` にする（78-44 の同じ式と色をそろえる）")

set_line("78-54", "legend", r"legend（3 行）: `\er{c}` ｜ 両差 ／ `\dfrac{d^2}{2R}` ｜ 球差。その <i>k</i> 倍が気差 ／ `k` ｜ 屈折係数（標準 0.13）")
set_line("78-54", "lead:", "lead: なし（「屈折係数 k = 0.13 なら、球差の 87 % が残る」は面に収まらないので notes で話す）")

set_line("78-57", "面の変更:", "面の変更: title「<i>s</i> sin <i>α</i> に、器械高 <i>i</i> と目標高 <i>t</i> を合わせる」、lead「斜距離 <i>s</i> と高低角 <i>α</i> を測る。<i>s</i> sin <i>α</i> は器械の中心から目標まで」")
set_line("78-59", "legend", r"legend（3 行）: `s,\ \alpha` ｜ 斜距離、高低角（仰角 +、俯角 −） ／ `\kn{i},\ \tg{t}` ｜ 器械高、目標高 ／ `\er{c}` ｜ 両差（<i>d</i> は水平距離）")
set_line("78-59", "lead:", "lead: なし（面に収まらないので、仰角・俯角の符号は凡例の 1 行目と notes で言う）")

add_after_head("78-64", "面の変更: lead を足す「楕円体: 地球の形を近似した、なめらかな面」（楕円体の説明が面に無かったため）")
add_after_head("78-68", "面の変更: table の GNSS 標高測量の行の「楕円体高−ジオイド高」を「楕円体高 − ジオイド高」にする（− の前後に空白。長音符に見えるため）")
set_line("78-68", "渡:", "渡: 今日の内容を 4 点に絞ると、何になるか")
set_line("78-69", "4. 広げる", r"4. 広げる ｜ 三角水準は両差を加える。衛星からは楕円体高 − ジオイド高 ｜ `H = h - N`（色なし。この枚の青・橙は後視・前視の意味で使っている）")
set_line("78-69", "受:", "受: 今日の内容を 4 点に絞ると、何になるか")
set_line("78-73", "面の変更:", "面の変更: bullets を 3 行にする（元の 2 行のあとに「演習・宿題の答え合わせは次回の最初」を足す）")
sub_once("| 08-18 | 長い区間ほど据付が多い | 78-46 の lead と notes |", "| 08-18 | 長い区間ほど据付が多い | 78-46 の notes |")

p.write_text(nl.join(lines), encoding="utf-8", newline="")
print("outline ok")

# ---------------------------------------------------------------- base_map（1 枚 1 行の書式を保つ）
p = N / "base_map.json"
t = p.read_text(encoding="utf-8")
CH = {
    "78-09": ["lead"], "78-11": ["lead"], "78-12": ["title"], "78-39": ["title", "legend"],
    "78-41": ["bullets"], "78-46": ["legend"], "78-48": ["formulas"], "78-64": ["lead"], "78-68": ["table"],
}
for sid, ch in CH.items():
    pat = re.compile(r'("%s": \{.*?"changed": )\[[^\]]*\]' % re.escape(sid))
    assert len(pat.findall(t)) == 1, sid
    t = pat.sub(lambda m: m.group(1) + json.dumps(ch, ensure_ascii=False), t)
json.loads(t)
p.write_text(t, encoding="utf-8", newline="")
print("base_map ok")

# ---------------------------------------------------------------- deck.json の題
p = D / "spec/deck.json"
t = p.read_text(encoding="utf-8")
old = '"title": "水準測量 — 高さを測り、確かめ、広げる"'
assert t.count(old) == 1
t = t.replace(old, '"title": "水準測量 — 測る・消す・確かめる・広げる"')
json.loads(t)
p.write_text(t, encoding="utf-8", newline="")
print("deck.json ok")
