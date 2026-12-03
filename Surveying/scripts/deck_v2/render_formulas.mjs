import { createHash, randomUUID } from 'node:crypto';
import { access, mkdir, readFile, readdir, rename, rm, writeFile } from 'node:fs/promises';
import { createRequire } from 'node:module';
import os from 'node:os';
import path from 'node:path';
import { parseArgs } from 'node:util';

const MATHJAX_MODULES = process.env.DECK_V2_NODE_MODULES_MATHJAX ||
  path.join(os.homedir(), 'AppData/Local/npm-cache/_npx/2f4ce326162343e3/node_modules');
const SHARP_MODULES = process.env.DECK_V2_NODE_MODULES_SHARP ||
  path.join(os.homedir(), '.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules');
const PX_PER_EX = 60;
const PAD = 4;
const INK = '#1F2933';

const requireMath = createRequire(path.resolve(MATHJAX_MODULES, '../package.json'));
const math = (file) => requireMath(path.resolve(MATHJAX_MODULES, 'mathjax-full/js', file));
const { mathjax } = math('mathjax.js');
const { TeX } = math('input/tex.js');
const { SVG } = math('output/svg.js');
const { liteAdaptor } = math('adaptors/liteAdaptor.js');
const { RegisterHTMLHandler } = math('handlers/html.js');
for (const name of ['ams/Ams', 'color/Color', 'configmacros/ConfigMacros']) {
  math('input/tex/' + name + 'Configuration.js');
}
const requireSharp = createRequire(path.resolve(SHARP_MODULES, '../package.json'));
const sharp = requireSharp(path.resolve(SHARP_MODULES, 'sharp'));

const adaptor = liteAdaptor();
RegisterHTMLHandler(adaptor);
// 引数を持つマクロ内の ## は、展開後に色コードの # になる。
const macros = {
  kn: ['\\textcolor{##0B5FA5}{#1}', 1],
  tg: ['\\textcolor{##D9480F}{#1}', 1],
  lv: ['\\textcolor{##2B8A3E}{#1}', 1],
  er: ['\\textcolor{##C2255C}{#1}', 1],
  BS: '\\kn{\\mathrm{BS}}', FS: '\\tg{\\mathrm{FS}}',
  IS: '\\tg{\\mathrm{IS}}', HI: '\\lv{\\mathrm{HI}}',
  U: ['\\,\\mathrm{#1}', 1],
};
const doc = mathjax.document('', {
  InputJax: new TeX({ packages: ['base', 'ams', 'color', 'configmacros'], macros }),
  OutputJax: new SVG({ fontCache: 'local' }),
});

function collect(value, file, equations) {
  if (!value || typeof value !== 'object') return;
  for (const [key, child] of Object.entries(value)) {
    if (key === 'tex' && typeof child === 'string') {
      if (!equations.has(child)) equations.set(child, new Set());
      equations.get(child).add(file);
    } else {
      collect(child, file, equations);
    }
  }
}

// 塗りの薄い画素や単独の細線も含め、アルファ値だけで描画範囲を決める。
function inkBounds(data, width, height) {
  let left = width, top = height, right = -1, bottom = -1;
  for (let y = 0; y < height; y++) {
    for (let x = 0; x < width; x++) {
      if (data[y * width + x] === 0) continue;
      left = Math.min(left, x);
      right = Math.max(right, x);
      top = Math.min(top, y);
      bottom = Math.max(bottom, y);
    }
  }
  if (right < 0) return { left: 0, top: 0, width: 1, height: 1 };
  return { left, top, width: right - left + 1, height: bottom - top + 1 };
}

async function render(tex) {
  const svg = adaptor.firstChild(doc.convert(tex, { display: true }));
  const error = adaptor.tags(svg, 'g').find(g => adaptor.getAttribute(g, 'data-mml-node') === 'merror');
  if (error) throw new Error(adaptor.getAttribute(error, 'data-mjx-error') || 'MathJax merror');
  const [x, y, w, h] = adaptor.getAttribute(svg, 'viewBox').split(/\s+/).map(Number);
  const ex = parseFloat(adaptor.getAttribute(svg, 'width'));
  const heightEx = parseFloat(adaptor.getAttribute(svg, 'height'));
  // 斜体などの張り出しを拾うため、元の viewBox の外にも一時的な余白をとる。
  const units = w > 0 && ex > 0 ? w / (ex * PX_PER_EX)
    : h > 0 && heightEx > 0 ? h / (heightEx * PX_PER_EX) : 442 / PX_PER_EX;
  const guard = PX_PER_EX;
  const ox = x - guard * units, oy = y - guard * units;
  function viewport(left, top, width, height) {
    adaptor.setAttribute(svg, 'viewBox', [left, top, width * units, height * units].join(' '));
    adaptor.setAttribute(svg, 'width', String(width));
    adaptor.setAttribute(svg, 'height', String(height));
  }
  adaptor.setAttribute(svg, 'color', INK);
  viewport(ox, oy, Math.ceil(w / units) + 2 * guard, Math.ceil(h / units) + 2 * guard);
  const vector = Buffer.from(adaptor.outerHTML(svg));
  const { data, info } = await sharp(vector).ensureAlpha().extractChannel('alpha').raw().toBuffer({ resolveWithObject: true });
  const rect = inkBounds(data, info.width, info.height);
  const png = await sharp(vector).extract(rect).extend({
    top: PAD, bottom: PAD, left: PAD, right: PAD, background: '#00000000',
  }).png().toBuffer({ resolveWithObject: true });
  viewport(ox + (rect.left - PAD) * units, oy + (rect.top - PAD) * units, png.info.width, png.info.height);
  return { svg: adaptor.outerHTML(svg), png };
}

// 完成したファイル単位で置き換え、中断時にも途中までの JSON や画像を残さない。
async function publish(file, content) {
  const part = file + '.' + randomUUID() + '.tmp';
  try {
    await writeFile(part, content);
    await rename(part, file);
  } finally {
    await rm(part, { force: true });
  }
}

async function main() {
  const { values } = parseArgs({ options: { deck: { type: 'string' }, force: { type: 'boolean' } } });
  if (!values.deck) throw new Error('使い方: node render_formulas.mjs --deck <デッキ> [--force]');
  const dir = path.join(values.deck, 'spec/slides');
  const dest = path.join(values.deck, 'assets/formulas');
  const files = (await readdir(dir)).filter(f => f.endsWith('.json')).sort();
  const equations = new Map();
  let errors = 0, drawn = 0, cached = 0;
  for (const file of files) {
    try {
      collect(JSON.parse((await readFile(path.join(dir, file), 'utf8')).replace(/^\uFEFF/, '')), file, equations);
    } catch (e) {
      console.error(file, e.message);
      errors++;
    }
  }
  await mkdir(dest, { recursive: true });
  const manifestFile = path.join(dest, 'manifest.json');
  let previous = {};
  try {
    previous = JSON.parse(await readFile(manifestFile, 'utf8'));
  } catch (e) {
    if (e.code !== 'ENOENT') throw e;
  }
  const manifest = {};
  for (const [tex, sources] of equations) {
    const hash = createHash('sha1').update(tex, 'utf8').digest('hex').slice(0, 16);
    const file = hash + '.png';
    const pngPath = path.join(dest, file), svgPath = path.join(dest, hash + '.svg');
    const entry = previous[hash];
    try {
      if (!values.force && entry?.tex === tex && entry.file === file && entry.px_per_ex === PX_PER_EX &&
          entry.width_ex > 0 && entry.height_ex > 0 &&
          await access(pngPath).then(() => true, () => false) && await access(svgPath).then(() => true, () => false)) {
        manifest[hash] = entry;
        cached++;
        continue;
      }
      const { svg, png } = await render(tex);
      await publish(svgPath, svg);
      await publish(pngPath, png.data);
      manifest[hash] = { tex, file, width_ex: png.info.width / PX_PER_EX,
        height_ex: png.info.height / PX_PER_EX, px_per_ex: PX_PER_EX };
      drawn++;
    } catch (e) {
      console.error([...sources].join(', ') + ': ' + tex + '\n  ' + e.message);
      errors++;
    }
  }
  await publish(manifestFile, JSON.stringify(manifest, null, 2) + '\n');
  console.log('仕様 ' + files.length + ' 枚、式 ' + equations.size + ' 種、描画 ' + drawn +
    '、キャッシュ ' + cached + '、エラー ' + errors);
  if (errors) process.exitCode = 1;
}
main().catch(e => { console.error(e.message); process.exitCode = 1; });
