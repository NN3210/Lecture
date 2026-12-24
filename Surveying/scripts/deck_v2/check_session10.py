"""第10回の数値・発表者ノート・スライドズームを検証する。"""

import argparse
from decimal import Decimal
import json
from math import isqrt
from pathlib import Path
import re
import sys
import unicodedata
from zipfile import ZipFile

from lxml import etree
from pptx import Presentation

from deck_text import strip_tags
from topo_zoom import CLICK_ACTION, NS, PRESENTATION, part_target, qname, rels_part


ROOT = Path(__file__).resolve().parents[2]
SESSION = "第10回_地形測量・地図編集・GIS"
DECK = ROOT / "materials/slides" / SESSION


def load(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def normalized(text):
    text = unicodedata.normalize("NFKC", text)
    text = re.sub(r"(?<=\d)(?:,|\\,|\\;|\\ )(?=\d{3}(?:\D|$))", "", text)
    text = text.translate(str.maketrans("−–〜～", "--~~"))
    return re.sub(r"\s+", "", text).replace(r"\%", "%")


def numbers(text):
    return tuple(Decimal(value) for value in re.findall(r"[+-]?\d+(?:\.\d+)?", normalized(text)))


def notes_text(spec):
    notes = spec.get("notes", "")
    return "\n".join(notes) if isinstance(notes, list) else notes


def slide_text(spec):
    fields = [spec.get("title", ""), spec.get("lead", ""), notes_text(spec)]
    fields.extend(formula["tex"] for formula in spec.get("formulas", ()))
    fields.extend(value["value"] for value in spec.get("given", ()))
    fields.extend(spec.get("questions", ()))
    fields.extend(spec.get("bullets", ()))
    fields.append(spec.get("figure", {}).get("brief", ""))
    fields.append(spec.get("result", {}).get("text", ""))
    return "\n".join(fields)


def grade(start, end):
    return (end[1] - start[1]) * 100 / (end[0] - start[0])


def profile_checks(check, distances, heights, rising, total):
    points = list(zip(distances, heights))
    found = [(start[0], end[0]) for start, end in zip(points, points[1:]) if grade(start, end) > 0]
    check(f"上り区間 {rising}", found == rising)
    check(f"全体勾配 {total} %", grade(points[0], points[-1]) == total)


def check_numbers(check, specs):
    example = [tuple(numbers(cell)[0] for cell in row[1:]) for row in specs["10-27"]["table"]["rows"]]
    check("講義例の距離と標高", example == [
        (0, 20, 40, 60, 80), tuple(map(Decimal, ("104", "103", "102.5", "103", "103.5"))),
    ])
    profile_checks(check, *example, [(40, 60), (60, 80)], Decimal("-0.625"))
    check("講義例の勾配表示", all(
        value in normalized(slide_text(specs["10-30"])) for value in ("-0.625%", "+2.5%")
    ))

    answers = (ROOT / "materials/exercises" / SESSION / "演習解答.md").read_text(encoding="utf-8-sig")
    exercise = [numbers(line.split("|", 2)[2]) for line in answers.splitlines()
                if re.match(r"^\|\s*(?:Cからの)?(?:距離|標高)", line)]
    check("演習２の距離と標高", exercise == [
        (0, 30, 50, 75, 90, 100), tuple(map(Decimal, ("102.5", "102", "101.2", "101.8", "101", "100.5"))),
    ])
    if len(exercise) == 2 and all(len(row) == 6 for row in exercise):
        profile_checks(check, *exercise, [(50, 75)], Decimal("-2"))
        points = list(zip(*exercise))
        check("演習２の上り勾配", grade(points[2], points[3]) == Decimal("2.4"))
    check("演習２の解答表示", all(
        value in normalized(slide_text(specs["10-56"])) for value in ("50~75m", "-2%", "+2.4%")
    ))

    question = slide_text(specs["10-49"])
    check("演習１の辺長・標高・内挿対象", all(
        phrase in normalized(question) for phrase in (
            "PQ40m", "QR50m", "Pが96m", "Qが104m", "Rが100m", "97m", "102m",
        )
    ))
    p, q, r = map(Decimal, (96, 104, 100))
    pq, qr = 40, 50
    from_p = [pq * (height - p) / (q - p) for height in (97, 102)]
    from_q = [pq - distance for distance in from_p]
    check("PQ の内挿距離", from_p == [5, 30] and from_q == [35, 10])
    check("QR は中点で交差し PR は交差しない", qr * (q - 102) / (q - r) == 25 and max(p, r) < 102)
    interpolation = slide_text(specs["10-55"])
    check("演習１の解答表示", set(from_p + from_q) <= set(numbers(interpolation))
          and "QRの中点" in normalized(interpolation))

    h = tuple(map(Decimal, ("57.812", "44.126", "39.404")))
    n = tuple(map(Decimal, ("32.195", "31.339", "37.098")))
    previous = ROOT / "materials/slides/第09回_GNSS測量/spec/slides"
    original_heights = tuple(Decimal(cell) for row in load(previous / "09-47.json")["table"]["rows"] for cell in row[1:])
    check("第９回の演習１の入力", original_heights == tuple(value for pair in zip(h, n) for value in pair))
    elevation = [height - geoid for height, geoid in zip(h, n)]
    elevation_diff = elevation[0] - elevation[1]
    ellipsoid_diff = h[0] - h[1]
    check("第９回の標高・標高差・楕円体高差・ずれ", set(
        elevation + [elevation_diff, ellipsoid_diff, ellipsoid_diff - elevation_diff]
    ) <= set(numbers(slide_text(specs["10-02"]))))
    components = [[numbers(cell)[0] for cell in row[1:]] for row in load(previous / "09-48.json")["table"]["rows"]]
    closure = [sum(values) * 1000 for values in zip(*components)]
    limits = [coefficient * isqrt(len(components)) for coefficient in (20, 20, 30)]
    rows = specs["10-03"]["table"]["rows"]
    check("第９回の環閉合差・許容範囲・判定", [
        (numbers(row[1])[0], numbers(row[2])[0], row[3]) for row in rows
    ] == [(error, limit, "範囲内" if abs(error) <= limit else "再測") for error, limit in zip(closure, limits)])

    area_cm2 = 2500 ** 2
    area_m2 = area_cm2 // 100 ** 2
    check("面積換算の数値", {2500, area_cm2, area_m2} <= set(numbers(slide_text(specs["10-34"]))))
    area_answer = next(row for row in specs["10-57"]["table"]["rows"] if row[0] == "面積")
    check("面積換算の正誤", area_answer[1] == "誤" and numbers(area_answer[2]) == (2 ** 2,))


def check_zoom(check, path):
    with ZipFile(path) as deck:
        def xml(part):
            return etree.fromstring(deck.read(part))

        def relationships(part):
            return {rel.get("Id"): rel for rel in xml(rels_part(part))}

        ids = xml(PRESENTATION).findall("p:sldIdLst/p:sldId", NS)
        slide_rels = relationships(PRESENTATION)
        source, target = [part_target(PRESENTATION, slide_rels[slide.get(qname("r:id"))].get("Target"))
                          for slide in ids[24:26]]
        zooms = xml(source).xpath(
            ".//mc:Choice/p:graphicFrame/a:graphic/a:graphicData/pslz:sldZm/pslz:sldZmObj", namespaces=NS
        )
        check("第25枚の第26枚へのスライドズーム", len(zooms) == 1 and zooms[0].get("sldId") == ids[25].get("id"))
        if len(zooms) != 1:
            return
        zoom = zooms[0]
        choice = zoom.xpath("ancestor::mc:Choice", namespaces=NS)[0]
        settings = zoom.find("pslz:zmPr", NS)
        cover = zoom.find("pslz:zmPr/p166:blipFill/a:blip", NS)
        fallback = choice.getparent().find("mc:Fallback/p:pic", NS)
        check("ズームにカバー画像があり、第26枚から先へ進める",
              settings is not None and settings.get("imageType") == "cover"
              and settings.get("returnToParent") == "0" and cover is not None)
        check("互換表示に同じ画像と第26枚へのリンクがある",
              fallback is not None and cover is not None and verify_fallback(
                  fallback, cover.get(qname("r:embed")), relationships(source), source, target, deck.namelist()
              ))


def verify_fallback(fallback, cover_id, relations, source, target, files):
    image = fallback.find("p:blipFill/a:blip", NS)
    click = fallback.find("p:nvPicPr/p:cNvPr/a:hlinkClick", NS)
    if image is None or click is None or not cover_id or image.get(qname("r:embed")) != cover_id:
        return False
    slide_link = relations.get(click.get(qname("r:id")))
    cover_link = relations.get(cover_id)
    return (click.get("action") == CLICK_ACTION and slide_link is not None and cover_link is not None
            and part_target(source, slide_link.get("Target")) == target
            and part_target(source, cover_link.get("Target")) in files)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pptx", type=Path, nargs="?", default=DECK / "slides.pptx")
    args = parser.parse_args()
    failures = []

    def check(label, condition):
        if not condition:
            failures.append(label)
            print(f"NG {label}")

    order = load(DECK / "spec/deck.json")["order"]
    specs = {sid: load(DECK / "spec/slides" / f"{sid}.json") for sid in order}
    slides = Presentation(args.pptx).slides
    check("仕様と PPTX は全57枚", len(slides) == len(order) == len(specs) == 57)
    for slide, sid in zip(slides, order):
        notes = slide.notes_slide.notes_text_frame if slide.has_notes_slide else None
        expected = strip_tags(notes_text(specs[sid])).strip()
        check(f"{sid} の発表者ノート", bool(expected) and notes is not None and notes.text == expected)
    check_numbers(check, specs)
    check_zoom(check, args.pptx)
    if failures:
        print(f"{len(failures)} 件の不一致")
        return 1
    print("全57枚の発表者ノート、計算結果、第25枚から第26枚へのズームを確認しました。")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
