#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""統合版（第7・8回を 1 回にまとめた 78-NN）の仕様を、元の仕様・構成案と機械で突き合わせる。

使い方:
    python scripts/deck_v2/check_merged.py                        # 全枚
    python scripts/deck_v2/check_merged.py --only 78-13,78-14     # 指定した枚だけ
    python scripts/deck_v2/check_merged.py --map <base_map.json>  # 既定は notes/session07_08_merged_20261203/base_map.json

構成案は対応表と同じフォルダの outline_78.md を読む。対応表の deck・bases は Surveying からの相対経路（絶対経路も可）。
調べること:
  1 仕様ファイルの有無（全枚のときは対応表にないファイルも）
  2 id・session（78）・section_no（対応表の sec）
  3 種別 S の枚: layout と面の項目が主の元と同じか（changed に挙げた項目は除く）
  4 図: {"id","box","reuse": true} の 3 項目だけか、対応表の並びと同じか、assets/figures/<id>.png があるか
  5 deck.json の order で隣り合う枚の 渡 → 受
  6 構成案の 受・渡・題（S の枚は「面の変更:」の title「…」。題の明示改行 \n は空白か無しとみなす）
  7 言葉: 面の「前回」「第7回」「第8回」「問 1」「問 2」「次回」、つなぎの「前回」、notes の「第7回」「第8回」「今日と次回」（ERROR）と「前回」「次回」（WARN）
--only のときは 1〜4・6・7 を指定した枚だけに、5 を指定した枚とその前後の組だけに行う。
ERROR が 1 つでもあれば終了コード 1。字数や禁止語などの書式は validate_specs.py が受け持つ。
"""
import argparse
import json
import re
import sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_MAP = ROOT / "notes" / "session07_08_merged_20261203" / "base_map.json"
OUTLINE_NAME = "outline_78.md"
SESSION = 78

FACE_KEYS = ("title", "subtitle", "lead", "bullets", "formulas", "legend", "table", "big", "steps",
             "compare", "points", "given", "questions", "result")
NOT_TEXT = {"tex", "color", "size", "align", "figure_id", "highlight_rows", "highlight_cells", "total_row"}
FIG_KEYS = {"id", "box", "reuse"}

RX_S7 = re.compile(r"第\s?[7７]\s?回")
RX_S8 = re.compile(r"第\s?[8８]\s?回")
FACE_BANNED = [
    (re.compile(r"前回"), "前回"),
    (RX_S7, "第7回"),
    (RX_S8, "第8回"),
    (re.compile(r"問\s?[1１]"), "問 1"),
    (re.compile(r"問\s?[2２]"), "問 2"),
]
FACE_NEXT_OK = {"78-23", "78-50", "78-71", "78-72", "78-73"}
BRIDGE_PREV_OK = {"78-01", "78-02"}
NOTES_BANNED = [(RX_S7, "第7回"), (RX_S8, "第8回"), (re.compile(r"今日と次回"), "今日と次回")]
SENT_RE = re.compile(r"[^。？！?!]+[。？！?!]?")
HEAD_RE = re.compile(r"^###\s+(\d\d-\d\d)\s*\|")
MISSING = object()


class Out:
    def __init__(self):
        self.n_err = 0
        self.n_warn = 0

    def err(self, sid, field, msg):
        self.n_err += 1
        print(f"ERROR {sid} {field}: {msg}")

    def warn(self, sid, field, msg):
        self.n_warn += 1
        print(f"WARN  {sid} {field}: {msg}")


def short(v, n=60):
    if v is MISSING:
        return "（なし）"
    s = v if isinstance(v, str) else json.dumps(v, ensure_ascii=False)
    return s if len(s) <= n else s[:n] + "…"


def load_json(path):
    """(データ, エラー文) を返す。"""
    try:
        return json.loads(Path(path).read_text(encoding="utf-8-sig")), None
    except FileNotFoundError:
        return None, f"ファイルがない: {Path(path).name}"
    except Exception as ex:
        return None, f"JSON として読めない: {ex}"


def resolve(p):
    return ROOT / p  # p が絶対経路ならそのまま


def take_bracket(s, start):
    """s[start] が「の位置。対応する」までの中身を返す（入れ子の「」も数える）。"""
    depth = 0
    for i in range(start, len(s)):
        c = s[i]
        if c == "「":
            depth += 1
        elif c == "」":
            depth -= 1
            if depth == 0:
                return s[start + 1:i]
    return None


def parse_outline(path):
    """{id: {"受": str, "渡": str, "題": str, "face_title": str}} を返す。"""
    items = {}
    cur = None
    for line in Path(path).read_text(encoding="utf-8-sig").splitlines():
        m = HEAD_RE.match(line)
        if m:
            cur = m.group(1)
            items[cur] = {}
            continue
        if line.startswith("#") or line.startswith("---"):
            cur = None
            continue
        if cur is None:
            continue
        for key in ("受", "渡", "題"):
            if line.startswith(key + ": "):
                items[cur][key] = line[len(key) + 2:].rstrip()
        if line.startswith("面の変更:"):
            pos = line.find("title「")
            if pos >= 0:
                t = take_bracket(line, pos + len("title"))
                if t is not None:
                    items[cur]["face_title"] = t
    return items


def face_strings(v, path):
    """面に出る文字列を (項目の経路, 文字列) で列挙する。tex・色などの指定は除く。"""
    if isinstance(v, str):
        yield path, v
    elif isinstance(v, list):
        for i, x in enumerate(v):
            yield from face_strings(x, f"{path}[{i}]")
    elif isinstance(v, dict):
        for k, x in v.items():
            if k not in NOT_TEXT:
                yield from face_strings(x, f"{path}.{k}")


def sentences(text):
    return [s.strip() for s in SENT_RE.findall(text) if s.strip()]


# ---- 1 枚ごとの検査（2・3・4・6・7） ----

def chk_ids(O, sid, ent, d):
    if d.get("id") != sid:
        O.err(sid, "id", f"id {d.get('id')!r} がファイル名・対応表の {sid!r} と違う")
    if d.get("session") != SESSION:
        O.err(sid, "session", f"session は {SESSION}（今 {d.get('session')!r}）")
    if d.get("section_no") != ent.get("sec"):
        O.err(sid, "section_no", f"対応表の sec は {ent.get('sec')!r}（今 {d.get('section_no')!r}）")


def chk_same_face(O, sid, ent, d, base, bid):
    changed = set(ent.get("changed", []))
    if "layout" not in changed and d.get("layout") != base.get("layout"):
        O.err(sid, "layout", f"主の元 {bid} と違う。元「{short(base.get('layout', MISSING))}」今「{short(d.get('layout', MISSING))}」")
    for k in FACE_KEYS:
        if k in changed:
            continue
        a = base.get(k, MISSING)
        b = d.get(k, MISSING)
        if a is MISSING and b is MISSING:
            continue
        if a is MISSING or b is MISSING or a != b:
            O.err(sid, k, f"S の枚は主の元 {bid} と同じにする（changed にない）。元「{short(a)}」今「{short(b)}」")


def chk_figures(O, sid, ent, d, fig_dir):
    figs = []
    if "figure" in d:
        figs.append(("figure", d["figure"]))
    if "figures" in d:
        if isinstance(d["figures"], list):
            figs.extend((f"figures[{i}]", f) for i, f in enumerate(d["figures"]))
        else:
            O.err(sid, "figures", "配列にする")
    got = []
    for field, fg in figs:
        if not isinstance(fg, dict):
            O.err(sid, field, f"オブジェクトにする: {short(fg)}")
            continue
        extra = sorted(set(fg) - FIG_KEYS)
        lack = sorted(FIG_KEYS - set(fg))
        if extra or lack or fg.get("reuse") is not True:
            why = []
            if extra:
                why.append(f"余分 {extra}")
            if lack:
                why.append(f"不足 {lack}")
            if "reuse" in fg and fg.get("reuse") is not True:
                why.append(f"reuse が {fg.get('reuse')!r}")
            O.err(sid, field, "図は {\"id\", \"box\", \"reuse\": true} の 3 項目だけ（" + "、".join(why) + "）")
        got.append((fg.get("id"), fg.get("box")))
    want = [tuple(x) for x in ent.get("figures", [])]
    if got != want:
        O.err(sid, "figure", f"図の (id, box) が対応表と違う。表 {want} 今 {got}")
    for fid, _ in got:
        if isinstance(fid, str) and not (fig_dir / f"{fid}.png").exists():
            O.err(sid, "figure", f"デッキの assets/figures/{fid}.png がない")


def chk_outline(O, sid, d, item):
    if item is None:
        O.err(sid, "outline", f"構成案（{OUTLINE_NAME}）に ### {sid} の項がない")
        return
    for key, field in (("受", "bridge_in"), ("渡", "bridge_out"), ("題", "title")):
        if key in item and d.get(field) != item[key]:
            O.err(sid, field, f"構成案の「{key}」と違う。案「{item[key]}」今「{short(d.get(field, MISSING))}」")
    # 題の明示改行（\n）は折り返し位置の指定なので、空白か無しとみなして比べる
    t = d.get("title")
    flat = {t, t.replace("\n", " "), t.replace("\n", "")} if isinstance(t, str) else {t}
    if "face_title" in item and item["face_title"] not in flat:
        O.err(sid, "title", f"構成案の「面の変更」の title と違う。案「{item['face_title']}」今「{short(d.get('title', MISSING))}」")


def chk_words(O, sid, d):
    for k in FACE_KEYS:
        if k not in d:
            continue
        for path, s in face_strings(d[k], k):
            for rx, word in FACE_BANNED:
                if rx.search(s):
                    O.err(sid, path, f"面に「{word}」は書かない「{s}」")
            if "次回" in s and sid not in FACE_NEXT_OK:
                O.err(sid, path, f"面の「次回」は {', '.join(sorted(FACE_NEXT_OK))} だけ「{s}」")
    for k in ("bridge_in", "bridge_out"):
        s = d.get(k)
        if isinstance(s, str) and "前回" in s and sid not in BRIDGE_PREV_OK:
            O.err(sid, k, f"つなぎの「前回」は {', '.join(sorted(BRIDGE_PREV_OK))} だけ「{s}」")
    notes = d.get("notes")
    if isinstance(notes, list):
        notes = "\n".join(notes)
    if isinstance(notes, str):
        for s in sentences(notes):
            for rx, word in NOTES_BANNED:
                if rx.search(s):
                    O.err(sid, "notes", f"「{word}」は 2 回に分かれていたときの言い方「{s}」")
            rest = s.replace("今日と次回", "")
            for word in ("前回", "次回"):
                if word in rest:
                    O.warn(sid, "notes", f"「{word}」を確かめる（同じ授業の中なら「さきほど」「〜節で」）「{s}」")


# ---- つながり（5） ----

def chk_bridges(O, order, get_spec, targets, outline):
    for i in range(1, len(order)):
        prev, cur = order[i - 1], order[i]
        if targets is not None and prev not in targets and cur not in targets:
            continue
        a = get_spec(prev)
        b = get_spec(cur)
        if a is None or b is None:
            continue  # 相手のファイルがまだ無い組は飛ばす
        out_s = a.get("bridge_out")
        in_s = b.get("bridge_in")
        if in_s == out_s:
            continue
        oa = outline.get(prev, {})
        ob = outline.get(cur, {})
        outline_break = ("渡" in oa and "受" in ob and oa["渡"] != ob["受"]
                         and out_s == oa["渡"] and in_s == ob["受"])
        msg = f"前の枚 {prev} の渡「{short(out_s, 80)}」と違う。今「{short(in_s, 80)}」"
        if outline_break:
            O.warn(cur, "bridge_in", msg + "（構成案でもここでつながりが切れている。案どおりなので WARN）")
        else:
            O.err(cur, "bridge_in", msg)


def main(argv):
    ap = argparse.ArgumentParser(description="統合版 78-NN の仕様を元の仕様・構成案と突き合わせる")
    ap.add_argument("--only", help="調べる枚の id をコンマ区切りで（例 78-13,78-14）")
    ap.add_argument("--map", default=str(DEFAULT_MAP), help="対応表 base_map.json")
    args = ap.parse_args(argv)

    O = Out()
    map_path = Path(args.map)
    m, e = load_json(map_path)
    if e:
        O.err("map", "json", e)
        print(f"--- ERROR {O.n_err} / WARN {O.n_warn}")
        return 1
    slides = m.get("slides", {})
    deck = resolve(m["deck"])
    bases = {k: resolve(v) for k, v in m.get("bases", {}).items()}
    spec_dir = deck / "spec" / "slides"
    fig_dir = deck / "assets" / "figures"
    outline_path = map_path.parent / OUTLINE_NAME
    outline = {}
    if outline_path.exists():
        outline = parse_outline(outline_path)
    else:
        O.err("outline", "file", f"構成案がない: {OUTLINE_NAME}（対応表と同じフォルダに置く）")

    if args.only:
        targets = [s.strip() for s in args.only.split(",") if s.strip()]
        for sid in targets:
            if sid not in slides:
                O.err(sid, "map", "対応表にない枚")
        targets = [s for s in targets if s in slides]
        target_set = set(targets)
    else:
        targets = list(slides)
        target_set = None
        if spec_dir.is_dir():
            for f in sorted(spec_dir.glob("*.json")):
                if f.stem not in slides:
                    O.err(f.stem, "file", "spec/slides にあるが対応表にない")

    cache = {}

    def get_spec(sid):
        if sid not in cache:
            p = spec_dir / f"{sid}.json"
            cache[sid] = load_json(p)[0] if p.exists() else None
            if cache[sid] is not None and not isinstance(cache[sid], dict):
                cache[sid] = None
        return cache[sid]

    n_checked = 0
    for sid in targets:
        ent = slides[sid]
        p = spec_dir / f"{sid}.json"
        if not p.exists():
            O.err(sid, "file", f"仕様ファイルがない: spec/slides/{sid}.json")
            continue
        d, e = load_json(p)
        if e or not isinstance(d, dict):
            O.err(sid, "json", e or "最上位はオブジェクト")
            continue
        cache[sid] = d
        n_checked += 1
        chk_ids(O, sid, ent, d)
        if ent.get("mode") == "S":
            bid = ent["base"][0]
            bdir = bases.get(bid[:2])
            if bdir is None:
                O.err(sid, "base", f"対応表の bases に {bid[:2]!r} がない")
            else:
                base, be = load_json(bdir / "spec" / "slides" / f"{bid}.json")
                if be:
                    O.err(sid, "base", f"主の元 {bid} が読めない: {be}")
                else:
                    chk_same_face(O, sid, ent, d, base, bid)
        chk_figures(O, sid, ent, d, fig_dir)
        chk_outline(O, sid, d, outline.get(sid) if outline else {})
        chk_words(O, sid, d)

    deck_json, e = load_json(deck / "spec" / "deck.json")
    if e:
        O.err("deck", "deck.json", e)
    else:
        chk_bridges(O, deck_json.get("order", []), get_spec, target_set, outline)

    print(f"--- {n_checked} 枚: ERROR {O.n_err} / WARN {O.n_warn}")
    return 1 if O.n_err else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
