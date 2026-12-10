"""差し替え教材をデスクトップPowerPointで画像化し、埋込GIFを検査する。

例: python scripts/check_rs_inserts.py GNSS 衛星観測
    python scripts/check_rs_inserts.py --movie GIS洪水
"""
from __future__ import annotations

import argparse
import hashlib
import io
import re
import time
import zipfile

from PIL import Image, ImageOps
from build_rs_inserts import ROOT, NAMES, parse


def verify_package(path, pages):
    with zipfile.ZipFile(path) as z:
        assert z.testzip() is None
        media = {hashlib.sha256(z.read(n)).digest() for n in z.namelist() if n.startswith("ppt/media/")}
        count = len([n for n in z.namelist() if re.fullmatch(r"ppt/slides/slide\d+\.xml",n)])
        assert count == len(pages)
        for i,p in enumerate(pages,1):
            for _, rel in p["images"]:
                original = (path.parent / rel).read_bytes()
                assert hashlib.sha256(original).digest() in media, (i,rel)
                if rel.lower().endswith(".gif"):
                    with Image.open(io.BytesIO(original)) as im:
                        assert im.n_frames > 1
                        print(i,rel,im.n_frames,"frames",f"1周 {gif_seconds(path.parent / rel):.1f} 秒")


def make_sheet(shots, path):
    width = 800
    tile_h = 450
    gutter = 5
    sheet=Image.new("RGB",(2*width+gutter,((len(shots)+1)//2)*(tile_h+gutter)-gutter),"#ced7d3")
    for n,image_path in enumerate(shots):
        with Image.open(image_path) as im:
            tile=ImageOps.contain(im,(width,tile_h))
            sheet.paste(tile,((n%2)*(width+gutter),(n//2)*(tile_h+gutter)))
    sheet.save(path,quality=90,optimize=True)


def gif_seconds(path):
    """GIF を1周するのにかかる秒数。"""
    with Image.open(path) as im:
        total = 0
        for k in range(im.n_frames):
            im.seek(k)
            total += im.info.get("duration", 100)
    return total / 1000


def export_movie(pres, pages, out, folder):
    animated = {n for n,p in enumerate(pages,1) if any(r.lower().endswith(".gif") for _,r in p["images"])}
    if not animated:
        return
    # 1枚の表示時間は、いちばん長い GIF の1周より少し長くする（最後の状態まで動画に入れるため）。
    longest = max(gif_seconds(folder / r) for p in pages for _, r in p["images"] if r.lower().endswith(".gif"))
    seconds = int(longest) + 3
    # 編集はUntitledで開いた検査用コピーのみに反映される。
    for n in range(len(pages),0,-1):
        if n not in animated:
            pres.Slides(n).Delete()
    out.parent.mkdir(exist_ok=True)
    pres.CreateVideo(str(out),False,seconds,480,10,75)
    deadline=time.monotonic()+600
    while pres.CreateVideoStatus in (1,2) and time.monotonic()<deadline:
        time.sleep(1)
    if pres.CreateVideoStatus != 3:
        raise RuntimeError(f"PowerPointの動画出力ステータス {pres.CreateVideoStatus}")
    print(out.name,out.stat().st_size,f"1枚 {seconds} 秒")


def main():
    import win32com.client
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("sets",nargs="+",choices=list(NAMES))
    cli.add_argument("--movie",action="store_true",help="動くページを検査用MP4にも出力")
    args=cli.parse_args()
    app=win32com.client.Dispatch("PowerPoint.Application")
    for tag in args.sets:
        folder=ROOT/("2026_"+tag)
        path=folder/(NAMES[tag]+".pptx")
        pages=list(parse(folder/"slides.md"))
        verify_package(path,pages)
        png=folder/"png"
        png.mkdir(exist_ok=True)
        pres=app.Presentations.Open(str(path),True,True,False)
        try:
            shots=[]
            for n in range(1,pres.Slides.Count+1):
                out=png/f"slide-{n:02}.png"
                pres.Slides(n).Export(str(out),"PNG",1600,900)
                shots.append(out)
            make_sheet(shots,folder/"投影画像一覧.jpg")
            print(tag,len(shots),"slides")
            if args.movie:
                export_movie(pres,pages,folder/"build"/"再生点検.mp4",folder)
        finally:
            pres.Saved=True
            pres.Close()


if __name__=="__main__":
    main()
