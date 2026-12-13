// Listar alla svenska textnycklar som spelet skickar genom t() och vilka som saknas i js/i18n-en.js.
//   node tools/i18n-lista.mjs [--saknas] [--var]
// --saknas skriver ut de saknade nycklarna som en mall att klistra in, --var visar var varje nyckel står.
// Nycklarna kommer från två håll:
//   1. direkta anrop t('…') i js/*.js
//   2. datatabeller vars strängar når t() via en variabel: RULES och TUTORIAL (texts.js), PRODUCTS (kop.js),
//      ROOMS (state.js), DAILY_TEXTS (notify.js), verktygsraden i play.js och sakerna i rummen
//      (assets/manifest-a.json, rooms.*.items[].sv – house.js gör t(it.sv)).
// Spelarnamnen (namn.js) och «Fler spel» (more.js) har egna sv/en-listor och går inte genom t().
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const rd = (f) => fs.readFileSync(path.join(ROOT, f), 'utf8');
const unq = (s) => s.replace(/\\(['"\\])/g, '$1').replace(/\\n/g, '\n');
export const jsFiles = () => fs.readdirSync(path.join(ROOT, 'js')).filter((f) => f.endsWith('.js') && !f.startsWith('i18n') && f !== 'banor.js').map((f) => 'js/' + f);
const lineOf = (src, ix) => src.slice(0, ix).split('\n').length;

// → Map(nyckel → ['fil:rad', …])
export async function collectKeys() {
  const keys = new Map();
  const add = (k, where) => { if (typeof k !== 'string' || !k) return; if (!keys.has(k)) keys.set(k, []); if (where && !keys.get(k).includes(where)) keys.get(k).push(where); };
  // var en sträng står i en fil (första träffen), för datatabellerna
  const find = (f, s) => { const src = rd(f); const esc = s.replace(/\\/g, '\\\\').replace(/'/g, "\\'"); let ix = src.indexOf("'" + esc + "'"); if (ix < 0) ix = src.indexOf(JSON.stringify(s)); return ix < 0 ? f : f + ':' + lineOf(src, ix); };

  // 1. direkta anrop
  for (const f of jsFiles()) {
    const src = rd(f);
    for (const m of src.matchAll(/(?<![\w.$])t\(\s*(['"])((?:(?!\1)[^\\\n]|\\.)*)\1/g)) add(unq(m[2]), f + ':' + lineOf(src, m.index));
  }
  // 2a. texts.js (inga beroenden, kan läsas in direkt)
  const T = await import(pathToFileURL(path.join(ROOT, 'js/texts.js')).href);
  for (const r of Object.values(T.RULES)) for (const s of [r.name, r.short, r.where, ...(r.rule || [])]) add(s, find('js/texts.js', s));
  for (const steps of Object.values(T.TUTORIAL)) for (const st of steps) add(st.s, find('js/texts.js', st.s));
  // 2b. tabeller i filer som behöver webbläsaren: läs strängarna ur källkoden
  const grab = (f, re, block = null) => {
    let src = rd(f), off = 0;
    if (block) { const m = block.exec(src); if (!m) throw new Error(`${f}: hittar inte ${block}`); off = m.index; src = m[0]; }
    let n = 0;
    for (const m of src.matchAll(re)) { add(unq(m[2]), f + ':' + lineOf(rd(f), off + m.index)); n++; }
    if (!n) throw new Error(`${f}: inga strängar för ${re} – har tabellen bytt form?`);
  };
  grab('js/kop.js', /\b(?:name|desc): (['"])((?:(?!\1)[^\\\n]|\\.)*)\1/g, /export const PRODUCTS = \{[\s\S]*?\n\};/);
  grab('js/state.js', /\bname: (['"])((?:(?!\1)[^\\\n]|\\.)*)\1/g, /export const ROOMS = \[[\s\S]*?\n\];/);
  grab('js/notify.js', /^\s*(['"])((?:(?!\1)[^\\\n]|\\.)*)\1,?\s*$/gm, /const DAILY_TEXTS = \[[\s\S]*?\n\];/);
  grab('js/play.js', /\bshort: (['"])((?:(?!\1)[^\\\n]|\\.)*)\1/g);
  // 2c. sakerna i rummen
  for (const l of ['a', 'b', 'c']) {
    const f = `assets/manifest-${l}.json`; if (!fs.existsSync(path.join(ROOT, f))) continue;
    const m = JSON.parse(rd(f));
    for (const [rid, r] of Object.entries(m.rooms || {})) for (const it of r.items || []) add(it.sv, `${f} rooms.${rid}.${it.id}`);
  }
  return keys;
}
// engelskan som redan står i manifestet (sv → en), som förslag och för jämförelse
export function manifestEn() {
  const out = {};
  for (const l of ['a', 'b', 'c']) {
    const f = path.join(ROOT, `assets/manifest-${l}.json`); if (!fs.existsSync(f)) continue;
    for (const r of Object.values(JSON.parse(fs.readFileSync(f, 'utf8')).rooms || {})) for (const it of r.items || []) if (it.sv && it.en) out[it.sv] = it.en;
  }
  return out;
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const { EN } = await import('../js/i18n-en.js');
  const keys = await collectKeys();
  const list = [...keys.keys()].sort((a, b) => a.localeCompare(b, 'sv'));
  const miss = list.filter((k) => typeof EN[k] !== 'string');
  if (process.argv.includes('--var')) for (const k of list) console.log(JSON.stringify(k) + '  ← ' + keys.get(k).join(', '));
  if (process.argv.includes('--saknas')) { const sug = manifestEn(); for (const k of miss) console.log(`  ${JSON.stringify(k)}: ${JSON.stringify(sug[k] || '')},`); }
  console.log(`${list.length} nycklar, ${miss.length} saknas på engelska`);
}
