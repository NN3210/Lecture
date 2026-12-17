"""第10回の演習プリントと解答を生成する（ReportLab、BIZ UDゴシック）。"""
import os
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "materials/exercises/第10回_地形測量・地図編集・GIS"
DATA = ((0, 102.5), (30, 102), (50, 101.2), (75, 101.8), (90, 101), (100, 100.5))
CONTOURS = {30: 102, 90: 101}
TITLE = "第10回　地形測量・地図編集・GIS"
SCALE = "測線の下の目盛は、Cからの水平距離（m）を表す。"
TASKS = (
    ("演習１　等高線の位置を求める（８分）", (
        "Pの標高は96 m、Qの標高は104 m、PQ間の水平距離は40 mである。",
        "（1）辺PQの傾きは一定とする。標高97 mと102 mの位置をPからの距離で求めよ。",
        "　　 それぞれQからの距離も求め、Pからの距離との和で検算せよ。",
        "（2）Rの標高は100 mで、PR＝30 m、QR＝50 m、Pで直角となる。",
        "　　 三角形内は一様な斜面とし、辺上の標高102 mの点を結んで等高線を引け。")),
    ("演習２　縦断図を描く（14分）", (
        "測線CからDへ、等高線との交点と標高点の距離・標高を表に記入する。",
        "６点を縦断図に打ち、順に直線で結ぶ。C→Dを正の向きとする。",
        "CからDまでの全体と、途中の上り区間の勾配を百分率で求めよ。",
        "全体の勾配の符号が、縦断図で見たCとDの高低関係と合うか確かめよ。",
        "地表の高さだけで水路の水が流れる向きを判断できるか。理由とともに答えよ。")),
    ("演習３　地図編集の正誤を判定する（３分）", (
        "ア　総描では、川の細かい曲がりを簡略化できる。",
        "イ　道路と建物が重なる場合、建物の位置を優先して道路をずらす。",
        "ウ　縮尺分母が２倍なら、同じ図上面積の実面積も２倍になる。",
        "各文の正誤を示し、誤りには理由を一言添えよ。")),
)
ANSWERS = (
    ("97 m：40 × (97 − 96) ÷ (104 − 96) = 5 m（Pから）。",
     "Qから35 m。検算は5 + 35 = 40 m。",
     "102 m：40 × (102 − 96) ÷ (104 − 96) = 30 m（Pから）。",
     "Qから10 m。検算は30 + 10 = 40 m。",
     "辺QRでは102 mが100 mと104 mの中間なので、QとRからそれぞれ25 m。",
     "辺PQでPから30 mの点と辺QRの中点を直線で結ぶ。"),
    ("全体：(100.5 − 102.5) ÷ 100 × 100 = −2 %。",
     "DはCより低いので、CからDに向かう全体の勾配の符号は負。",
     "上り区間は50〜75 m。(101.8 − 101.2) ÷ 25 × 100 = +2.4 %。",
     "判断できない。水路底の高さや水位を確かめる必要がある。"),
    ("ア　正。総描では、地物の特徴を保ちながら細部を簡略化する。",
     "イ　誤。道路の位置を優先し、必要に応じて建物を転位する。",
     "ウ　誤。長さの倍率が２倍なら、実面積の倍率は 2 × 2 = 4 倍。"),
)


def label(c, x, y, value, size=10, align="left"):
    c.setFillColor(colors.black)
    c.setFont("JP", size)
    draw = {"left": c.drawString, "center": c.drawCentredString, "right": c.drawRightString}
    draw[align](x, y, value)


def plane(c, y):
    x0, sx = 105, 3.87
    c.setStrokeColor(colors.HexColor("#999999"))
    c.rect(56, y - 43, 483, 86)
    c.saveState()
    clip = c.beginPath()
    clip.rect(56, y - 43, 483, 86)
    c.clipPath(clip, stroke=0)
    c.setLineWidth(1.1)
    c.setStrokeColor(colors.HexColor("#515151"))
    for distance in CONTOURS:
        path = c.beginPath()
        for offset in range(-44, 45, 2):
            x = x0 + sx * distance + .47 * offset + .004 * offset ** 2
            (path.moveTo if offset == -44 else path.lineTo)(x, y + offset)
        c.drawPath(path)
    c.restoreState()
    c.setStrokeColor(colors.black)
    c.setDash(4, 2)
    c.line(x0, y, x0 + sx * 100, y)
    c.setDash()
    for distance, elevation in DATA:
        x = x0 + sx * distance
        c.line(x, y - 43, x, y - 47)
        label(c, x, y - 60, str(distance), 9, "center")
        if distance in CONTOURS:
            c.circle(x, y, 2.7, stroke=1, fill=0)
            label(c, x - 13, y - 14, f"{CONTOURS[distance]:g} m", 9, "right")
        else:
            c.setFillColor(colors.black)
            c.circle(x, y, 2.7, stroke=0, fill=1)
            name = {0: "C　", 100: "D　"}.get(distance, "")
            label(c, x, y + 9, f"{name}{elevation:g} m", 9, "center")


def table(c, y, solved):
    left, width, height, name_width = 56, 483, 40, 119
    cell = (width - name_width) / 6
    c.setStrokeColor(colors.HexColor("#555555"))
    c.rect(left, y - height, width, height)
    c.line(left, y - height / 2, left + width, y - height / 2)
    label(c, left + 8, y - 14, "Cからの距離（m）", 9)
    label(c, left + 8, y - 34, "標高（m）", 9)
    for index, (distance, elevation) in enumerate(DATA):
        x = left + name_width + index * cell
        c.line(x, y, x, y - height)
        if solved:
            label(c, x + cell / 2, y - 14, str(distance), 9, "center")
            label(c, x + cell / 2, y - 34, f"{elevation:g}", 9, "center")


def profile(c, y, solved):
    x0, sx, sy = 105, 3.87, 105
    low = 100.5
    label(c, 57, y + 223, "標高（m）", 9)
    for i in range(21):
        h = low + i / 10
        yy = y + (h - low) * sy
        c.setStrokeColor(colors.HexColor("#AAAAAA" if i % 5 == 0 else "#D5D5D5"))
        c.line(x0, yy, x0 + 100 * sx, yy)
        if i % 5 == 0:
            label(c, x0 - 7, yy - 3, f"{h:.1f}", 9, "right")
    for distance in range(0, 101, 5):
        x = x0 + distance * sx
        c.setStrokeColor(colors.HexColor("#AAAAAA" if distance % 10 == 0 else "#D5D5D5"))
        c.line(x, y, x, y + 2 * sy)
        if not distance % 10:
            label(c, x, y - 14, str(distance), 9, "center")
    c.setStrokeColor(colors.black)
    c.line(x0, y, x0, y + 2 * sy)
    c.line(x0, y, x0 + 100 * sx, y)
    label(c, 298, y - 29, "Cからの水平距離（m）", 9, "center")
    if solved:
        path = c.beginPath()
        for i, (distance, h) in enumerate(DATA):
            point = x0 + distance * sx, y + (h - low) * sy
            (path.moveTo if i == 0 else path.lineTo)(*point)
        c.setLineWidth(1.6)
        c.drawPath(path)
        c.setFillColor(colors.black)
        for distance, h in DATA:
            c.circle(x0 + distance * sx, y + (h - low) * sy, 2.7, stroke=0, fill=1)
        c.setLineWidth(.5)


def add_lines(c, y, lines):
    for line in lines:
        label(c, 56, y, line)
        y -= 13


def triangle(c, solved):
    px, py, scale = 187, 440, 5
    qx, ry = px + 40 * scale, py + 30 * scale
    c.line(px, py, qx, py)
    c.line(px, py, px, ry)
    c.line(px, ry, qx, py)
    c.rect(px, py, 10, 10)
    label(c, px - 6, py - 17, "P（96 m）", align="right")
    label(c, qx + 6, py - 17, "Q（104 m）")
    label(c, px - 6, ry + 8, "R（100 m）", align="right")
    label(c, (px + qx) / 2, py - 17, "40 m", align="center")
    label(c, px - 8, (py + ry) / 2, "30 m", align="right")
    label(c, (px + qx) / 2 + 8, (py + ry) / 2 + 10, "50 m")
    if solved:
        start = (px + 30 * scale, py)
        end = ((px + qx) / 2, (py + ry) / 2)
        c.setLineWidth(1.6)
        c.line(*start, *end)
        c.circle(*start, 2.4, stroke=0, fill=1)
        c.circle(*end, 2.4, stroke=0, fill=1)
        label(c, start[0] - 27, py + 37, "102 m", align="right")
        c.setLineWidth(.5)


def footer(c, page):
    label(c, 539, 27, f"{page} / 2", 9, "right")


def pdf(file, solved):
    c = Canvas(str(file), pagesize=A4, invariant=True)
    c.setTitle(f"{TITLE} {file.stem}")
    c.setAuthor("")
    c.setLineWidth(.5)
    label(c, 56, 797, TITLE, 13)
    label(c, 56, 771, file.stem, 19)
    if not solved:
        label(c, 539, 773, "学籍番号　　　　　　　氏名　　　　　　　", 10, "right")

    label(c, 56, 742, TASKS[0][0], 12)
    add_lines(c, 724, TASKS[0][1])
    triangle(c, solved)
    if solved:
        add_lines(c, 394, ANSWERS[0])
    else:
        for y, elevation in ((658, 97), (636, 102)):
            label(c, 56, y, f"{elevation} m")
            for x, caption in ((102, "Pから"), (242, "Qから"), (382, "検算")):
                label(c, x, y, caption)
                c.line(x + 33, y - 3, x + 124, y - 3)

    label(c, 56, 313, TASKS[1][0], 12)
    add_lines(c, 293, TASKS[1][1])
    plane(c, 184)
    label(c, 56, 111, "等高線間隔 1 m　　● 標高点　　○ 等高線との交点　　破線 測線", 9)
    label(c, 56, 97, SCALE, 9)
    table(c, 85, solved)

    footer(c, 1)
    c.showPage()
    c.setLineWidth(.5)
    label(c, 56, 797, TITLE, 13)
    label(c, 56, 771, f"{TASKS[1][0]}　続き", 12)
    label(c, 56, 739, "横の目盛は5 m、縦の目盛は0.1 m。")
    profile(c, 496, solved)
    if solved:
        add_lines(c, 446, ANSWERS[1])
    else:
        label(c, 56, 446, "全体の勾配　　　　　　　　　上り区間　　　　　　　勾配　　　　　　　")
        label(c, 56, 415, "全体の勾配の符号と根拠")
        c.line(209, 412, 539, 412)
        label(c, 56, 384, "水の流れる向きと判断理由")
        c.line(209, 381, 539, 381)
        c.line(56, 357, 539, 357)

    label(c, 56, 309, TASKS[2][0], 12)
    add_lines(c, 289, TASKS[2][1])
    if solved:
        add_lines(c, 220, ANSWERS[2])
    else:
        for y, option in zip((215, 174, 133), "アイウ"):
            label(c, 56, y, option)
            c.line(77, y - 4, 539, y - 4)
    footer(c, 2)
    c.save()


def markdown(file, solved):
    content = [f"# {TITLE}　{file.stem}"]
    for i, (title, instructions) in enumerate(TASKS):
        content.extend((f"## {title}", "\n".join(instructions)))
        if i == 0:
            content.append(f"三角形PQRは[{file.stem}PDF]({file.stem}.pdf)の1ページ目を参照。")
        if i == 1:
            content.append(f"平面図は1ページ目、縦断図は2ページ目を参照。{SCALE}"
                           "縦断図の目盛は横5 m、縦0.1 m。")
            distances = [str(distance) if solved else "　" for distance, _ in DATA]
            heights = [f"{h:g}" if solved else "　" for _, h in DATA]
            content.append("\n".join((
                "| Cからの距離（m） | " + " | ".join(distances) + " |",
                "| --- " + "| --- " * 6 + "|",
                "| 標高（m） | " + " | ".join(heights) + " |",
            )))
        if solved:
            content.append("\n".join(f"- {line}" for line in ANSWERS[i]))
    file.write_text("\n\n".join(content) + "\n", encoding="utf-8")


def main():
    font = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts/BIZ-UDGothicR.ttc"
    font = Path(os.environ.get("SURVEYING_JP_FONT", font))
    pdfmetrics.registerFont(TTFont("JP", str(font), subfontIndex=0))
    OUT.mkdir(parents=True, exist_ok=True)
    for name, solved in (("演習プリント", False), ("演習解答", True)):
        pdf(OUT / f"{name}.pdf", solved)
        markdown(OUT / f"{name}.md", solved)


if __name__ == "__main__":
    main()
