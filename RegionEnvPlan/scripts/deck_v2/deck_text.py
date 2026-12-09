# -*- coding: utf-8 -*-
"""
build_deck.py の補助: インライン・タグの分解、文字幅の実測、折り返し。

- 文字幅は Windows のフォント（BIZ UDPゴシック、Cambria Math）を PIL で実測する。
  フォントが無い環境では、全角 1.0 em・半角 0.65 em の控えめな推定に切り替える。
- PowerPoint は自動縮小しないので、ここで行を決めて明示改行（a:br）で渡す。
"""
import os
import re
from functools import lru_cache

try:
    from PIL import ImageFont
except ImportError:  # Pillow が無くても推定で動かす
    ImageFont = None

FONT_DIR = os.path.join(os.environ.get("WINDIR", "C:/Windows"), "Fonts")
# 種類 → (ファイル名, ttc 内の番号)
FONT_FILES = {
    "ud": ("BIZ-UDGothicR.ttc", 1),    # BIZ UDPゴシック（プロポーショナル）
    "udb": ("BIZ-UDGothicB.ttc", 1),   # 同 太字
    "math": ("cambria.ttc", 1),        # Cambria Math（斜体は PowerPoint が合成する）
    "mono": ("consola.ttf", 0),
}
_REF = 1000
_fonts = {}

# サブ・スーパー文字の縮小率（PowerPoint は baseline 指定時に約 2/3 で描く）
SCRIPT_SCALE = 0.67

TAG_RE = re.compile(r"<(/?)(i|sub|sup|b|k|t|l|e)>")
COLOR_TAGS = {"k": "0B5FA5", "t": "D9480F", "l": "2B8A3E", "e": "C2255C"}


def strip_tags(s):
    return TAG_RE.sub("", s or "")


def _font(kind):
    if kind in _fonts:
        return _fonts[kind]
    f = None
    if ImageFont is not None:
        name, idx = FONT_FILES[kind]
        try:
            f = ImageFont.truetype(os.path.join(FONT_DIR, name), _REF, index=idx)
        except Exception:
            f = None
    _fonts[kind] = f
    return f


def is_cjk(ch):
    o = ord(ch)
    return (0x2E80 <= o <= 0x2FFF or 0x3000 <= o <= 0x30FF or 0x3400 <= o <= 0x9FFF
            or 0xF900 <= o <= 0xFAFF or 0xFF00 <= o <= 0xFFEF or 0x2460 <= o <= 0x24FF)


def is_hira(ch):
    return 0x3041 <= ord(ch) <= 0x309F


def is_kanji(ch):
    o = ord(ch)
    return 0x4E00 <= o <= 0x9FFF or 0x3400 <= o <= 0x4DBF or ch == "々"


def is_kata(ch):
    return 0x30A1 <= ord(ch) <= 0x30FA or ch == "ー"


@lru_cache(maxsize=None)
def char_em(ch, kind):
    """1 文字の送り幅（em）。"""
    if ch == "\n":
        return 0.0
    f = _font(kind)
    if f is not None:
        try:
            return f.getlength(ch) / _REF
        except Exception:
            pass
    if kind == "mono":
        return 0.55
    return 1.0 if is_cjk(ch) else 0.65


# BIZ UDPゴシックでは全角幅になる記号（分・秒のプライム、根号）。Cambria Math の立体で描く
MATH_CHARS = set("′″‴√")


class Style(tuple):
    """(bold, italic, script, color, face) を持つ不変の書式。face="math" は Cambria Math の立体。"""
    __slots__ = ()

    def __new__(cls, bold=False, italic=False, script=None, color=None, face=None):
        return tuple.__new__(cls, (bold, italic, script, color, face))

    bold = property(lambda s: s[0])
    italic = property(lambda s: s[1])
    script = property(lambda s: s[2])
    color = property(lambda s: s[3])
    face = property(lambda s: s[4])

    def kind(self):
        if self.italic or self.face == "math":
            return "math"
        return "udb" if self.bold else "ud"


def parse_tags(text, bold=False, color=None):
    """タグ付き文字列を [(文字列, Style), ...] に分ける。入れ子に対応。"""
    segs = []
    stack = []
    pos = 0
    text = text or ""

    def cur_style():
        b = bold or ("b" in stack)
        it = "i" in stack
        script = None
        col = color
        for t in stack:
            if t in ("sub", "sup"):
                script = t
            elif t in COLOR_TAGS:
                col = COLOR_TAGS[t]
        return Style(b, it, script, col)

    for m in TAG_RE.finditer(text):
        if m.start() > pos:
            segs.append((text[pos:m.start()], cur_style()))
        closing, name = m.group(1) == "/", m.group(2)
        if closing:
            # いちばん内側の同名タグを閉じる（対応が崩れていても落ちないように）
            for k in range(len(stack) - 1, -1, -1):
                if stack[k] == name:
                    del stack[k]
                    break
        else:
            stack.append(name)
        pos = m.end()
    if pos < len(text):
        segs.append((text[pos:], cur_style()))
    return [(t, s) for t, s in segs if t]


def char_w(ch, st, pt):
    """文字の幅（インチ）。"""
    em = char_em(ch, "math" if ch in MATH_CHARS else st.kind())
    if st.script:
        em *= SCRIPT_SCALE
    return em * pt / 72.0


def chars_w(chars, pt):
    return sum(char_w(c, s, pt) for c, s in chars)


# 行頭に来てはいけない文字・行末に来てはいけない文字
NO_START = set("、。，．,.）)」』】〕〉》］]｝}！？!?：:；;ー・…‥ぁぃぅぇぉっゃゅょゎァィゥェォッャュョヮ％%—–′″'\"")
NO_END = set("（(「『【〔〈《［[｛{")
PARTICLES = set("はがをにでともへ")
GOOD_AFTER = set("、。，：:；;")
BAD_BREAK = -2  # この点以下の切れ目（数と単位の間、カタカナ語の途中）はなるべく使わない


def _can_break(chars, k):
    """chars[k-1] と chars[k] の間で改行できるか。"""
    a, b = chars[k - 1][0], chars[k][0]
    if a == " " or b == " ":
        return True
    if b in NO_START or a in NO_END:
        return False
    if is_cjk(a) or is_cjk(b):
        return True
    return False


def _break_score(chars, k):
    """改行位置としての良さ。大きいほど自然。"""
    a, b = chars[k - 1][0], chars[k][0]
    if a in GOOD_AFTER:
        return 4
    if a == " " or b == " ":
        # 数と単位（10 cm、1.0 km）の間はなるべく切らない
        j = k - 1
        while j >= 0 and chars[j][0] == " ":
            j -= 1
        i = k
        while i < len(chars) and chars[i][0] == " ":
            i += 1
        if 0 <= j and i < len(chars):
            pa, nb = chars[j][0], chars[i][0]
            # 数のあとの単位・助数詞（10 cm、1 回、3 種類、1 つ）とは切り離さない
            if pa.isdigit() and not nb.isdigit() and nb not in "=＝+＋−-×→":
                return -2
            if nb in "=＝+＋−-×→" or pa in "=＝+＋−-×→":
                return 1
            # 「4 mm は」の「は」のように、助詞で行を始めない
            if is_hira(nb):
                return -1
        return 3
    if b in "（(「『【" or a in "）)」』】":
        return 2  # 括弧の外側
    if is_kata(a) and is_kata(b):
        return -2  # カタカナ語の途中
    if a in PARTICLES and not is_hira(b):
        return 2
    if a == "の" and not is_hira(b):
        return 1.5
    if is_hira(a) and is_hira(b):
        # ひらがなの連なり: 助詞のあと（谷は|どう）はまだまし、それ以外は語の途中の見込みが高い
        return 0.5 if a in PARTICLES else -0.5
    if is_hira(a) and is_cjk(b) and not is_hira(b):
        # 漢字＋送りがな 1 字＋漢字（測り直し、読み取り）は複合語の途中
        if k >= 2 and is_kanji(chars[k - 2][0]) and is_kanji(b) and a not in PARTICLES and a != "の":
            return -1
        return 1
    if is_cjk(a) and not is_hira(a) and is_hira(b):
        return -1
    return 0


def _trim(chars):
    i, j = 0, len(chars)
    while i < j and chars[i][0] == " ":
        i += 1
    while j > i and chars[j - 1][0] == " ":
        j -= 1
    return chars[i:j]


def wrap(segs, width, pt):
    """書式付き文字列を幅 width（インチ）で折り返す。戻り値: 行（[(文字, Style)]）のリスト。"""
    chars = [(c, s) for t, s in segs for c in t]
    # 明示改行で段落に分ける
    paras, cur = [], []
    for c in chars:
        if c[0] == "\n":
            paras.append(cur)
            cur = []
        else:
            cur.append(c)
    paras.append(cur)
    lines = []
    for p in paras:
        lines.extend(_wrap_para(p, width, pt))
    return lines


def _wrap_para(chars, width, pt):
    chars = _trim(chars)
    if not chars:
        return [[]]
    total = chars_w(chars, pt)
    if total <= width:
        return [chars]
    # 2 行に収まるなら、自然さと釣り合いで切る位置を選ぶ。
    # ただし数と単位・カタカナ語を割るしかないときは、1 行増やしてでも割らない
    # 語の途中（高|さ、測り|直し）でしか 2 行に割れないときも、3 行で自然に切れるならそちらを使う
    two = _best_two(chars, width, pt)
    if two is not None:
        lines2, sc = two
        if sc > -1:
            return lines2
        for fb in (-1, BAD_BREAK):
            if sc > fb:
                break
            alt = _best_many(chars, width, pt, forbid=fb)
            if alt is not None and len(alt) <= 3:
                return alt
        return lines2
    many = _best_many(chars, width, pt)
    if many is not None:
        alt = _best_many(chars, width, pt, forbid=BAD_BREAK)
        if alt is not None and len(alt) <= len(many) + 1:
            return alt
        return many
    lines = []
    i, n = 0, len(chars)
    while i < n:
        while i < n and chars[i][0] == " ":
            i += 1
        if i >= n:
            break
        w = 0.0
        j = i
        cands = []
        while j < n:
            cw = char_w(chars[j][0], chars[j][1], pt)
            if w + cw > width and j > i:
                break
            w += cw
            j += 1
            if j < n and _can_break(chars, j):
                cands.append((j, chars_w(_trim(chars[i:j]), pt), _break_score(chars, j)))
        if j >= n:
            lines.append(_trim(chars[i:]))
            break
        if not cands:
            # 切れ目が無い長い語: 幅を超えたところで強制的に切る
            lines.append(chars[i:j])
            i = j
            continue
        good = [c for c in cands if c[1] >= 0.6 * width]
        pool = good if good else cands
        k = max(pool, key=lambda c: (c[2], c[1]))[0] if good else pool[-1][0]
        lines.append(_trim(chars[i:k]))
        i = k
    return lines


def _best_two(chars, width, pt):
    best = None
    n = len(chars)
    for k in range(1, n):
        if not _can_break(chars, k):
            continue
        a, b = _trim(chars[:k]), _trim(chars[k:])
        if not a or not b:
            continue
        wa, wb = chars_w(a, pt), chars_w(b, pt)
        if wa > width or wb > width:
            continue
        score = _break_score(chars, k)
        ratio = min(wa, wb) / max(wa, wb, 1e-6)
        if ratio < 0.35:
            score -= 3  # 片方だけ極端に短い 2 行は避ける
        # 切れ目の自然さに、2 行の長さの釣り合い（0〜3 点）を足す
        key = (score + 3.0 * ratio, -abs(wa - wb))
        if best is None or key > best[0]:
            best = (key, [a, b], _break_score(chars, k))
    return None if best is None else (best[1], best[2])


def _best_many(chars, width, pt, forbid=None):
    """3 行以上: 行数を最少にし、その中で切れ目の自然さと行の長さのそろい具合が最もよい切り方（動的計画法）。
    forbid を与えると、自然さがそれ以下の切れ目は使わない。
    切れ目の無い長い語があって収まらないときは None（呼び出し側が強制的に切る）。"""
    n = len(chars)
    cum = [0.0]
    for c, s in chars:
        cum.append(cum[-1] + char_w(c, s, pt))

    def seg_w(i, j):
        # 両端の空白を除いた幅
        while i < j and chars[i][0] == " ":
            i += 1
        while j > i and chars[j - 1][0] == " ":
            j -= 1
        return cum[j] - cum[i]

    cuts = [k for k in range(1, n) if _can_break(chars, k)
            and (forbid is None or _break_score(chars, k) > forbid)]
    pos = [0] + cuts + [n]
    INF = (10 ** 9, 0.0)
    best = {0: (0, 0.0, None)}  # 位置 → (行数, 費用, 直前の位置)
    for b in pos[1:]:
        cand = None
        for a in pos:
            if a >= b:
                break
            if a not in best:
                continue
            w = seg_w(a, b)
            if w > width:
                continue
            if w <= 0:
                continue
            nl, cost, _ = best[a]
            if b < n:
                slack = (width - w) / width
                c = cost - _break_score(chars, b) + 3.0 * slack * slack
            else:
                c = cost + (2.0 if w < 0.3 * width else 0.0)  # 最後の行が極端に短いのは避ける
            key = (nl + 1, c)
            if cand is None or key < cand[:2]:
                cand = (nl + 1, c, a)
        if cand is not None:
            best[b] = cand
    if n not in best or best[n][0] >= INF[0]:
        return None
    out = []
    b = n
    while b:
        a = best[b][2]
        out.append(_trim(chars[a:b]))
        b = a
    return out[::-1]


def line_runs(line):
    """1 行を同じ書式の連続ごとにまとめる。プライム記号は Cambria Math の run に分ける。"""
    runs = []
    for c, s in line:
        if c in MATH_CHARS and not s.italic:
            s = Style(s.bold, s.italic, s.script, s.color, "math")
        if runs and runs[-1][1] == s:
            runs[-1][0].append(c)
        else:
            runs.append(([c], s))
    return [("".join(cs), s) for cs, s in runs]
