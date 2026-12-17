"""第10回の第25枚に、既存の図をカバーにしたスライドズームを追加する。"""

from __future__ import annotations

import argparse
from copy import deepcopy
from pathlib import Path
import posixpath
import shutil
from tempfile import NamedTemporaryFile
from uuid import uuid4
from zipfile import BadZipFile, ZipFile

from lxml import etree


NS = {
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    "rel": "http://schemas.openxmlformats.org/package/2006/relationships",
    "mc": "http://schemas.openxmlformats.org/markup-compatibility/2006",
    "p14": "http://schemas.microsoft.com/office/powerpoint/2010/main",
    "p166": "http://schemas.microsoft.com/office/powerpoint/2016/6/main",
    "pslz": "http://schemas.microsoft.com/office/powerpoint/2016/slidezoom",
}
SLIDE_REL = NS["r"] + "/slide"
CLICK_ACTION = "ppaction://hlinksldjump"
PRESENTATION = "ppt/presentation.xml"


def qname(name: str) -> str:
    prefix, local = name.split(":", 1)
    return f"{{{NS[prefix]}}}{local}"


def rels_part(part: str) -> str:
    directory, filename = posixpath.split(part)
    return posixpath.join(directory, "_rels", filename + ".rels")


def part_target(part: str, target: str) -> str:
    return posixpath.normpath(posixpath.join(posixpath.dirname(part), target)).lstrip("/")


def ensure_slide_relationship(
    relationships: etree._Element, source_part: str, target_part: str
) -> str:
    used_ids = set()
    for rel in relationships.findall("rel:Relationship", NS):
        used_ids.add(rel.attrib["Id"])
        if (
            rel.get("Type") == SLIDE_REL
            and rel.get("TargetMode", "Internal") == "Internal"
            and part_target(source_part, rel.attrib["Target"]) == target_part
        ):
            return rel.attrib["Id"]

    index = 1
    while f"rId{index}" in used_ids:
        index += 1
    rel_id = f"rId{index}"
    target = posixpath.relpath(target_part, posixpath.dirname(source_part))
    etree.SubElement(
        relationships, qname("rel:Relationship"), Id=rel_id, Type=SLIDE_REL, Target=target
    )
    return rel_id


def picture_area(picture: etree._Element) -> int:
    size = picture.find("p:spPr/a:xfrm/a:ext", NS)
    return int(size.attrib["cx"]) * int(size.attrib["cy"]) if size is not None else 0


def replace_with_zoom(
    picture: etree._Element, target_id: str, creation_id: str | None, rel_id: str
) -> None:
    # [MS-PPTX] §2.2.15、§2.10。PowerPoint が保存する graphicFrame の構造も参照する。
    # https://github.com/shbernal/pptx-ts/blob/main/test/regression/shape/zoom-links.test.ts
    properties = picture.find("p:nvPicPr/p:cNvPr", NS)
    image_fill = picture.find("p:blipFill", NS)
    if properties is None or image_fill is None:
        raise ValueError("第25枚の図のプロパティまたは画像参照を取得できません。")
    if image_fill.find("a:blip", NS) is None:
        raise ValueError("第25枚の図に画像データの参照がありません。")

    alternate = etree.Element(qname("mc:AlternateContent"), nsmap={"mc": NS["mc"]})
    choice = etree.SubElement(
        alternate, qname("mc:Choice"), nsmap={"pslz": NS["pslz"]}, Requires="pslz"
    )
    frame = etree.SubElement(choice, qname("p:graphicFrame"))
    non_visual = etree.SubElement(frame, qname("p:nvGraphicFramePr"))
    etree.SubElement(non_visual, qname("p:cNvPr"), **properties.attrib)
    frame_properties = etree.SubElement(non_visual, qname("p:cNvGraphicFramePr"))
    etree.SubElement(frame_properties, qname("a:graphicFrameLocks"), noChangeAspect="1")
    etree.SubElement(non_visual, qname("p:nvPr"))

    # フレームは元の座標に置き、フレーム内の画像は左上を原点にする。
    style = deepcopy(picture.find("p:spPr", NS))
    transform = style.find("a:xfrm", NS)
    offset = transform.find("a:off", NS)
    if offset is None:
        raise ValueError("第25枚の図の位置を取得できません。")
    frame_transform = etree.SubElement(frame, qname("p:xfrm"))
    frame_transform.append(deepcopy(offset))
    frame_transform.append(deepcopy(transform.find("a:ext", NS)))
    offset.set("x", "0")
    offset.set("y", "0")

    graphic = etree.SubElement(frame, qname("a:graphic"))
    data = etree.SubElement(graphic, qname("a:graphicData"), uri=NS["pslz"])
    container = etree.SubElement(data, qname("pslz:sldZm"))
    zoom = etree.SubElement(container, qname("pslz:sldZmObj"), sldId=target_id)
    if creation_id is not None:
        zoom.set("cId", creation_id)
    settings = etree.SubElement(
        zoom, qname("pslz:zmPr"), nsmap={"p166": NS["p166"]},
        id="{" + str(uuid4()).upper() + "}", returnToParent="0", imageType="cover",
        transitionDur="1000",
    )
    cover = deepcopy(image_fill)
    cover.tag = qname("p166:blipFill")
    style.tag = qname("p166:spPr")
    settings.extend((cover, style))

    fallback = etree.SubElement(alternate, qname("mc:Fallback"))
    old_click = properties.find("a:hlinkClick", NS)
    if old_click is not None:
        properties.remove(old_click)
    click = etree.Element(qname("a:hlinkClick"), {qname("r:id"): rel_id, "action": CLICK_ACTION})
    properties.insert(0, click)
    picture.getparent().replace(picture, alternate)
    fallback.append(picture)


def zoom_updates(deck: ZipFile) -> dict[str, bytes]:
    presentation = etree.fromstring(deck.read(PRESENTATION))
    slides = presentation.findall("p:sldIdLst/p:sldId", NS)
    if len(slides) < 27:
        raise ValueError("第25枚・第26枚・第27枚を含む PPTX を指定してください。")

    relationships = etree.fromstring(deck.read(rels_part(PRESENTATION)))
    parts = {
        rel.attrib["Id"]: part_target(PRESENTATION, rel.attrib["Target"])
        for rel in relationships.findall("rel:Relationship", NS)
        if rel.get("Type") == SLIDE_REL and rel.get("TargetMode", "Internal") == "Internal"
    }
    source_part, target_part = (parts[slide.attrib[qname("r:id")]] for slide in slides[24:26])
    target_id = slides[25].attrib["id"]
    source = etree.fromstring(deck.read(source_part))
    target = etree.fromstring(deck.read(target_part))
    shape_tree = source.find("p:cSld/p:spTree", NS)
    if shape_tree is None:
        raise ValueError("第25枚の図形を取得できません。")
    if any(zoom.get("sldId") == target_id for zoom in shape_tree.iter(qname("pslz:sldZmObj"))):
        return {}

    picture = max(shape_tree.findall("p:pic", NS), key=picture_area, default=None)
    if picture is None or picture_area(picture) <= 0:
        raise ValueError("第25枚に拡大の起点となる図がありません。")
    creation = target.find("p:cSld/p:extLst/p:ext/p14:creationId", NS)

    relationship_part = rels_part(source_part)
    relationships = etree.fromstring(deck.read(relationship_part))
    rel_id = ensure_slide_relationship(relationships, source_part, target_part)
    creation_id = creation.get("val") if creation is not None else None
    replace_with_zoom(picture, target_id, creation_id, rel_id)
    return {
        part: etree.tostring(element, encoding="UTF-8", xml_declaration=True, standalone=True)
        for part, element in ((source_part, source), (relationship_part, relationships))
    }


def add_slide_zoom(source: Path, output: Path | None = None) -> bool:
    """第25枚の図を第26枚へのズームに変換する。追加した場合に True を返す。"""
    source = source.resolve()
    output = output.resolve() if output else source
    temporary = None
    try:
        with ZipFile(source) as deck:
            updates = zoom_updates(deck)
            if not updates and source == output:
                return False
            with NamedTemporaryFile(dir=output.parent, suffix=".pptx", delete=False) as stream:
                temporary = Path(stream.name)
                if updates:
                    with ZipFile(stream, "w") as patched:
                        patched.comment = deck.comment
                        for entry in deck.infolist():
                            payload = updates[entry.filename] if entry.filename in updates else deck.read(entry)
                            patched.writestr(entry, payload)
                else:
                    with source.open("rb") as original:
                        shutil.copyfileobj(original, stream)
        temporary.replace(output)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)
    return bool(updates)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="第10回の入力 PPTX")
    parser.add_argument("output", type=Path, nargs="?", help="出力 PPTX。省略時は入力を更新")
    args = parser.parse_args()
    try:
        added = add_slide_zoom(args.input, args.output)
    except (BadZipFile, KeyError, OSError, ValueError, etree.XMLSyntaxError) as error:
        parser.exit(1, f"スライドズームの追加に失敗しました。{error}\n")
    status = "追加しました" if added else "設定済みです"
    print(f"第25枚から第26枚へのスライドズームを{status}。")


if __name__ == "__main__":
    main()
