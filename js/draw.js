// Ritningen som delas av startskärmen, spelet och varvet: himmel, öar, hav, båten, kajen och kranen.
// Allt ritas i spelpixlar. Saknas en bild (grafiken ritas parallellt) ritas en enkel reserv, så att spelet alltid går.
import { ui, C } from './ui.js';
import { spr, draw, animFrame, assets } from './assets.js';
import { BOATS, CARGO } from './data.js';
import { DECK_ROW } from './physics.js';

const SKY_TOP = ['#8fcbe6', '#a9cfe6', '#5e4f97'];
// himmel: en 8 px bred remsa som kaklas i sidled; ovanför remsan fylls med översta färgen
export function sky(ctx, arch = 1, horizon, storm = false) {
  const name = storm ? 'sky_storm' : 'sky_' + arch, s = spr(name);
  if (!s) { const g = ctx.createLinearGradient(0, 0, 0, horizon); g.addColorStop(0, storm ? '#4f5d73' : SKY_TOP[arch - 1]); g.addColorStop(1, storm ? '#a5b2bd' : '#eaf6fb'); ctx.fillStyle = g; ctx.fillRect(0, 0, ui.W, horizon); return; }
  const top = horizon - s.h;
  if (top > 0) { ctx.drawImage(s.img, 0, 0, 1, 1, 0, 0, ui.W, top + 1); }
  for (let x = 0; x < ui.W; x += s.w) draw(ctx, name, x, top);
}
// moln som driver (t = tid i sekunder, sx = hur långt båten gått)
const CLOUDS = [[0.1, 0.18, 'cloud_a', 3], [0.55, 0.1, 'cloud_b', 5], [0.85, 0.27, 'cloud_c', 4], [0.35, 0.32, 'cloud_b', 6]];
export function clouds(ctx, horizon, t, sx = 0, storm = false) {
  for (const [fx, fy, n, sp] of CLOUDS) {
    const name = storm ? (n === 'cloud_a' ? 'cloud_storm_a' : 'cloud_storm_b') : n;
    const s = spr(name), w = s?.w || 40, span = ui.W + w * 2;
    const x = ((fx * span - t * sp - sx * 0.08) % span + span) % span - w;
    const y = Math.round(horizon * fy + 4);
    if (!draw(ctx, name, x, y)) { ctx.fillStyle = storm ? '#76869a' : '#fffdf6'; ctx.fillRect(Math.round(x), y, 30, 8); }
  }
}
// öarna vid horisonten (kaklade) och en närmare ö
export function isles(ctx, arch, horizon, sx = 0, near = true) {
  const name = 'isles_' + arch, s = spr(name);
  if (s) { const off = Math.round(-(sx * 0.15) % s.w); for (let x = off - s.w; x < ui.W; x += s.w) draw(ctx, name, x, horizon - s.h); }
  else { ctx.fillStyle = '#8fcbe6'; ctx.fillRect(0, horizon - 6, ui.W, 6); }
  if (near) { const n = spr('isles_near_' + arch); if (n) { const span = ui.W + n.w * 2; const x = ((ui.W * 0.55 - sx * 0.35) % span + span) % span - n.w; draw(ctx, 'isles_near_' + arch, x, horizon - n.h + 6); } }
}
// havet bakom båten: fjärden från horisonten ner till vattenlinjen, med glitter
export function seaBack(ctx, horizon, wl, t, sx = 0, dark = false) {
  const g = ctx.createLinearGradient(0, horizon, 0, wl + 4);
  g.addColorStop(0, dark ? '#4f5d73' : '#8fcbe6'); g.addColorStop(0.35, dark ? '#2a5d93' : '#5aa3d4'); g.addColorStop(1, dark ? '#1f4470' : '#3a7bb8');
  ctx.fillStyle = g; ctx.fillRect(0, horizon, ui.W, wl - horizon + 6);
  const gl = spr('glint');
  for (let i = 0; i < 9; i++) {
    const x = ((i * 53 + 17 - sx * (0.2 + (i % 3) * 0.1)) % (ui.W + 20) + ui.W + 20) % (ui.W + 20) - 10, y = horizon + 4 + ((i * 29) % Math.max(8, wl - horizon - 10));
    if (gl) draw(ctx, 'glint', x, y, Math.floor(t * 4 + i)); else if (Math.sin(t * 3 + i) > 0.6) { ctx.fillStyle = '#eaf6fb'; ctx.fillRect(Math.round(x), Math.round(y), 3, 1); }
  }
}
// vattenytans form (samma för den bakre och den främre ytan)
export const surfY = (x, wl, t, amp, sx = 0) => wl + amp * (Math.sin((x + sx) * 0.07 - t * 2.1) * 0.6 + Math.sin((x + sx) * 0.031 + t * 1.3) * 0.4);
// vattnet framför båten: ytan med skum och djupet under (täcker skrovet under vattenlinjen)
export function seaFront(ctx, wl, t, amp, sx = 0, dark = false) {
  const H = ui.H;
  ctx.fillStyle = dark ? 'rgba(31,68,112,0.92)' : 'rgba(42,93,147,0.9)';
  ctx.beginPath(); ctx.moveTo(0, H);
  for (let x = 0; x <= ui.W; x += 3) ctx.lineTo(x, Math.round(surfY(x, wl, t, amp, sx)) + 2);
  ctx.lineTo(ui.W, H); ctx.closePath(); ctx.fill();
  // djupare band
  ctx.fillStyle = dark ? '#172f52' : '#1f4470'; ctx.fillRect(0, wl + 26, ui.W, H - wl - 26);
  ctx.fillStyle = dark ? '#0e1828' : '#172f52'; ctx.fillRect(0, wl + 48, ui.W, H - wl - 48);
  // skumkanten
  const wt = spr('wave_tile');
  if (wt) { const off = Math.round(-((sx + t * 12) % wt.w)); for (let x = off - wt.w; x < ui.W; x += wt.w) draw(ctx, 'wave_tile', x, Math.round(surfY(x + wt.w / 2, wl, t, amp, sx)) - 1, Math.floor(t * 5)); }
  else { ctx.fillStyle = '#eaf6fb'; for (let x = 0; x < ui.W; x += 2) if (Math.sin(x * 0.4 + t * 4) > 0.3) ctx.fillRect(x, Math.round(surfY(x, wl, t, amp, sx)) + 1, 2, 1); }
}

// ---------- båten ----------
// rita båten med däckets mitt (på däckhöjd) i (o.x, o.y), vinkel o.a. spec = boatSpec(). → där skorstenen är (värld)
export function boat(ctx, spec, o, keel = 0, t = 0) {
  const B = spec.B, L = spec.L, id = spec.id;
  ctx.save();
  ctx.translate(o.x, o.y); ctx.rotate(o.a);
  const x0 = Math.round(-L / 2), y0 = -DECK_ROW;
  if (keel > 0 && !draw(ctx, 'keel_' + keel, -20, 40 - DECK_ROW - 1)) { ctx.fillStyle = '#4f5d73'; ctx.fillRect(-8 - keel * 3, 17, 16 + keel * 6, 2 + keel); }
  const st = spr(id + '_stern');
  if (st) {
    draw(ctx, id + '_stern', x0, y0);
    for (let i = 0; i < spec.mids; i++) draw(ctx, id + '_mid', x0 + B.stern + i * 8, y0);
    draw(ctx, id + '_bow', x0 + B.stern + spec.mids * 8, y0);
  } else {
    // reserv: rött skrov, vit rand, hytt
    ctx.fillStyle = '#16243a'; ctx.fillRect(x0, 0, L, 17);
    ctx.fillStyle = id === 'barge' ? '#335f35' : id === 'cat' ? '#f4ecd6' : id === 'steam' ? '#f4ecd6' : '#d8432f'; ctx.fillRect(x0 + 1, 1, L - 2, 8);
    ctx.fillStyle = '#fffdf6'; ctx.fillRect(x0 + 1, 3, L - 2, 1);
    ctx.fillStyle = '#1f4470'; ctx.fillRect(x0 + 2, 9, L - 4, 7);
    const [cx, cy, cw, ch] = B.cab; ctx.fillStyle = '#16243a'; ctx.fillRect(x0 + cx, cy - DECK_ROW, cw, ch); ctx.fillStyle = '#f4ecd6'; ctx.fillRect(x0 + cx + 1, cy - DECK_ROW + 1, cw - 2, ch - 1);
    if (B.chim) { ctx.fillStyle = '#16243a'; ctx.fillRect(x0 + B.chim[0] - 2, y0, 5, 10); ctx.fillStyle = '#d8432f'; ctx.fillRect(x0 + B.chim[0] - 2, y0 + 2, 5, 2); }
  }
  // repen i fören (kanten som håller lasten): rep-nivån syns som stöttor med rep
  if (spec.lip > 2) { ctx.fillStyle = '#86582f'; const bx = Math.round(L / 2) - 5; ctx.fillRect(bx, -spec.lip, 2, spec.lip); ctx.fillStyle = '#ebc58f'; for (let k = 1; k < spec.lip; k += 2) ctx.fillRect(bx - 3, -k, 3, 1); }
  ctx.restore();
  if (!B.chim) return null;
  const c = Math.cos(o.a), s = Math.sin(o.a), lx = -L / 2 + B.chim[0], ly = -DECK_ROW + B.chim[1];
  return { x: o.x + c * lx - s * ly, y: o.y + s * lx + c * ly };
}

// en lastsak: kroppens läge (x, y), vinkel a, bildens hörn (dx, dy) relativt kroppen. frame = bildruta
export function cargo(ctx, id, x, y, a, dx, dy, frame = 0) {
  const Cg = CARGO[id];
  ctx.save(); ctx.translate(x, y); ctx.rotate(a);
  if (!draw(ctx, id, Math.round(dx), Math.round(dy), frame)) {
    ctx.fillStyle = '#4a2a22'; ctx.fillRect(Math.round(dx), Math.round(dy), Cg.w, Cg.h);
    ctx.fillStyle = id === 'piano' ? '#2e2d3a' : id === 'goat' ? '#f4ecd6' : id === 'cake' ? '#f7aac0' : id === 'lens' ? '#fbdc72' : id === 'plant' ? '#74ab4f' : '#cf9d62';
    ctx.fillRect(Math.round(dx) + 1, Math.round(dy) + 1, Cg.w - 2, Cg.h - 2);
  }
  ctx.restore();
}
// samma sak sedd rakt (i kroken, i listor): bildens mitt i (cx, cy)
export function cargoAt(ctx, id, cx, cy, rot = 0, frame = 0) {
  const Cg = CARGO[id];
  cargo(ctx, id, cx, cy, rot, -Cg.w / 2, -Cg.h / 2, frame);
}
export const cargoIcon = (ctx, id, x, y) => { if (!draw(ctx, 'ic_' + id, x, y)) { ctx.fillStyle = '#cf9d62'; ctx.fillRect(x + 2, y + 2, 8, 8); } };

// ---------- kajen och kranen ----------
// kajen mot vänsterkanten, x-förskjutning ox (när båten lämnar hamnen). → kajdäckets y
export function quay(ctx, wl, ox = 0) {
  const s = spr('quay');
  if (s) { draw(ctx, 'warehouse', ox + 26 - 28, wl - 36 - 48 + 2); draw(ctx, 'quay', ox + 0, wl + 28 - s.h); }
  else { ctx.fillStyle = '#74666a'; ctx.fillRect(ox, wl - 36, 56, 80); ctx.fillStyle = '#ad7a45'; ctx.fillRect(ox, wl - 38, 58, 3); }
  return wl - 36;
}
// kranen: torn på kajen, bom ut till höger på höjden boomY, löpkatten i hookX, kroken i hookY
export function crane(ctx, wl, boomY, hookX, hookY, ox = 0) {
  const deck = wl - 36, mx = ox + 18;
  const base = spr('crane_base');
  if (base) draw(ctx, 'crane_base', mx - 16, deck - base.h); else { ctx.fillStyle = '#d6962a'; ctx.fillRect(mx - 10, deck - 30, 20, 30); }
  const mast = spr('crane_mast'), top = boomY - 10, mastBot = deck - (base?.h || 30);
  if (mast) { for (let y = mastBot - mast.h; y > top - mast.h; y -= mast.h) draw(ctx, 'crane_mast', mx - 8, y); }
  else { ctx.fillStyle = '#f5c242'; ctx.fillRect(mx - 5, top, 10, mastBot - top); }
  // bommen
  const bm = spr('crane_boom');
  if (bm) { for (let x = mx + 10; x < ui.W + bm.w; x += bm.w) draw(ctx, 'crane_boom', x, boomY - 5); }
  else { ctx.fillStyle = '#f5c242'; ctx.fillRect(mx, boomY - 4, ui.W - mx, 6); ctx.fillStyle = '#9c6420'; ctx.fillRect(mx, boomY + 1, ui.W - mx, 1); }
  if (!draw(ctx, 'crane_cab', mx - 18, boomY - 22)) { ctx.fillStyle = '#d6962a'; ctx.fillRect(mx - 14, boomY - 20, 24, 18); }
  if (hookX === null) return;
  // linan och kroken
  const tr = spr('crane_trolley');
  if (!draw(ctx, 'crane_trolley', Math.round(hookX - 8), boomY + 1)) { ctx.fillStyle = '#4f5d73'; ctx.fillRect(Math.round(hookX) - 6, boomY + 1, 12, 5); }
  ctx.fillStyle = '#333e52'; ctx.fillRect(Math.round(hookX), boomY + (tr?.h || 6), 1, Math.max(0, Math.round(hookY - boomY - (tr?.h || 6))));
  if (!draw(ctx, 'crane_hook', Math.round(hookX - 6), Math.round(hookY))) { ctx.fillStyle = '#4f5d73'; ctx.fillRect(Math.round(hookX) - 3, Math.round(hookY), 7, 6); }
}
// mottagarbryggan på ön (högerkanten), x = bryggans vänsterkant. → bryggdäckets y
export function dock(ctx, wl, x) {
  const s = spr('dock_island');
  if (s) draw(ctx, 'dock_island', x, wl + 16 - s.h);
  else { ctx.fillStyle = '#86582f'; ctx.fillRect(x, wl - 24, 64, 4); for (let k = 0; k < 4; k++) ctx.fillRect(x + 4 + k * 16, wl - 20, 3, 36); }
  return wl - 24;
}
export { animFrame, assets };
