// 先端研究紹介スライド（1枚）：「炭化」の再発見 — バイオ炭で炭素を土に貯める
// 実行: node RegionEnvPlan/scripts/build_biochar_slide.js  （リポジトリ直下から）
// 既存スライド「有機性資源の利活用」の配色（生成り地・深緑・茶）に合わせている。
const path = require("path");
const pptxgen = require("pptxgenjs");
const { applyTheme } = require(process.env.PPTX_SKILL_DIR
  ? path.join(process.env.PPTX_SKILL_DIR, "scripts/apply_theme.js")
  : "./apply_theme.js");

const OUT = path.join(__dirname, "../materials/slides/有機性資源の利活用/先端研究_バイオ炭.pptx");

const THEME = {
  name: "OrganicResources",
  headFontFace: "Yu Gothic",
  bodyFontFace: "Yu Gothic",
  colors: {
    dk1: "2B2B2B", lt1: "F9F7F1", dk2: "1F4D2E", lt2: "E2ECDD",
    accent1: "1F4D2E", accent2: "8A4B1F", accent3: "F3E7DA",
    accent4: "5B7F63", accent5: "C9C5B8", accent6: "6B6B6B",
    hlink: "1F4D2E", folHlink: "5B7F63",
  },
};

(async () => {
  const pres = new pptxgen();
  pres.layout = "LAYOUT_WIDE"; // 13.33 x 7.5 in
  pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
  pres.title = "先端研究の紹介：バイオ炭";
  const C = pres.SchemeColor;

  pres.defineSlideMaster({
    title: "TITLE_ONLY",
    background: { color: C.background1 },
    objects: [
      { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.78, w: 12.1, h: 0.8,
          fontSize: 34, bold: true, color: C.text2, align: "left", valign: "middle", margin: 0 }, text: "" } },
    ],
  });

  const s = pres.addSlide({ masterName: "TITLE_ONLY" });

  // 見出し上の小見出し
  s.addText("研究の最前線", { x: 0.6, y: 0.42, w: 6, h: 0.34, fontSize: 14, bold: true,
    color: C.text2, margin: 0, isTextBox: true, objectName: "kicker" });
  s.addText("「炭化」の再発見：バイオ炭で炭素を土に貯める", { placeholder: "title" });

  s.addText("表5.2の「炭化」は、燃料・土づくりの技術から、気候変動対策の技術へ意味が広がった。", {
    x: 0.6, y: 1.66, w: 12.1, h: 0.42, fontSize: 16, color: C.text1, margin: 0, isTextBox: true, objectName: "lead" });

  // ── 流れ図（左） ─────────────────────────────
  const chipY = 2.4, chipH = 0.78;
  const chips = [
    { x: 0.6, w: 2.35, t: "もみ殻・竹・\n剪定枝など" },
    { x: 3.4, w: 2.55, t: "炭化\n350℃超・酸素を絞る" },
    { x: 6.4, w: 2.35, t: "バイオ炭を\n農地に入れる" },
  ];
  chips.forEach((c, i) => {
    s.addText(c.t, { shape: pres.ShapeType.rect, x: c.x, y: chipY, w: c.w, h: chipH,
      fill: { color: C.background2 }, fontSize: 15, bold: true, color: C.text2,
      align: "center", valign: "middle", margin: 0.04, objectName: "flow" + (i + 1) });
    if (i < chips.length - 1) {
      s.addText("→", { x: c.x + c.w, y: chipY, w: chips[i + 1].x - (c.x + c.w), h: chipH,
        fontSize: 18, color: C.text2, align: "center", valign: "middle", margin: 0, isTextBox: true,
        objectName: "arrow" + (i + 1) });
    }
  });
  s.addText([
    { text: "植物が光合成で吸ったCO₂の炭素を、分解されにくい形に変えて土に残す。", options: { breakLine: true } },
    { text: "燃やす・腐らせる場合は、炭素の大半がCO₂として大気に戻る。" },
  ], { x: 0.6, y: 3.36, w: 8.2, h: 0.84, fontSize: 14, color: C.text1, margin: 0, isTextBox: true,
       paraSpaceAfter: 4, valign: "top", objectName: "flowCaption" });

  // ── 数値の強調（右） ─────────────────────────
  s.addShape(pres.ShapeType.rect, { x: 9.3, y: 2.4, w: 3.4, h: 1.8, fill: { color: C.accent3 }, objectName: "statCard" });
  s.addText("89%", { x: 9.3, y: 2.46, w: 3.4, h: 0.95, fontSize: 54, bold: true, color: C.accent2,
    align: "center", valign: "middle", margin: 0, isTextBox: true, objectName: "statValue" });
  s.addText("木炭の炭素が100年後も\n土に残る割合（算定用の既定値）", { x: 9.4, y: 3.42, w: 3.2, h: 0.68,
    fontSize: 13, color: C.text1, align: "center", valign: "middle", margin: 0, isTextBox: true, objectName: "statLabel" });

  // ── いま進んでいること（3枚のカード） ─────────
  s.addText("いま進んでいること", { x: 0.6, y: 4.42, w: 6, h: 0.4, fontSize: 20, bold: true,
    color: C.accent2, margin: 0, isTextBox: true, objectName: "sectionHead" });

  const cards = [
    { k: "測る", h: "算定を国際ルールに",
      b: "IPCCの2019年改良ガイドラインが算定方法を示した。日本の温室効果ガスの算定にも採用。" },
    { k: "取引する", h: "炭素をクレジットに",
      b: "J-クレジット制度に「バイオ炭の農地施用」の方法論（2020年9月策定）。売れば農家の収入になる。" },
    { k: "高める", h: "高機能バイオ炭",
      b: "有用な微生物を組み合わせ、収量向上と炭素貯留の両立をねらう。全国の圃場で実証が進む。" },
  ];
  const cw = 3.84, gap = 0.29, cy = 4.92, ch = 1.68;
  cards.forEach((c, i) => {
    const x = 0.6 + i * (cw + gap);
    s.addShape(pres.ShapeType.rect, { x, y: cy, w: cw, h: ch, fill: { color: C.background2 }, objectName: "card" + (i + 1) });
    s.addText(c.k, { shape: pres.ShapeType.ellipse, x: x + 0.18, y: cy + 0.16, w: 1.2, h: 0.42,
      fill: { color: C.text2 }, fontSize: 13, bold: true, color: C.background1, align: "center", valign: "middle",
      margin: 0, objectName: "cardTag" + (i + 1) });
    s.addText(c.h, { x: x + 1.5, y: cy + 0.16, w: cw - 1.62, h: 0.42, fontSize: 16, bold: true, color: C.text2,
      valign: "middle", margin: 0, isTextBox: true, objectName: "cardHead" + (i + 1) });
    s.addText(c.b, { x: x + 0.18, y: cy + 0.7, w: cw - 0.36, h: 0.92, fontSize: 14, color: C.text1,
      valign: "top", margin: 0, isTextBox: true, objectName: "cardBody" + (i + 1) });
  });

  s.addText("出典：IPCC (2019) 2019 Refinement to the 2006 IPCC Guidelines, Vol.4 Ch.2 Appendix 4\nJ-クレジット制度 方法論 AG-004／環境省 温室効果ガス排出量算定方法の資料／NEDO グリーンイノベーション基金事業の資料", {
    x: 0.6, y: 6.74, w: 12.1, h: 0.44, fontSize: 10, color: C.accent6, margin: 0, valign: "top", isTextBox: true, objectName: "source" });

  s.addNotes([
    "【ねらい】表5.2の「炭化」の行が、いま研究と制度の最前線になっていることを1枚で示す。",
    "【話す順】(1) 表では炭化の産物は木炭・くん炭で、燃料や土づくりの資材だった。(2) 炭にすると炭素が分解されにくくなる。植物が吸ったCO₂を土に長く留められる。(3) 木炭の既定値は100年後の残存率0.89。もみ殻くん炭など、原料や焼く温度で値は変わる。(4) 測る・取引する・高めるの3方向で動いている。",
    "【注意】バイオ炭は養分を多く含む肥料ではない。1枚目の「養分の循環」とは別に、「炭素を貯める」という新しい物差しが加わった、と区別して話す。",
    "【確認状況】89%（0.89）は農研機構の資料の検索要約で確認。IPCC原典の表4A.2は今回直接読めていない。高機能バイオ炭の数値目標と実証結果は未確認のため、スライドには載せていない。",
  ].join("\n"));

  await pres.writeFile({ fileName: OUT });
  await applyTheme(OUT, THEME);
  console.log("wrote", OUT);
})();
