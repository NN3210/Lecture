"""通し点検（Sonnet 28 体）の指摘を仕様へ反映する。第7回の文字・数式の分。

何度実行しても同じ結果になる。図の指示（brief・labels）は fix_pass7c.py、第8回は fix_pass7b.py。
使い方: python notes/session07_08_20261203/fix_pass7.py
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
D07 = ROOT / "materials/slides/第07回_水準測量I/spec/slides"
D08 = ROOT / "materials/slides/第08回_水準測量IIと間接水準測量/spec/slides"


def load(p):
    return json.loads(p.read_text(encoding="utf-8"))


def dump(p, d):
    p.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def rebridge(folder, a, b, old, new):
    """a の bridge_out と b の bridge_in を old → new に替える。"""
    pa, pb = folder / f"{a}.json", folder / f"{b}.json"
    da, db = load(pa), load(pb)
    if da["bridge_out"] == new and db["bridge_in"] == new:
        return
    assert da["bridge_out"] == old, (a, da["bridge_out"])
    assert db["bridge_in"] == old, (b, db["bridge_in"])
    da["bridge_out"] = new
    db["bridge_in"] = new
    dump(pa, da)
    dump(pb, db)


def edit(folder, sid, fn):
    p = folder / f"{sid}.json"
    d = load(p)
    fn(d)
    dump(p, d)


def notes_sub(d, old, new):
    n = d["notes"]
    if new in n:
        return
    assert old in n, (d["id"], old)
    d["notes"] = n.replace(old, new, 1)


def fig(d, fid):
    f = d.get("figure") or d.get("figures")
    fs = f if isinstance(f, list) else [f]
    for x in fs:
        if x["id"] == fid:
            return x
    raise KeyError(fid)


def put(d, key, value, after="title"):
    """新しいキーを after の直後に入れる（既にあれば値だけ替える）。"""
    if key in d:
        d[key] = value
        return
    items = list(d.items())
    d.clear()
    for k, v in items:
        d[k] = v
        if k == after:
            d[key] = value
    if key not in d:
        d[key] = value


def L(tex, text):
    return {"tex": tex, "text": text}


def F(tex, size):
    return {"tex": tex, "size": size}


def main():
    # ---- 導入 ----
    def s03(d):
        d["title"] = "100 m で落差 10 cm。だから mm まで読む"
        d["bullets"] = ["水路・ほ場の設計は cm 単位", "水が流れるかは、この数 cm で決まる"]
        notes_sub(d, "100 m 進むと 10 cm だけ下がります。",
                  "100 m 進むと 10 cm だけ下がります。図は縦を大きく誇張して描いています。")
    edit(D07, "07-03", s03)

    def s04(d):
        d["title"] = "今日は 3 つのことができるようになる"
        notes_sub(d, "では、この 3 つに届くために、どの順番で考えていくのがよいでしょうか。",
                  "この 3 つの土台になるのが、高さの基準と測る原理です。では、どの順番で考えていくのがよいでしょうか。")
    edit(D07, "07-04", s04)

    def s05(d):
        d["steps"][3]["body"] = "読みに入る誤差を、どう消すか"
    edit(D07, "07-05", s05)

    # ---- 1 節 ----
    def s06(d):
        d["lead"] = "標高 10.000 m は、どこから測った高さか"
    edit(D07, "07-06", s06)

    def s08(d):
        d["title"] = "陸の上の基準は日本水準原点、標高 24.3900 m"
        d["big"]["color"] = "k"
    edit(D07, "07-08", s08)

    def s10(d):
        d["title"] = "標高は 2025 年 4 月から衛星測位で決める"
    edit(D07, "07-10", s10)

    def s11(d):
        put(d, "lead", "標高の決め方が変わっても、現場ではこの式を使う")
    edit(D07, "07-11", s11)

    # ---- 2 節 ----
    rebridge(D07, "07-12", "07-13", "水平な視線があると、なぜ高低差が分かるのか",
             "水平な視線で、何を読めば高低差が出るのか")

    def s12(d):
        notes_sub(d, "それでは、水平な視線があると、なぜ高低差が分かるのでしょうか。",
                  "それでは、水平な視線で何を読めば、高低差が出るのでしょうか。")
    edit(D07, "07-12", s12)

    def s13(d):
        put(d, "lead", "標尺の読みは、視線から地面の点までの高さ")
        notes_sub(d, "水平な視線があると、なぜ高低差が分かるのでしょうか。実際にどう読むのかを見ます。",
                  "水平な視線で何を読めば、高低差が出るのでしょうか。実際にどう読むのかを見ます。")
    edit(D07, "07-13", s13)

    def s14(d):
        d["legend"] = [
            L(r"\Delta H", "高低差: B の標高 − A の標高"),
            L(r"\BS", "後視: 既知点 A の標尺の読み"),
            L(r"\FS", "前視: 求点 B の標尺の読み"),
        ]
    edit(D07, "07-14", s14)

    def s15(d):
        d["title"] = "符号が + なら B が高く、− なら B が低い"
        put(d, "lead", "標尺の読みが小さい方の点が高い")
        d["compare"][0]["items"][0] = "<k>後視</k> 1.582 m > <t>前視</t> 0.947 m"
        d["compare"][1]["items"][0] = "<k>後視</k> 0.854 m < <t>前視</t> 1.492 m"
    edit(D07, "07-15", s15)

    def s16(d):
        put(d, "lead", "円形気泡管を見ながら、整準ねじで望遠鏡を水平にする")
    edit(D07, "07-16", s16)

    def s17(d):
        put(d, "lead", "色を付けた欄が、器械に任せた仕事")
    edit(D07, "07-17", s17)

    def s19(d):
        d["title"] = "脚頭が大きく傾くと、整準ねじでは直しきれない"
        d["bullets"] = ["整準ねじの動く範囲は小さい", "① 脚の長さで脚頭をほぼ水平に", "② 整準ねじで気泡を中央の円へ"]
        notes_sub(d, "原因の多くは、三脚の頭が大きく傾いたまま据えていることです。",
                  "原因の多くは、三脚の頭、つまり脚頭が大きく傾いたまま据えていることです。")
    edit(D07, "07-19", s19)
    rebridge(D07, "07-19", "07-20", "水平な視線ができた。標尺の目盛はどこまで読むのか",
             "標尺の目盛は、どこまで読むのか")

    def s20(d):
        d["bullets"] = ["目盛から 1.58 m", "1 mm の桁は目分量で 2"]
    edit(D07, "07-20", s20)

    def s21(d):
        d["title"] = "電子レベルなら読み違い・書き違いが入らない"
        d["bullets"] = ["バーコード標尺を自動で読む", "読みと距離を同時に記録"]
    edit(D07, "07-21", s21)

    # ---- 3 節 ----
    def s23(d):
        put(d, "lead", "もりかえ点 (TP): 前の据付と次の据付をつなぐ点")
    edit(D07, "07-23", s23)

    def s25(d):
        d["legend"] = [
            L(r"\tg{H_B} - \kn{H_A}", "A から B までの高低差"),
            L(r"\sum\BS", "後視の合計"),
            L(r"\sum\FS", "前視の合計"),
        ]
        notes_sub(d, "では、実際の数値で確かめるとどうなるでしょうか。",
                  "では、実際の数値では、何が分かっていて何を求めるのでしょうか。")
    edit(D07, "07-25", s25)
    rebridge(D07, "07-25", "07-26", "実際の数値で確かめるとどうなるか",
             "実際の数値では、何が分かっていて何を求めるのか")

    def s26(d):
        d["title"] = "例題: A の標高と 6 つの読みから B の標高へ"
        d["lead"] = "3 回の据付。A の標高は 10.000 m"
        d["table"]["columns"] = ["据付", "後視 BS (m)", "前視 FS (m)"]
    edit(D07, "07-26", s26)

    def s27(d):
        put(d, "lead", "前の点の <k>BS</k> − この点の <t>FS</t> が正なら昇、負なら降")
        t = d["table"]
        t["rows"] = [
            ["A", "1.582", "", "", "", "10.000"],
            ["TP1", "1.763", "0.947", "0.635", "", "10.635"],
            ["TP2", "0.854", "0.628", "1.135", "", "11.770"],
            ["B", "", "1.492", "", "0.638", "11.132"],
            ["計", "4.199", "3.067", "1.770", "0.638", ""],
        ]
        t["highlight_cells"] = [[0, 1], [1, 2], [1, 3], [1, 5]]
        t["total_row"] = True
    edit(D07, "07-27", s27)

    def s28(d):
        d["table"]["rows"][0][0] = "Σ<k>BS</k> − Σ<t>FS</t>"
    edit(D07, "07-28", s28)

    def s30(d):
        put(d, "lead", "視準線の標高を先に出しておけば、あとは引くだけ")
    edit(D07, "07-30", s30)

    def s31(d):
        d["formulas"][1] = F(
            r"\begin{aligned} \HI &= 10.635 + 1.763 = 12.398\U{m} \\ "
            r"H_P &= 12.398 - 1.210 = 11.188\U{m} \\ "
            r"H_{\mathrm{TP2}} &= 12.398 - 0.628 = 11.770\U{m} \end{aligned}", "M")
        put(d, "lead", "この計算の進め方が器高式。中間点は <t>IS</t> を引く")
        d["legend"] = [
            L(r"\HI", "器高: 視準線の標高"),
            L(r"\FS", "前視: 求める点の読み"),
            L(r"\IS", "中間視: 中間点の読み"),
        ]
    edit(D07, "07-31", s31)

    def s32(d):
        put(d, "lead", "<t>FS</t>・<t>IS</t> は、すぐ上の <l>HI</l> から引く")
    edit(D07, "07-32", s32)

    # ---- 4 節 ----
    def s34(d):
        d["title"] = "読みに入る誤差を、どう消すか"
        d["lead"] = "器械・標尺・地球が持ち込む誤差を、手順と補正で消す"
        notes_sub(d, "そうした誤差を計算で直すのではなく、測り方の手順で消していきます。",
                  "そうした誤差を、測り方の手順と補正の計算で消していきます。")
    edit(D07, "07-34", s34)

    def s35(d):
        d["title"] = "視線が <i>ε</i> 傾くと、読みは <i>dε</i> ずれる"
        d["legend"] = [
            L(r"\er{\varepsilon}", "視準線の傾き（視準線誤差）"),
            L("d", "視準距離"),
            L("206265''", "1 rad を秒で表した値"),
        ]
    edit(D07, "07-35", s35)

    def s36(d):
        d["lead"] = "<i>d</i><sub>1</sub> = <i>d</i><sub>2</sub>（等視距）なら、最後の項は 0"
        d["legend"] = [
            L("d_1", "後視側の視準距離"),
            L("d_2", "前視側の視準距離"),
            L(r"\er{\varepsilon}", "視準線の傾き（視準線誤差）"),
            L(r"\BS,\ \FS", "傾きがないときの読み"),
        ]
        d["notes"] = d["notes"].replace("器械の傾き", "視準線の傾き")
    edit(D07, "07-36", s36)
    rebridge(D07, "07-36", "07-37", "等視距で消えるのは、器械の傾きだけか",
             "等視距で消えるのは、視準線の傾きだけか")

    def s37(d):
        put(d, "lead", "前後の距離が同じなら、どれも同じ量ずれて差で消える")
        d["compare"][0]["items"][0] = "視準線の傾き"
        d["notes"] = d["notes"].replace("器械の傾き", "視準線の傾き")
    edit(D07, "07-37", s37)

    def s39(d):
        d["formulas"] = [F(
            r"\begin{aligned} \kn{a_1} - \tg{b_1} &= 1.537 - 1.284 \\ &= 0.253\U{m} \end{aligned}", "L")]
        d["legend"] = [
            L(r"\kn{a_1}", "位置 1 での標尺 A の読み"),
            L(r"\tg{b_1}", "位置 1 での標尺 B の読み"),
            L(r"\er{\varepsilon}", "視準線の傾き"),
            L(r"\er{d\varepsilon}", "傾きによる読みのずれ"),
        ]
    edit(D07, "07-39", s39)

    def s40(d):
        put(d, "lead", "中央で測った 0.253 m と合わない")
        d["formulas"] = [F(
            r"\begin{aligned} \kn{a_2} - \tg{b_2} &= 1.421 - 1.180 \\ &= 0.241\U{m} \end{aligned}", "L")]
        d["legend"] = [
            L(r"\kn{a_2}", "位置 2 での標尺 A の読み"),
            L(r"\tg{b_2}", "位置 2 での標尺 B の読み"),
        ]
    edit(D07, "07-40", s40)

    def s41(d):
        d["title"] = "③ 2 つの高低差の食い違いが、30 m 分の視準線誤差"
        d["formulas"] = [F(
            r"\begin{aligned} \er{e} &= (\kn{a_1} - \tg{b_1}) - (\kn{a_2} - \tg{b_2}) \\ "
            r"&= 0.253 - 0.241 = 0.012\U{m} \end{aligned}", "L")]
        d["legend"] = [
            L(r"\kn{a_1} - \tg{b_1}", "位置 1（中央）の高低差"),
            L(r"\kn{a_2} - \tg{b_2}", "位置 2（端）の高低差"),
            L(r"\er{e}", "30 m 分の読みのずれ"),
        ]
        put(d, "bullets", ["位置 1 は等視距で、ずれが消える", "位置 2 は B が 30 m 遠い分だけ残る"], after="legend")
    edit(D07, "07-41", s41)

    def s42(d):
        d["formulas"] = [F(
            r"\begin{aligned} \tg{b_2} - \dfrac{33}{30}\,\er{e} &= 1.180 - \dfrac{33}{30}\times 0.012 \\ "
            r"&= 1.180 - 0.013 = 1.167\U{m} \end{aligned}", "L")]
        d["legend"] = [
            L(r"\tg{b_2}", "位置 2 での標尺 B の読み"),
            L(r"\er{e}", "30 m 分の読みのずれ"),
        ]
    edit(D07, "07-42", s42)

    def s43(d):
        d["legend"] = [
            L("C_0", "標尺改正数（20 ℃、1 m あたり）"),
            L(r"\alpha", "膨張係数（1 ℃ あたり）"),
            L("T - T_0", "基準 20 ℃ からの温度差"),
        ]
    edit(D07, "07-43", s43)

    def s44(d):
        put(d, "lead", "<e>Δ<i>C</i></e>: 標尺の伸び縮みによる補正量")
    edit(D07, "07-44", s44)

    def s45(d):
        d["formulas"] = [
            F(r"\begin{aligned} \er{\Delta C} &= \{6.0 + (25 - 20)\times 1.0\}\times 10^{-6}\times 20.0000 \\ "
              r"&= +0.00022\U{m} \approx +0.0002\U{m} \end{aligned}", "M"),
            F(r"\Delta H + \er{\Delta C} = 20.0000 + 0.0002 = 20.0002\U{m}", "M"),
        ]
        d["legend"][1] = L(r"T = 25\,{}^\circ\mathrm{C},\ T_0 = 20\,{}^\circ\mathrm{C}", "観測時・基準の温度")
    edit(D07, "07-45", s45)

    def s46(d):
        d["compare"][0]["color"] = "e"
    edit(D07, "07-46", s46)

    def s47(d):
        d["title"] = "標尺の零点誤差は、偶数回の据付で消える"
        d["bullets"] = ["零点誤差: 標尺の底のすり減り", "標尺 2 本を交互に、据付は偶数回", "A と B が同じ標尺になり、差で消える"]
    edit(D07, "07-47", s47)

    def s48(d):
        t = d["table"]
        t["columns"] = ["誤差", "原因", "消し方"]
        t["align"] = ["l", "l", "l"]
        t["rows"] = [
            ["視準線誤差・球差・気差", "視線と水準面がずれる", "前後の距離を等しくする"],
            ["標尺の目盛の誤差", "目盛が伸び縮みする", "標尺補正を計算する"],
            ["標尺の零点誤差", "底がすり減る", "据付を偶数回にする"],
            ["標尺の傾き", "傾くと読みが大きい", "気泡管で鉛直に立てる"],
            ["地面近くのゆらぎ", "空気で光が曲がる", "下 20 cm は読まない"],
        ]
    edit(D07, "07-48", s48)

    def s49(d):
        put(d, "lead", "往と復の大きさの差が較差。採用するのは大きさの平均")
        d["formulas"][1] = F(r"\dfrac{2.531 + 2.527}{2} = +2.529\U{m}", "M")
    edit(D07, "07-49", s49)

    def s50(d):
        d["title"] = "較差が大きすぎたら、測り直す"
        d["bullets"] = ["許容範囲: 認められる較差の上限", "野帳の読みは現場で見た事実", "書き換えると、誤りの場所が分からなくなる"]
        notes_sub(d, "では、ここまでの計算を、演習で自分の手を動かして確かめてみましょう。",
                  "では、ここまでの計算を、自分の手で確かめられるでしょうか。")
    edit(D07, "07-50", s50)
    rebridge(D07, "07-50", "07-51", "ここまでの計算を、自分の手で確かめる",
             "ここまでの計算を、自分の手で確かめられるか")

    # ---- 演習・まとめ ----
    def s51(d):
        d["title"] = "野帳と標尺補正を、自分の手で計算できるか"
    edit(D07, "07-51", s51)

    def s53(d):
        d["lead"] = "ある路線の観測高低差 Δ<i>H</i> は +30.0000 m だった。標尺補正を行った後の高低差を求めよ。"
        d["given"] = [
            {"label": "標尺改正数 <i>C</i><sub>0</sub>", "value": "−5.0 μm/m"},
            {"label": "基準温度 <i>T</i><sub>0</sub>", "value": "20 ℃"},
            {"label": "観測時の温度 <i>T</i>", "value": "12 ℃"},
            {"label": "膨張係数 <i>α</i>", "value": "1.0×10<sup>−6</sup> /℃"},
        ]
        d["questions"][0] = "(1) 標尺補正量 <e>Δ<i>C</i></e> を求めよ"
    edit(D07, "07-53", s53)

    def s54(d):
        d["points"][0]["body"] = "<k>後視</k> − <t>前視</t>。検算: Σ<k>BS</k> − Σ<t>FS</t> が標高差と一致"
        d["points"][1]["head"] = "等視距と杭打ち法"
        d["points"][1]["body"] = "視準線誤差・球差・気差が消える。<e><i>ε</i></e> は杭打ち法で調べる"
    edit(D07, "07-54", s54)

    def s55(d):
        notes_sub(d, "さて、今日は答えを出さなかった問いが 1 つ残っています。往復の差 4 mm は合格なのか、という問いです。",
                  "さて、今日は答えを出さなかった問いが 1 つ残っています。それは何だったでしょうか。")
    edit(D07, "07-55", s55)
    rebridge(D07, "07-55", "07-56", "今日、答えを出さなかった問いが 1 つ残っている",
             "今日、答えを出さなかった問いは何か")

    def s56(d):
        d["title"] = "次回の問い: 往復の較差 4 mm は合格か"
        d["bullets"][0] = "どこまでの較差なら許されるか（許容範囲）"
        notes_sub(d, "差は 4 mm です。", "大きさの差、つまり較差は 4 mm です。")
        notes_sub(d, "この往復の差の判定", "この往復の較差の判定")
    edit(D07, "07-56", s56)

    print("fix_pass7: 第7回 完了")


if __name__ == "__main__":
    main()
