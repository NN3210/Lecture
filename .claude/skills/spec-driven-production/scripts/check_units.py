#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""1 単位 1 ファイルの仕様 JSON を、決まり（rules JSON）に照らして検査する。

使い方:
    python check_units.py --rules rules.json <仕様の JSON または そのディレクトリ> [...]

- ERROR が 1 つでもあれば終了コード 1（WARN だけなら 0）。決まりの読み込みに失敗したら 2。
- ファイルを 1 つだけ渡すと、その単位の中だけを調べる（書き手が自分の 1 ファイルを確かめる使い方）。
- ディレクトリを渡すと、単位どうしの検査（ID の重複、並び順ファイルとの過不足、前後のつながり）も行う。
- 決まりの書式は references/rules_and_specs.md と templates/rules.example.json。
"""
import argparse
import json
import math
import re
import sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

EMPTY = ("", None, [], {})


def toks(path):
    """'steps[].body' → ['steps', '[]', 'body']"""
    return re.findall(r"\[\]|[^.\[\]]+", path)


def walk(obj, tokens, label=""):
    """経路に当たる値を (ラベル, 値) で順に返す。無い経路は何も返さない。"""
    if not tokens:
        yield label, obj
        return
    t, rest = tokens[0], tokens[1:]
    if t == "[]":
        if isinstance(obj, list):
            for i, v in enumerate(obj):
                yield from walk(v, rest, f"{label}[{i}]")
    elif isinstance(obj, dict) and t in obj:
        yield from walk(obj[t], rest, f"{label}.{t}" if label else t)


def as_list(v):
    return v if isinstance(v, list) else [v]


def applies(rule, unit):
    """rule の when（すべて当てはまるときだけ）と unless（当てはまるときは除く）を見る。"""
    if not isinstance(rule, dict):
        return True
    for key, want in (("when", True), ("unless", False)):
        cond = rule.get(key)
        if not cond:
            continue
        hit = all(unit.get(k) in as_list(v) for k, v in cond.items())
        if hit != want:
            return False
    return True


class Report:
    def __init__(self):
        self.rows = []

    def add(self, level, uid, where, msg):
        self.rows.append((level.upper(), uid, where, msg))

    def count(self, level):
        return sum(1 for r in self.rows if r[0] == level)


class Checker:
    def __init__(self, rules):
        self.rules = rules
        w = rules.get("width", {})
        self.half = float(w.get("half", 0.5))
        self.strip = re.compile(w["strip"]) if w.get("strip") else None
        self.ratio = float(rules.get("hard_ratio", 1.2))
        self.face = rules.get("face_paths", [])

    def width(self, s):
        if self.strip:
            s = self.strip.sub("", s)
        return sum(self.half if ord(c) < 128 else 1.0 for c in s)

    def unit(self, u, uid, R):
        rules = self.rules
        allowed = rules.get("allowed_keys")
        if allowed:
            for k in u:
                if k not in allowed:
                    R.add("ERROR", uid, k, "決まりにない項目")
        for rule in rules.get("require", []):
            path = rule if isinstance(rule, str) else rule["path"]
            if not applies(rule, u):
                continue
            vals = [v for _, v in walk(u, toks(path))]
            if not vals or any(v in EMPTY for v in vals):
                R.add("ERROR", uid, path, "必須の項目が無い、または空")
        for rule in rules.get("lengths", []):
            if not applies(rule, u):
                continue
            for label, v in walk(u, toks(rule["path"])):
                if not isinstance(v, str):
                    R.add("ERROR", uid, label, f"文字列ではない: {v!r}")
                    continue
                w = self.width(v)
                if "max" in rule:
                    limit = rule["max"]
                    hard = rule.get("hard", math.floor(limit * self.ratio))
                    if w > hard:
                        R.add("ERROR", uid, label, f"{w:g} 字（上限 {limit} 字、{hard} 字を超えると ERROR）「{v}」")
                    elif w > limit:
                        R.add("WARN", uid, label, f"{w:g} 字（上限 {limit} 字）「{v}」")
                if "min" in rule and w < rule["min"]:
                    R.add(rule.get("min_level", "WARN"), uid, label, f"{w:g} 字（下限 {rule['min']} 字）")
        for rule in rules.get("counts", []):
            if not applies(rule, u):
                continue
            for label, v in walk(u, toks(rule["path"])):
                if not isinstance(v, list):
                    R.add("ERROR", uid, label, "並び（配列）ではない")
                    continue
                level = rule.get("level", "ERROR")
                if "max" in rule and len(v) > rule["max"]:
                    R.add(level, uid, label, f"{len(v)} 個（上限 {rule['max']} 個）")
                if "min" in rule and len(v) < rule["min"]:
                    R.add(level, uid, label, f"{len(v)} 個（下限 {rule['min']} 個）")
        for rule in rules.get("banned", []):
            if not applies(rule, u):
                continue
            rx = re.compile(rule["pattern"])
            for path in rule.get("paths", self.face):
                for label, v in walk(u, toks(path)):
                    if isinstance(v, str):
                        m = rx.search(v)
                        if m:
                            R.add(rule.get("level", "ERROR"), uid, label,
                                  f"書かない言葉「{m.group(0)}」（{rule.get('why', '')}）「{v}」")
        for rule in rules.get("match", []):
            if not applies(rule, u):
                continue
            rx = re.compile(rule["pattern"])
            negate = bool(rule.get("negate"))
            for label, v in walk(u, toks(rule["path"])):
                if isinstance(v, str) and (rx.search(v) is None) != negate:
                    R.add(rule.get("level", "WARN"), uid, label, f"{rule.get('why', '形が決まりと違う')}「{v}」")

    def cross(self, units, unit_dir, R):
        """units: [(uid, 仕様, ファイル)]。ディレクトリを渡されたときだけ呼ぶ。"""
        rules = self.rules
        seen = {}
        for uid, _, f in units:
            if uid in seen:
                R.add("ERROR", uid, "id", f"ID が重複（{seen[uid].name} と {f.name}）")
            seen[uid] = f
        for path in rules.get("unique", []):
            first = {}
            for uid, u, _ in units:
                for label, v in walk(u, toks(path)):
                    if isinstance(v, (str, int)) and v in first:
                        R.add("ERROR", uid, label, f"「{v}」が {first[v]} と重複")
                    elif isinstance(v, (str, int)):
                        first[v] = uid
        order = [uid for uid, _, _ in units]
        spec = rules.get("order")
        if spec:
            of = (unit_dir / spec["file"]).resolve()
            if not of.exists():
                R.add("ERROR", "-", spec["file"], "並び順のファイルが無い")
            else:
                listed = [x if isinstance(x, str) else x.get("id")
                          for x in json.loads(of.read_text(encoding="utf-8")).get(spec.get("key", "order"), [])]
                for x in listed:
                    if x not in seen:
                        R.add("ERROR", str(x), of.name, "並び順にあるが、仕様のファイルが無い")
                for uid in seen:
                    if uid not in listed:
                        R.add("ERROR", uid, of.name, "仕様のファイルはあるが、並び順に無い")
                order = [x for x in listed if x in seen]
        chain = rules.get("chain")
        if chain:
            by_id = {uid: u for uid, u, _ in units}
            for a, b in zip(order, order[1:]):
                out, inn = by_id[a].get(chain["from"]), by_id[b].get(chain["to"])
                if out != inn:
                    R.add(chain.get("level", "WARN"), b, chain["to"],
                          f"前の単位 {a} の {chain['from']}「{out}」と一致しない「{inn}」")
        return order


def main():
    ap = argparse.ArgumentParser(description="1 単位 1 ファイルの仕様 JSON を決まりに照らして検査する")
    ap.add_argument("--rules", required=True)
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--no-warn", action="store_true", help="WARN を表示しない（数だけ出す）")
    a = ap.parse_args()
    try:
        rules = json.loads(Path(a.rules).read_text(encoding="utf-8"))
        ck = Checker(rules)
    except Exception as e:  # 決まりそのものが読めない
        print(f"決まりを読めない: {e}")
        return 2
    id_field = rules.get("id_field", "id")
    R = Report()
    total, order_all = 0, []
    for p in map(Path, a.paths):
        files = sorted(p.glob("*.json")) if p.is_dir() else [p]
        units = []
        for f in files:
            try:
                u = json.loads(f.read_text(encoding="utf-8"))
            except Exception as e:
                R.add("ERROR", f.stem, f.name, f"JSON として読めない: {e}")
                continue
            if not isinstance(u, dict):
                R.add("ERROR", f.stem, f.name, "いちばん外側がオブジェクトではない")
                continue
            uid = str(u.get(id_field, f.stem))
            if rules.get("id_matches_filename", True) and uid != f.stem:
                R.add("ERROR", uid, id_field, f"ID とファイル名（{f.name}）が違う")
            ck.unit(u, uid, R)
            units.append((uid, u, f))
        total += len(units)
        order_all += ck.cross(units, p, R) if p.is_dir() else [uid for uid, _, _ in units]
    pos = {uid: i for i, uid in enumerate(order_all)}
    for level, uid, where, msg in sorted(R.rows, key=lambda r: (pos.get(r[1], -1), r[0])):
        if level == "WARN" and a.no_warn:
            continue
        print(f"{level:<5} {uid} {where}: {msg}")
    print(f"単位 {total}　ERROR {R.count('ERROR')}　WARN {R.count('WARN')}")
    return 1 if R.count("ERROR") else 0


if __name__ == "__main__":
    sys.exit(main())
