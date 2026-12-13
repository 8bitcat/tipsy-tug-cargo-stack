// Skärmbilder av spelet (Playwright): node tools/shot.mjs [--only namn] [--en] [--size mini|iphone|ipad]
//   node tools/shot.mjs --butik [--en]   App Store-bilderna ur riktigt spel (aldrig startskärmen, APPLE-FEL 2.3.3):
//   app/store/skarmbilder/<en|sv>/iphone69-N.png (1320×2868), iphone65-N.png (1242×2688), ipad-N.png (2064×2752)
//   → shots/<storlek>-<namn>.png. Scenerna ställs upp med spelets egna testkrokar (window.__tt).
import { chromium } from 'playwright';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { startServer } from './serve.mjs';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const OUT = path.join(ROOT, 'shots');
fs.mkdirSync(OUT, { recursive: true });
const PORT = +(process.env.SHOT_PORT || 8988);
const arg = (n) => (process.argv.includes('--' + n) ? process.argv[process.argv.indexOf('--' + n) + 1] : null);
let only = arg('only'); const lang = process.argv.includes('--en') ? 'en' : 'sv';
const SIZES = {
  iphone: { viewport: { width: 402, height: 874 }, deviceScaleFactor: 3, isMobile: true, hasTouch: true },
  mini: { viewport: { width: 375, height: 812 }, deviceScaleFactor: 3, isMobile: true, hasTouch: true },
  ipad: { viewport: { width: 1032, height: 1376 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true },
  iphone69: { viewport: { width: 440, height: 956 }, deviceScaleFactor: 3, isMobile: true, hasTouch: true },
  iap: { viewport: { width: 414, height: 736 }, deviceScaleFactor: 3, isMobile: true, hasTouch: true },   // 1242×2208, köpens granskningsbild
  iphone65: { viewport: { width: 414, height: 896 }, deviceScaleFactor: 3, isMobile: true, hasTouch: true },
};
const BUTIK = process.argv.includes('--butik') ? ['lastar', 'resan', 'hamnen', 'storm', 'sjokort', 'varv'] : null;
const sizes = arg('size') ? [arg('size')] : BUTIK ? ['iphone69', 'iphone65', 'ipad'] : ['iphone'];
const wait = (ms) => new Promise((r) => setTimeout(r, ms));

// spara-läge: en spelare som kommit en bit (12 öar, lite varv)
const seed = (page, js) => page.evaluate(async (src) => { const m = await import('/js/state.js'); new Function('save', 'm', src)(m.save, m); m.persist(); }, js);
const PROGRESS = `for (let n = 1; n <= 13; n++) save.stars[n] = n % 5 === 3 ? 2 : 3; save.wins = 13; save.trips = 15; save.coins = 2380; save.up = { deck: 1, keel: 1, rope: 1 }; save.tut = { guide: 1 }; save.days = ['a','b','c','d']; save.sessions = 2; save.sent = { forsta_tur: 1, intro_klar: 1 };`;
const X = [0, -16, 16, 0, -10, 10, -4, 6, 0, -12, 12, 0, 0, 0];
async function lasta(page, n) {
  for (let i = 0; i < n; i++) {
    await page.waitForFunction(() => { const s = window.__tt.G.scene; return !s._test.hook.id || s._test.hook.come <= 0.05; }, null, { timeout: 8000 });
    const has = await page.evaluate(() => !!window.__tt.G.scene._test.hook.id); if (!has) break;
    await page.evaluate((dx) => { const s = window.__tt.G.scene, h = s._test.hook; if (['crate_long', 'fishbox', 'bathtub', 'piano', 'haybale'].includes(h.id) === false && ['clock', 'plant', 'milkcan'].includes(h.id)) s._test.rotate(); h.x = window.__tt.ui.W / 2 + 12 + dx; }, X[i]);
    await wait(120); await page.evaluate(() => window.__tt.G.scene._test.drop()); await wait(1250);
  }
}
const goIsl = (page, n) => page.evaluate(async (n) => { const m = await import('/js/state.js'); window.__tt.G.goto('play', m.getIsland(n)); }, n);
const SCENES = {
  async forsta(page) { await wait(600); },
  async lastar(page) { await seed(page, PROGRESS); await goIsl(page, 13); await lasta(page, 6); await page.evaluate(() => { const s = window.__tt.G.scene; s._test.hook.x = window.__tt.ui.W / 2 + 4; }); await wait(900); },
  async resan(page) { await seed(page, PROGRESS); await goIsl(page, 14); await lasta(page, 7); await page.evaluate(() => window.__tt.G.scene._test.castOff()); await wait(6500); },
  async hamnen(page) { await seed(page, PROGRESS); await goIsl(page, 9); await lasta(page, 9); await page.evaluate(() => window.__tt.G.scene._test.castOff()); await page.waitForFunction(() => window.__tt.G.menus.open === 'harbor', null, { timeout: 25000 }); await wait(2800); },
  async storm(page) { await seed(page, PROGRESS); await page.evaluate(async () => { const d = await import('/js/data.js'); const m = await import('/js/state.js'); window.__tt.G.goto('play', d.stormIsland(m.weekNo())); }); await lasta(page, 7); await page.evaluate(() => window.__tt.G.scene._test.castOff()); await wait(7000); },
  async sjokort(page) { await seed(page, PROGRESS); await page.evaluate(() => window.__tt.G.goto('chart', 14)); await wait(700); },
  async varv(page) { await seed(page, PROGRESS + `save.build = { part: 'deck', lvl: 2, start: Date.now() - 1800e3, done: Date.now() + 1500e3 };`); await page.evaluate(() => window.__tt.G.goto('yard')); await wait(900); },
  async start(page) { await seed(page, PROGRESS); await page.evaluate(() => window.__tt.G.goto('start')); await wait(700); },
  async butik(page) { await seed(page, PROGRESS); await page.evaluate(() => { window.__tt.G.goto('start'); window.__tt.G.menus.show('shop'); }); await wait(600); },
  async gava(page) { await seed(page, PROGRESS); await page.evaluate(() => { window.__tt.G.goto('start'); window.__tt.G.menus.show('gift'); }); await wait(500); },
  async installningar(page) { await page.evaluate(() => { window.__tt.G.goto('start'); window.__tt.G.menus.show('settings'); }); await wait(500); },
  async flerspel(page) { await page.evaluate(() => { window.__tt.G.goto('start'); window.__tt.G.menus.show('more'); }); await wait(700); },
  async vanner(page) { await page.evaluate(() => { window.__tt.G.goto('start'); window.__tt.G.menus.show('friends'); }); await wait(1500); },
};

const srv = await startServer(PORT);
const browser = await chromium.launch();
const errors = [];
for (const sz of sizes) {
  const ctx = await browser.newContext({ ...SIZES[sz], bypassCSP: true });
  const page = await ctx.newPage();
  page.on('pageerror', (e) => errors.push(String(e)));
  page.on('response', (r) => { if (r.status() >= 400) errors.push(r.status() + ': ' + r.url()); });
  page.on('console', (m) => { if (m.type() === 'error') errors.push(m.text()); });
  await page.route('**/stats.8bitcat.io/**', (r) => r.fulfill({ status: 204, body: '' }));
  await page.route('**/tipsytug.8bitcat.io/**', (r) => r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ ok: true, kod: 'KLM4PQ', namn: { a: 0, v: 0, n: 42 }, vanner: [{ kod: 'ABC234', namn: { a: 2, v: 1, n: 17 }, inne: true, dagens: { n: 9, v: 640 }, svit: 9 }, { kod: 'XYZ789', namn: { a: 5, v: 4, n: 63 }, inne: false, dagens: null, svit: 0 }] }) }));
  await page.goto(`http://127.0.0.1:${PORT}/index.html?testkop=1&lang=${lang}${sz === 'ipad' ? '' : '&safe=1'}`);
  await page.waitForFunction(() => window.__tt?.ready);
  if (BUTIK) {
    const dir = path.join(ROOT, 'app', 'store', 'skarmbilder', lang); fs.mkdirSync(dir, { recursive: true });
    let n = 0;
    for (const name of BUTIK) { await SCENES[name](page); await page.screenshot({ path: path.join(dir, `${sz === 'ipad' ? 'ipad' : sz}-${++n}.png`) }); console.log('✓ butik', lang, sz, n, name); }
    await ctx.close(); continue;
  }
  for (const [name, f] of Object.entries(SCENES)) {
    if (only && !only.split(',').includes(name)) continue;
    await f(page);
    await page.screenshot({ path: path.join(OUT, `${sz}-${name}${lang === 'en' ? '-en' : ''}.png`) });
    console.log('✓', sz, name);
  }
  await ctx.close();
}
await browser.close(); srv.close();
if (errors.length) { console.log('FEL I SIDAN:\n' + [...new Set(errors)].slice(0, 12).join('\n')); process.exit(1); }
