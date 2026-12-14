// Granskningsfilmen till App Review (engelska, stående iPhone-format 720×1564), inspelad ur spelet med Playwright:
//   node tools/granskningsfilm.mjs [ut.mp4]        → app/store/granskningsfilm.mp4
// Visar: första starten (hamnkapten Kajsas guide på ö 1) med riktiga drag och släpp, resan och hamnrutan, ö 2 och
// spelets egen fråga om notiser, sjökortet och ökortet, butiken, dagens gåva, vänner, inställningarna, varvet och dagens last.
// Spelet körs i webbläsaren med samma kod som ligger i appen. Köp görs inte i filmen (i appen går de via StoreKit).
// Servrarna (statistik, vänner) är låtsade som i tools/prov.mjs, så inget skickas någonstans.
// Ladda upp: node app/tools/asc-app.mjs film app/store/granskningsfilm.mp4
import { chromium } from 'playwright';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { startServer } from './serve.mjs';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const UT = path.resolve(process.argv[2] || path.join(ROOT, 'app', 'store', 'granskningsfilm.mp4'));
const PORT = +(process.env.FILM_PORT || 18971), W = 720, H = 1564;
const DIR = fs.mkdtempSync(path.join(os.tmpdir(), 'ttfilm-'));
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const log = (s) => console.log(s);

// en ring som visar var «fingret» trycker, och listan över träffytor (som i tools/prov.mjs)
const INIT = `(() => {
  window.open = () => null;
  try { Object.defineProperty(navigator, 'share', { value: undefined, configurable: true }); } catch {}
  window.__dot = (x, y) => { const d = document.createElement('div'); d.style.cssText = 'position:fixed;z-index:9;pointer-events:none;width:56px;height:56px;border-radius:50%;border:5px solid rgba(255,255,255,.95);background:rgba(242,193,78,.45);box-shadow:0 0 0 2px rgba(31,58,45,.6);left:' + (x - 33) + 'px;top:' + (y - 33) + 'px;transition:opacity .45s, transform .45s'; document.body.appendChild(d); setTimeout(() => { d.style.opacity = '0'; d.style.transform = 'scale(1.5)'; }, 180); setTimeout(() => d.remove(), 700); };
  window.__regs = () => {
    const ui = window.__tt.ui, m = new Map();
    for (let y = 0; y < ui.H; y++) for (let x = 0; x < ui.W; x++) {
      const r = ui.find(x, y); if (!r || r.opt.block) continue;
      const k = [r.x, r.y, r.w, r.h].join(',');
      let e = m.get(k); if (!e) m.set(k, e = { x: r.x, y: r.y, w: r.w, h: r.h, pts: [] });
      e.pts.push([x, y]);
    }
    return [...m.values()].map((e) => { const cx = e.x + e.w / 2, cy = e.y + e.h / 2; let best = e.pts[0], bd = 1e9; for (const p of e.pts) { const d = (p[0] - cx) ** 2 + (p[1] - cy) ** 2; if (d < bd) { bd = d; best = p; } } return { x: e.x, y: e.y, w: e.w, h: e.h, px: best[0], py: best[1] }; }).sort((a, b) => a.y - b.y || a.x - b.x);
  };
})();`;

const srv = await startServer(PORT);
const browser = await chromium.launch();
const ctx = await browser.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: 1, isMobile: true, hasTouch: true, bypassCSP: true, locale: 'en-US', recordVideo: { dir: DIR, size: { width: W, height: H } } });
await ctx.addInitScript(INIT);
const page = await ctx.newPage();
const errors = [];
page.on('pageerror', (e) => errors.push(String(e?.message || e)));
await page.route('**/stats.8bitcat.io/**', (r) => r.fulfill({ status: 204, body: '' }));
await page.route('**/8bitcat.github.io/**', (r) => r.fulfill({ status: 404, body: '' }));
const friends = [{ kod: 'ABC234', namn: { a: 2, v: 1, n: 17 }, inne: true, dagens: { n: 9, v: 640 }, svit: 9 }, { kod: 'XYZ789', namn: { a: 5, v: 4, n: 63 }, inne: false, dagens: null, svit: 0 }];
await page.route('**/tipsytug.8bitcat.io/**', (r) => {
  const p = new URL(r.request().url()).pathname, me = { kod: 'KLM4PQ', namn: { a: 0, v: 0, n: 42 } };
  const body = p === '/hej' ? { ok: true, ...me } : p === '/vanner' ? { ok: true, ...me, vanner: friends } : p === '/dagens' ? { ok: true, plats: 2 } : { ok: false };
  return r.fulfill({ status: 200, contentType: 'application/json', headers: { 'access-control-allow-origin': '*', 'access-control-allow-headers': 'content-type' }, body: JSON.stringify(body) });
});
// testkop=1: butikens knappar visar priset som i appen; inget köp görs i filmen.
// testnotis=1: spelets egen fråga om notiser visas (iOS-rutan finns bara i appen).
await page.goto(`http://127.0.0.1:${PORT}/index.html?lang=en&testnotis=1&testkop=1`);
await page.waitForFunction(() => window.__tt?.ready);

const snap = () => page.evaluate(() => {
  const g = window.__tt, G = g.G, sc = G.scene, T = sc?._test, ui = g.ui;
  return { scene: G.sceneName, menu: G.menus.open, W: ui.W, H: ui.H, wins: g.save.wins,
    play: T ? { phase: T.phase, hook: { id: T.hook.id, x: T.hook.x, y: T.hook.y, come: T.hook.come }, queue: T.queue.length, guide: T.guide.visible() ? T.guide.cur().k : null } : null };
});
const scr = (gx, gy) => page.evaluate(([x, y]) => { const ui = window.__tt.ui, d = window.devicePixelRatio, cw = Math.round(window.innerWidth * d), OX = Math.floor((cw - ui.W * ui.S) / 2); return [((x + 0.5) * ui.S + OX) / d, ((y + 0.5) * ui.S) / d]; }, [gx, gy]);
async function tapG(gx, gy, paus = 550) {
  const [sx, sy] = await scr(gx, gy);
  await page.evaluate(([x, y]) => window.__dot(x, y), [sx, sy]);
  await sleep(120);
  await page.mouse.click(sx, sy);
  await sleep(paus);
}
const regs = async () => { await sleep(120); return page.evaluate(() => window.__regs()); };
async function tapWhere(pred, what, paus = 900, last = false) {
  const r = (await regs()).filter(pred);
  if (!r.length) throw new Error(`filmen: knappen «${what}» finns inte`);
  const b = last ? r[r.length - 1] : r[0];
  await tapG(b.px, b.py, paus);
}
const tapLast = async (what, paus = 900) => { const r = await regs(); if (!r.length) throw new Error(`filmen: «${what}» saknas`); const b = r[r.length - 1]; await tapG(b.px, b.py, paus); };
const untilMenu = async (name, max = 25000) => { for (let t = 0; t < max; t += 150) { if ((await snap()).menu === name) return true; await sleep(150); } return false; };
const closeAll = () => page.evaluate(() => { const G = window.__tt.G; for (let i = 0; i < 9 && G.menus.open; i++) G.menus.hide(); });
const untilHook = async () => { for (let t = 0; t < 8000; t += 100) { const s = await snap(); if (s.play?.hook.id && s.play.hook.come <= 0.05) return s; if (s.play && !s.play.hook.id && !s.play.queue) return null; await sleep(100); } return null; };
// ett riktigt drag: tryck vid kroken, dra till dx från båtens mitt, släpp
async function dragDrop(dx) {
  const s = await untilHook(); if (!s) return false;
  const tx = Math.round(s.W / 2 + 12 + dx), y = Math.round(s.play.hook.y + 10);
  const [ax, ay] = await scr(s.play.hook.x, y), [bx, by] = await scr(tx, y);
  await page.evaluate(([x, y]) => window.__dot(x, y), [ax, ay]);
  await page.mouse.move(ax, ay); await page.mouse.down(); await sleep(150);
  const [wx] = await scr(tx + (dx >= 0 ? 34 : -34), y);   // en sväng åt sidan, som ett riktigt finger
  for (let k = 1; k <= 10; k++) { await page.mouse.move(ax + ((wx - ax) * k) / 10, ay); await sleep(35); }
  for (let k = 1; k <= 10; k++) { await page.mouse.move(wx + ((bx - wx) * k) / 10, ay); await sleep(35); }
  await sleep(450); await page.mouse.up(); await sleep(1400);
  return true;
}
const playBtn = (r) => r.h === 28 && r.w === 28;
async function castOff() { await tapWhere((r) => r.h === 28 && r.w > 60, 'KASTA LOSS', 600); if (!(await untilMenu('harbor'))) throw new Error('filmen: hamnrutan kom inte'); await sleep(4200); }
async function startScreen() { await closeAll(); if ((await snap()).scene !== 'start') { await page.evaluate(() => window.__tt.G.goto('start')); await sleep(1200); } }
const iconRow = async (i, what, paus) => { const r = (await regs()).filter((b) => b.w === 28 && b.h === 28).sort((a, b) => a.x - b.x); if (!r[i]) throw new Error('filmen: ' + what); await tapG(r[i].px, r[i].py, paus); };

try {
  log('1 första starten: ö 1 med Kajsas guide');
  await sleep(3000);
  await dragDrop(-14);                                     // guiden: dra, släpp
  await untilHook(); await sleep(1500);
  await tapWhere((r) => playBtn(r) && r.x < 40 && r.y > 200, 'Vrid', 900);   // guiden: vrid
  await tapWhere((r) => playBtn(r) && r.x < 40 && r.y > 200, 'Vrid', 700);
  await dragDrop(14);
  await sleep(1500);
  { const s = await snap(); if (s.play?.guide === 'clino') { await sleep(2500); await tapWhere((r) => r.w > 100 && r.h >= 30, 'pratbubblan', 900); } }
  await dragDrop(0);
  await sleep(2500);
  await castOff();
  log('2 ö 2, sedan spelets egen fråga om notiser');
  await tapLast('Nästa ö', 2500);
  for (const dx of [-12, 12, 0, 0]) await dragDrop(dx);
  await sleep(800);
  await castOff();
  await tapLast('Nästa ö', 600);
  if (await untilMenu('notis', 4000)) { await sleep(3500); await tapLast('Ja tack', 1500); }
  log('3 sjökortet och ökortet');
  await page.evaluate(() => window.__tt.G.goto('start')); await sleep(1500);
  await iconRow(0, 'sjökortet', 3000);
  { const r = (await regs()).filter((b) => b.w === 36 && b.h === 52); if (r[0]) { const b = r[r.length - 1]; await tapG(b.px, b.py, 4000); } }
  await closeAll(); await sleep(500);
  log('4 startskärmen: gåvan, butiken, vänner, inställningar, varvet');
  await startScreen();
  await iconRow(2, 'gåvan', 2500);
  await tapWhere((r) => r.h === 28 && r.w > 100, 'Ta emot', 3500);
  await startScreen(); await iconRow(3, 'butiken', 4500);
  await startScreen(); await iconRow(4, 'vänner', 4000);
  await startScreen(); await iconRow(5, 'inställningar', 4000);
  await startScreen(); await iconRow(1, 'varvet', 2500);
  await tapWhere((r) => r.w === 64 && r.h === 28, 'bygg en del', 3500, true);
  log('5 dagens last');
  await startScreen();
  await tapWhere((r) => r.h === 28 && r.w > 100, 'Dagens last', 2000);
  for (const dx of [0, -14, 14, 0]) await dragDrop(dx);
  await castOff();
  await sleep(1500);
  if (errors.length) throw new Error('filmen: fel i spelet: ' + errors.join(' | '));
} finally {
  const video = page.video();
  await ctx.close(); await browser.close(); srv.close?.();
  const webm = video ? await video.path() : null;
  if (webm && fs.existsSync(webm)) {
    fs.mkdirSync(path.dirname(UT), { recursive: true });
    execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-i', webm, '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '23', '-r', '30', '-movflags', '+faststart', UT]);
    log(`Filmen: ${UT} (${(fs.statSync(UT).size / 1e6).toFixed(1)} MB)`);
  }
}
