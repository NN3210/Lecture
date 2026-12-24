"""TeX から実寸の透明 PNG を作る。式が長すぎる場合は縮小しない。"""
import argparse
import io
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
from PIL import Image

DPI = 200
HOME = Path.home()
MATH = Path(os.getenv("DECK_V2_NODE_MODULES_MATHJAX",
                     HOME / "AppData/Local/npm-cache/_npx/2f4ce326162343e3/node_modules")) / "mathjax-full/js"
SHARP = Path(os.getenv("DECK_V2_NODE_MODULES_SHARP",
                      HOME / ".cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules")) / "sharp"
NODE = r"""
const {math, sharpPath, tex, pixels} = JSON.parse(require("fs").readFileSync(0,"utf8"));
const load = name => require(require("path").join(math, name + ".js"));
const sharp = require(sharpPath);
const {mathjax} = load("mathjax");
const {TeX} = load("input/tex");
const {SVG} = load("output/svg");
const ad = load("adaptors/liteAdaptor").liteAdaptor();
load("handlers/html").RegisterHTMLHandler(ad);
load("input/tex/ams/AmsConfiguration");
load("input/tex/color/ColorConfiguration");
const doc = mathjax.document("", {InputJax:new TeX({packages:["base","ams","color"]}),
                                  OutputJax:new SVG({fontCache:"none"})});
const svg = ad.firstChild(doc.convert(tex, {display:true}));
for (const g of ad.tags(svg,"g")) {
  if (ad.getAttribute(g,"data-mml-node")==="merror")
    throw Error(ad.getAttribute(g,"data-mjx-error") || "TeX");
}
const [x,y,w,h] = ad.getAttribute(svg,"viewBox").split(/\s+/).map(Number);
ad.setAttribute(svg,"viewBox",[x-400,y-400,w+800,h+800].join(" "));
ad.setAttribute(svg,"width",String(Math.ceil((w+800)*pixels/1000)));
ad.setAttribute(svg,"height",String(Math.ceil((h+800)*pixels/1000)));
ad.setAttribute(svg,"color","#292929");
sharp(Buffer.from(ad.outerHTML(svg))).png().toBuffer().then(b=>process.stdout.write(b));
"""


def mathtext(tex, pt):
    """色指定を外側の区間で分け、各区間のベースラインをそろえる。"""
    os.environ["MPLCONFIGDIR"] = str(Path(__file__).resolve().parent / "_fontcache")
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import figstyle  # -I の依存先とキャッシュ
    from matplotlib.mathtext import MathTextParser
    from matplotlib.font_manager import FontProperties
    import numpy as np
    pieces = []
    while tex:
        m = re.search(r"\\textcolor\{([^}]+)\}\{", tex)
        if not m:
            pieces.append((tex, "#292929"))
            break
        pieces.append((tex[:m.start()], "#292929"))
        depth = 1
        for i in range(m.end(), len(tex)):
            depth += (tex[i] == "{") - (tex[i] == "}")
            if depth == 0:
                break
        if depth:
            raise ValueError("textcolor の括弧が閉じていません")
        pieces.append((tex[m.end():i], m[1]))
        tex = tex[i+1:]
    parser = MathTextParser("agg")
    images = []
    for part, color in pieces:
        if not part.strip():
            continue
        result = parser.parse(f"${part}$", dpi=DPI, prop=FontProperties(size=pt))
        alpha = Image.fromarray(np.asarray(result.image))
        img = Image.new("RGBA", alpha.size, color)
        img.putalpha(alpha)
        images.append((img, round(result.depth)))
    baseline = max(im.height - d for im, d in images)
    out = Image.new("RGBA", (sum(im.width for im, d in images), baseline + max(d for im, d in images)))
    x = 0
    for im, d in images:
        out.alpha_composite(im, (x, baseline + d - im.height))
        x += im.width
    return out


def render(tex, out, width_cm=29.8, height_cm=4.2):
    canvas = Image.new("RGBA", tuple(round(cm / 2.54 * DPI) for cm in (width_cm, height_cm)))
    use_node = shutil.which("node") and (MATH / "mathjax.js").exists() and SHARP.exists()
    for pt in (48, 44, 40, 36, 32):
        if use_node:
            data = dict(tex=tex, math=str(MATH.resolve()), sharpPath=str(SHARP.resolve()), pixels=pt*DPI/72)
            process = subprocess.run(["node", "-e", NODE], input=json.dumps(data).encode(), capture_output=True)
            if process.returncode:
                err = process.stderr.decode(errors="replace")
                if "MODULE_NOT_FOUND" not in err and "Could not load" not in err:
                    raise ValueError(err)
                use_node = False
            else:
                ink = Image.open(io.BytesIO(process.stdout)).convert("RGBA")
        if not use_node:
            ink = mathtext(tex, pt)
        if not ink.getbbox():
            raise ValueError("式が空です")
        ink = ink.crop(ink.getbbox())
        x, y = (canvas.width - ink.width)//2, (canvas.height - ink.height)//2
        if min(x, y) >= 5:
            canvas.alpha_composite(ink, (x, y))
            Path(out).parent.mkdir(parents=True, exist_ok=True)
            canvas.save(out, "PNG", dpi=(DPI, DPI))
            print("MathJax + sharp" if use_node else "matplotlib mathtext", f"{pt} pt", out)
            return
    raise ValueError("指定の枠には 32 pt で収まりません")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--tex", required=True)
    cli.add_argument("--out", required=True, type=Path)
    cli.add_argument("--width-cm", type=float, default=29.8)
    cli.add_argument("--height-cm", type=float, default=4.2)
    render(**vars(cli.parse_args()))
