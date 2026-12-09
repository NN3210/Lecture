# -*- coding: utf-8 -*-
"""
build_deck.py の補助: 数式画像がまだ無いときに、TeX 文字列から仮の寸法（ex 単位）を推定する。
画像ができれば manifest.json の width_ex / height_ex が優先される。精度は「配置の見当」程度。
1 ex = 0.5 em（本文の文字の高さの半分）として数える。
"""
import re

TOKEN_RE = re.compile(r"\\[A-Za-z]+|\\.|[{}^_&]|\s+|.", re.S)

# コマンド → 幅（ex）
CMD_W = {
    "times": 2.45, "pm": 2.45, "cdot": 1.4, "approx": 2.7, "propto": 2.7, "le": 2.7, "ge": 2.7,
    "leq": 2.7, "geq": 2.7, "neq": 2.7, "equiv": 2.7, "to": 2.7, "rightarrow": 2.7,
    ",": 0.35, ";": 0.55, ":": 0.45, " ": 0.55, "!": -0.35, "quad": 2.0, "qquad": 4.0,
    "{": 1.0, "}": 1.0, "circ": 0.9, "prime": 0.6, "ell": 0.9, "sum": 2.6, "prod": 2.6,
    "sin": 3.4, "cos": 3.4, "tan": 3.4, "log": 3.4, "ln": 2.4,
    "BS": 2.9, "FS": 2.7, "IS": 2.3, "HI": 2.6, "%": 1.6, "infty": 2.0, "partial": 1.2,
}
GREEK_LOWER = {"alpha", "beta", "gamma", "delta", "epsilon", "varepsilon", "zeta", "eta", "theta",
               "iota", "kappa", "lambda", "mu", "nu", "xi", "pi", "rho", "sigma", "tau",
               "upsilon", "phi", "varphi", "chi", "psi", "omega"}
GREEK_UPPER = {"Gamma", "Delta", "Theta", "Lambda", "Xi", "Pi", "Sigma", "Phi", "Psi", "Omega"}
WRAP_CMDS = {"kn", "tg", "lv", "er", "mathrm", "mathit", "mathbf", "text", "textrm", "operatorname",
             "boldsymbol", "mathsf"}
CHAR_W = {".": 0.55, ",": 0.9, "=": 2.7, "<": 2.7, ">": 2.7, "+": 2.45, "-": 2.45, "/": 1.0,
          "(": 0.8, ")": 0.8, "[": 0.6, "]": 0.6, "|": 0.55, "!": 0.55, ":": 1.6, ";": 1.0,
          "'": 0.6, "*": 1.0}
ROW_H = 2.4


class _P:
    def __init__(self, tex):
        self.t = [x for x in TOKEN_RE.findall(tex or "") if not x.isspace()]
        self.i = 0

    def peek(self):
        return self.t[self.i] if self.i < len(self.t) else None

    def next(self):
        tok = self.peek()
        self.i += 1
        return tok

    def group_name(self):
        # {aligned} のような名前を読む
        if self.peek() != "{":
            return ""
        self.next()
        name = []
        while self.peek() not in (None, "}"):
            name.append(self.next())
        self.next()
        return "".join(name)

    def seq(self, stop=("}",)):
        """横に並ぶ列。戻り値 (幅, 高さ)。"""
        w, h = 0.0, ROW_H
        while True:
            tok = self.peek()
            if tok is None or tok in stop:
                return w, h
            if tok == "\\end":
                return w, h
            aw, ah = self.atom()
            # 添字
            while self.peek() in ("^", "_"):
                self.next()
                sw, sh = self.atom()
                aw += 0.7 * sw
                ah = max(ah, ROW_H + 0.6 + max(0.0, sh - ROW_H) * 0.7)
            w += aw
            h = max(h, ah)

    def atom(self):
        tok = self.next()
        if tok is None:
            return 0.0, ROW_H
        if tok == "{":
            r = self.seq()
            self.next()
            return r
        if tok in ("&", "^", "_"):
            return 0.0, ROW_H
        if tok == "\\\\":
            return 0.0, ROW_H
        if tok.startswith("\\") and len(tok) > 1:
            name = tok[1:]
            if name in ("dfrac", "frac", "tfrac"):
                a = self.atom()
                b = self.atom()
                k = 0.72 if name == "tfrac" else 1.0
                return (max(a[0], b[0]) + 0.5) * k, (a[1] + b[1] + 0.3) * k
            if name == "sqrt":
                a = self.atom()
                return a[0] + 1.6, a[1] + 0.4
            if name == "U":
                a = self.atom()
                return a[0] * 1.05 + 0.5, a[1]
            if name in WRAP_CMDS:
                return self.atom()
            if name in ("left", "right", "bigl", "bigr", "Bigl", "Bigr", "big", "Big"):
                d = self.next() or ""
                return (1.0 if d in ("\\{", "\\}") else 0.8 if d != "." else 0.0), ROW_H
            if name == "begin":
                self.group_name()
                return self.rows()
            if name in GREEK_LOWER:
                return 1.15, ROW_H
            if name in GREEK_UPPER:
                return 1.7, ROW_H
            return CMD_W.get(name, 1.2), ROW_H
        if tok.isalpha():
            return (1.4 if tok.isupper() else 1.0) if tok.isascii() else 2.0, ROW_H
        if tok.isdigit():
            return 1.0, ROW_H
        return CHAR_W.get(tok, 1.0), ROW_H

    def rows(self):
        ws, hs = [], []
        while True:
            w, h = self.seq(stop=("}", "\\\\", "\\end"))
            ws.append(w)
            hs.append(h)
            tok = self.peek()
            if tok == "\\\\":
                self.next()
                continue
            if tok == "\\end":
                self.next()
                self.group_name()
            elif tok == "}":
                self.next()
            break
        return max(ws), sum(hs) + 0.6 * (len(hs) - 1)


def estimate_ex(tex):
    """TeX の仮寸法 (幅 ex, 高さ ex)。"""
    try:
        p = _P(tex)
        w, h = p.seq(stop=())
        # 途中で止まった（閉じ括弧の過多など）ときは残りも足す
        while p.peek() is not None:
            p.next()
            w2, h2 = p.seq(stop=("}",))
            w += w2
            h = max(h, h2)
        return max(w, 1.0) + 0.4, h + 0.2
    except Exception:
        return max(1.0, len(tex) * 0.6), ROW_H
