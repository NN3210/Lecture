"""仕様を検査する。組み立て側でも同じ検査・寸法計算を使用する。"""
import argparse
import json
import math
from pathlib import Path
import re
import sys
import unicodedata
from zipfile import BadZipFile
from PIL import Image
from pptx import Presentation
from pptx.exc import PackageNotFoundError
from pptx.shapes.picture import Picture

ROOT = Path(__file__).resolve().parents[1]
RULES = json.loads((ROOT / "scripts/check_rules.json").read_text(encoding="utf8"))
TYPES = dict(bullets="body", bullets_fig="body figure", lead_bullets="lead body",
             lead_fig="lead figure", table="lead table", figure_full="figure",
             formula="lead formula body", section="subtitle")
OPS = dict(set_paragraphs="shape paragraphs", replace_text="shape find to",
           replace_image="shape file",
           set_cell="shape row col paragraphs", add_textbox="box paragraphs",
           add_picture="file box", delete_shape="shape", set_source="text")
MARK = re.compile(r"(\*\*|!!|__)(.+?)\1")


def plain(t):
    return MARK.sub(r"\2", t)


def count(t):
    return sum(.5 if unicodedata.east_asian_width(c) in ("Na", "H") or c.isascii()
               else 1 for c in plain(t) if c not in "\n\r\v")


def lines(t, cm, pt):
    cap = max(.5, math.floor(cm * 72 / 2.54 / pt * 2) / 2)
    return sum(max(1, math.ceil(count(line)/cap)) for line in re.split(r"[\n\v]", t))


def lead_end(spec):
    return 5.0 if len(spec.get("lead") or []) <= 1 else 6.9


def slot(spec):
    y = lead_end(spec)
    return {"bullets_fig": (18.6, 3.6, 14.3, 13.6), "figure_full": (1, 2.8, 31.9, 14.8),
            "lead_fig": (1.4, y, 31, 17.5-y), "formula": (2, 5, 29.8, 4.2)}[spec["type"]]


def table_size(table):
    widths = [30.9*w/sum(table["col_widths"]) for w in table["col_widths"]]
    pt = table.get("pt", 24)
    counts = [[lines(t, (30.9 if len(row) == 1 else widths[j])-.508, pt)
               for j, t in enumerate(row)] for row in [table["header"], *table["rows"]]]
    heights = [.30 + max(row)*pt*1.42*2.54/72 for row in counts]
    return widths, heights, counts


def number(x):
    return type(x) in (float, int) and math.isfinite(x) and x > 0


def replacement_path(sh, file):
    """検査と組み立てで同じ条件を使い、配置枠や切り抜き前後の比は比較しない。"""
    if not isinstance(sh, Picture) or not sh._element.blip_rId:
        raise ValueError("対象の図形が埋め込み画像ではありません")
    if not isinstance(file, str) or not file.strip():
        raise ValueError("画像ファイル名が必要です")
    path = ROOT / file
    if not path.is_file():
        raise ValueError(f"図なし {file}")
    with Image.open(path) as im:
        w, h = im.size
        im.verify()
    ow, oh = sh.image.size
    # 元画像に対する縦横比の差。整数で比較してちょうど1%の差は許す。
    diff = abs(w*oh - ow*h)
    if 100*diff > ow*h:
        raise ValueError(f"元画像との縦横比の差が1%超（{diff/(ow*h):.3%}） {file}")
    return path


def groups(shape):
    """改行やフィールドをまたがない、連続した run の列。"""
    for p in shape._element.xpath(".//a:p"):
        runs = []
        for el in p:
            if el.tag.endswith("}r"):
                runs.append(el)
            elif runs:
                yield runs
                runs = []
        if runs:
            yield runs


class Checker:
    def __init__(self, strict):
        self.strict = strict
        self.errors = 0
        self.id = "deck"
        self.first = set()

    def issue(self, field, message, limit, value, warn=False):
        self.errors += int(not warn)
        value = str(value).replace("\n", "↵").replace("\r", "")
        print(f"{'WARN' if warn else 'ERROR'} {self.id} {field} {message}（基準 {limit}／実際 {value}）")

    def require(self, obj, keys, prefix=""):
        if not isinstance(obj, dict):
            self.issue(prefix or "JSON", "形式", "オブジェクト", obj)
            return False
        missing = [k for k in keys.split() if obj.get(k) is None]
        for k in missing:
            self.issue(prefix+k, "必須欄", "あり", "なし")
        return not missing

    def upper(self, field, val, limit, name="字数"):
        if val > limit:
            self.issue(field, name, limit, f"{val:g}")

    def text(self, field, t, limit=None, empty=False):
        if not isinstance(t, str) or (not empty and not t.strip()):
            self.issue(field, "文字列", "文字あり", repr(t))
            return False
        if limit:
            self.upper(field, count(t), limit)
        raw = plain(t)
        for word in RULES["surface"] + RULES["terms"]:
            if word in raw:
                self.issue(field, "禁止語", "使用不可", word)
        for word in RULES["outside_parentheses"]:
            if word in re.sub(r"[（(][^）)]*[）)]", "", raw):
                self.issue(field, "用語", "括弧内のみ", word)
        for word in RULES["first_only"]:
            if raw.count(word) + (word in self.first) > 1:
                self.issue(field, "用語", "初出のみ", word)
            if word in raw:
                self.first.add(word)
        return True

    def pt(self, field, value, minimum=20):
        if not number(value) or value < minimum:
            self.issue(field, "文字サイズ", f"{minimum} pt以上", value)

    def paragraphs(self, field, arr, kind, lead=False):
        if not isinstance(arr, list) or not arr:
            self.issue(field, "段落", "空でない配列", arr)
            return
        total = 0
        for i, p in enumerate(arr):
            f = f"{field}[{i}]."
            if not self.require(p, "t", f):
                continue
            lv = p.get("lv", 0)
            if type(lv) != int or lv not in (0, 1):
                self.issue(f+"lv", "段", "0/1", lv)
                lv = 0
            if "bullet" in p and type(p["bullet"]) != bool:
                self.issue(f+"bullet", "行頭", "真偽値", p["bullet"])
            self.pt(f+"pt", p.get("pt", 24))
            narrow = kind == "bullets_fig"
            cap = (19, 22)[lv] if narrow else 27 if lead else (
                (40 if lv else 30 if p.get("pt") == 28 else 34)
                if kind == "bullets" else 36 if kind else None)
            if self.text(f+"t", p["t"], cap*2 if narrow else cap):
                n = sum(max(1, math.ceil(count(t)/cap)) if narrow else 1
                        for t in re.split(r"[\n\v]", p["t"]))
                self.upper(f+"t", n, 2 if narrow else 1, "段落の行数")
                total += n
        if kind:
            self.upper(field, total, 2 if lead else {"bullets": 8, "bullets_fig": 9,
                                                    "formula": 4}.get(kind, 6), "行数")

    def box(self, field, box):
        if (not isinstance(box, list) or len(box) != 4 or
                not all(type(n) in (int, float) and math.isfinite(n) for n in box)
                or min(box[2:]) <= 0):
            self.issue(field, "座標", "[x,y,幅,高さ]", box)
            return False
        return True

    def picture(self, field, file, box):
        if not isinstance(file, str) or not file.strip():
            self.issue(field, "図", "ファイル名", file)
            return
        path = ROOT / file
        if not path.is_file():
            self.issue(field, "図なし", "実在", file, not self.strict)
            return
        try:
            with Image.open(path) as im:
                delta = abs(im.width/im.height * box[3]/box[2] - 1)
                im.verify()
            if delta >= .15 - 1e-9:
                self.issue(field, "縦横比の差", "15%未満", f"{delta:.1%}", True)
        except (OSError, ValueError, SyntaxError) as e:
            self.issue(field, "画像", "読める画像", e)

    def table(self, obj, top):
        if not self.require(obj, "header rows col_widths", "table."):
            return
        self.pt("table.pt", obj.get("pt", 24))
        widths, header, rows = (obj[k] for k in ("col_widths", "header", "rows"))
        if not all(isinstance(a, list) and a for a in (widths, header, rows)) or not all(map(number, widths)):
            self.issue("table", "幅、見出し、行", "正の幅と空でない配列", obj)
            return
        self.upper("table.rows", len(rows), 5, "行数")
        valid = number(obj.get("pt", 24))
        for i, row in enumerate([header, *rows]):
            f = "table.header" if i == 0 else f"table.rows[{i-1}]"
            if not isinstance(row, list) or not (len(row) == len(widths) or i == 0 and len(row) == 1):
                self.issue(f, "列数", len(widths), row)
                valid = False
                continue
            for j, t in enumerate(row):
                valid &= self.text(f"{f}[{j}]", t, empty=True)
        if valid:
            _, heights, counts = table_size(obj)
            for i, row in enumerate(counts):
                f = "table.header" if not i else f"table.rows[{i-1}]"
                for j, n in enumerate(row):
                    self.upper(f"{f}[{j}]", n, 2, "セル行数")
            self.upper("table", round(top+sum(heights), 4), 17.6, "下端cm")

    def new(self, s):
        k = s.get("type")
        if not isinstance(k, str) or k not in TYPES:
            self.issue("type", "型", "/".join(TYPES), k)
            return
        self.require(s, "title notes in_q out_q refs "+TYPES[k])
        self.text("title", s.get("title"), 23 if k.startswith("bullets") else 16 if k=="section" else 20)
        for name in ("in_q", "out_q", "notes"):
            if not isinstance(s.get(name), str) or not s[name].strip():
                self.issue(name, "必須文", "空でない文字列", s.get(name))
        if isinstance(s.get("notes"), str) and not 120 <= count(s["notes"]) <= 500:
            self.issue("notes", "字数", "120〜500", count(s["notes"]))
        if not isinstance(s.get("refs"), list) or not all(isinstance(r, str) for r in s["refs"]):
            self.issue("refs", "参照", "文字列の配列", s.get("refs"))
        if s.get("source") is not None:
            self.text("source", s["source"], 16, empty=True)
        if k == "section":
            self.text("subtitle", s.get("subtitle"))
        for f in ("lead", "body"):
            if f in TYPES[k].split():
                self.paragraphs(f, s.get(f), k, f=="lead")
        if not isinstance(s.get("lead") or [], list):
            return
        if k=="formula" and len(s.get("lead") or [])>1:
            self.issue("lead", "固定の式枠と重なる可能性", "1行推奨", len(s["lead"]), True)
        if k=="table":
            self.table(s.get("table"), lead_end(s))
        if s.get("callout") is not None and self.require(s["callout"], "box t", "callout."):
            self.box("callout.box", s["callout"]["box"])
            self.text("callout.t", s["callout"]["t"])
            self.pt("callout.pt", s["callout"].get("pt",24))
        for f in ("figure", "formula"):
            if f not in TYPES[k].split():
                continue
            obj = s.get(f)
            if self.require(obj, "file kind" if f=="figure" else "file tex", f+"."):
                if f=="figure" and obj["kind"] not in ("chart","diagram","illust","photo"):
                    self.issue("figure.kind", "図の型", "chart/diagram/illust/photo", obj["kind"])
                self.picture(f+".file", obj["file"], slot(s))
                if f=="formula" and (not isinstance(obj["tex"], str) or not obj["tex"].strip()):
                    self.issue("formula.tex", "式", "TeX文字列", obj["tex"])
                labels = obj.get("labels") or []
                if not isinstance(labels, list):
                    self.issue(f+".labels", "ラベル", "文字列の配列", labels)
                    continue
                for j, t in enumerate(labels):
                    self.text(f"{f}.labels[{j}]", t)

    def edit(self, s, slide, src):
        if s.get("src") != src:
            self.issue("src", "元の枚", src, s.get("src"))
        basic = slide.slide_layout.name == "1_basic"
        if s.get("title") is not None:
            self.text("title", s["title"], 23 if basic else 16 if slide.slide_layout.name=="セクション見出し" else 20)
        for f in ("notes_append", "notes_replace"):
            if s.get(f) is not None and not isinstance(s[f], str):
                self.issue(f, "ノート", "文字列", s[f])
        if s.get("notes_replace") is not None and slide.has_notes_slide and "テスト：" in slide.notes_slide.notes_text_frame.text:
            self.issue("notes_replace", "テスト行あり", "追記のみ", "置換")
        if not isinstance(s.get("ops"), list):
            self.issue("ops", "操作", "配列", s.get("ops"))
            return
        removed = set()
        for i, op in enumerate(s["ops"]):
            f = f"ops[{i}]."
            if not self.require(op, "op", f):
                continue
            name = op["op"]
            if not isinstance(name, str) or name not in OPS:
                self.issue(f+"op", "操作", "/".join(OPS), name)
                continue
            if not self.require(op, OPS[name], f):
                continue
            if "paragraphs" in OPS[name]:
                self.paragraphs(f+"paragraphs", op["paragraphs"],
                                ("bullets" if basic else "lead_bullets") if name=="set_paragraphs" else None)
            if name=="set_source":
                self.text(f+"text", op["text"], 16)
                self.pt(f+"pt", op.get("pt",16), 16)
            if name=="replace_text":
                self.text(f+"to", op["to"], empty=True)
            if name.startswith("add_"):
                if self.box(f+"box", op["box"]) and name=="add_picture":
                    self.picture(f+"file", op["file"], op["box"])
                if op.get("fill") is not None and (not isinstance(op["fill"],str)
                                                      or not re.fullmatch("#?[0-9a-fA-F]{6}", op["fill"])):
                    self.issue(f+"fill", "色", "RGB 6桁", op["fill"])
            if "shape" not in OPS[name]:
                continue
            idx = op["shape"]
            if type(idx)!=int or not 0 <= idx < len(slide.shapes) or idx in removed:
                self.issue(f+"shape", "図形なし", f"0〜{len(slide.shapes)-1}（削除済みを除く）", idx)
                continue
            sh = slide.shapes[idx]
            if name=="replace_image":
                try:
                    replacement_path(sh, op["file"])
                except (OSError, ValueError, SyntaxError) as e:
                    self.issue(f+"file", f"shape#{idx} の画像差し替え", "読める画像・縦横比の差1%以下",
                               e, not self.strict)
            if name=="delete_shape":
                removed.add(idx)
            if name in ("delete_shape", "set_paragraphs") and not sh.has_text_frame:
                self.issue(f+"shape", "図形の種類", "文字枠", idx)
            if name=="replace_text":
                find = op["find"]
                if not isinstance(find, str) or not find or not any(
                        find in "".join(r.text for r in runs) for runs in groups(sh)):
                    self.issue(f+"find", "見つからない", f"shape#{idx}内", find)
            if name=="set_cell":
                if not sh.has_table:
                    self.issue(f+"shape", "表なし", "表", idx)
                else:
                    for key, cells in [("row",sh.table.rows), ("col",sh.table.columns)]:
                        if type(op[key]) != int or not 0 <= op[key] < len(cells):
                            self.issue(f+key, "セルなし", f"0〜{len(cells)-1}", op[key])
                    if isinstance(op["paragraphs"], list):
                        self.upper(f+"paragraphs", len(op["paragraphs"]), 2, "セル行数")

    def read(self, path):
        try:
            return json.loads(path.read_text(encoding="utf8"))
        except (ValueError, OSError) as e:
            self.issue(path.name, "読み込み", "UTF-8 JSON", e)

    def load(self, path):
        d = self.read(path)
        if not self.require(d, "base out slides"):
            return
        for f in ("base", "out"):
            if not isinstance(d[f], str) or not d[f].lower().endswith(".pptm"):
                self.issue(f, "ファイル名", "*.pptm", d[f])
                return
        if not isinstance(d["slides"], list) or not d["slides"]:
            self.issue("slides", "並び", "空でない配列", d["slides"])
            return
        try:
            prs = Presentation(ROOT / d["base"])
        except (OSError, ValueError, BadZipFile, PackageNotFoundError, KeyError) as e:
            self.issue("base", "元のデッキ", "読めるpptm", e)
            return
        ids, sources, jobs = set(), set(), []
        for i, item in enumerate(d["slides"]):
            self.id = "deck"
            field = f"slides[{i}]."
            if not self.require(item, "id", field):
                continue
            key = item["id"]
            if not isinstance(key, str) or not re.fullmatch(r"[\w-]+", key) or key in ids:
                self.issue(field+"id", "ID", "一意のファイル名", key)
                continue
            ids.add(key)
            self.id = key
            if "hidden" in item and type(item["hidden"])!=bool:
                self.issue(field+"hidden", "表示", "真偽値", item["hidden"])
            src = item.get("src")
            if "src" in item:
                if type(src)!=int or not 1 <= src <= len(prs.slides):
                    self.issue(field+"src", "枚なし", f"1〜{len(prs.slides)}", src)
                    continue
                if src in sources:
                    self.issue(field+"src", f"元の{src}枚目の重複", "1回", "2回以上")
                sources.add(src)
            file = path.with_name(key+".json")
            s = None
            if file==path:
                self.issue(field+"id", "並びファイルと同名", "別のID", key)
                continue
            if file.exists():
                s = self.read(file)
                if not self.require(s, "id"):
                    continue
                if s["id"] != key:
                    self.issue("id", "ID不一致", key, s["id"])
                self.first.clear()
                if src:
                    self.edit(s, prs.slides[src-1], src)
                else:
                    self.new(s)
            elif not src:
                self.issue(field+"id", "新しい枚の仕様なし", file.name, "なし")
            jobs.append((item,s))
        for file in sorted(path.parent.glob("*.json")):
            if file != path and file.stem not in ids:
                self.id = file.stem
                self.issue("slides", "並びにない仕様", "1回", 0)
        if not self.errors:
            return d, prs, jobs


def arguments(build=False):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--deck", type=Path, default=ROOT/"specs/deck.json")
    parser.add_argument("--strict", action="store_true")
    if build:
        parser.add_argument("--out", type=Path)
    return parser.parse_args()


if __name__=="__main__":
    sys.stdout.reconfigure(encoding="utf8")
    args = arguments()
    result = Checker(args.strict).load(args.deck.resolve())
    if not result:
        sys.exit(1)
    print(f"OK {len(result[2])} 枚")
