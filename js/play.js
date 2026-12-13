// Spelscenen: lastningen vid kajen (kranen, vrid, släpp, ångra), vågfasen (15 s) och ankomsten till ön.
// Faserna: 'load' → 'sail' → 'arrive' → hamnrutan (menus.js 'harbor').
import { ui, C, text, tw, nine, button, roundButton, bar, icon, fit, wrap, lineH } from './ui.js';
import { draw, spr, animFrame } from './assets.js';
import { play, music, loop } from './sound.js';
import { t, LANG } from './i18n.js';
import { CARGO, VOYAGE_S, ISLAND_COUNT } from './data.js';
import { makeSim, boatSpec, STEP } from './physics.js';
import * as D from './draw.js';
import { save, persist, curBoat, tripResult, recordTrip, recordDaily, stormPaid, markStorm, weekNo } from './state.js';
import { streakBonus } from './gavor.js';

const HOLD_Y = 14;           // avstånd från kroken till lastens överkant
const SAIL_SPEED = 46;       // px/s som världen glider förbi under resan

export function makePlay(G, isl) {
  const W0 = ui.W, top0 = ui.safeT, bot0 = ui.H - ui.safeB;
  const wl = bot0 - 98, boomY = top0 + 74, horizon = wl - 44;
  const cx = Math.round(W0 / 2 + 12);
  const boatId = curBoat(), spec = boatSpec(boatId, save.up);
  const seed = (isl.n ? isl.n * 7919 : (isl.daily ?? isl.storm ?? 0) * 104729 + 17) >>> 0;
  const sim = makeSim({
    boat: boatId, up: save.up, wl, cx, W: W0, island: isl, seed, voyageS: VOYAGE_S,
    buoys: () => save.buoys, useBuoy: () => { save.buoys--; persist(); },
  });
  const queue = isl.cargo.slice();
  const hook = { id: null, rot: 0, x: cx, y: boomY + 30, come: 0, wait: 0 };
  let phase = 'load', T = 0, acc = 0, dragging = false, freeUndo = 1, undosUsed = 0, sx = 0, arriveT = 0, result = null;
  const fx = [], floaters = [];
  let smokeT = 0, creakT = 0, gullT = 4, gull = null, lastA = 0, moved = 0, dropped = 0, rotated = false;
  const stormy = isl.storm !== undefined;
  const guide = makeGuide();

  music('lasta'); loop('harbor', 1); loop('sea', 0);
  nextItem();

  function nextItem() {
    hook.id = queue.length ? queue.shift() : null;
    hook.rot = 0; hook.come = hook.id ? 1 : 0;
    if (hook.id) play('crane');
  }
  const dims = (id, rot) => { const c = CARGO[id]; return (Math.round(rot / (Math.PI / 2)) % 2) ? [c.h, c.w] : [c.w, c.h]; };
  function hookY() {
    const h = hook.id ? dims(hook.id, hook.rot)[1] : 10;
    const want = Math.min(wl - 150, sim.top() - h - HOLD_Y - 22);
    return Math.max(boomY + 10, want);
  }
  const canDrop = () => phase === 'load' && hook.id && hook.come <= 0.05;
  const undosLeft = () => freeUndo + save.undos;

  function drop() {
    if (!canDrop()) return;
    const [, h] = dims(hook.id, hook.rot);
    sim.drop(hook.id, hook.x, hook.y + HOLD_Y + h / 2, hook.rot);
    play('release'); dropped++;
    if (CARGO[hook.id].live) play('goat', { delay: 0.3 });
    hook.id = null; hook.wait = 0.55;
    guide.event('drop');
  }
  function rotate() {
    if (phase !== 'load' || !hook.id || CARGO[hook.id].round) return;
    hook.rot = (hook.rot + Math.PI / 2) % (Math.PI * 2); rotated = true; guide.event('rotate');
  }
  function undo() {
    if (phase !== 'load' || !sim.items.length) return;
    if (undosLeft() <= 0) { G.menus.show('shop', { focus: 'buoy' }); return; }
    const id = sim.undo(); if (!id) return;
    if (freeUndo > 0) freeUndo--; else { save.undos--; persist(); }
    undosUsed++;
    // saken går tillbaka till kroken (det som hängde där läggs först i kön igen)
    if (hook.id) queue.unshift(hook.id);
    hook.id = id; hook.rot = 0; hook.come = 0.6; hook.wait = 0;
    // flytande saker från samma sak tas bort
    const fi = floaters.findIndex((f) => f.id === id); if (fi >= 0) floaters.splice(fi, 1);
    play('crane');
  }
  function castOff() {
    if (phase !== 'load' || !sim.items.some((it) => it.state === 'board' || it.state === 'fall')) return;
    if (hook.id) { queue.unshift(hook.id); hook.id = null; }
    phase = 'sail'; sim.setMode('voyage'); T = 0;
    play('whistle'); play('bell', { delay: 0.6 });
    music('resa'); loop('harbor', 0); loop('sea', 1);
    if (stormy) play('thunder', { delay: 3 });
    guide.event('sail');
    G.st8Once('forsta_tur');
  }

  // ---------- resultatet ----------
  function finish() {
    const delivered = [], lost = [];
    for (const it of sim.items) {
      if (it.state === 'saved') delivered.push(it.id);
      else if (it.state === 'lost') lost.push(it.id);
      else if (it.body.position.y < wl + 4) delivered.push(it.id);
      else lost.push(it.id);
    }
    const r = tripResult(isl, delivered, lost, queue.length + (hook.id ? 1 : 0));
    r.deliveredN = delivered.length; r.lostN = lost.length; r.delivered = delivered; r.lost = lost;
    r.bonus = Math.round(r.pay * streakBonus()); r.pay += r.bonus;
    if (stormy) { if (stormPaid(isl.storm)) { r.pay = Math.round(r.pay / 3); r.stormDone = true; } else if (r.stars > 0) markStorm(isl.storm); }
    if (isl.daily !== undefined) { recordDaily(isl.daily, delivered.length, r.pay); }
    const rec = recordTrip(isl, r);
    Object.assign(r, rec, { isl, undosUsed });
    result = r;
    return r;
  }

  // ---------- guiden (hamnkapten Kajsa, första turen; kan visas igen från inställningarna) ----------
  function makeGuide() {
    const on = isl.n === 1 && !save.tut.guide;
    const S = [
      { k: 'drag', s: 'Dra med fingret åt sidan för att flytta kroken.', at: () => ({ x: hook.x - 12, y: hook.y, w: 24, h: 34 }), done: () => moved > 24 },
      { k: 'drop', s: 'Lyft fingret, så släpper kroken lasten på däck.', at: () => ({ x: cx - spec.L / 2, y: wl - 30, w: spec.L, h: 26 }), done: () => dropped > 0 },
      { k: 'rotate', s: 'Tryck på Vrid för att vända saken innan du släpper den.', at: () => btnRect.rot, done: () => rotated || dropped > 1 },
      { k: 'clino', s: 'Mätaren visar hur båten krängar. Håll visaren i det gröna!', at: () => clinoRect, tap: true },
      { k: 'go', s: 'Allt på däck? Tryck på KASTA LOSS och ge dig av!', at: () => btnRect.go, when: () => !hook.id && !queue.length, done: () => phase !== 'load' },
      { k: 'waves', s: 'Vågorna gungar båten i 15 sekunder. Det som ramlar i sjön dras från lönen.', at: () => ({ x: 0, y: wl - 4, w: ui.W, h: 20 }), when: () => phase === 'sail', timeout: 4.5 },
    ];
    let i = on ? 0 : S.length, shownT = 0;
    const g = {
      active: () => i < S.length && (S[i].when ? S[i].when() : phase === 'load'),
      cur: () => S[i],
      event(e) { if (i < S.length && S[i].k === 'rotate' && e === 'drop' && dropped >= 2) g.next(); },
      next() { i++; shownT = 0; if (i >= S.length) end(); },
      skip() { i = S.length; end(); },
      tick(dt) {
        if (i >= S.length) return;
        const s = S[i];
        if (s.k === 'rotate' && dropped < 1) return;            // vrid visas på andra saken
        if (s.k === 'clino' && dropped < 2) return;
        if (!g.active()) return;
        shownT += dt;
        if (s.done?.() || (s.timeout && shownT > s.timeout)) g.next();
      },
      visible() {
        if (i >= S.length) return false; const s = S[i];
        if (s.k === 'rotate' && dropped < 1) return false;
        if (s.k === 'clino' && dropped < 2) return false;
        return g.active();
      },
      on,
    };
    function end() { if (!save.tut.guide) { save.tut.guide = 1; persist(); G.st8Once('intro_klar'); } }
    return g;
  }
  let clinoRect = { x: 4, y: top0 + 24, w: 64, h: 36 };
  const btnRect = { rot: { x: 8, y: bot0 - 30, w: 24, h: 24 }, go: { x: 0, y: 0, w: 0, h: 0 }, undo: { x: 0, y: 0, w: 24, h: 24 } };

  // ---------- uppdatering ----------
  function update(dt) {
    T += dt;
    acc += dt * 1000;
    let n = 0;
    while (acc >= STEP && n < 5) { sim.step(); acc -= STEP; n++; }
    if (n === 5) acc = 0;
    // händelser från fysiken
    for (const e of sim.events.splice(0)) {
      if (e.e === 'land') {
        const C0 = CARGO[e.it.id];
        if (e.v > 0.6) play(C0.heavy ? 'land_heavy' : C0.soft || C0.live ? 'land_soft' : 'land_wood', {});
        e.it.landT = T;
        fx.push({ n: 'dust', x: e.it.body.position.x - 4, y: e.it.body.bounds.max.y - 6, t: 0, life: 0.5 });
      } else if (e.e === 'splash') {
        const C0 = CARGO[e.it.id];
        play(C0.w * C0.h > 300 ? 'splash' : 'splash_small');
        fx.push({ n: 'splash', x: e.x - 14, y: wl - 16, t: 0, life: 0.75 });
        floaters.push({ id: e.it.id, x: e.x, y: wl, a: e.it.lostAt.a, t: 0, sink: !!C0.heavy });
        if (C0.live) play('goat', { delay: 0.4 });
      } else if (e.e === 'save') {
        play('buoy');
        fx.push({ n: 'buoy', x: e.it.lostAt.x - 7, y: wl - 8, t: 0, life: 2, vy: -14 });
        G.flash = { s: t('Räddningsbojen fångade lasten!'), life: 2 };
      }
    }
    // kroken
    if (phase === 'load') {
      if (!hook.id && hook.wait > 0) { hook.wait -= dt; if (hook.wait <= 0) nextItem(); }
      hook.come = Math.max(0, hook.come - dt * 2.2);
      const [w] = hook.id ? dims(hook.id, hook.rot) : [10];
      hook.x = Math.max(44 + w / 2, Math.min(ui.W - 6 - w / 2, hook.x));
      const ty = hookY();
      hook.y += (ty - hook.y) * Math.min(1, dt * 8);
    }
    // resan
    if (phase === 'sail') {
      const v = SAIL_SPEED * Math.min(1, T / 1.5) * Math.min(1, Math.max(0.15, (VOYAGE_S - T) / 2));
      sx += v * dt;
      if (T >= VOYAGE_S) { phase = 'arrive'; arriveT = 0; sim.setMode('harbor'); play('arrive'); loop('sea', 0.4); music(null); }
    }
    if (phase === 'arrive') {
      arriveT += dt;
      if (arriveT > 1.2 && !result) {
        const r = finish();
        G.onTrip(r);
      }
    }
    // rök, gnissel, måsar
    smokeT -= dt;
    if (smokeT <= 0) { smokeT = phase === 'sail' ? 0.18 : 0.45; if (chim) fx.push({ n: 'smoke', x: chim.x - 5, y: chim.y - 8, t: 0, life: 0.9, vx: phase === 'sail' ? -22 : -3, vy: -10 }); }
    const da = Math.abs(sim.angle - lastA); lastA = sim.angle;
    creakT -= dt; if (da > 0.006 && creakT <= 0 && Math.abs(sim.angle) > 0.06) { play('creak'); creakT = 1.6; }
    if (phase === 'sail' && Math.random() < dt * 0.5) play('wave');
    gullT -= dt; if (gullT <= 0) { gull = { x: -20, y: boomY - 30 + Math.random() * 30, t: 0 }; gullT = 9 + Math.random() * 10; if (Math.random() < 0.5) play('gull'); }
    if (gull) { gull.x += dt * 34; gull.t += dt; if (gull.x > ui.W + 20) gull = null; }
    for (const f of fx) { f.t += dt; f.x += (f.vx || 0) * dt; f.y += (f.vy || 0) * dt; }
    for (let i = fx.length - 1; i >= 0; i--) if (fx[i].t > fx[i].life) fx.splice(i, 1);
    for (const f of floaters) { f.t += dt; if (phase === 'sail') f.x -= (SAIL_SPEED * 0.9) * dt; if (f.sink) f.y += dt * 9; }
    for (let i = floaters.length - 1; i >= 0; i--) if (floaters[i].x < -40 || floaters[i].y > wl + 60) floaters.splice(i, 1);
    guide.tick(dt);
  }

  let chim = null;
  // ---------- ritning ----------
  function drawScene(ctx) {
    const dy = (ui.H - ui.safeB) - bot0;          // skärmen ändrade höjd: flytta världen
    ctx.save(); ctx.translate(0, dy);
    const env = sim.st.env || 0, dark = stormy && phase !== 'load';
    D.sky(ctx, isl.arch, horizon, dark);
    if (!dark) { if (!draw(ctx, 'sun', ui.W - 52, top0 + 30)) { ctx.fillStyle = '#fbdc72'; ctx.fillRect(ui.W - 46, top0 + 34, 14, 14); } }
    D.clouds(ctx, horizon, T + 40, sx, dark);
    D.isles(ctx, isl.arch, horizon, sx);
    D.seaBack(ctx, horizon, wl, T, sx, dark);
    if (gull) draw(ctx, 'gull', gull.x, gull.y + Math.sin(gull.t * 3) * 3, Math.floor(gull.t * 8));
    // kajen och kranen (glider bort när båten lämnar)
    const qx = -sx * 1.0;
    if (qx > -140) {
      D.quay(ctx, wl, qx);
      if (phase === 'load') {
        const ks = spr('kajsa');
        if (ks) draw(ctx, 'kajsa', qx + 44, wl - 36 - ks.h, animFrame('kajsa', guide.visible() ? 'point' : 'idle', T));
      }
      D.crane(ctx, wl, boomY, phase === 'load' ? hook.x : null, hook.y, qx);
    }
    // mottagarbryggan
    let dockX = null;
    if (phase !== 'load') {
      const left = Math.max(0, VOYAGE_S - T);
      dockX = Math.round(ui.W - 58 + (phase === 'sail' ? left * 34 : 0));
      if (dockX < ui.W + 10) D.dock(ctx, wl, dockX);
    }
    // flytande saker (bakom vattnet)
    for (const f of floaters) D.cargoAt(ctx, f.id, f.x, f.y - 3 + Math.sin(f.t * 2.4) * 1.5, f.a + Math.sin(f.t * 1.7) * 0.15);
    // båten och lasten
    const o = sim.deckOrigin();
    chim = D.boat(ctx, spec, o, save.up.keel | 0, T);
    const tilting = Math.abs(sim.st.w) > 0.25;
    for (const it of sim.items) {
      if (it.state === 'lost' || it.state === 'saved') continue;
      const C0 = CARGO[it.id];
      let fr = 0;
      if (C0.frames === 4) fr = (Math.floor(T * 2 + it.order) % 9 === 0) ? 2 : (Math.floor(T * 3 + it.order) % 5 === 0 ? 1 : 0);
      else if (tilting || (it.landT && T - it.landT < 0.25)) fr = 1;
      D.cargo(ctx, it.id, it.body.position.x, it.body.position.y, it.body.angle, it.dx, it.dy, fr);
    }
    // kroken med saken och siktlinjen
    if (phase === 'load' && hook.id) {
      const [w, h] = dims(hook.id, hook.rot);
      const yy = hook.y - hook.come * 50;
      const cyI = yy + HOLD_Y + h / 2;
      // siktlinje till där saken landar
      const land = landingY(hook.x, w, cyI + h / 2);
      ctx.fillStyle = 'rgba(255,253,246,0.55)';
      for (let y = Math.round(cyI + h / 2 + 3); y < land - 2; y += 4) ctx.fillRect(Math.round(hook.x), y, 1, 2);
      ctx.fillRect(Math.round(hook.x - w / 2), Math.round(land) - 1, Math.round(w), 1);
      D.cargoAt(ctx, hook.id, hook.x, cyI, hook.rot, CARGO[hook.id].frames === 4 ? Math.floor(T * 3) % 4 : 0);
    }
    D.seaFront(ctx, wl + sim.st.heave * 0.7, T, 1.2 + env * (2 + isl.wave * 40), sx, dark);
    if (dark && phase === 'sail') {
      if (spr('rain')) for (let x = -((T * 60) % 32); x < ui.W; x += 32) for (let y = ((T * 140) % 64) - 64; y < ui.H; y += 64) draw(ctx, 'rain', x, y);
      if (Math.floor(T * 10) % 47 === 0) { ctx.fillStyle = 'rgba(255,255,240,0.18)'; ctx.fillRect(0, 0, ui.W, ui.H); }
    }
    // öborna på bryggan
    if (dockX !== null && dockX < ui.W) {
      const mood = phase === 'arrive' ? (sim.counts().lost > sim.items.length / 2 ? 'sad' : 'cheer') : 'idle';
      ['islander_a', 'islander_b', 'islander_c'].forEach((n, k) => { const s = spr(n); if (s) draw(ctx, n, dockX + 8 + k * 16, wl - 24 - s.h, animFrame(n, mood, T + k * 0.3)); });
    }
    // partiklar
    for (const f of fx) {
      const s = spr(f.n);
      if (s) draw(ctx, f.n, f.x, f.y, Math.floor((f.t / f.life) * (s.frames || 1)));
      else if (f.n === 'splash') { ctx.fillStyle = '#eaf6fb'; const k = f.t / f.life; ctx.fillRect(Math.round(f.x + 6 - k * 6), Math.round(f.y + 10 - k * 10), 16 + k * 12, 3); }
      else if (f.n === 'smoke') { ctx.fillStyle = 'rgba(244,236,214,0.6)'; ctx.fillRect(Math.round(f.x), Math.round(f.y), 4 + f.t * 6, 4 + f.t * 6); }
    }
    ctx.restore();
  }
  // var saken landar om den släpps rakt ner: överkanten på det som ligger under (kroppar i kolumnen)
  function landingY(x, w, fromY) {
    let y = wl - 2;
    const x0 = x - w / 2 + 1, x1 = x + w / 2 - 1;
    for (const b of sim.engine.world.bodies) {
      const bb = b.bounds;
      if (bb.max.x < x0 || bb.min.x > x1 || bb.max.y < fromY) continue;
      for (const p of (b.parts.length > 1 ? b.parts.slice(1) : [b])) { const q = p.bounds; if (q.max.x < x0 || q.min.x > x1 || q.min.y < fromY - 1) continue; y = Math.min(y, q.min.y); }
    }
    return y;
  }

  // ---------- HUD ----------
  function drawHud(ctx) {
    const top = ui.safeT, bot = ui.H - ui.safeB;
    roundButton(ctx, 4, top + 3, 'pause', () => G.menus.show('pause'), { sound: 'open' });
    // ön och mynten
    const name = isl.n ? t('Ö {0}/{1}', isl.n, ISLAND_COUNT) : LANG === 'en' ? isl.en : isl.sv;
    const sub = isl.n ? (LANG === 'en' ? isl.en : isl.sv) : '';
    text(ctx, name, ui.W / 2 + 4, top + 5, { font: 'med', align: 'center', color: C.paper, outline: C.ink });
    if (sub) text(ctx, fit(sub, ui.W - 120, 'small'), ui.W / 2 + 4, top + 16, { font: 'small', align: 'center', color: C.paper, outline: C.ink });
    const cs = String(save.coins), cw = tw(cs) + 22;
    nine(ctx, 'hud_coin', ui.W - cw - 4, top + 6, cw, 15, (c, X, Y, W, H) => { c.fillStyle = C.ink; c.fillRect(X, Y, W, H); });
    icon(ctx, 's_coin', ui.W - cw, top + 8);
    text(ctx, cs, ui.W - 8, top + 10, { align: 'right', color: C.sun2 });
    // krängningsmätaren
    const cr = { x: 4, y: top + 28, w: 64, h: 36 }; clinoRect = cr;
    if (!draw(ctx, 'clino', cr.x, cr.y)) { nine(ctx, 'panel_navy', cr.x, cr.y, cr.w, cr.h); ctx.fillStyle = '#74ab4f'; ctx.fillRect(cr.x + 26, cr.y + 6, 12, 4); }
    const deg = sim.angle * 57.3, va = Math.max(-80, Math.min(80, deg)) / 57.3;
    const px0 = cr.x + 32, py0 = cr.y + 32;
    ctx.strokeStyle = Math.abs(deg) > 18 ? C.red : Math.abs(deg) > 8 ? C.sun : C.ink; ctx.lineWidth = 1.5;
    ctx.beginPath(); ctx.moveTo(px0, py0); ctx.lineTo(px0 + Math.sin(va) * 25, py0 - Math.cos(va) * 25); ctx.stroke();
    ctx.fillStyle = C.ink; ctx.fillRect(px0 - 1, py0 - 1, 3, 3);
    // lastlistan: nästa saker
    if (phase === 'load') {
      const list = queue.slice(0, 5);
      const lx = ui.W - 4 - 5 * 15;
      text(ctx, t('Kvar: {0}', queue.length + (hook.id ? 1 : 0)), ui.W - 4, top + 26, { font: 'small', align: 'right', color: C.paper, outline: C.ink });
      list.forEach((id, k) => { const x = lx + k * 15, y = top + 34; nine(ctx, k === 0 ? 'slot_next' : 'slot', x, y, 14, 14, (c, X, Y, Wd, Hd) => { c.fillStyle = 'rgba(244,236,214,0.8)'; c.fillRect(X, Y, Wd, Hd); }); D.cargoIcon(ctx, id, x + 1, y + 1); });
      if (isl.want && !isl.daily && isl.storm === undefined) {
        const ws = t('{0} väntar på: {1}', LANG === 'en' ? isl.en : isl.sv, t(CARGO[isl.want].sv));
        text(ctx, fit(ws, ui.W - 80, 'small'), ui.W - 4, top + 52, { font: 'small', align: 'right', color: C.paper, outline: C.ink });
      }
      // knapparna
      const by = bot - 30;
      btnRect.rot = { x: 8, y: by + 2, w: 24, h: 24 };
      const round = hook.id && CARGO[hook.id].round;
      roundButton(ctx, 8, by + 2, 'rotate', rotate, { sound: round ? 'fel' : 'click' });
      text(ctx, t('Vrid'), 20, by + 28, { font: 'small', align: 'center', color: C.paper, outline: C.ink });
      const gw = Math.min(118, ui.W - 90), gx = (ui.W - gw) >> 1;
      btnRect.go = { x: gx, y: by, w: gw, h: 28 };
      const any = sim.items.some((it) => it.state === 'board' || it.state === 'fall');
      const left = queue.length + (hook.id ? 1 : 0);
      button(ctx, gx, by, gw, 28, t('KASTA LOSS'), castOff, { color: 'red', disabled: !any, sound: 'click', sub: left && any ? t('{0} kvar på kajen', left) : null, font: 'big' });
      const ux = ui.W - 32;
      btnRect.undo = { x: ux, y: by + 2, w: 24, h: 24 };
      roundButton(ctx, ux, by + 2, 'undo', undo, { badge: undosLeft(), badgeColor: undosLeft() ? C.blue2 : C.red });
      text(ctx, t('Ångra'), ux + 12, by + 28, { font: 'small', align: 'center', color: C.paper, outline: C.ink });
    } else if (phase === 'sail') {
      const by = bot - 22, bw = ui.W - 60;
      const dest = isl.n ? (LANG === 'en' ? isl.en : isl.sv) : t('hamnen');
      text(ctx, t('Mot {0}', dest), ui.W / 2, by - 12, { align: 'center', color: C.paper, outline: C.ink });
      bar(ctx, 30, by, bw, Math.min(1, T / VOYAGE_S), 9, true);
      icon(ctx, 'boat', 30 + Math.min(1, T / VOYAGE_S) * (bw - 16), by - 4);
      const c = sim.counts();
      if (c.lost) text(ctx, t('I sjön: {0}', c.lost), 30, by + 13, { font: 'small', color: C.paper, outline: C.red });
      if (save.buoys) { icon(ctx, 's_buoy', ui.W - 52, by + 12); text(ctx, String(save.buoys), ui.W - 40, by + 13, { font: 'small', color: C.paper, outline: C.ink }); }
    }
    // guiden
    if (guide.visible()) drawGuide(ctx);
  }
  function drawGuide(ctx) {
    const s = guide.cur(), r = s.at();
    // ring kring det hon pratar om
    const pulse = Math.floor(T * 3) % 2;
    ctx.strokeStyle = pulse ? C.sun : C.paper; ctx.lineWidth = 1;
    ctx.strokeRect(Math.round(r.x) - 2.5, Math.round(r.y) - 2.5, Math.round(r.w) + 5, Math.round(r.h) + 5);
    // pratbubblan: över eller under målet
    const bw = Math.min(ui.W - 16, 200), lines = wrap(t(s.s), bw - 54, 'med'), bh = Math.max(44, lines.length * lineH('med') + 24);
    const below = r.y < ui.H * 0.45;
    let by = below ? r.y + r.h + 10 : r.y - bh - 12;
    by = Math.max(ui.safeT + 2, Math.min(ui.H - ui.safeB - bh - 2, by));
    const bx = (ui.W - bw) >> 1;
    nine(ctx, 'bubble', bx, by, bw, bh, (c, X, Y, Wd, Hd) => { c.fillStyle = C.ink; c.fillRect(X, Y, Wd, Hd); c.fillStyle = C.paper; c.fillRect(X + 1, Y + 1, Wd - 2, Hd - 2); });
    if (!draw(ctx, 'kajsa_face_' + (s.k === 'waves' ? 'wow' : s.k === 'clino' ? 'neutral' : 'happy'), bx + 5, by + 4)) { ctx.fillStyle = C.sun; ctx.fillRect(bx + 6, by + 6, 34, 34); }
    lines.forEach((l, k) => text(ctx, l, bx + 48, by + 7 + k * lineH('med'), { color: C.ink }));
    const sk = t('Hoppa över guiden');
    text(ctx, sk, bx + bw - 6, by + bh - 11, { font: 'small', align: 'right', color: C.blue2 });
    ui.hit(bx + bw - tw(sk, 'small') - 12, by + bh - 16, tw(sk, 'small') + 12, 16, () => guide.skip());
    if (s.tap) { text(ctx, t('Tryck för att fortsätta'), bx + 48, by + bh - 11, { font: 'small', color: C.grey }); ui.hit(bx, by, bw - tw(sk, 'small') - 14, bh, () => guide.next()); }
  }

  return {
    name: 'play', isl,
    draw(ctx, dt) {
      const m = G.menus.open;
      if (!m || m === 'harbor' || m === 'reward' || (phase !== 'load' && m !== 'pause' && m !== 'settings' && m !== 'confirm')) update(dt);
      drawScene(ctx);
      if (!result) drawHud(ctx);
    },
    pointerDown(x, y) { if (phase !== 'load') return; dragging = true; if (hook.id) { moved += Math.abs(x - hook.x); hook.x = x; } },
    pointerMove(x) { if (!dragging || phase !== 'load') return; if (hook.id) { moved += Math.abs(x - hook.x); hook.x = x; } },
    pointerUp() { if (!dragging) return; dragging = false; drop(); },
    leave() { sim.destroy(); loop('sea', 0); loop('harbor', 0); },
    retry() { G.goto('play', isl); },
    get phase() { return phase; },
    showGuideAgain() { save.tut.guide = 0; persist(); },
    _test: { sim, hook, queue, drop, rotate, undo, castOff, guide, get phase() { return phase; }, get T() { return T; }, set T(v) { T = v; } },
  };
}
