# -*- coding: utf-8 -*-
"""出来上がりの全数点検（2 回目）の直しを、仕様に入れる。

fix_round2.py のあとに 1 回だけ走らせる。採否は review/render_round2_triage.md。

使い方（Surveying/ で）:
  python notes/session11_20261224/review/fix_round3.py
  python notes/session11_20261224/make_specs.py
"""
import io
import json
import sys

MS = "notes/session11_20261224/make_specs.py"
SPEC = "materials/slides/第11回_写真測量・UAV・点群/spec/slides/%s.json"

FACE = [
    # 11-12: 「2 倍に写り」は、物が大きく写るとも読める
    (r'"縦も横も 2 倍に写り、枚数は約 4 分の 1"]', r'"写る範囲は縦横 2 倍、枚数は約 4 分の 1"]'),
    # 11-14: ねらいの言葉「対地高度」を面に出す
    (r'legend=[L(r"\kn{H_c}", "海面からの撮影高度"), L(r"\kn{z}", "地面の標高")],',
     r'legend=[L(r"\tg{H}", "対地高度"), L(r"\kn{H_c}", "海面からの撮影高度"), L(r"\kn{z}", "地面の標高")],'),
    # 11-25: 90 % は点群の場合
    (r'bullets=["撮影後に確かめにくいときは、進む向き 90 % 以上"],', r'bullets=["点群で撮影後に確かめにくければ、進む向き 90 % 以上"],'),
    # 11-28: 何の両端か
    (r'"両端の 2 枚（48 m）なら、視差 1 画素で 1.9 cm"]', r'"5 枚の両端（48 m）なら、視差 1 画素で 1.9 cm"]'),
    # 11-37: 「2 行目」は見出しを数えると逆に読める
    (r'"60 m で撮った 1.5 cm は、2 行目にあたる"],', r'"60 m で撮った 1 画素 1.5 cm は、0.10 m の行"],'),
    # 11-50: 「検証点」の途中で折れる
    (r'"土工の要領: 点群の検証点は ±50 mm 以内"],', r'"土工の要領: 検証点の\n較差は ±50 mm 以内"],'),
    # 11-57: かたまりの切れ目を G と S_1 の間に
    (r'''    formulas=[F("M", r"\begin{aligned} M &= \dfrac{36\U{m}}{0.012\U{m}} = 3000 \\[4pt] G &= 0.003\U{mm}\times 3000 = 9\U{mm} = 0.9\U{cm} \end{aligned}"),
              F("M", r"\begin{aligned} S_1 &= 4000\times 0.9\U{cm} = 36\U{m} \\ B &= 36\U{m}\times(1 - 0.80) = 7.2\U{m} \\[6pt] S_2 &= 5000\times 0.9\U{cm} = 45\U{m} \\ C &= 45\U{m}\times(1 - 0.60) = 18\U{m} \end{aligned}")],''',
     r'''    formulas=[F("M", r"\begin{aligned} M &= \dfrac{36\U{m}}{0.012\U{m}} = 3000 \\[4pt] G &= 0.003\U{mm}\times 3000 = 9\U{mm} = 0.9\U{cm} \\[16pt] S_1 &= 4000\times 0.9\U{cm} = 36\U{m} \\ B &= 36\U{m}\times(1 - 0.80) = 7.2\U{m} \\[4pt] S_2 &= 5000\times 0.9\U{cm} = 45\U{m} \\ C &= 45\U{m}\times(1 - 0.60) = 18\U{m} \end{aligned}")],'''),
]

NOTES = [
    ("11-07", "カメラに近い物は、大きく写ります。", "【指す】右の図の緑の破線と、地面の緑の点"),
    ("11-07", "高い物は、外へ倒れて写ります。", "高い物の先は、根元より外側に写ります。"),
    ("11-37", "60 m で撮ると 1.5 cm なので、表の 2 行目です。", "60 m で撮ると 1.5 cm なので、0.10 m の行です。"),
]


def main():
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
    text = open(MS, encoding="utf-8").read()
    for old, new in FACE:
        if text.count(old) != 1:
            print("止めた（面）: old が %d 回: %s" % (text.count(old), old[:80]))
            sys.exit(1)
        text = text.replace(old, new)
    docs = {}
    for sid, old, new in NOTES:
        d = docs.get(sid) or json.load(open(SPEC % sid, encoding="utf-8"))
        if d["notes"].count(old) != 1:
            print("止めた（カンペ）: %s に「%s」が %d 回" % (sid, old, d["notes"].count(old)))
            sys.exit(1)
        d["notes"][d["notes"].index(old)] = new
        docs[sid] = d
    open(MS, "w", encoding="utf-8", newline="\n").write(text)
    for sid, d in docs.items():
        open(SPEC % sid, "w", encoding="utf-8", newline="\n").write(json.dumps(d, ensure_ascii=False, indent=1) + "\n")
    print("面の直し %d か所、カンペの直し %d 行" % (len(FACE), len(NOTES)))


if __name__ == "__main__":
    main()
