#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""仕様 JSON を 1 枚数行の一覧にして、全体の整合を目で確かめるための出力を作る。

使い方:
  python scripts/deck_v2/dump_specs.py <デッキのディレクトリ> [--mode face|tex|fig|bridge|notes] [--from 07-01] [--to 07-20]
    face   : 題・面の文字・式・表・図 ID（既定）
    tex    : 式だけ（色マクロと記号の確かめ用）
    fig    : 図の ID・box・kind・labels・brief
    bridge : bridge_out と次の枚の bridge_in が一致しない組だけ
    notes  : notes の全文
"""
import argparse
import json
import sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass


def cell(c):
    if isinstance(c, dict):
        if "tex" in c:
            return "$" + c["tex"] + "$"
        return c.get("text", "") + ("{" + c.get("color", "") + "}" if c.get("color") else "")
    return str(c)


def texs(o, out):
    if isinstance(o, dict):
        for k, v in o.items():
            if k == "tex" and isinstance(v, str):
                out.append(v)
            else:
                texs(v, out)
    elif isinstance(o, list):
        for v in o:
            texs(v, out)


def figs(s):
    r = []
    if "figure" in s:
        r.append(s["figure"])
    r.extend(s.get("figures", []))
    return r


def face(s):
    L = [f"## {s['id']} | {s['layout']} | sec {s.get('section_no')} | {s.get('title', '')}"]
    if s.get("subtitle"):
        L.append(f"  subtitle: {s['subtitle']}")
    if s.get("lead"):
        L.append(f"  lead: {s['lead']}")
    for b in s.get("bullets", []):
        L.append(f"  ・{b}")
    for f in s.get("formulas", []):
        L.append(f"  式{f.get('size', '?')}: {f['tex']}")
    for g in s.get("legend", []):
        L.append(f"  凡例: {g.get('tex', '')} = {g.get('text', '')}")
    if "big" in s:
        b = s["big"]
        L.append(f"  big: {b.get('value')} {b.get('unit', '')} / {b.get('caption', '')}")
    for i, st in enumerate(s.get("steps", []), 1):
        L.append(f"  step{i}: {st.get('head', '')} / {st.get('body', '')}" + (f" / ${st['tex']}$" if st.get("tex") else ""))
    for c in s.get("compare", []):
        L.append(f"  列[{c.get('color', '')}] {c.get('head', '')}: " + " ｜ ".join(c.get("items", []))
                 + (f" / ${c['tex']}$" if c.get("tex") else "") + (f" / 図 {c['figure_id']}" if c.get("figure_id") else ""))
    for i, p in enumerate(s.get("points", []), 1):
        L.append(f"  要点{i}: {p.get('head', '')} / {p.get('body', '')}" + (f" / ${p['tex']}$" if p.get("tex") else ""))
    for g in s.get("given", []):
        L.append(f"  与件: {g.get('label', '')} = {g.get('value', '') or '$' + g.get('tex', '') + '$'}")
    for i, q in enumerate(s.get("questions", []), 1):
        L.append(f"  問({i}): {q}")
    if "result" in s:
        r = s["result"]
        L.append("  答: " + (r.get("text") or "$" + r.get("tex", "") + "$"))
    if "table" in s:
        t = s["table"]
        L.append("  表: " + " | ".join(cell(c) for c in t.get("columns", []))
                 + f"   [hl_rows={t.get('highlight_rows', [])} hl_cells={t.get('highlight_cells', [])} total={t.get('total_row', False)}]")
        for r in t.get("rows", []):
            L.append("      " + " | ".join(cell(c) for c in r))
    for f in figs(s):
        if f.get("reuse"):
            L.append(f"  図: [={f['id']}] {f.get('box')}")
        else:
            L.append(f"  図: {f['id']} {f.get('box')} {f.get('kind')} labels={f.get('labels', [])}")
    return L


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("deck")
    ap.add_argument("--mode", default="face")
    ap.add_argument("--from", dest="lo", default="")
    ap.add_argument("--to", dest="hi", default="")
    a = ap.parse_args()
    deck = Path(a.deck)
    order = json.loads((deck / "spec" / "deck.json").read_text(encoding="utf-8"))["order"]
    specs = []
    for sid in order:
        p = deck / "spec" / "slides" / f"{sid}.json"
        if not p.exists():
            print(f"!! {sid}: ファイルなし")
            continue
        specs.append(json.loads(p.read_text(encoding="utf-8")))
    sel = [s for s in specs if (not a.lo or s["id"] >= a.lo) and (not a.hi or s["id"] <= a.hi)]
    if a.mode == "face":
        for s in sel:
            print("\n".join(face(s)))
    elif a.mode == "tex":
        for s in sel:
            out = []
            texs(s, out)
            for t in out:
                print(f"{s['id']}: {t}")
    elif a.mode == "fig":
        for s in sel:
            for f in figs(s):
                if f.get("reuse"):
                    print(f"{s['id']}: [={f['id']}] {f.get('box')}")
                else:
                    print(f"{s['id']}: {f['id']} {f.get('box')} {f.get('kind')} labels={f.get('labels', [])}\n    {f.get('brief', '')}")
    elif a.mode == "bridge":
        n = 0
        for x, y in zip(specs, specs[1:]):
            bo, bi = x.get("bridge_out", ""), y.get("bridge_in", "")
            if bo != bi:
                n += 1
                print(f"{x['id']} 渡: {bo}\n{y['id']} 受: {bi}\n")
        print(f"--- 不一致 {n} 組 / {len(specs) - 1}")
    elif a.mode == "notes":
        for s in sel:
            notes = s.get("notes", "")
            if isinstance(notes, list):
                notes = "\n".join(notes)
            print(f"## {s['id']} {s.get('title', '')}\n{notes}\n")


if __name__ == "__main__":
    main()
