// Röktest i webbläsaren (Playwright): kör en hel tur på ö 1 och öppnar alla scener och rutor.
//   node tools/prov.mjs [--en] [--size iphone|mini|ipad]  → shots/prov-*.png, exit 1 vid fel i konsolen
import { chromium } from 'playwright';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { startServer } from './serve.mjs';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const OUT = path.join(ROOT, 'shots'); fs.mkdirSync(OUT, { recursive: true });
const arg = (n) => (process.argv.includes('--' + n) ? process.argv[process.argv.indexOf('--' + n) + 1] : null);
const PORT = +(arg("port") || 8987);
const lang = process.argv.includes('--en') ? 'en' : 'sv';
const SIZES = { iphone: { width: 402, height: 874, s: 3 }, mini: { width: 375, height: 667, s: 2 }, ipad: { width: 1032, height: 1376, s: 2 } };
const sz = SIZES[arg('size') || 'iphone'];
const wait = (ms) => new Promise((r) => setTimeout(r, ms));
const srv = await startServer(PORT);
const browser = await chromium.launch();
const ctx = await browser.newContext({ viewport: { width: sz.width, height: sz.height }, deviceScaleFactor: sz.s, isMobile: true, hasTouch: true });
const page = await ctx.newPage();
const errors = [];
page.on('pageerror', (e) => errors.push('pageerror: ' + e.message));
page.on('console', (m) => { if (m.type() === 'error' && !/stats\.8bitcat|tipsytug\.8bitcat|ERR_|Failed to load resource/.test(m.text())) errors.push('console: ' + m.text()); });
const ljud = { ok: new Set(), fel: new Set() };   // ljudfilerna ska finnas och laddas (README i audio/)
page.on('response', (r) => { const m = r.url().match(/audio\/(.+\.m4a)/); if (m) (r.ok() ? ljud.ok : ljud.fel).add(m[1]); });
const shot = async (n) => { await page.screenshot({ path: path.join(OUT, `prov-${lang}-${n}.png`) }); console.log('bild', n); };
const ev = (f, a) => page.evaluate(f, a);

await page.goto(`http://127.0.0.1:${PORT}/?lang=${lang}&safe`);
await page.waitForFunction(() => window.__tt?.ready, null, { timeout: 15000 });
await wait(600);
await shot('01-forsta-start');
// lasta ö 1: släpp tre lådor i mitten
for (let i = 0; i < 3; i++) {
  await page.waitForFunction(() => { const s = window.__tt.G.scene; return s._test.hook.id && s._test.hook.come <= 0.05; }, null, { timeout: 8000 });
  await ev((k) => { const s = window.__tt.G.scene; s._test.hook.x = window.__tt.ui.W / 2 + 12 + (k - 1) * 14; }, i);
  await wait(200);
  if (i === 1) await shot('02-lastar');
  await ev(() => window.__tt.G.scene._test.drop());
  await wait(1400);
}
await shot('03-lastat');
await ev(() => window.__tt.G.scene._test.castOff());
await wait(5000);
await shot('04-resan');
await page.waitForFunction(() => window.__tt.G.menus.open === 'harbor', null, { timeout: 20000 });
await wait(2500);
await shot('05-hamnen');
const r = await ev(() => { const a = window.__tt.G.menus.arg; return { stars: a.stars, pay: a.pay, d: a.deliveredN, l: a.lostN }; });
console.log('resultat ö 1:', JSON.stringify(r));
for (const m of ['pause', 'shop', 'gift', 'settings', 'friends', 'notis', 'more', 'confirm']) {
  await ev((m) => { window.__tt.G.menus.hide(); window.__tt.G.menus.show(m); }, m);
  await wait(500); await shot('06-' + m);
}
await ev(() => { const G = window.__tt.G; G.menus.hide(); G.menus.show('island', window.__tt.G.scene.isl); });
await wait(400); await shot('06-island');
await ev(() => { const G = window.__tt.G; G.menus.hide(); window.__tt.save.coins = 1500; G.goto('start'); });
await wait(700); await shot('07-start');
await ev(() => window.__tt.G.goto('chart'));
await wait(700); await shot('08-sjokort');
await ev(() => window.__tt.G.goto('yard'));
await wait(700); await shot('09-varv');
// ö 20 med full last: en tur med dumma släpp, för att se ras och plask
await ev(async () => { const m = await import('/js/state.js'); window.__tt.G.goto('play', m.getIsland(20)); });
for (let i = 0; i < 6; i++) {
  await page.waitForFunction(() => { const s = window.__tt.G.scene; return s._test.hook.id && s._test.hook.come <= 0.05; }, null, { timeout: 8000 });
  await ev((k) => { const s = window.__tt.G.scene; s._test.hook.x = window.__tt.ui.W / 2 + 12 + ((k % 3) - 1) * 16; }, i);
  await wait(150); await ev(() => window.__tt.G.scene._test.drop()); await wait(1300);
}
await shot('10-o20-lastat');
await ev(() => window.__tt.G.scene._test.castOff());
await wait(7000); await shot('11-o20-resan');
await page.waitForFunction(() => window.__tt.G.menus.open === 'harbor', null, { timeout: 20000 });
await wait(2500); await shot('12-o20-hamnen');
// ljudet låses upp av ett riktigt tryck (pointerdown); sist, så att det inte stör flödet ovan
await page.mouse.click(2, 2);
for (let i = 0; i < 60 && ljud.ok.size + ljud.fel.size < 31; i++) await wait(500);
await browser.close(); srv.close();
console.log(`ljud: ${ljud.ok.size} filer laddade${ljud.fel.size ? `, ${ljud.fel.size} fel: ${[...ljud.fel].join(', ')}` : ''}`);
if (ljud.fel.size) errors.push('ljudfiler laddades inte: ' + [...ljud.fel].join(', '));
if (errors.length) { console.log('FEL:\n' + [...new Set(errors)].join('\n')); process.exit(1); }
console.log('inga fel i konsolen');
