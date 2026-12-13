// Granskningsfilmen till App Review (engelska, stående iPhone-format 720×1564), inspelad ur spelet med Playwright:
//   node tools/granskningsfilm.mjs [ut.mp4]        → app/store/granskningsfilm.mp4
// Visar: första starten (fru Fernsbys genomgång), bana 1–3 lösta med riktiga tryck, spelets egen fråga om notiser,
// kartan, det låsta rummet och butiken, dagens gåva, vänner, inställningarna, växthuset och dagens rabatt.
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
const PORT = 8987, W = 720, H = 1564;
const DIR = fs.mkdtempSync(path.join(os.tmpdir(), 'ghfilm-'));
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
const friends = [{ kod: 'ABC234', namn: { a: 2, v: 1, n: 17 }, inne: true, dagens: { t: 102, h: 0, s: 3 }, svit: 9 }, { kod: 'XYZ789', namn: { a: 5, v: 4, n: 63 }, inne: false, dagens: null, svit: 0 }];
await page.route('**/tipsytug.8bitcat.io/**', (r) => {
  const p = new URL(r.request().url()).pathname, me = { kod: 'KLM4PQ', namn: { a: 0, v: 0, n: 42 } };
  const body = p === '/hej' ? { ok: true, ...me } : p === '/vanner' ? { ok: true, ...me, vanner: friends } : p === '/dagens' ? { ok: true, plats: 2 } : { ok: false };
  return r.fulfill({ status: 200, contentType: 'application/json', headers: { 'access-control-allow-origin': '*', 'access-control-allow-headers': 'content-type' }, body: JSON.stringify(body) });
});
// testkop=1: butikens knappar står som i appen före StoreKits pris («Buy»); inget köp görs i filmen.
// las=1: Kaktushörnan är låst som i appen. testnotis=1: spelets egen fråga om notiser visas (iOS-rutan finns bara i appen).
await page.goto(`http://127.0.0.1:${PORT}/index.html?lang=en&las=1&testnotis=1&testkop=1`);
await page.waitForFunction(() => window.__tt?.ready);

const snap = () => page.evaluate(() => {
  const g = window.__tt, G = g.G, sc = G.scene, T = sc?._t, ui = g.ui;
  return { scene: G.sceneName, menu: G.menus.open, W: ui.W, wins: g.save.wins,
    play: T ? { tool: T.tool, solved: T.solved, tut: !!T.tut, trayY: T.L.trayY, sol: sc.P.sol, kinds: sc.P.kinds, given: Object.keys(sc.P.given).map(Number), xy: [...sc.P.sol].map((_, i) => T.cellXY(i)) } : null };
});
async function tapG(gx, gy, paus = 550) {
  const [sx, sy] = await page.evaluate(([x, y]) => { const ui = window.__tt.ui, d = window.devicePixelRatio, cw = Math.round(window.innerWidth * d), OX = Math.floor((cw - ui.W * ui.S) / 2); const p = [((x + 0.5) * ui.S + OX) / d, ((y + 0.5) * ui.S) / d]; window.__dot(p[0], p[1]); return p; }, [gx, gy]);
  await sleep(120);
  await page.mouse.click(sx, sy);
  await sleep(paus);
}
const regs = async () => { await sleep(120); return page.evaluate(() => window.__regs()); };
async function tapReg(i, what, paus = 900) {
  const r = await regs(), b = r[i < 0 ? r.length + i : i];
  if (!b) throw new Error(`filmen: knappen «${what}» finns inte (${r.length} knappar)`);
  await tapG(b.px, b.py, paus);
}
const untilMenu = async (name, max = 12000) => { for (let t = 0; t < max; t += 150) { if ((await snap()).menu === name) return true; await sleep(150); } return false; };
const closeAll = () => page.evaluate(() => { const G = window.__tt.G; for (let i = 0; i < 9 && G.menus.open; i++) G.menus.hide(); });
async function tutorial() { for (let i = 0; i < 30; i++) { const s = await snap(); if (!s.play?.tut) return; await sleep(1700); await tapG(s.W >> 1, 200, 350); } }
async function solve() {
  await tutorial();
  let s = await snap();
  for (const k of s.play.kinds) {
    const todo = [...s.play.sol].map((c, i) => [c, i]).filter(([c, i]) => c === k && !s.play.given.includes(i)).map(([, i]) => i);
    if (!todo.length) continue;
    const tools = [...s.play.kinds, 'x', 'e'], sw = 30, gap = tools.length > 5 ? 0 : 2, total = tools.length * sw + (tools.length - 1) * gap, x0 = Math.round((s.W - total) / 2);
    if ((await snap()).play.tool !== k) await tapG(x0 + tools.indexOf(k) * (sw + gap) + 15, s.play.trayY + 20, 700);
    for (const i of todo) { await tapG(s.play.xy[i][0] + 12, s.play.xy[i][1] + 12, 650); await tutorial(); }
  }
  s = await snap();
  if (!s.play?.solved && s.menu !== 'win') throw new Error('filmen: banan blev inte löst');
  if (!(await untilMenu('win'))) throw new Error('filmen: vinstpanelen kom inte');
  await sleep(3200);
}
const START = { karta: 1, spela: 2, dagens: 3, hus: 4, gava: 5, butik: 6, vanner: 7, inst: 8 };
async function start(name, paus = 3000) {
  await closeAll();
  if ((await snap()).scene !== 'start') { await page.evaluate(() => window.__tt.G.goto('start')); await closeAll(); await sleep(1200); }
  await tapReg(START[name], 'start/' + name, paus);
}

try {
  log('1 första starten: bana 1 med genomgången');
  await sleep(2500);
  await solve();
  await tapReg(-1, 'Nästa bana', 1500);
  log('2 bana 2, sedan spelets egen fråga om notiser');
  await solve();
  await tapReg(-1, 'Nästa bana', 600);
  if (await untilMenu('notis', 3000)) { await sleep(3500); await tapReg(-1, 'Ja tack', 1500); }
  log('3 bana 3, regelboken, tillbaka till kartan');
  await tutorial();
  { const s = await snap(); await sleep(800); await tapG(s.W - 68, (await page.evaluate(() => window.__tt.G.scene._t.L.top)) + 12, 3500); await closeAll(); await sleep(600); }
  await solve();
  await tapReg(-2, 'Till kartan', 3500);
  log('4 kartan: det låsta rummet och butiken');
  await page.evaluate(() => window.__tt.G.goto('map', 'cactus'));
  await sleep(3000);
  await tapReg(-1, 'Öppna i butiken', 4500);
  await closeAll();
  log('5 startskärmen: gåvan, vänner, inställningar, växthuset, dagens rabatt');
  await start('gava', 2500);
  await tapReg(-1, 'Ta emot', 3500);
  await start('butik', 4000);
  await start('vanner', 4000);
  await start('inst', 4000);
  await start('hus', 5000);
  await start('dagens', 2000);
  await tutorial();
  await sleep(3500);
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
