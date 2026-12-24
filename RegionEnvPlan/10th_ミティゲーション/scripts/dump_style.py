"""元デッキの見た目（テーマのフォント・配色、レイアウトの文字設定、各枚の図形の位置・字の大きさ・色）を書き出す。

使い方:
    python -I scripts/dump_style.py <deck.pptm> > notes/改0_見た目の抽出.md
"""
import sys
import re
import zipfile
from pptx import Presentation
from pptx.util import Emu

NS = {
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
}


def emu_cm(v):
    return "-" if v is None else f"{Emu(v).cm:.2f}"


def run_props(r):
    rpr = r.find("a:rPr", NS)
    out = []
    if rpr is None:
        return ""
    sz = rpr.get("sz")
    if sz:
        out.append(f"{int(sz) / 100:g}pt")
    if rpr.get("b") == "1":
        out.append("B")
    if rpr.get("u") and rpr.get("u") != "none":
        out.append("U")
    fill = rpr.find("a:solidFill", NS)
    if fill is not None and len(fill):
        c = fill[0]
        tag = c.tag.split("}")[1]
        out.append(f"{tag}:{c.get('val')}")
    for t in ("latin", "ea"):
        f = rpr.find(f"a:{t}", NS)
        if f is not None:
            out.append(f"{t}={f.get('typeface')}")
    return ",".join(out)


def run_props_el(d):
    out = []
    fill = d.find("a:solidFill", NS)
    if fill is not None and len(fill):
        c = fill[0]
        mods = ",".join(f"{m.tag.split('}')[1]}={m.get('val')}" for m in c)
        out.append(f"{c.tag.split('}')[1]}:{c.get('val')}{'(' + mods + ')' if mods else ''}")
    for t in ("latin", "ea"):
        f = d.find(f"a:{t}", NS)
        if f is not None:
            out.append(f"{t}={f.get('typeface')}")
    return " ".join(out)


def shape_fill(sp):
    sppr = sp._element.find(".//p:spPr", NS)
    if sppr is None:
        return ""
    out = []
    fill = sppr.find("a:solidFill", NS)
    if fill is not None and len(fill):
        c = fill[0]
        out.append(f"fill={c.tag.split('}')[1]}:{c.get('val')}")
    ln = sppr.find("a:ln", NS)
    if ln is not None:
        lf = ln.find("a:solidFill", NS)
        if lf is not None and len(lf):
            c = lf[0]
            out.append(f"line={c.tag.split('}')[1]}:{c.get('val')},w={ln.get('w')}")
    geom = sppr.find("a:prstGeom", NS)
    if geom is not None:
        out.append(f"geom={geom.get('prst')}")
    return " ".join(out)


def dump_shape(sh, indent="  "):
    ph = ""
    if sh.is_placeholder:
        ph = f" ph={sh.placeholder_format.type}/{sh.placeholder_format.idx}"
    print(
        f"{indent}- [{sh.shape_type}] name='{sh.name}'{ph} "
        f"x={emu_cm(sh.left)} y={emu_cm(sh.top)} w={emu_cm(sh.width)} h={emu_cm(sh.height)} {shape_fill(sh)}"
    )
    if sh.shape_type == 6:  # group
        for s in sh.shapes:
            dump_shape(s, indent + "  ")
    if sh.has_text_frame:
        for p in sh.text_frame.paragraphs:
            txt = "".join(r.text for r in p.runs)
            if not txt.strip():
                continue
            lvl = p.level
            props = sorted({run_props(r._r) for r in p.runs})
            ppr = p._p.find("a:pPr", NS)
            bu = ""
            if ppr is not None:
                b = ppr.find("a:buChar", NS)
                if b is not None:
                    bu = f" bu='{b.get('char')}'"
                if ppr.find("a:buNone", NS) is not None:
                    bu = " buNone"
            print(f"{indent}    L{lvl}{bu} {{{' | '.join(props)}}} {txt[:60]}")
    if getattr(sh, "has_table", False) and sh.has_table:
        tbl = sh.table
        print(f"{indent}    table {len(tbl.rows)}x{len(tbl.columns)}")
        for ri, row in enumerate(tbl.rows):
            for ci, cell in enumerate(row.cells):
                tcpr = cell._tc.find("a:tcPr", NS)
                cf = ""
                if tcpr is not None:
                    f = tcpr.find("a:solidFill", NS)
                    if f is not None and len(f):
                        cf = f"fill={f[0].get('val')}"
                for p in cell.text_frame.paragraphs:
                    props = sorted({run_props(r._r) for r in p.runs})
                    txt = "".join(r.text for r in p.runs)
                    if txt.strip():
                        print(f"{indent}      r{ri}c{ci} {cf} {{{' | '.join(props)}}} {txt[:40]}")


def main(path):
    z = zipfile.ZipFile(path)
    print("# テーマ")
    for n in z.namelist():
        if re.match(r"ppt/theme/theme\d+\.xml", n):
            x = z.read(n).decode("utf8")
            fonts = re.findall(r"<a:(majorFont|minorFont)>.*?<a:latin typeface=\"([^\"]*)\".*?<a:ea typeface=\"([^\"]*)\"", x, re.S)
            jpan = re.findall(r"<a:font script=\"Jpan\" typeface=\"([^\"]*)\"", x)
            clr = re.findall(r"<a:(dk1|lt1|dk2|lt2|accent\d|hlink|folHlink)>\s*<a:(\w+) (?:val|lastClr)=\"([^\"]*)\"", x)
            clr2 = re.findall(r"<a:(dk1|lt1)><a:sysClr val=\"\w+\" lastClr=\"([^\"]*)\"", x)
            print(f"- {n}: fonts={fonts} jpan={jpan}")
            print(f"  colors={clr} {clr2}")
    prs = Presentation(path)
    print("\n# レイアウト")
    for m in prs.slide_masters:
        print(f"## master '{m.name}'")
        tx = m._element.find("p:txStyles", NS)
        if tx is not None:
            for kind in ("titleStyle", "bodyStyle"):
                st = tx.find(f"p:{kind}", NS)
                if st is None:
                    continue
                for lv in st:
                    d = lv.find("a:defRPr", NS)
                    if d is None:
                        continue
                    bu = lv.find("a:buChar", NS)
                    print(
                        f"  {kind} {lv.tag.split('}')[1]}: sz={d.get('sz')} b={d.get('b')} "
                        f"bu={bu.get('char') if bu is not None else None} marL={lv.get('marL')} indent={lv.get('indent')}"
                    )
        bg = m._element.find(".//p:bg", NS)
        if bg is not None:
            from lxml import etree

            print("  bg:", etree.tostring(bg)[:300])
        for lay in m.slide_layouts:
            print(f"### layout '{lay.name}'")
            lbg = lay._element.find(".//p:bg", NS)
            if lbg is not None:
                from lxml import etree

                print("  bg:", etree.tostring(lbg)[:400])
            for sh in lay.shapes:
                dump_shape(sh)
                if sh.has_text_frame:
                    lst = sh._element.find(".//a:lstStyle", NS)
                    if lst is not None:
                        for lv in lst:
                            d = lv.find("a:defRPr", NS)
                            if d is not None:
                                bu = lv.find("a:buChar", NS)
                                buf = lv.find("a:buFont", NS)
                                ln = lv.find("a:lnSpc", NS)
                                lnv = ln[0].get("val") if ln is not None and len(ln) else None
                                aft = lv.find("a:spcAft", NS)
                                aftv = aft[0].get("val") if aft is not None and len(aft) else None
                                print(
                                    f"      lst {lv.tag.split('}')[1]}: marL={lv.get('marL')} indent={lv.get('indent')} "
                                    f"algn={lv.get('algn')} lnSpc={lnv} spcAft={aftv} "
                                    f"bu={bu.get('char') if bu is not None else None}"
                                    f"({buf.get('typeface') if buf is not None else None}) "
                                    f"sz={d.get('sz')} b={d.get('b')} spc={d.get('spc')} {run_props_el(d)}"
                                )
    print("\n# 各枚")
    for i, s in enumerate(prs.slides, 1):
        print(f"\n## [{i:03d}] layout={s.slide_layout.name}")
        for si, sh in enumerate(s.shapes):
            print(f"  shape#{si}", end="")
            dump_shape(sh, indent="  ")
        if s.has_notes_slide:
            nt = s.notes_slide.notes_text_frame.text.strip()
            if nt:
                print(f"  notes({len(nt)}字): {nt[:120]}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(sys.argv[1])
