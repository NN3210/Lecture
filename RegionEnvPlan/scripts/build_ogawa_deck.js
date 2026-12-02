// 「川から、魚が消えていく」— Ogawa et al. (2026) 紹介スライド（改訂版）を組み立てる。
//
// 使い方:
//   node build_ogawa_deck.js <出力.pptx>
// 事前に extract_ogawa_assets.py で assets_ogawa/ を作っておく。
// 必要なパッケージ: pptxgenjs react react-dom react-icons sharp
//
// 文字はすべて Meiryo。行送りは「固定値（pt）」で指定し、フォントが置き換わっても
// 行の高さが変わらないようにしている。

const path = require("path");
const fs = require("fs");
const pptxgen = require("pptxgenjs");
const React = require("react");
const ReactDOMServer = require("react-dom/server");
const sharp = require("sharp");
const fa = require("react-icons/fa");
const md = require("react-icons/md");
const gi = require("react-icons/gi");

const OUT = process.argv[2] || "ogawa_freshwater_fishes_GBIF_v2.pptx";
const A = (name) => path.join(__dirname, "assets_ogawa", name);
const ORIG_NOTES = JSON.parse(fs.readFileSync(A("orig_notes.json"), "utf8"));

// ---- 色と文字 -------------------------------------------------------------
const FONT = "Meiryo";
const INK = "10303A"; // 本文
const DARK = "0B3540"; // 濃色背景
const DARK2 = "15505C"; // 濃色背景の上のカード
const TEAL = "0E7C86"; // 主色（川）
const TEALL = "D5E9EA";
const MIST = "EDF4F4"; // カードの地
const VERM = "D9482B"; // 強調（減少・問い）
const VERML = "FBE6E0";
const AMBER = "E9A23B"; // 1950年代・記憶
const AMBERL = "FBEED3";
const MUTED = "5F7379";
const WHITE = "FFFFFF";

const CITE =
  "出典　Ogawa, K., Moriyama, T., Nakashima, N., Kato, T. & Fukuda, S. (2026). Historical data to recover the distribution of freshwater fishes across 1950s Japan. Biological Conservation 313, 111644. https://doi.org/10.1016/j.biocon.2025.111644";

const FISH = ["ウナギ", "アユ", "タナゴ類", "ナマズ"];
const FISH_RATIO = 970 / 336; // 魚の模式図の横縦比

const STAGES = ["背景", "聞き取り", "分布の推定", "検証", "まとめ"];

// ---- 部品 -----------------------------------------------------------------
async function icon(Icon, color, size = 256) {
  const svg = ReactDOMServer.renderToStaticMarkup(React.createElement(Icon, { color: "#" + color, size: String(size) }));
  const buf = await sharp(Buffer.from(svg)).png().toBuffer();
  return "image/png;base64," + buf.toString("base64");
}

// 文字箱。行送りは固定値にする。
function T(slide, text, o) {
  const size = o.fontSize || 14;
  const opts = Object.assign(
    { fontFace: FONT, fontSize: size, color: INK, margin: 0, valign: "top", align: "left", isTextBox: true, lineSpacing: Math.round(size * 1.38) },
    o
  );
  slide.addText(text, opts);
}

function card(pres, slide, x, y, w, h, fill, o = {}) {
  slide.addShape(pres.ShapeType.roundRect, Object.assign({ x, y, w, h, fill: { color: fill }, line: { color: o.lineColor || fill, width: o.lineWidth || 0.5 }, rectRadius: o.r || 0.1 }, o.extra || {}));
}

function pill(pres, slide, text, x, y, w, h, fill, color, fontSize = 13) {
  slide.addShape(pres.ShapeType.roundRect, { x, y, w, h, fill: { color: fill }, line: { color: fill, width: 0.5 }, rectRadius: h / 2 });
  T(slide, text, { x, y, w, h, fontSize, bold: true, color, align: "center", valign: "middle" });
}

function numCircle(pres, slide, n, x, y, d, fill = TEAL) {
  slide.addShape(pres.ShapeType.ellipse, { x, y, w: d, h: d, fill: { color: fill }, line: { color: fill, width: 0.5 } });
  T(slide, String(n), { x, y, w: d, h: d, fontSize: Math.round(d * 34), bold: true, color: WHITE, align: "center", valign: "middle", fontFace: "Arial" });
}

function arrow(pres, slide, x, y, w, h, color = TEAL) {
  slide.addShape(pres.ShapeType.rightArrow, { x, y, w, h, fill: { color }, line: { color, width: 0.5 } });
}

function fish(slide, i, x, y, w, o = {}) {
  slide.addImage(Object.assign({ path: A(`fish${i}${o.white ? "_white" : ""}.png`), x, y, w, h: w / FISH_RATIO, altText: FISH[i] + "の模式図" }, o.transparency ? { transparency: o.transparency } : {}));
}

// 図版を箱の中に縦横比を保って中央に置く
function fitImage(slide, file, pxW, pxH, x, y, w, h, alt) {
  const r = pxW / pxH;
  let iw = w, ih = w / r;
  if (ih > h) { ih = h; iw = h * r; }
  slide.addImage({ path: A(file), x: x + (w - iw) / 2, y: y + (h - ih) / 2, w: iw, h: ih, altText: alt });
  return { x: x + (w - iw) / 2, y: y + (h - ih) / 2, w: iw, h: ih };
}

// 上端の現在地表示
function tracker(pres, slide, cur) {
  let x = 0.6;
  STAGES.forEach((s, i) => {
    const w = 0.42 + s.length * 0.17;
    if (i === cur) pill(pres, slide, s, x, 0.3, w, 0.3, TEAL, WHITE, 11);
    else T(slide, s, { x, y: 0.3, w, h: 0.3, fontSize: 11, color: MUTED, align: "center", valign: "middle" });
    x += w + 0.06;
  });
}

function source(slide, text) {
  T(slide, text, { x: 0.6, y: 6.9, w: 11.3, h: 0.32, fontSize: 10.5, color: MUTED, valign: "middle" });
}

(async () => {
  const pres = new pptxgen();
  pres.layout = "LAYOUT_WIDE"; // 13.33 x 7.5
  pres.theme = { headFontFace: FONT, bodyFontFace: FONT };
  pres.title = "川から、魚が消えていく — 1950年代、日本の淡水魚はどこにいたのか";
  pres.subject = "Ogawa et al. (2026) Biological Conservation 313, 111644 の紹介";

  const titlePh = (color) => ({
    placeholder: {
      options: { name: "title", type: "title", x: 0.6, y: 0.7, w: 12.13, h: 0.8, fontFace: FONT, fontSize: 30, bold: true, color, align: "left", valign: "middle", margin: 0 },
      text: "",
    },
  });
  pres.defineSlideMaster({
    title: "CONTENT",
    background: { color: WHITE },
    objects: [titlePh(INK)],
    slideNumber: { x: 12.03, y: 6.9, w: 0.7, h: 0.32, fontFace: FONT, fontSize: 11, color: MUTED, align: "right" },
  });
  pres.defineSlideMaster({
    title: "DARK",
    background: { color: DARK },
    objects: [],
    slideNumber: { x: 12.03, y: 6.9, w: 0.7, h: 0.32, fontFace: FONT, fontSize: 11, color: "9DBFC4", align: "right" },
  });

  const ic = {
    child: await icon(fa.FaChild, AMBER),
    elder: await icon(md.MdElderly, TEAL),
    rod: await icon(gi.GiFishingPole, AMBER),
    question: await icon(fa.FaQuestion, WHITE),
    bulb: await icon(fa.FaLightbulb, WHITE),
    clipboard: await icon(fa.FaClipboardList, WHITE),
    layers: await icon(fa.FaLayerGroup, WHITE),
    check: await icon(fa.FaCheckCircle, WHITE),
    compare: await icon(md.MdCompareArrows, TEAL),
    warn: await icon(fa.FaExclamationTriangle, VERM),
    fishIcon: await icon(fa.FaFish, WHITE),
    water: await icon(fa.FaWater, WHITE),
    search: await icon(fa.FaSearch, WHITE),
  };
  const iconDot = (slide, data, x, y, d, fill) => {
    slide.addShape(pres.ShapeType.ellipse, { x, y, w: d, h: d, fill: { color: fill }, line: { color: fill, width: 0.5 } });
    slide.addImage({ data, x: x + d * 0.24, y: y + d * 0.24, w: d * 0.52, h: d * 0.52 });
  };

  // ======================================================================
  // 1. 表紙
  // ======================================================================
  pres.addSection({ title: "背景" });
  {
    const s = pres.addSlide({ masterName: "DARK", sectionTitle: "背景" });
    T(s, "論文紹介　Ogawa et al. (2026)　Biological Conservation", { x: 0.7, y: 0.62, w: 6.8, h: 0.35, fontSize: 14, color: "9DBFC4", bold: true });
    T(s, "川から、魚が消えていく", { x: 0.7, y: 1.3, w: 7.15, h: 0.95, fontSize: 43, bold: true, color: WHITE, lineSpacing: 56, valign: "middle" });
    T(s, "ウナギ、アユ、タナゴ、ナマズ。\n身近だった魚たちが、どんどん減り、\n姿を消しつつある。", { x: 0.7, y: 2.55, w: 6.6, h: 1.45, fontSize: 21, color: "D9E9EB", lineSpacing: 33 });
    T(s, "この研究の問い", { x: 0.7, y: 4.4, w: 4, h: 0.32, fontSize: 14, bold: true, color: AMBER });
    T(s, "1950年代、日本の淡水魚は\nどこにいたのか", { x: 0.7, y: 4.78, w: 6.6, h: 1.15, fontSize: 28, bold: true, color: WHITE, lineSpacing: 40 });
    T(s, "833集落の記憶と古地図から、4種類の魚の分布を推定する", { x: 0.7, y: 6.05, w: 6.8, h: 0.35, fontSize: 15, color: "D9E9EB" });
    T(s, "小川洸生 ほか (2026)　Biological Conservation 313, 111644", { x: 0.7, y: 6.82, w: 7.2, h: 0.3, fontSize: 11.5, color: "9DBFC4" });

    // 右側：だんだん薄くなる魚（減少の模式的な表現）
    const colX = [7.95, 9.6, 11.25];
    const fw = 1.5;
    T(s, "かつて", { x: colX[0], y: 0.95, w: fw, h: 0.3, fontSize: 13, bold: true, color: AMBER, align: "center" });
    T(s, "いま", { x: colX[2], y: 0.95, w: fw, h: 0.3, fontSize: 13, bold: true, color: "9DBFC4", align: "center" });
    s.addShape(pres.ShapeType.line, { x: colX[0] + fw + 0.02, y: 1.1, w: colX[2] - colX[0] - fw - 0.04, h: 0, line: { color: "5E8A92", width: 1.25, dashType: "dash", endArrowType: "triangle" } });
    for (let i = 0; i < 4; i++) {
      const y = 1.55 + i * 1.33;
      fish(s, i, colX[0], y, fw, { white: true });
      fish(s, i, colX[1], y, fw, { white: true, transparency: 55 });
      fish(s, i, colX[2], y, fw, { white: true, transparency: 84 });
      T(s, FISH[i], { x: colX[0], y: y + fw / FISH_RATIO + 0.1, w: fw, h: 0.3, fontSize: 13, color: "D9E9EB", align: "center" });
    }
    s.addNotes(
      "最初に伝えること：ウナギ、アユ、タナゴ類、ナマズのような、かつて身近だった川の魚が減り、姿を消しつつある。では、減る前（1950年代）にはどこにいたのか。これがこの研究の問いである。\n\n" +
        "右側の「かつて→いま」で薄くなっていく魚は、減少を表す模式的な表現であり、実際の減少率を示すものではない。魚のイラストは本スライド用の模式図。\n\n" +
        ORIG_NOTES["1"]
    );
  }

  // ======================================================================
  // 2. 背景①　魚が減っている
  // ======================================================================
  {
    const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "背景" });
    tracker(pres, s, 0);
    s.addText("身近だった川の魚が、絶滅の危機にある", { placeholder: "title" });
    const xs = [0.6, 4.74, 8.88], w = 3.85, y = 1.75, h = 3.75;
    xs.forEach((x) => card(pres, s, x, y, w, h, MIST));
    // A
    iconDot(s, ic.warn, xs[0] + 0.3, y + 0.28, 0.6, VERML);
    T(s, "絶滅のおそれのある\n汽水・淡水魚", { x: xs[0] + 1.05, y: y + 0.26, w: 2.6, h: 0.7, fontSize: 15, bold: true, lineSpacing: 21, valign: "middle" });
    T(s, [{ text: "169", options: { fontSize: 66, fontFace: "Arial" } }, { text: " 種", options: { fontSize: 26 } }], { x: xs[0], y: y + 1.15, w, h: 1.15, bold: true, color: VERM, align: "center", valign: "middle", lineSpacing: 80 });
    T(s, "評価した約400種の約4割にあたる\n（環境省レッドリスト）", { x: xs[0] + 0.3, y: y + 2.5, w: w - 0.6, h: 0.95, fontSize: 14, lineSpacing: 21 });
    // B
    s.addShape(pres.ShapeType.ellipse, { x: xs[1] + 0.3, y: y + 0.28, w: 0.6, h: 0.6, fill: { color: VERML }, line: { color: VERML, width: 0.5 } });
    s.addImage({ path: A("fish0.png"), x: xs[1] + 0.36, y: y + 0.28 + 0.3 - 0.48 / FISH_RATIO / 2, w: 0.48, h: 0.48 / FISH_RATIO, altText: "ウナギ" });
    T(s, "天然ウナギの漁獲量\n（川や湖でとれた量）", { x: xs[1] + 1.05, y: y + 0.26, w: 2.7, h: 0.7, fontSize: 15, bold: true, lineSpacing: 21, valign: "middle" });
    T(s, [{ text: "98", options: { fontSize: 66, fontFace: "Arial" } }, { text: " %減", options: { fontSize: 26 } }], { x: xs[1], y: y + 1.15, w, h: 1.15, bold: true, color: VERM, align: "center", valign: "middle", lineSpacing: 80 });
    T(s, "3,387トン（1961年）\n→ 52トン（2024年）\nニホンウナギは絶滅危惧ⅠB類", { x: xs[1] + 0.3, y: y + 2.5, w: w - 0.5, h: 1.1, fontSize: 14, lineSpacing: 21 });
    // C
    s.addShape(pres.ShapeType.ellipse, { x: xs[2] + 0.3, y: y + 0.28, w: 0.6, h: 0.6, fill: { color: VERML }, line: { color: VERML, width: 0.5 } });
    s.addImage({ path: A("fish2.png"), x: xs[2] + 0.36, y: y + 0.28 + 0.3 - 0.48 / FISH_RATIO / 2, w: 0.48, h: 0.48 / FISH_RATIO, altText: "タナゴ類" });
    T(s, "ミヤコタナゴ\n（タナゴ類）", { x: xs[2] + 1.05, y: y + 0.26, w: 2.6, h: 0.7, fontSize: 15, bold: true, lineSpacing: 21, valign: "middle" });
    T(s, "絶滅危惧ⅠA類", { x: xs[2], y: y + 1.15, w, h: 1.15, fontSize: 34, bold: true, color: VERM, align: "center", valign: "middle", lineSpacing: 46 });
    T(s, "関東平野の一部にすむ日本固有種。\nいまは栃木県・千葉県などの\nごく一部に、わずかに生息するのみ", { x: xs[2] + 0.3, y: y + 2.5, w: w - 0.5, h: 1.1, fontSize: 14, lineSpacing: 21 });

    iconDot(s, ic.question, 0.6, 5.85, 0.62, VERM);
    T(s, "減っていることは分かっている。では、減る前は、どこにいたのか？", { x: 1.4, y: 5.85, w: 11.2, h: 0.62, fontSize: 22, bold: true, valign: "middle" });
    source(s, "出典　環境省レッドリスト2020・第4次レッドリスト公表資料／水産庁・水産研究・教育機構「国際漁業資源の現況」／環境省 ミヤコタナゴ解説。詳細はノート");
    s.addNotes(
      "【伝えること】川の魚が減っていることは、国のレッドリストや漁獲統計に表れている。しかし「減る前にどこにいたのか」は分かっていない。次のスライドにつなぐ。\n\n" +
        "【事実と出典】\n" +
        "・汽水・淡水魚類の絶滅危惧種は169種。環境省レッドリスト2020にもとづく環境省資料「国内希少野生動植物種の指定に関する状況と課題」（令和6年11月） https://www.env.go.jp/content/000266685.pdf\n" +
        "・評価対象は約400種、絶滅危惧種の割合は42%（第4次レッドリスト公表時の値。当時は167種）。環境省「第4次レッドリストの公表について（汽水・淡水魚類）」2013年 https://www.env.go.jp/press/16264.html 。スライドの「約4割」はこの42%による。\n" +
        "・天然ウナギ（黄ウナギ）の内水面漁獲量は2024年に52トン、直近5年間は52〜65トン。1970年に3,000トンを割り込んで以降、減少傾向。水産庁・水産研究・教育機構「令和7年度 国際漁業資源の現況 83 ニホンウナギ」 https://kokushi.fra.go.jp/R07/R07_83_ELJ.pdf\n" +
        "・1961年の3,387トンは、農林水産省「漁業・養殖業生産統計」の値として報道記事（Wedge ONLINE https://wedge.ismedia.jp/articles/-/39465 ）に引用されている数値。統計の原表は、この資料の作成時には直接確認できていない。\n" +
        "・ニホンウナギは環境省第4次レッドリスト（2013年）で絶滅危惧ⅠB類。\n" +
        "・ミヤコタナゴは環境省第4次レッドリストで絶滅危惧ⅠA類。関東平野の一部に局所的に生息する日本固有種で、現在は栃木県・千葉県等のごく一部にわずかに生息するのみ。環境省「ミヤコタナゴ」 https://www.env.go.jp/nature/kisho/hogozoushoku/miyakotanago.html\n\n" +
        "【計算】「98%減」は 1 −（52 ÷ 3,387）≒ 0.985 から求めた計算値で、出典に書かれた数字ではない。\n\n" +
        "【注意】漁獲量は漁をする人の数や漁のしかたにも左右されるため、漁獲量の減少率は個体数の減少率と同じではない。アユとナマズについては、全国的な減少を示す数値をこの資料の作成時に出典で確認できなかったため、載せていない。上の出典は検索結果の要約で内容を確認したもので、各ページの原文を直接開いての照合はできていない。"
    );
  }

  // ======================================================================
  // 3. 背景②　変わる前の記録がない
  // ======================================================================
  {
    const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "背景" });
    tracker(pres, s, 0);
    s.addText("全国の川の調査が始まったのは、川が変わった後だった", { placeholder: "title" });
    const X0 = 1.0, X1 = 12.3, k = (X1 - X0) / 76;
    const X = (yr) => X0 + (yr - 1950) * k;
    const AY = 4.3;
    // 帯
    card(pres, s, X(1950), 3.02, X(1970) - X(1950), 1.0, AMBERL, { r: 0.08 });
    T(s, "エネルギー革命\n1950〜60年代　石炭 → 石油", { x: X(1950) + 0.12, y: 3.02, w: X(1970) - X(1950) - 0.2, h: 1.0, fontSize: 13, bold: true, lineSpacing: 20, valign: "middle" });
    T(s, "この間に、市街地の拡大や\n水田の減少など土地利用が変化", { x: X(1970) + 0.15, y: 3.02, w: X(1990) - X(1970) - 0.3, h: 1.0, fontSize: 13, color: MUTED, lineSpacing: 20, valign: "middle" });
    card(pres, s, X(1990), 3.02, X(2026) - X(1990), 1.0, TEALL, { r: 0.08 });
    T(s, "河川水辺の国勢調査（1990年度〜）\n全国の川で、魚などの生きものを定期的に調査", { x: X(1990) + 0.15, y: 3.02, w: X(2026) - X(1990) - 0.25, h: 1.0, fontSize: 13, bold: true, lineSpacing: 20, valign: "middle" });
    // 軸
    s.addShape(pres.ShapeType.line, { x: X0, y: AY, w: X1 - X0, h: 0, line: { color: "9DBFC4", width: 3 } });
    s.addShape(pres.ShapeType.line, { x: X(1950), y: AY, w: X(1960) - X(1950), h: 0, line: { color: VERM, width: 6 } });
    [1950, 1960, 1970, 1980, 1990, 2000, 2010, 2020].forEach((yr) => {
      s.addShape(pres.ShapeType.line, { x: X(yr), y: AY - 0.08, w: 0, h: 0.16, line: { color: MUTED, width: 1 } });
      T(s, String(yr), { x: X(yr) - 0.4, y: AY + 0.14, w: 0.8, h: 0.28, fontSize: 12, color: MUTED, align: "center", fontFace: "Arial" });
    });
    T(s, "いま", { x: X(2026) - 0.4, y: AY + 0.14, w: 0.8, h: 0.28, fontSize: 12, bold: true, color: TEAL, align: "center" });
    // 知りたい時代
    card(pres, s, 0.75, 1.68, 3.3, 0.95, WHITE, { lineColor: VERM, lineWidth: 2, r: 0.08 });
    T(s, "知りたいのは、この時代\n川が変わる前の魚の分布", { x: 0.75, y: 1.68, w: 3.3, h: 0.95, fontSize: 15, bold: true, color: VERM, align: "center", valign: "middle", lineSpacing: 22 });
    s.addShape(pres.ShapeType.line, { x: (X(1950) + X(1960)) / 2, y: 2.63, w: 0, h: 0.36, line: { color: VERM, width: 2, endArrowType: "triangle" } });
    // 結論
    card(pres, s, 0.6, 5.05, 12.13, 1.5, MIST);
    iconDot(s, ic.question, 0.9, 5.47, 0.66, VERM);
    T(s, "もとの姿が分からなければ、どこで何を取り戻せばよいのかを決められない", { x: 1.8, y: 5.2, w: 10.7, h: 0.6, fontSize: 21, bold: true, valign: "middle" });
    T(s, "→　川が変わる前の「魚がどこにいたか」という情報を、全国の川で復元したい", { x: 1.8, y: 5.85, w: 10.7, h: 0.5, fontSize: 17, bold: true, color: VERM, valign: "middle" });
    source(s, "出典　資源エネルギー庁「日本のエネルギー、150年の歴史③」／国土交通省「河川水辺の国勢調査」資料。詳細はノート");
    s.addNotes(
      "【伝えること】魚を守り、取り戻すには「もとの姿」が基準になる。ところが、全国の川を定期的に調べる国の調査が始まったのは1990年度で、川や土地利用が大きく変わった後だった。だから、変わる前の時代の情報を別の方法で復元する必要がある。\n\n" +
        "【事実と出典】\n" +
        "・1950年代〜1960年代は、エネルギーの主役が石炭から石油に交代した「エネルギー革命」の時代。資源エネルギー庁「【日本のエネルギー、150年の歴史③】」 https://www.enecho.meti.go.jp/about/special/johoteikyo/history3shouwa.html\n" +
        "・一次エネルギーの内訳は、1960年が石炭41%・石油38%、1973年が石油77%。資源エネルギー庁「エネルギー白書2018」 https://www.enecho.meti.go.jp/about/whitepaper/2018pdf/whitepaper2018pdf_1_1.pdf\n" +
        "・河川水辺の国勢調査は平成2年度（1990年度）に開始。魚類を含む生物を、主に全国109の一級水系の直轄区間で5年に一巡で調べる。国土交通省資料 https://www.mlit.go.jp/river/shinngikai_blog/mizubekokutyou/dai01kai/dai01kai_siryou3.pdf\n" +
        "・市街地の拡大と水田の減少は、原論文 図6b（アユの推定出現確率が下がった集落での1950年代→1985年の変化）に示されている。\n\n" +
        "【推論・説明上の整理】\n" +
        "・「1950年代の全国規模の分布記録が乏しい」は、この研究の問題設定である。それ以前の地域ごとの調査や標本記録が存在しないという意味ではない。1990年度より前に行われた他の全国調査の有無は、この資料の作成時には確認していない。\n" +
        "・エネルギー革命は時代の目印として示している。エネルギー革命と魚の減少との因果関係を、原論文が直接示しているわけではない。\n" +
        "・上の出典は検索結果の要約で内容を確認したもので、各ページの原文を直接開いての照合はできていない。"
    );
  }

  // ======================================================================
  // 4. 背景③　着想
  // ======================================================================
  {
    const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "背景" });
    tracker(pres, s, 0);
    s.addText("着想：あの頃、川で魚をとっていた子どもたちに聞く", { placeholder: "title" });
    const y = 1.75, h = 3.0;
    // 左：1950年代
    card(pres, s, 0.6, y, 4.9, h, AMBERL);
    pill(pres, s, "1950年代", 0.9, y + 0.28, 1.5, 0.38, AMBER, WHITE, 14);
    s.addImage({ data: ic.child, x: 0.95, y: y + 0.95, w: 0.95, h: 0.95 });
    s.addImage({ data: ic.rod, x: 1.9, y: y + 0.9, w: 1.05, h: 1.05 });
    T(s, "農村集落の\n子どもたち", { x: 3.15, y: y + 0.9, w: 2.2, h: 1.05, fontSize: 22, bold: true, lineSpacing: 31, valign: "middle" });
    T(s, "エネルギー革命が起こる前。\n川や水路で魚釣りをして遊んでいた", { x: 0.95, y: y + 2.05, w: 4.4, h: 0.8, fontSize: 15, lineSpacing: 22 });
    // 中央：矢印
    T(s, "およそ70年", { x: 5.55, y: y + 0.75, w: 2.23, h: 0.35, fontSize: 15, bold: true, color: MUTED, align: "center" });
    arrow(pres, s, 5.75, y + 1.15, 1.83, 0.6, TEAL);
    T(s, "同じ人たち", { x: 5.55, y: y + 1.85, w: 2.23, h: 0.35, fontSize: 13, color: MUTED, align: "center" });
    // 右：いま
    card(pres, s, 7.83, y, 4.9, h, TEALL);
    pill(pres, s, "いま", 8.13, y + 0.28, 1.1, 0.38, TEAL, WHITE, 14);
    s.addImage({ data: ic.elder, x: 8.2, y: y + 0.9, w: 1.05, h: 1.05 });
    T(s, [{ text: "80歳以上", options: { color: TEAL } }, { text: "の\nお年寄り" }], { x: 9.45, y: y + 0.9, w: 3.1, h: 1.05, fontSize: 22, bold: true, lineSpacing: 31, valign: "middle" });
    T(s, "変わる前の川を、自分の目で見て\n覚えている世代", { x: 8.18, y: y + 2.05, w: 4.4, h: 0.8, fontSize: 15, lineSpacing: 22 });
    // 下：やること
    const by = 5.05, bh = 1.45;
    card(pres, s, 0.6, by, 12.13, bh, MIST);
    iconDot(s, ic.bulb, 0.9, by + 0.4, 0.66, VERM);
    T(s, "全国の農村集落のお年寄りにアンケートをして、子どもの頃に見た魚を尋ねる", { x: 1.8, y: by + 0.15, w: 10.7, h: 0.6, fontSize: 21, bold: true, valign: "middle" });
    T(s, "→　人の記憶を集めれば、記録に残っていない時代の魚の分布を復元できるのではないか", { x: 1.8, y: by + 0.8, w: 10.7, h: 0.5, fontSize: 17, bold: true, color: VERM, valign: "middle" });
    source(s, "着想の背景は研究チームの説明による。回答者の年齢など調査の詳細は原論文 方法2.1を参照");
    s.addNotes(
      "【伝えること】記録が残っていないなら、覚えている人に聞けばよい。エネルギー革命が起こる前の時代に、農村集落で子ども時代を過ごし、川で魚釣りをしていた世代は、いま80歳以上になっている。その人たちにアンケートをして、川が変わる前の魚の情報を復元する、という着想である。\n\n" +
        "【事実】原論文は、高齢の市民が子どもの頃の記憶を全国調査で提供し、それを1950年代の歴史的な土地被覆図や地形と組み合わせた、と説明している（論文要旨の紹介による）。\n\n" +
        "【計算】1950年代に10歳前後だった人は1940〜1949年ごろの生まれで、2026年時点ではおよそ77〜86歳になる。\n\n" +
        "【確認が必要な点】「80歳以上」は現在の年齢で表した言い方である。元資料のノートには、予備聞き取りの対象者が平均71.8歳だったとあり、アンケートを実施した時点の回答者の年齢はこれより若い可能性がある。実施年と回答者の年齢は、原論文の方法2.1で確認すること（この資料の作成時には論文本文を開けなかった）。\n\n" +
        "【出典のない部分】着想にいたった経緯（子どもの頃の魚釣りの記憶を使うという発想）は、講演者である研究チームの説明にもとづくもので、公表された出典は確認していない。\n\n" +
        CITE
    );
  }

  // ======================================================================
  // 5. 研究の流れ
  // ======================================================================
  {
    const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "背景" });
    tracker(pres, s, 0);
    s.addText("研究の流れ：記憶と古地図から、当時の分布を描く", { placeholder: "title" });
    const xs = [0.6, 4.865, 9.13], w = 3.6, y = 1.75, h = 3.2;
    const steps = [
      ["記憶を集める", "全国833集落のアンケートで、\n4種類の魚が「いた」か\n「いなかった」かを尋ねる", ic.clipboard],
      ["古地図と結びつける", "1950年代の土地利用図や標高と\n組み合わせ、全国の出現確率を\nモデルで推定する", ic.layers],
      ["比べる・確かめる", "1985年の土地利用に置き換えて\n変化を見る。現代の観察記録\n（GBIF）と照合する", ic.check],
    ];
    steps.forEach(([head, body, icn], i) => {
      card(pres, s, xs[i], y, w, h, MIST);
      numCircle(pres, s, i + 1, xs[i] + 0.3, y + 0.3, 0.5);
      iconDot(s, icn, xs[i] + w - 1.0, y + 0.25, 0.7, TEAL);
      T(s, head, { x: xs[i] + 0.3, y: y + 1.05, w: w - 0.5, h: 0.5, fontSize: 21, bold: true, valign: "middle" });
      T(s, body, { x: xs[i] + 0.3, y: y + 1.7, w: w - 0.4, h: 1.35, fontSize: 14.5, lineSpacing: 23 });
      if (i < 2) arrow(pres, s, xs[i] + w + 0.12, y + h / 2 - 0.22, 0.42, 0.44, TEAL);
    });
    // 対象の4種類
    T(s, "対象は\n4種類の魚", { x: 0.6, y: 5.3, w: 1.9, h: 1.2, fontSize: 17, bold: true, color: TEAL, lineSpacing: 25, valign: "middle" });
    for (let i = 0; i < 4; i++) {
      const x = 2.6 + i * 2.55;
      card(pres, s, x, 5.3, 2.4, 1.2, WHITE, { lineColor: "C5D8DA", lineWidth: 1 });
      fish(s, i, x + 0.45, 5.42, 1.5);
      T(s, FISH[i], { x, y: 6.05, w: 2.4, h: 0.35, fontSize: 15, bold: true, align: "center", valign: "middle" });
    }
    s.addNotes(
      "【伝えること】研究は3段階。①お年寄りの記憶を集める、②1950年代の土地利用図や地形と結びつけて全国の分布を推定する、③1985年の土地利用に置き換えて変化を見るとともに、現代の観察記録（GBIF）と照合して確かめる。以降のスライドは、上端の「聞き取り→分布の推定→検証→まとめ」の順に進む。\n\n" +
        "対象はウナギ、アユ、タナゴ類、ナマズの4分類群。この4つが選ばれた理由は、この資料の作成時には原論文で確認できていない。\n\n" +
        CITE
    );
  }

  // ======================================================================
  // 6. 聞き取り①　地図にした
  // ======================================================================
  pres.addSection({ title: "聞き取り" });
  {
    const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "聞き取り" });
    tracker(pres, s, 1);
    s.addText("魚を見た記憶を、集落ごとに地図にした", { placeholder: "title" });
    T(s, [{ text: "833", options: { fontSize: 72, fontFace: "Arial" } }, { text: " 集落", options: { fontSize: 28 } }], { x: 0.6, y: 1.7, w: 5.2, h: 1.2, bold: true, color: TEAL, valign: "middle", lineSpacing: 86 });
    T(s, "北海道・沖縄を除く45都府県から回答", { x: 0.6, y: 2.95, w: 5.3, h: 0.4, fontSize: 16, color: MUTED });
    const st = ["「昭和30年ごろ、どんな魚を\n見ましたか」と尋ねる", "魚の絵を見せて、\n種類を確かめてもらう", "当時の集落名と結びつけて、\n地図の上に置く"];
    st.forEach((t, i) => {
      const y = 3.7 + i * 0.98;
      numCircle(pres, s, i + 1, 0.6, y + 0.08, 0.5);
      T(s, t, { x: 1.3, y, w: 4.6, h: 0.8, fontSize: 17, bold: i === 0, lineSpacing: 25, valign: "middle" });
    });
    card(pres, s, 6.3, 1.65, 6.43, 5.0, WHITE, { lineColor: "C5D8DA", lineWidth: 1 });
    T(s, "ウナギについての回答", { x: 6.3, y: 1.78, w: 6.43, h: 0.4, fontSize: 16, bold: true, align: "center", valign: "middle" });
    fitImage(s, "eel_survey.png", 532, 468, 6.5, 2.2, 6.03, 3.75, "ウナギについての集落ごとの回答を示した日本地図");
    const lg = [["いた", "181818"], ["いなかった", "DE0000"], ["不明", "0076BC"], ["無回答", "54AA32"]];
    let lx = 7.35;
    lg.forEach(([t, c]) => {
      s.addShape(pres.ShapeType.ellipse, { x: lx, y: 6.2, w: 0.16, h: 0.16, fill: { color: c }, line: { color: c, width: 0.5 } });
      T(s, t, { x: lx + 0.24, y: 6.1, w: 1.3, h: 0.36, fontSize: 13, valign: "middle" });
      lx += 0.55 + t.length * 0.2;
    });
    source(s, "出典　原論文 図2aを抜粋・日本語化、方法2.1.1および2.1.3");
    s.addNotes(ORIG_NOTES["2"]);
  }

  // ======================================================================
  // 7. 聞き取り②　「いた」の割合
  // ======================================================================
  {
    const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "聞き取り" });
    tracker(pres, s, 1);
    s.addText("「いた」という回答は、ウナギとナマズで約8割", { placeholder: "title" });
    T(s, "1950年代に「いた」と回答した割合", { x: 0.6, y: 1.7, w: 8, h: 0.4, fontSize: 16, color: MUTED });
    const cx = 3.05, cy = 2.2, cw = 5.6, ch = 4.2;
    const vals = [81.1, 54.4, 48.7, 81.4];
    s.addChart(pres.charts.BAR, [{ name: "「いた」と回答した割合（%）", labels: FISH, values: vals }], {
      x: cx, y: cy, w: cw, h: ch, barDir: "bar", barGapWidthPct: 55,
      chartColors: [TEAL, "8FB8C4", "8FB8C4", TEAL],
      layout: { x: 0.0, y: 0.02, w: 0.84, h: 0.96 },
      catAxisOrientation: "maxMin", catAxisHidden: true, catGridLine: { style: "none" },
      valAxisHidden: true, valAxisMinVal: 0, valAxisMaxVal: 100, valGridLine: { style: "none" },
      showLegend: false, showTitle: false,
      showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: '0.0"%"', dataLabelFontSize: 22, dataLabelFontBold: true, dataLabelColor: INK, dataLabelFontFace: "Arial",
      altText: "4種類の魚について「いた」と回答した割合の横棒グラフ。ウナギ81.1%、アユ54.4%、タナゴ類48.7%、ナマズ81.4%",
    });
    for (let i = 0; i < 4; i++) {
      const rowC = cy + ch * (0.02 + (0.96 * (i + 0.5)) / 4);
      fish(s, i, 0.6, rowC - 0.4 / FISH_RATIO * 1.0, 1.15);
      T(s, FISH[i], { x: 1.92, y: rowC - 0.25, w: 1.1, h: 0.5, fontSize: 16, bold: true, valign: "middle" });
    }
    card(pres, s, 9.0, 2.2, 3.73, 2.05, AMBERL);
    T(s, "タナゴ類は「不明」も", { x: 9.25, y: 2.38, w: 3.3, h: 0.4, fontSize: 15, bold: true });
    T(s, [{ text: "15.0", options: { fontSize: 44, fontFace: "Arial" } }, { text: " %", options: { fontSize: 22 } }], { x: 9.25, y: 2.8, w: 3.3, h: 0.85, bold: true, color: VERM, valign: "middle", lineSpacing: 54 });
    T(s, "4種類のなかで最も多い", { x: 9.25, y: 3.7, w: 3.3, h: 0.4, fontSize: 15 });
    card(pres, s, 9.0, 4.45, 3.73, 1.95, MIST);
    T(s, "読むときの注意", { x: 9.25, y: 4.62, w: 3.3, h: 0.35, fontSize: 14, bold: true, color: TEAL });
    T(s, "これは回答の割合。魚の数や、\n生息していた面積の割合を\n表すものではない", { x: 9.25, y: 5.02, w: 3.4, h: 1.25, fontSize: 14, lineSpacing: 22 });
    source(s, "出典　原論文 表1をグラフ化。割合の分母には「不明」と無回答も含む。");
    s.addNotes(ORIG_NOTES["3"]);
  }

  // ======================================================================
  // 8. 推定①　モデル
  // ======================================================================
  pres.addSection({ title: "分布の推定" });
  {
    const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "分布の推定" });
    tracker(pres, s, 2);
    s.addText("当時の分布を推定し、1985年の土地利用で再計算した", { placeholder: "title" });
    const my = 2.25, mw = 3.3, mh = 3.33;
    pill(pres, s, "1950年代", 0.6 + mw / 2 - 0.8, 1.75, 1.6, 0.38, AMBER, WHITE, 14);
    pill(pres, s, "1985年", 4.5 + mw / 2 - 0.8, 1.75, 1.6, 0.38, TEAL, WHITE, 14);
    s.addImage({ path: A("map50.png"), x: 0.6, y: my, w: mw, h: mh, altText: "1950年代の土地利用図" });
    s.addImage({ path: A("map85.png"), x: 4.5, y: my, w: mw, h: mh, altText: "1985年の土地利用図" });
    arrow(pres, s, 3.95, my + mh / 2 - 0.22, 0.5, 0.44, MUTED);
    T(s, "土地利用図の例", { x: 0.6, y: 5.85, w: 2.0, h: 0.4, fontSize: 13, color: MUTED, valign: "middle" });
    s.addShape(pres.ShapeType.rect, { x: 2.75, y: 5.95, w: 0.22, h: 0.2, fill: { color: "D7191C" }, line: { color: "D7191C", width: 0.5 } });
    T(s, "市街地", { x: 3.05, y: 5.85, w: 1.0, h: 0.4, fontSize: 13, valign: "middle" });
    s.addShape(pres.ShapeType.rect, { x: 4.15, y: 5.95, w: 0.22, h: 0.2, fill: { color: "F2D43D" }, line: { color: "C9AE22", width: 0.5 } });
    T(s, "水田", { x: 4.45, y: 5.85, w: 1.0, h: 0.4, fontSize: 13, valign: "middle" });

    const rx = 8.3, rw = 4.43;
    card(pres, s, rx, 1.75, rw, 2.5, AMBERL);
    numCircle(pres, s, 1, rx + 0.28, 1.98, 0.5, AMBER);
    T(s, "1950年代の分布を推定", { x: rx + 0.95, y: 1.98, w: rw - 1.1, h: 0.5, fontSize: 19, bold: true, valign: "middle" });
    T(s, "魚の有無（アンケート）と、\n集落の土地利用・標高・河口までの\n距離・集水面積との関係を\nモデルにした", { x: rx + 0.3, y: 2.65, w: rw - 0.45, h: 1.5, fontSize: 14, lineSpacing: 21 });
    card(pres, s, rx, 4.45, rw, 2.0, TEALL);
    numCircle(pres, s, 2, rx + 0.28, 4.68, 0.5, TEAL);
    T(s, "1985年の条件に置き換える", { x: rx + 0.95, y: 4.68, w: rw - 1.05, h: 0.5, fontSize: 19, bold: true, valign: "middle" });
    T(s, "同じモデルに1985年の土地利用を\n入力し、魚の出現確率を比べた", { x: rx + 0.3, y: 5.35, w: rw - 0.45, h: 0.95, fontSize: 14, lineSpacing: 21 });
    source(s, "出典　原論文 図1から地図を抜粋、方法2.1.4〜2.2");
    s.addNotes(ORIG_NOTES["4"]);
  }

  // ======================================================================
  // 9. 推定②　標高
  // ======================================================================
  {
    const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "分布の推定" });
    tracker(pres, s, 2);
    s.addText("4種類とも、低地で出現確率が高かった", { placeholder: "title" });
    T(s, "集落の平均標高と、モデルが推定した出現確率", { x: 0.6, y: 1.7, w: 10, h: 0.4, fontSize: 16, color: MUTED });
    const w = 2.9, gap = (12.13 - 4 * w) / 3, y = 2.25, h = 3.55;
    const px = [[404, 293], [400, 293], [404, 294], [400, 294]];
    for (let i = 0; i < 4; i++) {
      const x = 0.6 + i * (w + gap);
      card(pres, s, x, y, w, h, MIST);
      fish(s, i, x + 0.25, y + 0.22, 1.15);
      T(s, FISH[i], { x: x + 1.5, y: y + 0.17, w: 1.3, h: 0.5, fontSize: 18, bold: true, valign: "middle" });
      s.addShape(pres.ShapeType.rect, { x: x + 0.15, y: y + 0.85, w: w - 0.3, h: 2.05, fill: { color: WHITE }, line: { color: WHITE, width: 0.5 } });
      fitImage(s, `elev${i}.png`, px[i][0], px[i][1], x + 0.2, y + 0.9, w - 0.4, 1.95, FISH[i] + "の平均標高と出現確率の関係を示す応答曲線");
      T(s, "低い　←　標高　→　高い", { x, y: y + 3.02, w, h: 0.35, fontSize: 12, color: MUTED, align: "center", valign: "middle" });
    }
    T(s, "横軸は集落の平均標高（m）、縦軸は魚の出現確率（0〜1）。標高の高い端では曲線が急に変わり、ばらつきも見られる。", { x: 0.6, y: 6.05, w: 12.13, h: 0.5, fontSize: 14, valign: "middle" });
    source(s, "出典　原論文 図5a–dの「平均標高」を抜粋。曲線はモデルの反復計算を示す。");
    s.addNotes(ORIG_NOTES["5"]);
  }

  // ======================================================================
  // 10. 推定③　アユとナマズ
  // ======================================================================
  {
    const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "分布の推定" });
    tracker(pres, s, 2);
    s.addText("アユの適地は都市周辺で減り、ナマズの適地は広く残った", { placeholder: "title" });
    const colX = [2.15, 4.65, 7.15], cw = 2.35, rowY = [2.2, 4.3], rh = 2.0;
    card(pres, s, colX[2] - 0.05, 1.65, cw + 0.1, 4.75, WHITE, { r: 0.08, lineColor: VERM, lineWidth: 1.5 });
    pill(pres, s, "1950年代", colX[0] + 0.4, 1.75, 1.55, 0.34, AMBER, WHITE, 13);
    pill(pres, s, "1985年", colX[1] + 0.4, 1.75, 1.55, 0.34, TEAL, WHITE, 13);
    pill(pres, s, "出現確率の差", colX[2] + 0.3, 1.75, 1.75, 0.34, VERM, WHITE, 13);
    const imgs = [[["a50", 336, 308], ["a85", 336, 308], ["adif", 351, 308]], [["c50", 336, 331], ["c85", 336, 331], ["cdif", 351, 331]]];
    const who = [1, 3];
    imgs.forEach((row, r) => {
      fish(s, who[r], 0.6, rowY[r] + 0.55, 1.3);
      T(s, FISH[who[r]], { x: 0.6, y: rowY[r] + 1.1, w: 1.3, h: 0.4, fontSize: 17, bold: true, align: "center", valign: "middle" });
      row.forEach(([f, pw, ph], c) => fitImage(s, f + ".png", pw, ph, colX[c], rowY[r], cw, rh, `${FISH[who[r]]}の${["1950年代の出現確率", "1985年の出現確率", "出現確率の差"][c]}の地図`));
    });
    T(s, "左・中央：赤いほど出現確率が高い　　右：赤いほど確率の低下が大きい", { x: 2.15, y: 6.45, w: 7.4, h: 0.35, fontSize: 12, color: MUTED, valign: "middle" });
    const px = 9.95, pw = 2.78;
    card(pres, s, px, 2.2, pw, 2.0, MIST);
    T(s, "アユ", { x: px + 0.22, y: 2.35, w: pw - 0.4, h: 0.35, fontSize: 15, bold: true, color: VERM });
    T(s, "東京・大阪・名古屋\nなど大都市の周辺で\n出現確率が低下", { x: px + 0.22, y: 2.75, w: pw - 0.3, h: 1.35, fontSize: 14, lineSpacing: 22 });
    card(pres, s, px, 4.3, pw, 2.0, MIST);
    T(s, "ナマズ", { x: px + 0.22, y: 4.45, w: pw - 0.4, h: 0.35, fontSize: 15, bold: true, color: TEAL });
    T(s, "低下はゆるやかで、\n広い範囲に適地が\n残ると推定", { x: px + 0.22, y: 4.85, w: pw - 0.3, h: 1.35, fontSize: 14, lineSpacing: 22 });
    source(s, "出典　原論文 図3b・d。図中の地図を抜粋し、日本語の見出しと凡例を付した。");
    s.addNotes(ORIG_NOTES["6"]);
  }

  // ======================================================================
  // 11. 推定④　アユと土地利用
  // ======================================================================
  {
    const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "分布の推定" });
    tracker(pres, s, 2);
    s.addText("アユの出現確率が下がった集落では、水田が減った", { placeholder: "title" });
    const fx = 0.6, fy = 1.75, fw = 7.1, fh = fw * 671 / 1018;
    s.addImage({ path: A("ayu_land.png"), x: fx, y: fy, w: fw, h: fh, altText: "アユの推定出現確率が低下した集落での土地利用割合の変化を示す横棒グラフ" });
    const P = (u, v) => [fx + fw * u, fy + fh * v];
    // 図中の日本語ラベル
    let [bx, by] = P(0.69, 0.24);
    pill(pres, s, "市街地（Urban）", bx, by, 1.9, 0.36, "3F78B5", WHITE, 12.5);
    s.addShape(pres.ShapeType.line, { x: bx + 0.95, y: fy + fh * 0.105, w: 0, h: by - (fy + fh * 0.105), line: { color: "3F78B5", width: 1.5, beginArrowType: "triangle" } });
    [bx, by] = P(0.335, 0.5);
    pill(pres, s, "水田（Paddy）", bx, by, 1.75, 0.36, VERM, WHITE, 12.5);
    s.addShape(pres.ShapeType.line, { x: bx + 1.4, y: by + 0.36, w: 0, h: fy + fh * 0.765 - (by + 0.36), line: { color: VERM, width: 1.5, endArrowType: "triangle" } });
    T(s, "青＝面積割合が増加　　赤＝減少　　横軸は面積割合の変化（パーセントポイント）", { x: fx, y: fy + fh + 0.05, w: fw, h: 0.35, fontSize: 12, color: MUTED, valign: "middle" });

    const rx = 8.1, rw = 4.63;
    card(pres, s, rx, 1.75, rw, 1.45, "E3EDF7");
    T(s, "市街地", { x: rx + 0.3, y: 1.75, w: 1.5, h: 1.45, fontSize: 19, bold: true, valign: "middle" });
    T(s, [{ text: "約 ", options: { fontSize: 18 } }, { text: "+34", options: { fontSize: 42, fontFace: "Arial" } }, { text: " ポイント", options: { fontSize: 15 } }], { x: rx + 1.5, y: 1.75, w: rw - 1.6, h: 1.45, bold: true, color: "2F67A5", valign: "middle", lineSpacing: 50 });
    card(pres, s, rx, 3.4, rw, 1.45, VERML);
    T(s, "水田", { x: rx + 0.3, y: 3.4, w: 1.5, h: 1.45, fontSize: 19, bold: true, valign: "middle" });
    T(s, [{ text: "約 ", options: { fontSize: 18 } }, { text: "−25", options: { fontSize: 42, fontFace: "Arial" } }, { text: " ポイント", options: { fontSize: 15 } }], { x: rx + 1.5, y: 3.4, w: rw - 1.6, h: 1.45, bold: true, color: VERM, valign: "middle", lineSpacing: 50 });
    T(s, "アユの推定出現確率が10%を超えて\n低下した集落について、1950年代から\n1985年の土地利用割合の変化を\n平均した。", { x: rx + 0.1, y: 5.05, w: rw - 0.1, h: 1.5, fontSize: 14, lineSpacing: 21 });
    source(s, "出典　原論文 図6bを抜粋。数値は棒グラフから読み取った概数。");
    s.addNotes(ORIG_NOTES["7"]);
  }

  // ======================================================================
  // 12. 検証①　GBIF
  // ======================================================================
  pres.addSection({ title: "検証" });
  {
    const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "検証" });
    tracker(pres, s, 3);
    s.addText("GBIFの観察記録で、推定した分布を検証した", { placeholder: "title" });
    const y = 1.75, h = 4.05, w = 5.45;
    const xs = [0.6, 7.28];
    const heads = ["1985年の土地利用から推定", "GBIFに集まった現代の観察記録"];
    const caps = ["赤いほど推定出現確率が高い", "黒＝確認あり　赤＝確認なし"];
    const im = [["eel_85_for_validation.png", 349, 304, "1985年の土地利用から推定したウナギの出現確率の地図"], ["eel_gbif.png", 521, 468, "GBIFに登録されたウナギの現代の観察記録の地図"]];
    xs.forEach((x, i) => {
      card(pres, s, x, y, w, h, WHITE, { lineColor: "C5D8DA", lineWidth: 1 });
      T(s, heads[i], { x, y: y + 0.15, w, h: 0.45, fontSize: 18, bold: true, color: i === 0 ? TEAL : INK, align: "center", valign: "middle" });
      fitImage(s, im[i][0], im[i][1], im[i][2], x + 0.3, y + 0.7, w - 0.6, 2.8, im[i][3]);
      T(s, caps[i], { x, y: y + 3.55, w, h: 0.38, fontSize: 13, color: MUTED, align: "center", valign: "middle" });
    });
    pill(pres, s, "ウナギの例", 6.07, y + 0.75, 1.19, 0.32, AMBER, WHITE, 12);
    s.addImage({ data: ic.compare, x: 6.24, y: y + 1.55, w: 0.85, h: 0.85 });
    T(s, "照合", { x: 6.05, y: y + 2.4, w: 1.23, h: 0.35, fontSize: 14, bold: true, color: TEAL, align: "center" });
    card(pres, s, 0.6, 5.98, 12.13, 0.72, MIST);
    T(s, "GBIF＝地球規模生物多様性情報機構。観察地点の土地利用をそろえて、推定値と実際の記録を照合した。", { x: 0.85, y: 5.98, w: 11.7, h: 0.72, fontSize: 15, bold: true, valign: "middle" });
    source(s, "出典　原論文 図3a・図2aを抜粋、方法2.1.2および2.2");
    s.addNotes(ORIG_NOTES["8"]);
  }

  // ======================================================================
  // 13. 検証②　AUC
  // ======================================================================
  {
    const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "検証" });
    tracker(pres, s, 3);
    s.addText("GBIF記録との照合では、アユの判別力が最も高い", { placeholder: "title" });
    T(s, "在・不在を区別する力（AUC）", { x: 0.6, y: 1.7, w: 5, h: 0.4, fontSize: 16, color: MUTED });
    // 凡例
    s.addShape(pres.ShapeType.rect, { x: 4.3, y: 1.8, w: 0.24, h: 0.2, fill: { color: TEAL }, line: { color: TEAL, width: 0.5 } });
    T(s, "1950年代の回答", { x: 4.62, y: 1.7, w: 1.9, h: 0.4, fontSize: 13, valign: "middle" });
    s.addShape(pres.ShapeType.rect, { x: 6.45, y: 1.8, w: 0.24, h: 0.2, fill: { color: AMBER }, line: { color: AMBER, width: 0.5 } });
    T(s, "1985年の推定と現代のGBIF記録", { x: 6.77, y: 1.7, w: 3.3, h: 0.4, fontSize: 13, valign: "middle" });
    const cx = 0.6, cy = 2.2, cw = 8.2, ch = 3.75;
    const L = { x: 0.07, y: 0.07, w: 0.91, h: 0.88 };
    s.addChart(
      pres.charts.BAR,
      [
        { name: "1950年代の回答", labels: FISH, values: [0.74, 0.75, 0.79, 0.83] },
        { name: "1985年の推定と現代のGBIF記録", labels: FISH, values: [0.51, 0.74, 0.3, 0.5] },
      ],
      {
        x: cx, y: cy, w: cw, h: ch, barDir: "col", barGrouping: "clustered", barGapWidthPct: 70,
        chartColors: [TEAL, AMBER], layout: L,
        catAxisLabelFontSize: 1, catAxisLabelColor: WHITE, catAxisLineShow: true, catGridLine: { style: "none" }, catAxisLabelPos: "low",
        valAxisMinVal: 0, valAxisMaxVal: 1, valAxisMajorUnit: 0.5, valAxisLabelFormatCode: "0.0", valAxisLabelFontSize: 13, valAxisLabelColor: MUTED, valAxisLabelFontFace: "Arial", valAxisLineShow: false,
        valGridLine: { color: "9DB2B6", size: 1 },
        showLegend: false, showTitle: false,
        showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "0.00", dataLabelFontSize: 16, dataLabelFontBold: true, dataLabelColor: INK, dataLabelFontFace: "Arial",
        altText: "4種類の魚のAUCの縦棒グラフ。1950年代の回答による評価はウナギ0.74、アユ0.75、タナゴ類0.79、ナマズ0.83。現代のGBIF記録との照合はウナギ0.51、アユ0.74、タナゴ類0.30、ナマズ0.50",
      }
    );
    for (let i = 0; i < 4; i++) {
      const c = cx + cw * (L.x + (L.w * (i + 0.5)) / 4);
      fish(s, i, c - 0.45, cy + ch * 0.95 + 0.12, 0.9);
      T(s, FISH[i], { x: c - 0.9, y: cy + ch * 0.95 + 0.5, w: 1.8, h: 0.36, fontSize: 15, bold: true, align: "center", valign: "middle" });
    }
    const rx = 9.2, rw = 3.53;
    card(pres, s, rx, 2.2, rw, 2.0, MIST);
    T(s, "AUCの読み方", { x: rx + 0.25, y: 2.35, w: rw - 0.4, h: 0.35, fontSize: 14, bold: true, color: TEAL });
    T(s, "1に近いほど、よく区別\nできる。0.5は無作為に\n順位をつけた場合の目安", { x: rx + 0.25, y: 2.75, w: rw - 0.3, h: 1.35, fontSize: 14, lineSpacing: 22 });
    card(pres, s, rx, 4.4, rw, 2.05, AMBERL);
    T(s, "読むときの注意", { x: rx + 0.25, y: 4.55, w: rw - 0.4, h: 0.35, fontSize: 14, bold: true, color: VERM });
    T(s, "2つの評価は期間もデータも\n違う。差を、魚の減少率とは\n解釈しない", { x: rx + 0.25, y: 4.95, w: rw - 0.3, h: 1.4, fontSize: 14, lineSpacing: 22 });
    source(s, "出典　原論文 表2・3のAUCを抜粋。現代の記録との比較には重み付けなしの値を使用。");
    s.addNotes(ORIG_NOTES["9"]);
  }

  // ======================================================================
  // 14. まとめ
  // ======================================================================
  pres.addSection({ title: "まとめ" });
  {
    const s = pres.addSlide({ masterName: "DARK", sectionTitle: "まとめ" });
    T(s, "まとめ", { x: 0.7, y: 0.55, w: 3, h: 0.35, fontSize: 14, bold: true, color: AMBER });
    T(s, "1950年代の分布は、今の川を見直す手がかりになる", { x: 0.7, y: 0.95, w: 12, h: 0.85, fontSize: 32, bold: true, color: WHITE, valign: "middle", lineSpacing: 44 });
    const xs = [0.7, 4.8, 8.9], w = 3.75, y = 2.2, h = 3.45;
    const cols = [
      ["分かったこと", "お年寄りの記憶と古地図から、\n1950年代の4種類の魚の分布を\n全国で推定できた。\n4種類とも、低地で出現確率が\n高かった。", ic.search],
      ["活かし方", "かつて魚がいた低地で、\n水田・水路・川のつながりが\n今も保たれているかを\n検討できる。", ic.water],
      ["これからの課題", "現地の記録と突き合わせ、\nダムによる分断や水温など、\n土地利用以外の要因も\n確かめたい。", ic.fishIcon],
    ];
    cols.forEach(([head, body, icn], i) => {
      card(pres, s, xs[i], y, w, h, DARK2);
      iconDot(s, icn, xs[i] + 0.3, y + 0.3, 0.62, TEAL);
      T(s, head, { x: xs[i] + 1.1, y: y + 0.3, w: w - 1.3, h: 0.62, fontSize: 20, bold: true, color: AMBER, valign: "middle" });
      T(s, body, { x: xs[i] + 0.3, y: y + 1.15, w: w - 0.4, h: 2.2, fontSize: 15, color: WHITE, lineSpacing: 27 });
    });
    T(s, "Ogawa et al. (2026). Historical data to recover the distribution of freshwater fishes across 1950s Japan.\nBiological Conservation 313, 111644.   DOI  10.1016/j.biocon.2025.111644", { x: 0.7, y: 6.1, w: 11, h: 0.75, fontSize: 11.5, color: "9DBFC4", lineSpacing: 18 });
    s.addNotes("「分かったこと」は、スライド5・9・13の内容（分布の推定、低地での高い出現確率）をまとめたもの。\n\n" + ORIG_NOTES["10"]);
  }

  // ======================================================================
  // 15. GBIF 記事
  // ======================================================================
  {
    const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "まとめ" });
    tracker(pres, s, 4);
    s.addText("GBIFがこの研究をデータ活用事例として紹介", { placeholder: "title" });
    const URL = "https://www.gbif.org/data-use/39tjrzQTj4F9qqLUtMAX5a/reconstructing-freshwater-ecosystem-change-in-japan-through-local-stories";
    card(pres, s, 0.6, 1.75, 7.9, 4.4, MIST);
    T(s, "2026年5月13日　地球規模生物多様性情報機構（GBIF）", { x: 0.95, y: 2.0, w: 7.3, h: 0.4, fontSize: 14, bold: true, color: TEAL });
    T(s, "Reconstructing freshwater ecosystem\nchange in Japan through local stories", { x: 0.95, y: 2.55, w: 7.3, h: 1.2, fontSize: 24, bold: true, fontFace: "Arial", lineSpacing: 34 });
    T(s, "記事では、農村で魚を捕った人々の記憶を、\n古地図や現代の観察記録と結びつけた手法を紹介。\n現在の調査だけでは捉えにくい変化に光を当てた。", { x: 0.95, y: 4.05, w: 7.3, h: 1.7, fontSize: 17, lineSpacing: 30 });
    card(pres, s, 9.0, 1.75, 3.73, 4.4, WHITE, { lineColor: "C5D8DA", lineWidth: 1 });
    s.addImage({ path: A("gbif_article_qr.png"), x: 9.0 + (3.73 - 2.7) / 2, y: 2.1, w: 2.7, h: 2.7, altText: "GBIF公式記事へのQRコード", hyperlink: { url: URL } });
    s.addText([{ text: "GBIF公式記事を開く", options: { hyperlink: { url: URL, tooltip: "GBIF公式記事" } } }], { x: 9.0, y: 5.1, w: 3.73, h: 0.45, fontFace: FONT, fontSize: 16, bold: true, color: TEAL, align: "center", valign: "middle", margin: 0, isTextBox: true, underline: { style: "sng" } });
    T(s, "QRコードとリンクは同じ記事", { x: 9.0, y: 5.6, w: 3.73, h: 0.35, fontSize: 12, color: MUTED, align: "center", valign: "middle" });
    s.addNotes(ORIG_NOTES["11"]);
  }

  await pres.writeFile({ fileName: OUT });

  // 後処理：テーマの日本語フォントを Meiryo にし、ZIP 内のフォルダ項目を取り除く
  const JSZip = require("jszip");
  const zip = await JSZip.loadAsync(fs.readFileSync(OUT));
  const themePath = "ppt/theme/theme1.xml";
  let theme = await zip.file(themePath).async("string");
  theme = theme.replace(/<a:ea typeface=""\/>/g, `<a:ea typeface="${FONT}"/>`);
  theme = theme.replace(/<a:font script="Jpan" typeface="[^"]*"\/>/g, `<a:font script="Jpan" typeface="${FONT}"/>`);
  zip.file(themePath, theme);
  const out = new JSZip();
  for (const n of Object.keys(zip.files)) if (!zip.files[n].dir) out.file(n, await zip.file(n).async("nodebuffer"), { createFolders: false });
  fs.writeFileSync(OUT, await out.generateAsync({ type: "nodebuffer", compression: "DEFLATE" }));
  console.log("wrote", OUT);
})();
