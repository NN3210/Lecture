#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""スライド仕様 JSON（スライド作成指針 v2）の検査。

使い方:
    python scripts/deck_v2/validate_specs.py <JSON ファイル または spec/slides ディレクトリ> [...]

ERROR が 1 つでもあれば終了コード 1。字数は上限を超えると WARN、上限の 1.2 倍を超えると ERROR。
ディレクトリを渡したときは、1 つ上の deck.json と突き合わせて、枚の過不足・図 ID の重複・再利用先も調べる。
第7・8回を 1 回にまとめた統合版（id 78-NN、session 78、section_no 6・92・93 も可）にも使える。
回ごとの決まりは deck.json の "rules" で変えられる（第9回から）:
  notes_soft / notes_hard … 話す原稿の字数 [下限, 上限]。notes_short_layouts の枚は notes_short_soft / notes_short_hard。
  notes_script … true なら、話す原稿に箇条書きの記号を書かせず、です・ます体の文の割合も見る。
  labels_max … 図のラベルの数の上限（既定 8）。
統合版は図を全部使い回すので、デッキの assets/figures/<図ID>.png があれば、描く枚がなくても再利用を認める。
"""
import json
import math
import re
import sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

COMMON = {"id", "session", "section_no", "layout", "title", "bridge_in", "bridge_out", "notes"}
LAYOUTS = {
    "cover": {"req": {"subtitle"}, "opt": {"figure"}},
    "section": {"req": set(), "opt": {"lead", "figure"}},
    "statement": {"req": {"lead"}, "opt": {"bullets", "formulas"}},
    "figure": {"req": {"figure"}, "opt": {"lead"}},
    "figure_side": {"req": {"figure"}, "opt": {"bullets", "legend", "formulas"}},
    "formula": {"req": {"formulas"}, "opt": {"legend", "figure", "lead", "bullets"}},
    "table": {"req": {"table"}, "opt": {"lead", "bullets", "formulas"}},
    "steps": {"req": {"steps"}, "opt": {"lead"}},
    "compare": {"req": {"compare"}, "opt": {"lead", "figures"}},
    "number": {"req": {"big"}, "opt": {"figure", "bullets"}},
    "exercise": {"req": {"lead", "questions"}, "opt": {"given", "table", "figure", "formulas"}},
    "answer": {"req": {"result"}, "opt": {"formulas", "table"}},
    "summary": {"req": {"points"}, "opt": set()},
}
FIG_BOX = {
    "cover": {"cover"}, "section": {"door"}, "figure": {"wide"}, "figure_side": {"side"},
    "formula": {"half"}, "number": {"half"}, "exercise": {"half"},
}
BOXES = {"wide", "side", "half", "col2", "col3", "cover", "door"}
SECTION_NOS = {0, 1, 2, 3, 4, 5, 6, 90, 91, 92, 93, 99}
BULLET_MAX = {"table": 2, "number": 2, "formula": 2}
FORMULA_RULE = {  # layout: (最大本数, L を許すか)
    "formula": (3, True), "statement": (1, True), "figure_side": (2, False),
    "table": (1, True), "exercise": (1, False), "answer": (4, False),
}

TAG_RE = re.compile(r"</?(i|sub|sup|b|k|t|l|e)>")
ANY_TAG_RE = re.compile(r"<[^<>]{0,12}>")

BANNED = [
    (re.compile(r"出典|引用|参考"), "出典・引用・参考の断り書き"),
    (re.compile(r"より[）)]?$"), "「〜より」で終わる断り書き"),
    (re.compile(r"重要|大切|注意|ポイント|覚えよう|ましょう|ですね"), "掛け声・評価語"),
    (re.compile(r"ちなみに|いよいよ|まとめると"), "つなぎ・前置き"),
    (re.compile(r"(^|。)\s*(なお|さて|実は)[、,\s]"), "つなぎ・前置き"),
    (re.compile(r"^以上[。、]?$|以上です"), "つなぎ・前置き"),
    (re.compile(r"(違う|異なる|別物|違います|異なります)[。]?$"), "中身のない対比（どこが・どれだけを図か数値で）"),
    (re.compile(r"[！!]|※|（笑）|\(笑\)"), "感嘆符・※・（笑）"),
]
BANNED.append((re.compile(r"とは(違う|異なる|別)"), "中身のない対比（どこが・どれだけを図か数値で）"))
TITLE_TOPIC = re.compile(r"(について|とは|の概要|の種類)[？?]?$")
POLITE = re.compile(r"(です|ます|でしょう)[。]?$")

TEX_KNOWN = set("""
BS FS IS HI kn tg lv er U Delta sum dfrac frac tfrac times sqrt sin cos tan alpha beta gamma delta varepsilon
epsilon sigma theta phi rho pi mu Sigma propto approx simeq sim begin end circ mathrm mathit mathbf left right cdot
quad qquad le ge leq geq lt gt neq ne pm mp to rightarrow Rightarrow Leftrightarrow leftarrow dots cdots ldots
overline underline bar hat vec infty prime text color textcolor displaystyle lvert rvert big Big bigl bigr Bigl Bigr
underbrace overbrace boxed phantom hphantom vphantom mathstrut strut ell
rho lambda tau nabla Phi varphi omega ll gg min max log ln exp dot tilde longrightarrow iff bigm mid
""".split())


DEFAULT_RULES = {
    "notes_soft": [150, 350], "notes_hard": [100, 450],
    "notes_short_layouts": [], "notes_short_soft": [150, 350], "notes_short_hard": [100, 450],
    "notes_script": False, "labels_max": 8,
}
_RULES_CACHE = {}
NOTE_BULLET = re.compile(r"(?m)^\s*([・•\-–—*＊●■□◆▶]|[①-⑳]|\d+[.)．）]|[（(]\d+[)）])")
NOTE_POLITE_END = re.compile(r"(です|ます|ません|でした|ました|でしょう|ください|ましょう|ですね|ますね|ですよ|ますよ|ですか|ますか|でしょうか|ませんか|ですよね|ますよね)[」）)]?$")


def load_rules(path):
    """仕様ファイル（spec/slides/x.json）の 1 つ上にある deck.json の rules を読む。無ければ既定。"""
    deck = Path(path).resolve().parent.parent / "deck.json"
    if deck not in _RULES_CACHE:
        rules = dict(DEFAULT_RULES)
        if deck.exists():
            try:
                rules.update(json.loads(deck.read_text(encoding="utf-8-sig")).get("rules", {}) or {})
            except Exception:
                pass
        _RULES_CACHE[deck] = rules
    return _RULES_CACHE[deck]


def width(s):
    s = TAG_RE.sub("", s)
    return sum(0.5 if ord(c) < 128 else 1.0 for c in s)


class Report:
    def __init__(self, sid):
        self.sid = sid
        self.errors = []
        self.warns = []

    def err(self, field, msg):
        self.errors.append(f"ERROR {self.sid} {field}: {msg}")

    def warn(self, field, msg):
        self.warns.append(f"WARN  {self.sid} {field}: {msg}")


def chk_len(R, field, s, limit, hard=None):
    w = width(s)
    hard = hard if hard is not None else math.floor(limit * 1.2)
    if w > hard:
        R.err(field, f"{w:g} 字（上限 {limit} 字、{hard} 字を超えると ERROR）「{s}」")
    elif w > limit:
        R.warn(field, f"{w:g} 字（上限 {limit} 字）「{s}」")


def chk_face(R, field, s, is_title=False):
    """スライド面に出る文字列の検査（禁止語・タグ・絵文字）。"""
    if not isinstance(s, str):
        R.err(field, f"文字列ではない: {s!r}")
        return
    plain = TAG_RE.sub("", s)
    for m in ANY_TAG_RE.finditer(plain):
        R.err(field, f"使えないタグ {m.group(0)}（使えるのは i sub sup b k t l e）")
    for tag in ("i", "sub", "sup", "b", "k", "t", "l", "e"):
        if s.count(f"<{tag}>") != s.count(f"</{tag}>"):
            R.err(field, f"<{tag}> の開きと閉じの数が合わない")
    for rx, why in BANNED:
        m = rx.search(plain)
        if m:
            R.err(field, f"禁止語「{m.group(0).strip()}」（{why}）「{s}」")
    for c in plain:
        o = ord(c)
        if o >= 0x1F000 or 0x2600 <= o <= 0x27BF:
            R.err(field, f"絵文字・記号 {c!r} は使えない")
            break
    if POLITE.search(plain):
        R.warn(field, f"スライド面は常体・体言止め「{s}」")
    if "$" in plain or "\\" in plain:
        R.err(field, f"文字列に TeX が混ざっている。式は formulas か tex に書く「{s}」")
    if is_title and TITLE_TOPIC.search(plain):
        R.err(field, f"話題だけの題。主張文か問いにする「{s}」")


def chk_tex(R, field, tex):
    if not isinstance(tex, str) or not tex.strip():
        R.err(field, "tex が空")
        return
    bad = sorted({c for c in tex if ord(c) > 127})
    if bad:
        R.err(field, f"tex に ASCII 以外の文字 {''.join(bad)!r}。日本語は入れず、記号はコマンドで書く（\\times, -, ^\\circ, \\sqrt, \\Delta）")
    if "$" in tex:
        R.err(field, "tex に $ は不要")
    if "*" in tex:
        R.err(field, "掛け算は \\times")
    body = tex.replace("\\\\", "  ").replace("\\{", "  ").replace("\\}", "  ")
    depth = 0
    for c in body:
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth < 0:
                break
    if depth != 0:
        R.err(field, f"波かっこの数が合わない: {tex}")
    begins = re.findall(r"\\begin\{(\w+)\}", tex)
    ends = re.findall(r"\\end\{(\w+)\}", tex)
    if sorted(begins) != sorted(ends):
        R.err(field, f"\\begin と \\end が対応していない: {tex}")
    for env in begins:
        if env not in ("aligned", "array", "cases", "matrix", "pmatrix"):
            R.warn(field, f"環境 {env} は想定外（aligned を使う）")
    for cmd in set(re.findall(r"\\([A-Za-z]+)", tex)):
        if cmd not in TEX_KNOWN:
            R.warn(field, f"想定外のコマンド \\{cmd}")
    if re.search(r"\\frac\b", tex):
        R.warn(field, "分数は \\dfrac")
    if re.search(r"\\text\{", tex):
        R.warn(field, "\\text は使わず、単位は \\U{...}、立体は \\mathrm{...}")
    if re.search(r"\d\s*\\mathrm\{(m|mm|cm|km)\}", tex):
        R.warn(field, "単位は \\U{m} の形で書く")


def chk_figure(R, field, fig, slide_id, layout, allowed_boxes, labels_max=8):
    if not isinstance(fig, dict):
        R.err(field, "figure はオブジェクト")
        return None
    fid = fig.get("id", "")
    if not re.fullmatch(r"\d\d-\d\d[a-z]?-fig", str(fid)):
        R.err(field, f"図 ID の形が違う（例 07-13-fig、07-15a-fig）: {fid!r}")
    box = fig.get("box")
    if box not in BOXES:
        R.err(field, f"box が不正: {box!r}")
    elif allowed_boxes and box not in allowed_boxes:
        R.err(field, f"layout {layout} の図は box {sorted(allowed_boxes)}。{box!r} は不可")
    if fig.get("reuse") is True:
        extra = set(fig) - {"id", "box", "reuse"}
        if extra:
            R.err(field, f"reuse の図には id, box, reuse だけを書く（余分: {sorted(extra)}）")
        return {"id": fid, "reuse": True}
    extra = set(fig) - {"id", "box", "kind", "brief", "labels"}
    if extra:
        R.err(field, f"figure に使えない項目: {sorted(extra)}")
    if isinstance(fid, str) and not fid.startswith(slide_id):
        R.err(field, f"新しく描く図の ID は枚の ID で始める（{slide_id}…-fig）。既存の図なら reuse: true")
    kind = fig.get("kind")
    if kind not in ("diagram", "chart", "illustration"):
        R.err(field, f"kind が不正: {kind!r}")
    brief = fig.get("brief", "")
    if not isinstance(brief, str) or not brief.strip():
        R.err(field, "brief がない")
        brief = ""
    w = width(brief)
    if kind == "illustration":
        if w < 30:
            R.err(field, f"brief が短すぎる（{w:g} 字）")
        elif w < 60:
            R.warn(field, f"brief が短い（{w:g} 字）。構図・人物・背景を書く")
        if fig.get("labels"):
            R.err(field, "illustration には文字を入れない（labels は空にする）")
    else:
        if w < 60 or w > 400:
            R.err(field, f"brief は 120〜300 字（現在 {w:g} 字）")
        elif w < 120 or w > 300:
            R.warn(field, f"brief は 120〜300 字（現在 {w:g} 字）")
        labels = fig.get("labels", [])
        if not isinstance(labels, list):
            R.err(field, "labels は配列")
            labels = []
        if len(labels) > labels_max:
            R.err(field, f"labels は {labels_max} 個まで（現在 {len(labels)}）")
        for i, lab in enumerate(labels):
            if not isinstance(lab, str):
                R.err(field, f"labels[{i}] は文字列")
                continue
            chk_len(R, f"{field}.labels[{i}]", lab, 10)
            chk_face(R, f"{field}.labels[{i}]", lab)
    return {"id": fid, "reuse": False}


def chk_table(R, tb):
    if not isinstance(tb, dict):
        R.err("table", "table はオブジェクト")
        return
    extra = set(tb) - {"columns", "rows", "align", "highlight_rows", "highlight_cells", "total_row"}
    if extra:
        R.err("table", f"使えない項目: {sorted(extra)}")
    cols = tb.get("columns")
    rows = tb.get("rows")
    if not isinstance(cols, list) or not cols:
        R.err("table.columns", "columns がない")
        return
    if not isinstance(rows, list) or not rows:
        R.err("table.rows", "rows がない")
        return
    if len(cols) > 7:
        R.err("table.columns", f"列は 7 まで（現在 {len(cols)}）")
    if len(rows) > 8:
        R.err("table.rows", f"行は見出しを除き 8 まで（現在 {len(rows)}）")
    for j, c in enumerate(cols):
        if isinstance(c, str):
            chk_len(R, f"table.columns[{j}]", c, 10)
            chk_face(R, f"table.columns[{j}]", c)
        else:
            R.err(f"table.columns[{j}]", "列名は文字列")
    for i, row in enumerate(rows):
        if not isinstance(row, list) or len(row) != len(cols):
            R.err(f"table.rows[{i}]", f"セルの数が列の数（{len(cols)}）と合わない")
            continue
        for j, cell in enumerate(row):
            f = f"table.rows[{i}][{j}]"
            if isinstance(cell, str):
                chk_len(R, f, cell, 10)
                chk_face(R, f, cell)
            elif isinstance(cell, dict) and "tex" in cell and set(cell) <= {"tex"}:
                chk_tex(R, f, cell["tex"])
            elif isinstance(cell, dict) and "text" in cell and set(cell) <= {"text", "color"}:
                chk_len(R, f, cell["text"], 10)
                chk_face(R, f, cell["text"])
                if cell.get("color") not in ("k", "t", "l", "e", None):
                    R.err(f, f"color は k/t/l/e: {cell.get('color')!r}")
            else:
                R.err(f, f"セルは文字列、{{\"tex\"}}、{{\"text\",\"color\"}} のどれか: {cell!r}")
    al = tb.get("align")
    if al is not None and (not isinstance(al, list) or len(al) != len(cols) or any(a not in ("l", "c", "r") for a in al)):
        R.err("table.align", "align は列の数だけ l/c/r を並べる")
    for r in tb.get("highlight_rows", []) or []:
        if not isinstance(r, int) or not (0 <= r < len(rows)):
            R.err("table.highlight_rows", f"行番号が範囲外: {r!r}（0 始まり、見出し行を除く）")
    for rc in tb.get("highlight_cells", []) or []:
        if not (isinstance(rc, list) and len(rc) == 2 and all(isinstance(x, int) for x in rc)
                and 0 <= rc[0] < len(rows) and 0 <= rc[1] < len(cols)):
            R.err("table.highlight_cells", f"[行, 列] が範囲外: {rc!r}")
    if "total_row" in tb and not isinstance(tb["total_row"], bool):
        R.err("table.total_row", "true か false")


def validate_slide(path):
    """1 ファイルを検査して (Report, 図の情報) を返す。"""
    sid_guess = path.stem
    R = Report(sid_guess)
    figs = []
    rules = load_rules(path)
    try:
        d = json.loads(path.read_text(encoding="utf-8-sig"))
    except Exception as ex:
        R.err("json", f"JSON として読めない: {ex}")
        return R, figs, None
    if not isinstance(d, dict):
        R.err("json", "最上位はオブジェクト")
        return R, figs, None

    sid = d.get("id")
    if sid != path.stem:
        R.err("id", f"id {sid!r} がファイル名 {path.stem!r} と違う")
    if not isinstance(sid, str) or not re.fullmatch(r"\d\d-\d\d", sid):
        R.err("id", f"id の形が違う: {sid!r}")
        sid = path.stem
    sess = d.get("session")
    if sess not in (7, 8, 9, 10, 78) or f"{sess:02d}" != sid[:2]:
        R.err("session", f"session {sess!r} が id と合わない")
    if d.get("section_no") not in SECTION_NOS:
        R.err("section_no", f"section_no が不正: {d.get('section_no')!r}")
    layout = d.get("layout")
    if layout not in LAYOUTS:
        R.err("layout", f"layout が不正: {layout!r}")
        return R, figs, d
    spec = LAYOUTS[layout]
    allowed = COMMON | spec["req"] | spec["opt"]
    for k in d:
        if k not in allowed:
            R.err(k, f"layout {layout} では使えない項目（使えるのは {sorted(spec['req'] | spec['opt'])}）")
    for k in sorted(spec["req"] | {"title", "bridge_out", "notes"}):
        if k not in d or d[k] in ("", None, [], {}):
            R.err(k, f"layout {layout} に必須")
    if layout != "cover" and not d.get("bridge_in"):
        R.err("bridge_in", "必須（前の枚が残した問い）")

    # 題
    title = d.get("title", "")
    if isinstance(title, str):
        chk_len(R, "title", title, 24, 28)
        chk_face(R, "title", title, is_title=(layout != "cover"))
        if layout == "section" and not re.search(r"(か|？|\?)$", TAG_RE.sub("", title)):
            R.warn("title", f"節の扉は問いの形にする「{title}」")
    for k in ("bridge_in", "bridge_out"):
        if isinstance(d.get(k), str) and width(d[k]) > 60:
            R.warn(k, f"1 文で短く（現在 {width(d[k]):g} 字）")

    # notes
    notes = d.get("notes", "")
    if isinstance(notes, str):
        w = width(notes)
        short = layout in rules["notes_short_layouts"]
        s_lo, s_hi = rules["notes_short_soft"] if short else rules["notes_soft"]
        h_lo, h_hi = rules["notes_short_hard"] if short else rules["notes_hard"]
        if w < h_lo or w > h_hi:
            R.err("notes", f"notes は {s_lo}〜{s_hi} 字（現在 {w:g} 字）")
        elif w < s_lo or w > s_hi:
            R.warn("notes", f"notes は {s_lo}〜{s_hi} 字（現在 {w:g} 字）")
        if rules["notes_script"]:
            m = NOTE_BULLET.search(notes)
            if m:
                R.err("notes", f"話す原稿に箇条書きの記号「{m.group(0).strip()}」。つながった文章で書く")
            sents = [x.strip() for x in re.split(r"[。？?\n]", notes) if x.strip()]
            if sents:
                polite = sum(1 for x in sents if NOTE_POLITE_END.search(x))
                if polite / len(sents) < 0.7:
                    R.warn("notes", f"です・ます体の文が {polite}/{len(sents)}。体言止めや書き言葉を話し言葉に直す")
    else:
        R.err("notes", "文字列")

    if "subtitle" in d:
        chk_len(R, "subtitle", d["subtitle"], 24)
        chk_face(R, "subtitle", d["subtitle"])
    if "lead" in d:
        chk_len(R, "lead", d["lead"], 110 if layout == "exercise" else 40)
        chk_face(R, "lead", d["lead"])
    if "bullets" in d:
        b = d["bullets"]
        mx = BULLET_MAX.get(layout, 3)
        if not isinstance(b, list):
            R.err("bullets", "配列")
        else:
            if len(b) > mx:
                R.err("bullets", f"layout {layout} の箇条書きは {mx} 行まで（現在 {len(b)}）")
            for i, s in enumerate(b):
                if isinstance(s, str):
                    chk_len(R, f"bullets[{i}]", s, 24)
                chk_face(R, f"bullets[{i}]", s)
    if "formulas" in d:
        fs = d["formulas"]
        mx, allow_l = FORMULA_RULE.get(layout, (3, True))
        if not isinstance(fs, list) or not fs:
            R.err("formulas", "配列（1 本以上）")
        else:
            if len(fs) > mx:
                R.err("formulas", f"layout {layout} の数式は {mx} 本まで（現在 {len(fs)}）")
            n_l = 0
            for i, f in enumerate(fs):
                if not isinstance(f, dict) or set(f) - {"tex", "size"}:
                    R.err(f"formulas[{i}]", "{\"tex\", \"size\"} の形")
                    continue
                chk_tex(R, f"formulas[{i}].tex", f.get("tex"))
                if f.get("size") not in ("L", "M"):
                    R.err(f"formulas[{i}].size", "L か M")
                if f.get("size") == "L":
                    n_l += 1
                    if not allow_l:
                        R.err(f"formulas[{i}].size", f"layout {layout} では M だけ")
            if n_l > 1:
                R.err("formulas", f"size L（主役の式）は 1 枚に 1 本（現在 {n_l}）")
    if "legend" in d:
        lg = d["legend"]
        if not isinstance(lg, list):
            R.err("legend", "配列")
        else:
            if len(lg) > 4:
                R.err("legend", f"4 行まで（現在 {len(lg)}）")
            for i, it in enumerate(lg):
                if not isinstance(it, dict) or set(it) - {"tex", "text"} or "tex" not in it or "text" not in it:
                    R.err(f"legend[{i}]", "{\"tex\", \"text\"} の形")
                    continue
                chk_tex(R, f"legend[{i}].tex", it["tex"])
                chk_len(R, f"legend[{i}].text", it["text"], 20)
                chk_face(R, f"legend[{i}].text", it["text"])
    if "table" in d:
        chk_table(R, d["table"])
    if "big" in d:
        bg = d["big"]
        if not isinstance(bg, dict) or set(bg) - {"value", "unit", "caption", "color"} or not bg.get("value"):
            R.err("big", "{\"value\", \"unit\", \"caption\", \"color\"} の形（value は必須）")
        elif bg.get("color") not in (None, "k", "t", "l", "e"):
            R.err("big.color", "k（既知の側）・t（求める側）・l（水平な基準）・e（誤差・補正）のどれか。省くと文字色")
        else:
            chk_len(R, "big.value", str(bg["value"]), 8)
            chk_face(R, "big.value", str(bg["value"]))
            if bg.get("caption"):
                chk_len(R, "big.caption", bg["caption"], 30)
                chk_face(R, "big.caption", bg["caption"])
    if "steps" in d:
        st = d["steps"]
        if not isinstance(st, list) or not (2 <= len(st) <= 4):
            R.err("steps", "2〜4 個")
        else:
            for i, it in enumerate(st):
                if not isinstance(it, dict) or set(it) - {"head", "body", "tex"} or not it.get("head"):
                    R.err(f"steps[{i}]", "{\"head\", \"body\", \"tex\"} の形（head は必須）")
                    continue
                chk_len(R, f"steps[{i}].head", it["head"], 12)
                chk_face(R, f"steps[{i}].head", it["head"])
                if it.get("body"):
                    chk_len(R, f"steps[{i}].body", it["body"], 28)
                    chk_face(R, f"steps[{i}].body", it["body"])
                if "tex" in it:
                    chk_tex(R, f"steps[{i}].tex", it["tex"])
                if not it.get("body") and "tex" not in it:
                    R.err(f"steps[{i}]", "body か tex のどちらかが必要")
    local_fig_ids = set()
    if "figures" in d:
        fl = d["figures"]
        if not isinstance(fl, list):
            R.err("figures", "配列")
        else:
            for i, fg in enumerate(fl):
                info = chk_figure(R, f"figures[{i}]", fg, sid, layout, {"col2", "col3"}, rules["labels_max"])
                if info:
                    figs.append(info)
                    local_fig_ids.add(info["id"])
    if "compare" in d:
        cp = d["compare"]
        if not isinstance(cp, list) or not (2 <= len(cp) <= 3):
            R.err("compare", "2〜3 列")
        else:
            for i, it in enumerate(cp):
                if not isinstance(it, dict) or set(it) - {"head", "color", "items", "tex", "figure_id"} or not it.get("head"):
                    R.err(f"compare[{i}]", "{\"head\", \"color\", \"items\", \"tex\", \"figure_id\"} の形（head は必須）")
                    continue
                chk_len(R, f"compare[{i}].head", it["head"], 12)
                chk_face(R, f"compare[{i}].head", it["head"])
                if it.get("color") not in ("k", "t", "l", "e", "g"):
                    R.err(f"compare[{i}].color", "k/t/l/e/g のどれか")
                items = it.get("items", [])
                if not isinstance(items, list) or len(items) > 3:
                    R.err(f"compare[{i}].items", "3 行まで")
                    items = []
                for j, s in enumerate(items):
                    if isinstance(s, str):
                        chk_len(R, f"compare[{i}].items[{j}]", s, 18)
                    chk_face(R, f"compare[{i}].items[{j}]", s)
                if "tex" in it:
                    chk_tex(R, f"compare[{i}].tex", it["tex"])
                if "figure_id" in it and it["figure_id"] not in local_fig_ids:
                    R.err(f"compare[{i}].figure_id", f"figures に {it['figure_id']!r} がない")
                if not items and "tex" not in it and "figure_id" not in it:
                    R.err(f"compare[{i}]", "items・tex・figure_id のどれかが必要")
            if "figures" in d and isinstance(d["figures"], list):
                want = "col2" if len(cp) == 2 else "col3"
                for i, fg in enumerate(d["figures"]):
                    if isinstance(fg, dict) and fg.get("box") in BOXES and fg.get("box") != want:
                        R.err(f"figures[{i}].box", f"{len(cp)} 列の並置では box は {want}")
    if "points" in d:
        pt = d["points"]
        if not isinstance(pt, list) or not (1 <= len(pt) <= 4):
            R.err("points", "4 個まで")
        else:
            for i, it in enumerate(pt):
                if not isinstance(it, dict) or set(it) - {"head", "body", "tex"} or not it.get("head"):
                    R.err(f"points[{i}]", "{\"head\", \"body\", \"tex\"} の形（head は必須）")
                    continue
                chk_len(R, f"points[{i}].head", it["head"], 14)
                chk_face(R, f"points[{i}].head", it["head"])
                if it.get("body"):
                    chk_len(R, f"points[{i}].body", it["body"], 30)
                    chk_face(R, f"points[{i}].body", it["body"])
                if "tex" in it:
                    chk_tex(R, f"points[{i}].tex", it["tex"])
    if "given" in d:
        gv = d["given"]
        if not isinstance(gv, list) or len(gv) > 6:
            R.err("given", "6 個まで")
        else:
            for i, it in enumerate(gv):
                if not isinstance(it, dict) or set(it) - {"label", "value", "tex"} or not it.get("label"):
                    R.err(f"given[{i}]", "{\"label\", \"value\"} の形（値を式で書くなら value の代わりに tex）")
                    continue
                chk_len(R, f"given[{i}].label", it["label"], 12)
                chk_face(R, f"given[{i}].label", it["label"])
                if "tex" in it:
                    chk_tex(R, f"given[{i}].tex", it["tex"])
                elif it.get("value"):
                    chk_len(R, f"given[{i}].value", it["value"], 20)
                    chk_face(R, f"given[{i}].value", it["value"])
                else:
                    R.err(f"given[{i}]", "value か tex が必要")
    if "questions" in d:
        qs = d["questions"]
        if not isinstance(qs, list) or not (1 <= len(qs) <= 3):
            R.err("questions", "1〜3 問")
        else:
            for i, s in enumerate(qs):
                if isinstance(s, str):
                    chk_len(R, f"questions[{i}]", s, 45)
                chk_face(R, f"questions[{i}]", s)
    if "result" in d:
        rs = d["result"]
        if not isinstance(rs, dict) or set(rs) - {"text", "tex"} or not (rs.get("text") or rs.get("tex")):
            R.err("result", "{\"text\"} か {\"tex\"}")
        else:
            if rs.get("text"):
                chk_len(R, "result.text", rs["text"], 44)
                chk_face(R, "result.text", rs["text"])
            if rs.get("tex"):
                chk_tex(R, "result.tex", rs["tex"])
    if "figure" in d:
        info = chk_figure(R, "figure", d["figure"], sid, layout, FIG_BOX.get(layout), rules["labels_max"])
        if info:
            figs.append(info)
    R.sid = sid
    return R, figs, d


def main(argv):
    if not argv:
        print(__doc__)
        return 2
    files = []
    dirs = []
    for a in argv:
        p = Path(a)
        if p.is_dir():
            dirs.append(p)
            files.extend(sorted(p.glob("*.json")))
        elif p.exists():
            files.append(p)
        else:
            print(f"ERROR 見つからない: {a}")
            return 1
    n_err = n_warn = 0
    by_dir = {}
    for f in files:
        R, figs, d = validate_slide(f)
        for line in R.errors + R.warns:
            print(line)
        n_err += len(R.errors)
        n_warn += len(R.warns)
        by_dir.setdefault(f.parent, []).append((f.stem, figs, d))
    # デッキ単位の検査（ディレクトリを渡したとき）
    for dpath in dirs:
        deck = dpath.parent / "deck.json"
        items = by_dir.get(dpath, [])
        ids = [x[0] for x in items]
        if deck.exists():
            order = json.loads(deck.read_text(encoding="utf-8-sig")).get("order", [])
            for sid in order:
                if sid not in ids:
                    print(f"ERROR deck {sid}: 仕様ファイルがない")
                    n_err += 1
            for sid in ids:
                if sid not in order:
                    print(f"ERROR deck {sid}: deck.json の order にない")
                    n_err += 1
        defined = {}
        for sid, figs, _ in items:
            for fg in figs:
                if not fg["reuse"]:
                    if fg["id"] in defined:
                        print(f"ERROR deck {sid}: 図 ID {fg['id']} が {defined[fg['id']]} と重複")
                        n_err += 1
                    defined[fg["id"]] = sid
        fig_dir = dpath.resolve().parent.parent / "assets" / "figures"
        for sid, figs, _ in items:
            for fg in figs:
                if fg["reuse"] and fg["id"] not in defined and not (fig_dir / f"{fg['id']}.png").exists():
                    print(f"ERROR deck {sid}: 再利用する図 {fg['id']} を描く枚がない")
                    n_err += 1
    print(f"--- {len(files)} ファイル: ERROR {n_err} / WARN {n_warn}")
    return 1 if n_err else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
