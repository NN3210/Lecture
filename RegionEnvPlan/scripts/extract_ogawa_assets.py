"""元の pptx（ogawa_freshwater_fishes_GBIF.pptx）から図版と発表者ノートを取り出す。

使い方:
    python3 extract_ogawa_assets.py <元の.pptx> <出力ディレクトリ>

出力:
    <出力>/fish0.png ... 各図版（元 pptx の図をそのまま保存）
    <出力>/fish0_white.png ... 濃色背景用に白く塗った魚の模式図
    <出力>/orig_notes.json   元スライド番号 -> 発表者ノート
"""
import json
import os
import sys

from PIL import Image
from pptx import Presentation

# 元 pptx の ppt/media/imageN.png と内容の対応（元スライドの配置から確認済み）
NAMES = {
    1: "fish0", 2: "fish1", 3: "fish2", 4: "fish3",          # ウナギ・アユ・タナゴ類・ナマズ
    5: "eel_survey", 6: "map50", 7: "map85",
    8: "elev0", 9: "elev1", 10: "elev2", 11: "elev3",
    12: "a50", 13: "a85", 14: "adif", 15: "c50", 16: "c85", 17: "cdif",
    18: "ayu_land", 19: "eel_85_for_validation", 20: "eel_gbif", 21: "gbif_article_qr",
}


def main(src, out):
    os.makedirs(out, exist_ok=True)
    prs = Presentation(src)
    notes = {}
    seen = {}
    for idx, slide in enumerate(prs.slides, 1):
        if slide.has_notes_slide:
            notes[idx] = slide.notes_slide.notes_text_frame.text
        for shape in slide.shapes:
            if shape.shape_type == 13:  # PICTURE
                part = shape.image
                num = int("".join(c for c in os.path.basename(shape._element.blip_rId and slide.part.related_part(shape._element.blip_rId).partname) if c.isdigit()))
                if num not in seen:
                    seen[num] = part.blob
    for num, blob in sorted(seen.items()):
        path = os.path.join(out, NAMES[num] + ".png")
        with open(path, "wb") as f:
            f.write(blob)
    # 濃色背景用の白い魚
    for i in range(4):
        im = Image.open(os.path.join(out, f"fish{i}.png")).convert("RGBA")
        white = Image.new("RGBA", im.size, (255, 255, 255, 0))
        white.putalpha(im.getchannel("A"))
        white.save(os.path.join(out, f"fish{i}_white.png"))
    with open(os.path.join(out, "orig_notes.json"), "w", encoding="utf-8") as f:
        json.dump(notes, f, ensure_ascii=False, indent=1)
    print("images:", len(seen), "notes:", len(notes))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
