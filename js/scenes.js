// Startskärmen (hamnen i solnedgång), sjökortet med de 30 öarna och varvet där båten byggs om.
import { ui, C, text, tw, nine, button, roundButton, bar, icon, fit, para, stars, fmtTime } from './ui.js';
import { draw, spr, animFrame } from './assets.js';
import { play, music } from './sound.js';
import { t, LANG } from './i18n.js';
import { ISLANDS, ISLAND_COUNT, ARCHS, BOATS, BOAT_ORDER, PARTS, PART_ORDER, isStormDay, dailyIsland, stormIsland } from './data.js';
import { save, islandStars, islandOpen, nextIsland, totalStars, islandsDone, getIsland, dayNo, weekNo, dailyDone, stormPaid,
  boatOwned, curBoat, setBoat, partLevel, partCost, buildLeft, startBuild, yardOffer } from './state.js';
import { owns } from './kop.js';
import { giftReady, streakNow, gv } from './gavor.js';
import { boatSpec, DECK_ROW } from './physics.js';
import * as D from './draw.js';
import { VERSION } from './config.js';

const nm = (o) => (LANG === 'en' ? o.en : o.sv);
const plaque = (c, x, y, w, h) => nine(c, 'panel_navy', x, y, w, h, (cc, X, Y, W2, H2) => { cc.fillStyle = 'rgba(22,36,58,0.82)'; cc.fillRect(X, Y, W2, H2); });
function coinsHud(c, G) {
  const cs = String(save.coins), cw = tw(cs) + 22, top = ui.safeT;
  plaque(c, ui.W - cw - 4, top + 5, cw, 17);
  icon(c, 's_coin', ui.W - cw, top + 8);
  text(c, cs, ui.W - 8, top + 10, { align: 'right', color: C.sun2 });
  ui.hit(ui.W - cw - 4, top + 5, cw, 17, () => G.menus.show('shop'), { sound: 'open' });
}

// ---------- startskärmen ----------
export function makeStart(G) {
  let time = 0;
  music('meny');
  return {
    name: 'start',
    draw(c, dt) {
      time += dt;
      const W = ui.W, H = ui.H, bg = spr('title_bg');
      c.fillStyle = C.sea3; c.fillRect(0, 0, W, H);
      if (bg) {
        const x = Math.round((W - bg.w) / 2), y = Math.min(0, H - ui.safeB - 150 - bg.h + 90);
        D.sky(c, 1, y + 120);
        draw(c, 'title_bg', x, y);
        // vattnet under bilden
        c.fillStyle = C.sea3; c.fillRect(0, y + bg.h, W, H);
        for (let k = 0; k < 5; k++) { const ph = (time * 0.5 + k * 0.29) % 1; if (ph < 0.3) draw(c, 'glint', x + 30 + k * 41, y + bg.h + 6 + (k * 23) % 50, Math.floor(ph * 13)); }
        D.seaFront(c, y + bg.h - 2, time, 1.2, 0);
      } else { D.sky(c, 1, H * 0.5); D.isles(c, 1, H * 0.5, time * 4); D.seaBack(c, H * 0.5, H * 0.7, time); }
      // en mås
      const gx = ((time * 22) % (W + 60)) - 30; draw(c, 'gull', gx, ui.safeT + 120 + Math.sin(time) * 6, Math.floor(time * 8));
      // logotypen
      const lg = spr('logo'), ly = ui.safeT + 26 + Math.round(Math.sin(time * 1.3) * 1.5);
      if (lg) draw(c, 'logo', Math.round((W - lg.w) / 2), ly);
      else { text(c, 'TIPSY TUG', W / 2, ly + 6, { font: 'big', align: 'center', color: C.paper, outline: C.ink }); text(c, 'CARGO STACK', W / 2, ly + 24, { align: 'center', color: C.sun2, outline: C.ink }); }
      // räknarna: sviten, stjärnorna, mynten
      const cy = ui.safeT + 5, sN = giftReady() ? streakNow() : gv.streak;
      plaque(c, 4, cy, 42, 17); icon(c, 'streak', 6, cy + 1); text(c, sN, 24, cy + 5, { color: C.sun2 });
      ui.hit(4, cy, 42, 17, () => G.menus.show('gift'), { sound: 'open' });
      const st = String(totalStars()), sw = tw(st) + 22;
      plaque(c, 50, cy, sw, 17); icon(c, 's_star', 53, cy + 3); text(c, st, 50 + sw - 4, cy + 5, { align: 'right', color: C.sun2 });
      ui.hit(50, cy, sw, 17, () => G.goto('chart'), { sound: 'open' });
      coinsHud(c, G);
      // knapparna
      const bw = Math.min(W - 40, 156), bx = (W - bw) >> 1, by = H - ui.safeB - 136;
      const n = nextIsland(), isl = getIsland(n);
      button(c, bx, by, bw, 34, t('SPELA'), () => G.goto('play', isl), { color: 'red', font: 'big', icon: 'play', sub: t('Ö {0}: {1}', n, nm(isl)) });
      const dd = dailyDone(), storm = isStormDay();
      const hw = storm ? (bw - 4) >> 1 : bw;
      button(c, bx, by + 38, hw, 26, storm ? t('Dagens') : t('Dagens last'), () => G.goto('play', dailyIsland(dayNo())), { color: dd ? 'cream' : 'yellow', icon: dd ? 'check' : 'calendar', font: 'med', dot: !dd });
      if (storm) button(c, bx + hw + 4, by + 38, bw - hw - 4, 26, t('Storm'), () => G.goto('play', stormIsland(weekNo())), { color: stormPaid() ? 'cream' : 'blue', icon: 'storm', font: 'med', dot: !stormPaid() });
      const icons = [['chart', () => G.goto('chart'), false], ['wrench', () => G.goto('yard'), G.yardDot()], ['gift', () => G.menus.show('gift'), giftReady()], ['shop', () => G.menus.show('shop'), !!yardOffer()], ['friends', () => G.menus.show('friends'), false], ['gear', () => G.menus.show('settings'), false]];
      const gap = Math.min(8, Math.floor((W - 16 - icons.length * 24) / (icons.length - 1))), tot = icons.length * 24 + (icons.length - 1) * gap, ix = (W - tot) >> 1, iy = by + 74;
      plaque(c, ix - 6, iy - 5, tot + 12, 34);
      icons.forEach(([k, f, dot], i) => roundButton(c, ix + i * (24 + gap), iy, k, f, { dot, sound: 'open' }));
      if (save.build) { const left = buildLeft(); text(c, left > 0 ? t('Varvet: {0}', fmtTime(Math.ceil(left / 1000))) : t('Varvet är klart!'), W / 2, iy + 34, { font: 'small', align: 'center', color: C.paper, outline: C.ink }); }
      text(c, 'v' + VERSION, W - 3, H - ui.safeB - 7, { font: 'small', align: 'right', color: 'rgba(255,253,246,0.5)' });
    },
  };
}

// ---------- sjökortet ----------
const ROW = 64;
const nodeX = (n, W) => Math.round(W / 2 + Math.sin(n * 1.15) * (W / 2 - 44));
export function makeChart(G, focus = null) {
  let time = 0, scrolled = false;
  music('meny');
  const archTop = (a) => (ARCHS[a - 1].from - 1) * ROW + (a - 1) * 48;
  const nodeY = (n) => archTop(ISLANDS[n - 1].arch) + 48 + (n - ARCHS[ISLANDS[n - 1].arch - 1].from) * ROW + 16;
  const total = archTop(3) + 48 + 10 * ROW + 30;
  return {
    name: 'chart',
    draw(c, dt) {
      time += dt;
      const W = ui.W, H = ui.H, top = ui.safeT + 30, vh = H - ui.safeB - top;
      const sc = ui.scroll('chart', 0, top, W, vh, total);
      if (!scrolled) { scrolled = true; const n = focus || nextIsland(); sc.y = Math.max(0, Math.min(sc.max, nodeY(n) - vh / 2)); }
      const oy = top - Math.round(sc.y);
      // vattnet per skärgård (sjökortspapper i kanterna)
      c.fillStyle = '#e9dfc2'; c.fillRect(0, 0, W, H);
      ui.clip(c, 0, top, W, vh);
      for (const a of ARCHS) {
        const y0 = oy + archTop(a.id), y1 = a.id < 3 ? oy + archTop(a.id + 1) : oy + total;
        const tile = spr('chart_water_' + a.id);
        if (tile) for (let y = y0 - (((y0 % 64) + 64) % 64); y < y1; y += 64) for (let x = 0; x < W; x += 64) { c.save(); c.beginPath(); c.rect(0, y0, W, y1 - y0); c.clip(); draw(c, 'chart_water_' + a.id, x, y); c.restore(); }
        else { c.fillStyle = ['#bfe0ea', '#a9cfe0', '#8db6cf'][a.id - 1]; c.fillRect(0, y0, W, y1 - y0); }
        // skärgårdens namnskylt
        const lab = nm(a), lw = tw(lab) + 20;
        nine(c, 'panel_label', (W - lw) >> 1, y0 + 8, lw, 18, (cc, X, Y, W2, H2) => { cc.fillStyle = C.cream; cc.fillRect(X, Y, W2, H2); });
        text(c, lab, W / 2, y0 + 13, { align: 'center', color: C.ink });
      }
      if (spr('chart_compass')) draw(c, 'chart_compass', 4, oy + 2);
      if (spr('chart_monster')) draw(c, 'chart_monster', 14 + Math.round(Math.sin(time * 0.4) * 10), oy + archTop(3) + 140, Math.floor(time * 2));
      // leden: prickad linje mellan öarna
      c.fillStyle = C.red;
      for (let n = 1; n < ISLAND_COUNT; n++) {
        const x0 = nodeX(n, W), y0 = oy + nodeY(n), x1 = nodeX(n + 1, W), y1 = oy + nodeY(n + 1);
        if (y1 < top - ROW || y0 > top + vh + ROW) continue;
        const steps = Math.ceil(Math.hypot(x1 - x0, y1 - y0) / 5);
        c.fillStyle = islandStars(n) ? C.red : 'rgba(22,36,58,0.35)';
        for (let k = 2; k < steps - 1; k++) c.fillRect(Math.round(x0 + ((x1 - x0) * k) / steps), Math.round(y0 + ((y1 - y0) * k) / steps), 2, 2);
      }
      // öarna
      const nx = nextIsland();
      for (let n = 1; n <= ISLAND_COUNT; n++) {
        const x = nodeX(n, W), y = oy + nodeY(n);
        if (y < top - ROW || y > top + vh + ROW) continue;
        const isl = ISLANDS[n - 1], open = islandOpen(n), s = islandStars(n);
        const iv = 'chart_isle_' + 'abcdef'[(n * 5) % 6], is = spr(iv);
        if (is) draw(c, iv, x - (is.w >> 1), y - (is.h >> 1)); else { c.fillStyle = '#c9a66b'; c.fillRect(x - 10, y - 8, 20, 16); }
        if (!open) draw(c, 'chart_mark_lock', x - 6, y - 22) || icon(c, 's_lock', x - 4, y - 20);
        else if (n === nx && !s) { draw(c, 'chart_mark_next', x - 9, y - 26 - (Math.floor(time * 3) % 2), Math.floor(time * 6)); draw(c, 'chart_tug', x + 12, y + 4 + Math.round(Math.sin(time * 2))); }
        else if (s) { draw(c, 'chart_mark_done', x - 6, y - 23); }
        // nummer och stjärnor
        text(c, String(n), x, y + 10, { font: 'med', align: 'center', color: open ? C.paper : C.cream2, outline: open ? C.ink : C.grey });
        if (open) for (let k = 0; k < 3; k++) { if (k >= s) c.globalAlpha = 0.3; icon(c, 's_star', x - 15 + k * 10, y + 21); c.globalAlpha = 1; }
        if (open) ui.hit(x - 18, y - 22, 36, 52, () => G.menus.show('island', isl));
        // Kobbarna öppnas: Kaptensflottan visas i den första ön där
        if (n === 11 && open && !owns('fleet') && y > top && y < top + vh - 40) {
          const s2 = t('Kaptensflottan'), bw2 = tw(s2, 'small') + 24, bx2 = x > W / 2 ? x - bw2 - 26 : x + 26;
          button(c, bx2, y - 8, bw2, 18, s2, () => G.menus.show('shop', { focus: 'fleet' }), { font: 'small', color: 'yellow', icon: 's_box' });
        }
      }
      ui.unclip(c);
      // överkanten
      c.fillStyle = C.ink; c.fillRect(0, 0, W, top); c.fillStyle = C.sand; c.fillRect(0, top - 1, W, 1);
      roundButton(c, 4, ui.safeT + 3, 'back', () => G.goto('start'), { sound: 'close' });
      text(c, t('Sjökortet'), 34, ui.safeT + 8, { font: 'med', color: C.paper });
      text(c, t('{0} av {1} öar', islandsDone(), ISLAND_COUNT), 34, ui.safeT + 19, { font: 'small', color: C.sun2 });
      coinsHud(c, G);
    },
  };
}

// ---------- varvet ----------
export function makeYard(G) {
  let time = 0, sparkT = 0, msg = null;
  music('meny');
  const say = (s) => { msg = { s, t: time }; };
  return {
    name: 'yard',
    draw(c, dt) {
      time += dt;
      const W = ui.W, H = ui.H, top = ui.safeT;
      c.fillStyle = '#cfe7ef'; c.fillRect(0, 0, W, H);
      const bg = spr('yard_bg'), bx = Math.round((W - 200) / 2), by = top + 26;
      if (bg) { c.fillStyle = '#8a7556'; c.fillRect(0, by + 134, W, H); draw(c, 'yard_bg', bx, by); }
      else { c.fillStyle = '#8a7556'; c.fillRect(0, by + 134, W, H); }
      // båten på bockarna
      const id = curBoat(), spec = boatSpec(id, save.up), gy = by + 124;
      draw(c, 'yard_blocks', W / 2 - 40, gy); draw(c, 'yard_blocks', W / 2 + 16, gy);
      const o = { x: W / 2, y: gy - (40 - DECK_ROW) + 1, a: 0 };
      D.boat(c, spec, o, save.up.keel | 0, time);
      if (save.build) {
        draw(c, 'yard_scaffold', W / 2 - 20, gy - 48);
        sparkT -= dt; if (sparkT <= 0) { sparkT = 0.7 + Math.random(); play('yard', { vol: 0.25 }); }
        draw(c, 'yard_spark', W / 2 - 4 + Math.round(Math.sin(time * 3) * 18), gy - 22, Math.floor(time * 10));
      }
      // överkanten
      roundButton(c, 4, top + 3, 'back', () => G.goto('start'), { sound: 'close' });
      text(c, t('Varvet'), 34, top + 8, { font: 'med', color: C.ink });
      coinsHud(c, G);
      // båtväljaren
      const py = by + 150, pw = Math.min(W - 8, 230), px = (W - pw) >> 1;
      const bw = Math.floor((pw - 6) / 4);
      BOAT_ORDER.forEach((b, i) => {
        const own = boatOwned(b), sel = b === id, x = px + i * (bw + 2);
        button(c, x, py, bw, 22, fit(nm(BOATS[b]), bw - 6, 'small'), () => { if (own) { setBoat(b); play('click'); } else G.menus.show('shop', { focus: 'fleet' }); }, { font: 'small', color: sel ? 'green' : own ? 'cream' : 'blue', });
      });
      text(c, fit(LANG === 'en' ? BOATS[id].descEn : BOATS[id].desc, pw, 'small'), W / 2, py + 26, { font: 'small', align: 'center', color: C.paper, outline: C.ink });
      // delarna
      let yy = py + 38;
      const left = buildLeft();
      for (const p of PART_ORDER) {
        const P = PARTS[p], lvl = partLevel(p), cost = partCost(p), building = save.build?.part === p;
        nine(c, 'panel_sail', px, yy, pw, 40, (cc, X, Y, W2, H2) => { cc.fillStyle = C.cream; cc.fillRect(X, Y, W2, H2); });
        icon(c, P.icon, px + 5, yy + 5);
        text(c, nm(P), px + 25, yy + 5, { color: C.ink });
        text(c, fit(LANG === 'en' ? P.descEn : P.desc, pw - 100, 'small'), px + 25, yy + 16, { font: 'small', color: C.blue2 });
        for (let k = 0; k < 3; k++) { c.fillStyle = k < lvl ? C.green : C.cream2; c.fillRect(px + 25 + k * 12, yy + 27, 10, 5); c.fillStyle = C.ink; c.fillRect(px + 25 + k * 12, yy + 32, 10, 1); }
        const bx2 = px + pw - 68;
        if (building) {
          const tot = save.build.done - save.build.start;
          text(c, left > 0 ? fmtTime(Math.ceil(left / 1000)) : t('Klar!'), bx2 + 32, yy + 7, { align: 'center', color: C.ink });
          bar(c, bx2 + 2, yy + 20, 60, 1 - left / Math.max(1, tot), 7);
          if (left > 0 && !owns('yard')) ui.hit(bx2, yy, 66, 38, () => G.menus.show('shop', { focus: 'yard' }));
        } else if (cost === null) { icon(c, 'check', bx2 + 24, yy + 11); }
        else button(c, bx2, yy + 8, 64, 24, String(cost), () => {
          const r = startBuild(p);
          if (r === 'ok') { play('yard'); G.st8Once('varv_forsta'); G.planNotis?.(); say(t('Varvet bygger: klart om {0}', fmtTime(P.min[lvl] * 60))); }
          else if (r === 'busy') { play('fel'); say(t('Varvet bygger redan en del.')); }
          else if (r === 'coins') { play('fel'); say(t('Du behöver fler mynt. Kör last!')); }
        }, { icon: 's_coin', color: save.coins >= cost && !save.build ? 'yellow' : 'cream', font: 'med', disabled: !!save.build && !building });
        yy += 43;
      }
      const off = yardOffer();
      if (off && !owns('yard')) {
        button(c, px, yy + 2, pw, 24, t('Varvspaketet: {0} h kvar', Math.ceil(off / 3600e3)), () => G.menus.show('shop', { focus: 'yard' }), { color: 'yellow', icon: 'wrench', font: 'med' });
        yy += 28;
      }
      if (msg && time - msg.t < 3) text(c, msg.s, W / 2, Math.min(yy + 6, H - ui.safeB - 12), { align: 'center', color: C.paper, outline: C.ink });
    },
  };
}
