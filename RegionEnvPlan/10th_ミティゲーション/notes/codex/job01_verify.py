"""見本と全枚版の検証。プロジェクト直下で python -I notes/codex/job01_verify.py"""
from pathlib import Path
import sys
import json
import posixpath
import re
from zipfile import ZipFile
from hashlib import sha256
from lxml import etree
from pptx import Presentation
from pptx.util import Cm
from PIL import Image

sys.stdout.reconfigure(encoding="utf8")
root = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(root/"scripts"))
from check_specs import slot, count, Checker
from build_deck import assemble

base = root/"261224_ミティゲーション.pptm"
samples = root/"specs/_samples"
read = lambda key: json.loads((samples/(key+".json")).read_text(encoding="utf8"))
assert sha256(base.read_bytes()).hexdigest()=="34ac11d37f43af1cbeb3b7d865bc8c5adca4479441c96ea1e80ad1f0afdbc86f"
original = Presentation(base)
with ZipFile(base) as z:
    vba = z.read("ppt/vbaProject.bin")
    content = z.read("[Content_Types].xml")
    main = re.search(b'application/vnd.ms-powerpoint.presentation.macroEnabled.main\\+xml', content)[0]


def package(name, length):
    path = root/"build"/(name+".pptm")
    prs = Presentation(path)
    assert len(prs.slides)==length
    with ZipFile(path) as z:
        files = set(z.namelist())
        assert len(files)==len(z.namelist()) and z.testzip() is None
        assert vba == z.read("ppt/vbaProject.bin")
        assert main in z.read("[Content_Types].xml")
        for part in files:
            if not part.endswith(".rels"):
                continue
            folder = posixpath.dirname(posixpath.dirname(part))
            for link in etree.fromstring(z.read(part)):
                if link.get("TargetMode")!="External":
                    target = posixpath.normpath(posixpath.join(folder,link.get("Target"))).lstrip("/")
                    assert target in files,(part,target)
        for directory, parts in [("slides",prs.slides),
                                 ("notesSlides",[s.notes_slide for s in prs.slides if s.has_notes_slide])]:
            xml = {str(s.part.partname).lstrip("/") for s in parts}
            rels = {posixpath.join("ppt",directory,"_rels",posixpath.basename(x)+".rels") for x in xml}
            assert xml|rels == {x for x in files if x.startswith(f"ppt/{directory}/")}
            print(name, directory, len(xml),len(rels))
        print("VBA・型・関係 OK",path.stat().st_size,"bytes")
    return prs


def note(s):
    return s.notes_slide.notes_text_frame.text if s.has_notes_slide else ""


full = package("roundtrip",60)
for a,b in zip(full.slides,original.slides):
    assert a.slide_id==b.slide_id and a.slide_layout.name==b.slide_layout.name
    assert a._element.get("show")==b._element.get("show")
    assert note(a)==note(b)
    assert [t.text for t in a._element.xpath(".//a:r/a:t")]==[t.text for t in b._element.xpath(".//a:r/a:t")]
print("全枚の ID・配置型・表示・本文・ノート一致")
sample = package("sample",14)
for i,(s,item) in enumerate(zip(sample.slides,read("deck")["slides"]),1):
    key=item["id"]
    heights=[sh.top+sh.height for sh in s.shapes if sh.has_text_frame or sh.has_table]
    assert max(heights)<=Cm(19.05)
    ids=[sh.shape_id for sh in s.shapes]
    assert len(ids)==len(set(ids))
    print(i,key,"文字枠下端",round(max(heights)/360000,4))
    if "src" in item:
        assert s.slide_id==original.slides[item["src"]-1].slide_id
        continue
    spec=read(key)
    ph={sh.placeholder_format.idx for sh in s.placeholders}
    assert 14 not in ph and 0 in ph and all(sh.text.strip() for sh in s.placeholders)
    assert note(s)==spec["notes"]
    if s.slide_layout.name=="1_basic":
        assert 12 not in ph
    else:
        assert s.placeholders[12]._element.xpath(".//a:fld[@type='slidenum']/a:t")[0].text==str(i)
    if spec.get("figure") or spec.get("formula"):
        x,y,w,h=slot(spec)
        pic,=[sh for sh in s.shapes if sh.shape_type==13]
        l,t,pw,ph=(a.cm for a in (pic.left,pic.top,pic.width,pic.height))
        assert l>=x-.00001 and t>=y-.00001 and l+pw<=x+w+.00001 and t+ph<=y+h+.00001
        assert abs(l+pw/2-x-w/2)<.00001 and abs(t+ph/2-y-h/2)<.00001
        iw,ih=pic.image.size
        assert abs(pw/ph-iw/ih)<.00001
        print("  図",tuple(round(a,4) for a in (l,t,pw,ph)))
    if spec.get("table"):
        tbl,=[sh for sh in s.shapes if sh.has_table]
        assert len(tbl.table.rows)==4 and len(tbl.table.columns)==3
        assert tbl.top+tbl.height<=Cm(17.6)
        print("  表下端",round((tbl.top+tbl.height)/360000,4))
assert "（1995 年の指針、2008 年の規則）"==sample.slides[12].shapes[6].text
assert note(sample.slides[12])==note(original.slides[54]).rstrip()+"\n\n"+read("k55")["notes_append"]
assert sample.slides[12].placeholders[15].text==read("k55")["ops"][1]["text"]
assert [p.level for p in sample.slides[13].shapes[1].text_frame.paragraphs]==[0,0,1,0,0]
assert "OVERFLOW?" not in (root/"build/build_report.md").read_text(encoding="utf8")
for key in ("bar","line","full","formula"):
    with Image.open(root/f"figures/_sample_{key}.png") as im:
        print(key,im.size)
        if key=="formula":
            assert im.getpixel((0,0))[3]==0
            l,t,r,b=im.getbbox()
            assert (b-t)*72/200>=32
            print("式のインク高", (b-t)*72/200,"pt")

# 追加操作・非表示・結合見出し・仮枠をメモリ上でも試す。
s=read("s5")
s["table"]["header"]=["全列結合"]
ops=[dict(op="set_cell",shape=4,row=1,col=1,paragraphs=[dict(t="**確認**")]),
     dict(op="delete_shape",shape=3),
     dict(op="add_textbox",box=[2,2,3,2],paragraphs=[dict(t="文字",bullet=False)],fill="99C7FF"),
     dict(op="add_picture",file="figures/_sample_bar.png",box=[2,2,5,5])]
jobs=[(dict(id="k60",src=60,hidden=True),dict(id="k60",ops=ops,notes_replace="置換")),
      (dict(id="s5"),s),(dict(id="k01",src=1,hidden=False),None)]
spec=read("s4")
spec["figure"]["file"]="figures/_sample_missing.png"
jobs.append((dict(id="s4"),spec))
assemble(original,jobs,False)
a,b,c,d=original.slides
assert a._element.get("show")=="0" and c._element.get("show")=="1"
assert note(a)=="置換" and a.shapes[3].table.cell(1,1).text=="確認"
assert a.shapes[4].text=="文字" and a.shapes[5].shape_type==13
assert b.shapes[-1].table.cell(0,0).span_width==3
assert d.shapes[-1].text=="図："+spec["figure"]["file"]
check=Checker(True)
check.id="strict試験"
check.new(spec)
assert check.errors==1
print("全検査 OK（直前の図なし ERROR は strict 試験の期待値）")
