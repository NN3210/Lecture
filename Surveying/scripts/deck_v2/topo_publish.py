"""PowerPointのPDFから配布版を切り出し、文書情報を整理する。"""
from pathlib import Path
import fitz
import json
root=Path('materials/slides/第10回_地形測量・地図編集・GIS')
source=root/'slides.pdf'
with fitz.open(source) as doc:
    assert len(doc)==57
    for n,page in enumerate(doc,1):
        assert page.get_text().strip(),n
        if n==25: assert page.get_images(),n
    doc.del_xml_metadata()
    doc.set_metadata({'title':'測量学 第10回　地形測量・地図編集・GIS'})
    def add_detail_link(pdf):
        page=pdf[24]
        if not page.get_links():
            page.insert_link({'kind':fitz.LINK_GOTO,'from':fitz.Rect(page.get_image_info()[0]['bbox']),'page':25,'to':fitz.Point(0,0)})
    add_detail_link(doc)
    full=doc.tobytes(garbage=4,deflate=True)
    with fitz.open() as student:
        student.insert_pdf(doc,from_page=0,to_page=53,links=False,annots=False)
        add_detail_link(student)
        student.set_metadata({'title':'測量学 第10回　地形測量・地図編集・GIS（配布用）'})
        (root/'配布用_解答なし.pdf').write_bytes(student.tobytes(garbage=4,deflate=True))
source.write_bytes(full)
for p in root.glob('*.pdf'):
    with fitz.open(p) as doc:
        print(p.name,len(doc),p.stat().st_size)
        assert not doc.metadata['author']
for lo,hi in [(1,4),(5,11),(12,23),(24,31),(32,40),(41,48),(49,51),(52,54),(55,57)]:
    lengths=[len(json.loads((root/'spec'/'slides'/f'10-{i:02}.json').read_text(encoding='utf8'))['notes']) for i in range(lo,hi+1)]
    print(lo,hi,sum(lengths),round(sum(lengths)/320,1))
