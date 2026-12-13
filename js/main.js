// Tipsy Tug: Cargo Stack – start. En canvas i enhetens egna pixlar; allt ritas i spelpixlar med HELTALSSKALA
// (aldrig bråkskala, aldrig suddigt). Stående skärm: ca 200–264 spelpixlar bred och minst 400 hög. På breda skärmar
// (dator, liggande) ritas spelet i en mittkolumn.
// Scenerna: start → sjökortet → lastningen och resan, och varvet. Ovanpå ligger rutorna i menus.js.
import { ui, C, text, tw, nine } from './ui.js';
import { loadAssets } from './assets.js';
import { unlockAudio, play, loop } from './sound.js';
import { t } from './i18n.js';
import { ISLAND_COUNT, PARTS, dailyIsland } from './data.js';
import { save, persist, dayNo, getIsland, tickBuild, islandStars, buildLeft, yardOffer } from './state.js';
import { owns } from './kop.js';
import { makePlay } from './play.js';
import { makeMenus } from './menus.js';
import { makeStart, makeChart, makeYard } from './scenes.js';
import { VERSION, STATS_APP, APP_STORE_ID } from './config.js';
import { startaAppuppdatering } from './appupdate.js';
import { happyMoment } from './rate.js';
import { startShop } from './shop.js';
import { startNotify, canAsk, plan } from './notify.js';
import { sendDaily, V } from './vanner.js';
import { MORE } from './more.js';

startaAppuppdatering();   // tidigt: Capgo vill ha notifyAppReady inom 15 s

const canvas = document.getElementById('game');
const ctx = canvas.getContext('2d', { alpha: false });
let S = 4, dpr = 1, OX = 0;
const probe = document.createElement('div');
probe.style.cssText = 'position:fixed;left:0;top:0;width:0;height:0;visibility:hidden;padding-top:env(safe-area-inset-top);padding-bottom:env(safe-area-inset-bottom)';
document.body.appendChild(probe);
let lastSafe = '';
function safe() {
  const cs = getComputedStyle(probe);
  let top = parseFloat(cs.paddingTop) || 0, bot = parseFloat(cs.paddingBottom) || 0;
  // WKWebView ger ibland 0 de första bildrutorna: på en hög, smal iPhone i appen antas kameraön och hemstrecket
  const native = !!window.Capacitor?.isNativePlatform?.();
  if (native && !top && window.innerHeight / window.innerWidth > 1.9) { top = 50; bot = 30; }
  try { const q = new URLSearchParams(location.search); if (q.has('safe')) { top = 59; bot = 34; } } catch { /* ok */ }
  return [top, bot];
}
function resize() {
  dpr = window.devicePixelRatio || 1;
  const cw = Math.round(window.innerWidth * dpr), ch = Math.round(window.innerHeight * dpr);
  canvas.width = cw; canvas.height = ch;
  canvas.style.width = window.innerWidth + 'px'; canvas.style.height = window.innerHeight + 'px';
  S = Math.max(1, Math.floor(Math.min(cw / 200, ch / 400)));
  ui.S = S; ui.H = Math.ceil(ch / S);
  ui.W = Math.min(Math.floor(cw / S), 264);
  OX = Math.floor((cw - ui.W * S) / 2);
  const [st, sb] = safe();
  lastSafe = st + '/' + sb;
  ui.safeT = Math.ceil(st * dpr / S); ui.safeB = Math.ceil(sb * dpr / S);
  // lastningen bygger världen efter skärmens mått: börja om turen om skärmen ändras mitt i lastningen
  if (G.scene?.name === 'play' && G.scene.phase === 'load' && G.ready && (G._W !== ui.W)) G.scene.retry();
  G._W = ui.W;
}
setInterval(() => { const [a, b] = safe(); if (a + '/' + b !== lastSafe) resize(); }, 500);

const st8 = (h) => { try { window.stats8?.h(h); } catch { /* ingen statistik */ } };
const G = {
  scene: null, menus: null, sceneName: null, moreIcons: {}, ready: false,
  st8,
  // statistikhändelser som bara ska räknas en gång per installation
  st8Once(h) { const f = (save.sent ||= {}); if (f[h]) return; f[h] = 1; persist(); st8(h); },
  goto(name, arg) {
    if (G.menus?.open !== 'reward') G.menus?.hide();   // en belöningsruta följer med till nästa scen
    G.scene?.leave?.();
    G.sceneName = name;
    if (name === 'play') G.scene = makePlay(G, arg);
    else if (name === 'chart') G.scene = makeChart(G, arg);
    else if (name === 'yard') G.scene = makeYard(G);
    else G.scene = makeStart(G);
    window.__tt.scene = name;
  },
  yardDot() { return (save.build && buildLeft() <= 0) || (!save.build && Object.keys(PARTS).some((p) => { const c = PARTS[p].cost[save.up[p] | 0]; return c != null && save.coins >= c; })); },
  yardOfferLeft: () => yardOffer(),
  planNotis() { try { plan(); } catch { /* ok */ } },
  // efter turen: hamnrutan
  onTrip(r) {
    const isl = r.isl;
    if (r.stars > 0 && save.wins === 1) st8('forsta_vinst');
    if (save.wins === 5) G.st8Once('fem_oar');
    if (r.lostN) G.st8Once('forsta_plask');
    if (isl.daily !== undefined) { G.st8Once('dagens_kord'); sendDaily(isl.daily, r.deliveredN, r.pay).then((x) => { if (x?.ok && x.plats) r.plats = x.plats; }); }
    if (isl.storm !== undefined) G.st8Once('storm_kord');
    if (isl.n === 10 && r.first) G.st8Once('skargard_2');
    if (isl.n === 20 && r.first) G.st8Once('skargard_3');
    if (isl.n === ISLAND_COUNT && r.first) G.st8Once('alla_oar');
    // ny skärgård öppnas
    if (r.first && (isl.n === 10 || isl.n === 20)) {
      play('bell', { delay: 1.4 });
      G.menus.reward({ icon: 'chart', title: isl.n === 10 ? t('Kobbarna är öppna!') : t('Stormskären är öppna!'), text: isl.n === 10 ? t('Nu blåser det i byar. Tio nya öar väntar.') : t('Långa dyningar och tung last. Tio nya öar väntar.'), go: () => G.goto('chart', isl.n + 1) });
      if (isl.n === 10 && !owns('fleet')) G.menus.reward({ sprite: 'cat_bow', icon: 'boat', title: t('Kaptensflottan'), text: t('Pråmen, katamaranen och ångbåten, och dubbla mynt på varje tur.'), go: () => G.menus.show('shop', { focus: 'fleet' }) });
    }
    G.menus.show('harbor', r);
  },
  // efter hamnrutan: först frågan om notiser (efter andra lyckade turen), sedan betygsfrågan i ett glatt ögonblick
  afterTrip(r, where) {
    const isl = r.isl;
    if (where === 'retry') G.goto('play', isl);
    else if (where === 'next') G.goto('play', getIsland(Math.min(ISLAND_COUNT, isl.n + 1)));
    else if (where === 'chart') G.goto('chart', isl.n || null);
    else G.goto(where);
    if (save.wins >= 2 && canAsk()) { G.menus.show('notis'); return; }
    if (r.stars === 3 && (save.wins === 6 || save.wins % 20 === 0 || isl.daily !== undefined)) happyMoment(isl.daily !== undefined ? 'dagens' : 'tur', save.days.length);
  },
  onBought(k) {
    G.planNotis();
    if (k === 'fleet') G.menus.reward({ icon: 'boat', title: t('Tack, kapten!'), text: t('Tre nya båtar ligger vid varvet, och du får dubbla mynt på varje tur.'), go: () => G.goto('yard') });
    else if (k === 'yard') G.menus.reward({ icon: 'wrench', title: t('Varvspaketet'), text: t('3000 mynt, bredare däck och tyngre köl. Varvet blev klart direkt.'), go: () => G.goto('yard') });
    else if (k === 'buoy') G.menus.reward({ icon: 'buoy', title: t('Räddningsbojar'), text: t('Du fick 10 ångra-drag och 5 bojar.') });
    else if (k === null) G.menus.reward({ icon: 'restore', title: t('Dina köp är tillbaka!'), text: '' });
  },
  shareInvite() { G.share(t('Lasta dagens last med mig i Tipsy Tug! Min vänkod: {0}', V.kod) + `\nhttps://apps.apple.com/app/id${APP_STORE_ID}`); G.st8Once('van_inbjudan'); },
  async share(textS) {
    try { if (navigator.share) { await navigator.share({ text: textS }); return; } } catch (e) { if (e?.name === 'AbortError') return; }
    try { await navigator.clipboard.writeText(textS); G.flash = { s: t('Kopierat!'), life: 2 }; } catch { /* ok */ }
    window.__tt.shared = textS;
  },
  deepLink(o) {
    if (o === 'gava') { G.goto('start'); G.menus.show('gift'); }
    else if (o === 'vanner') { G.goto('start'); G.menus.show('friends'); }
    else if (o === 'varv') G.goto('yard');
    else G.goto('play', dailyIsland(dayNo()));
  },
};
window.__tt = { G, scene: null, save, ui };
G.menus = makeMenus(G);
resize();
window.addEventListener('resize', resize);
window.addEventListener('orientationchange', () => setTimeout(resize, 200));

// ---------- varvet: en del som byggts klart medan appen var stängd ----------
function checkYard() {
  const p = tickBuild();
  if (p) { play('yard'); G.menus.reward({ icon: PARTS[p].icon, title: t('Varvet har byggt klart!'), text: t('{0} sitter nu på båten.', t(PARTS[p].sv)), go: () => G.goto('yard') }); G.planNotis(); }
}

// ---------- rita ----------
let last = performance.now(), yardT = 1;
function frame(now) {
  const dt = Math.min(0.1, (now - last) / 1000); last = now;
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.fillStyle = '#16243a'; ctx.fillRect(0, 0, canvas.width, canvas.height);
  ctx.setTransform(S, 0, 0, S, OX, 0);
  ctx.imageSmoothingEnabled = false;
  ctx.save(); ctx.beginPath(); ctx.rect(0, 0, ui.W, ui.H); ctx.clip();
  ui.ctx = ctx; ui.begin(); ui.markScrolls();
  G.scene?.draw(ctx, dt);
  G.menus.draw(ctx, dt);
  if (G.flash) {
    G.flash.life -= dt;
    if (G.flash.life <= 0) G.flash = null;
    else { const w0 = tw(G.flash.s) + 16; nine(ctx, 'panel_navy', (ui.W - w0) >> 1, ui.H - ui.safeB - 64, w0, 17, (c, X, Y, W2, H2) => { c.fillStyle = C.ink; c.fillRect(X, Y, W2, H2); }); text(ctx, G.flash.s, ui.W >> 1, ui.H - ui.safeB - 59, { align: 'center', color: C.cream }); }
  }
  ctx.restore();
  yardT -= dt; if (yardT <= 0) { yardT = 1; if (G.sceneName !== 'play' || G.scene?.phase !== 'sail') checkYard(); }
  requestAnimationFrame(frame);
}

// ---------- inmatning ----------
const pts = new Map();
const toUi = (e) => [Math.floor((e.clientX * dpr - OX) / S), Math.floor(e.clientY * dpr / S)];
canvas.addEventListener('pointerdown', (e) => {
  unlockAudio();
  canvas.setPointerCapture?.(e.pointerId);
  const [x, y] = toUi(e);
  const p = { x, y, sx: x, sy: y };
  pts.set(e.pointerId, p);
  if (pts.size > 1) return;
  const r = ui.pointerDown(x, y);
  p.ui = !!r;
  p.scroll = ui.scrollAt(x, y);
  if (p.scroll) p.sy0 = p.scroll.y;
  if (!r && !G.menus.open) G.scene?.pointerDown?.(x, y);
});
canvas.addEventListener('pointermove', (e) => {
  const p = pts.get(e.pointerId); if (!p) return;
  const [x, y] = toUi(e); p.x = x; p.y = y;
  if (p.scroll) { if (Math.abs(y - p.sy) > 3) p.scrolled = true; if (p.scrolled) p.scroll.y = Math.max(0, Math.min(p.scroll.max, p.sy0 - (y - p.sy))); return; }
  if (!p.ui && !G.menus.open) G.scene?.pointerMove?.(x, y);
});
function up(e) {
  const p = pts.get(e.pointerId); if (!p) return;
  pts.delete(e.pointerId);
  const [x, y] = toUi(e);
  const moved = Math.abs(x - p.sx) + Math.abs(y - p.sy) > 6;
  if (p.scroll && p.scrolled) { ui.pointerDown(-1, -1); return; }
  if (p.ui) { if (!moved) ui.tap(p.sx, p.sy); ui.pointerDown(-1, -1); return; }
  if (!G.menus.open) G.scene?.pointerUp?.(x, y);
  ui.pointerDown(-1, -1);
}
canvas.addEventListener('pointerup', up);
canvas.addEventListener('pointercancel', (e) => { pts.delete(e.pointerId); ui.pointerDown(-1, -1); });
canvas.addEventListener('wheel', (e) => { e.preventDefault(); const [x, y] = toUi(e); const s = ui.scrollAt(x, y); if (s) s.y = Math.max(0, Math.min(s.max, s.y + e.deltaY * 0.3)); }, { passive: false });
window.addEventListener('keydown', (e) => {
  if (e.key === 'Escape') { if (G.menus.open) G.menus.hide(); else if (G.sceneName === 'play') G.menus.show('pause'); else if (G.sceneName !== 'start') G.goto('start'); }
});

// ---------- appen kommer fram / går undan ----------
document.addEventListener('visibilitychange', () => { if (document.hidden) { persist(); G.planNotis(); } else checkYard(); });
window.addEventListener('pagehide', () => persist());
// speldagar (betygsfrågan kräver några) och sessioner (Varvspaketet erbjuds från den tredje)
{ const d = new Date(), k = `${d.getFullYear()}-${d.getMonth() + 1}-${d.getDate()}`; if (!save.days.includes(k)) { save.days.push(k); if (save.days.length > 90) save.days.shift(); } save.sessions++; persist(); }

// ---------- start ----------
try { window.stats8?.start(STATS_APP, { version: VERSION, befintlig: false }); } catch { /* ingen statistik */ }
startNotify(G);
startShop((k) => { if (k) G.onBought(k); });
for (const m of MORE) { const im = new Image(); im.onload = () => { G.moreIcons[m.id] = im; }; im.src = `img/more/${m.id}.jpg`; }
loadAssets().then(() => {
  // första starten går rakt in i spelet (ingen meny, ingen fråga): ö 1 med hamnkapten Kajsas genomgång
  const q = new URLSearchParams(location.search);
  if (q.has('scen')) { const s = q.get('scen'); G.goto(s, s === 'play' ? getIsland(+(q.get('o') || 1)) : undefined); }
  else if (!islandStars(1) && !save.trips) G.goto('play', getIsland(1)); else G.goto('start');
  checkYard();
  G.ready = true;
  requestAnimationFrame((n) => { last = n; frame(n); });
  window.__tt.ready = true;
});
