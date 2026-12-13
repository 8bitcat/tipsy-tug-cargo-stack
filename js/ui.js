// Gränssnittet, ritat i canvas i spelpixlar (heltalsskala). Utseendet är hamnens egna saker: segelduk med rep,
// målade brädor, mässing och nitar, sjökortspapper och fraktsedlar (9-slice-bilder och tre egna typsnitt i assets/ui).
// Omedelbart läge: varje bildruta ritas allt om och knapparna registrerar sina träffytor med en funktion.
import { assets, spr, draw } from './assets.js';
import { play } from './sound.js';

export const C = {
  ink: '#16243a', ink2: '#0e1828', warm: '#4a2a22', cream: '#f4ecd6', cream2: '#e4d7b6', paper: '#fffdf6', sand: '#c9b791',
  green: '#74ab4f', green2: '#a7d070', green3: '#4f8540', leaf: '#d6eaa0', sun: '#f5c242', sun2: '#fbdc72', gold: '#d6962a',
  terra: '#e8603f', terra2: '#a92f26', red: '#d8432f', blue: '#5aa3d4', blue2: '#3a7bb8', sky: '#c4e6f3', white: '#ffffff', grey: '#a2916d', dark: '#16243a',
  sea: '#3a7bb8', sea2: '#2a5d93', sea3: '#1f4470', sea4: '#172f52', foam: '#eaf6fb', wood: '#ad7a45', wood2: '#5e3b22',
};

// ---------- text ----------
const FONT = { small: 'font_small', med: 'font_med', big: 'font_big' };
const fontOf = (o) => assets.fonts[FONT[o.font || 'med']] || null;
function tinted(f, color) {
  let c = f.tint.get(color);
  if (c) return c;
  c = document.createElement('canvas'); c.width = f.img.width; c.height = f.img.height;
  const x = c.getContext('2d');
  x.drawImage(f.img, 0, 0); x.globalCompositeOperation = 'source-in'; x.fillStyle = color; x.fillRect(0, 0, c.width, c.height);
  f.tint.set(color, c);
  return c;
}
export function tw(s, font = 'med') {
  const f = assets.fonts[FONT[font]]; s = String(s);
  if (!f) return s.length * (font === 'big' ? 9 : font === 'small' ? 4 : 6);
  let w = 0;
  for (const ch of fix(s)) { const g = f.glyphs[ch]; w += (ch === ' ' ? f.space : g ? g[1] : sysW(ch, f)) + 1; }
  return Math.max(0, w - 1);
}
// Tecken som pixeltypsnittet saknar (valutatecken i App Stores priser, andra alfabet) ritas med systemets typsnitt.
const fix = (s) => (s.includes('·') ? s.replaceAll('·', '•') : s);
const sysFont = (f) => `bold ${f.cap + 2}px -apple-system, 'Segoe UI', sans-serif`;
const sysCache = new Map(); let sysCtx = null;
function sysW(ch, f) {
  const k = f.cap + ch; let w = sysCache.get(k);
  if (w === undefined) { try { sysCtx ||= document.createElement('canvas').getContext('2d'); sysCtx.font = sysFont(f); w = Math.max(2, Math.ceil(sysCtx.measureText(ch).width)); } catch { w = f.space; } sysCache.set(k, w); }
  return w;
}
// text(ctx, s, x, y, { font, color, align, shadow, outline }) – y = versalhöjdens överkant
export function text(ctx, s, x, y, o = {}) {
  s = fix(String(s));
  const f = fontOf(o), font = o.font || 'med', w = tw(s, font);
  let x0 = Math.round(o.align === 'center' ? x - w / 2 : o.align === 'right' ? x - w : x);
  const y0 = Math.round(y);
  if (!f || !f.img) { ctx.fillStyle = o.color || C.ink; ctx.font = (font === 'big' ? 12 : font === 'small' ? 6 : 8) + 'px monospace'; ctx.textBaseline = 'top'; ctx.fillText(s, x0, y0); return w; }
  const top = y0 - (f.base - f.cap);
  const pass = (color, dx, dy) => {
    const im = tinted(f, color); let xx = x0 + dx;
    for (const ch of s) { const g = f.glyphs[ch]; if (ch === ' ') { xx += f.space + 1; continue; } if (!g) { ctx.fillStyle = color; ctx.font = sysFont(f); ctx.textBaseline = 'alphabetic'; ctx.textAlign = 'left'; ctx.fillText(ch, xx, y0 + dy + f.cap); xx += sysW(ch, f) + 1; continue; } ctx.drawImage(im, g[0], 0, g[1], f.h, xx, top + dy, g[1], f.h); xx += g[1] + 1; }
  };
  if (o.outline) for (const [dx, dy] of [[-1, 0], [1, 0], [0, -1], [0, 1], [-1, -1], [1, -1], [-1, 1], [1, 1], [0, 2], [-1, 2], [1, 2]]) pass(o.outline, dx, dy);
  else if (o.shadow) pass(o.shadow, 0, 1);
  pass(o.color || C.ink, 0, 0);
  return w;
}
export const capH = (font = 'med') => assets.fonts[FONT[font]]?.cap || (font === 'big' ? 11 : font === 'small' ? 5 : 7);
export const lineH = (font = 'med') => assets.fonts[FONT[font]]?.lh || (font === 'big' ? 15 : font === 'small' ? 8 : 10);
export function wrap(s, maxW, font = 'med') {
  const out = [];
  for (const part of String(s).split('\n')) {
    let line = '';
    for (const w of part.split(/\s+/)) {
      const cand = line ? line + ' ' + w : w;
      if (tw(cand, font) <= maxW || !line) line = cand; else { out.push(line); line = w; }
    }
    out.push(line);
  }
  return out;
}
export function fit(s, maxW, font = 'med') {
  s = String(s);
  if (tw(s, font) <= maxW) return s;
  while (s.length > 1 && tw(s + '…', font) > maxW) s = s.slice(0, -1);
  return s + '…';
}
// stycke med radbrytning → höjden
export function para(ctx, s, x, y, maxW, o = {}) {
  const font = o.font || 'med', lines = wrap(s, maxW, font), lh = o.lh || lineH(font);
  lines.forEach((l, i) => text(ctx, l, o.align === 'center' ? x + maxW / 2 : x, y + i * lh, o));
  return lines.length * lh;
}
export const paraH = (s, maxW, font = 'med', lh = 0) => wrap(s, maxW, font).length * (lh || lineH(font));

// ---------- 9-slice ----------
export function nine(ctx, name, x, y, w, h, fallback) {
  const s = spr(name);
  x = Math.round(x); y = Math.round(y); w = Math.round(w); h = Math.round(h);
  if (!s) { if (fallback) fallback(ctx, x, y, w, h); else box(ctx, x, y, w, h, C.cream, C.ink); return; }
  const im = s.img, iw = s.w, ih = s.h, s0 = s.slice || 8;
  const sx = Math.min(s0, Math.floor((iw - 1) / 2), w >> 1), sy = Math.min(s0, Math.floor((ih - 1) / 2), h >> 1);
  const mw = iw - 2 * sx, mh = ih - 2 * sy, cw = Math.max(0, w - 2 * sx), ch = Math.max(0, h - 2 * sy);
  ctx.drawImage(im, 0, 0, sx, sy, x, y, sx, sy);
  ctx.drawImage(im, iw - sx, 0, sx, sy, x + w - sx, y, sx, sy);
  ctx.drawImage(im, 0, ih - sy, sx, sy, x, y + h - sy, sx, sy);
  ctx.drawImage(im, iw - sx, ih - sy, sx, sy, x + w - sx, y + h - sy, sx, sy);
  if (s.tile) {                       // mönstrade paneler: kanter och mitt läggs som plattor, inte utdragna
    for (let dx = 0; dx < cw; dx += mw) { const q = Math.min(mw, cw - dx); ctx.drawImage(im, sx, 0, q, sy, x + sx + dx, y, q, sy); ctx.drawImage(im, sx, ih - sy, q, sy, x + sx + dx, y + h - sy, q, sy); }
    for (let dy = 0; dy < ch; dy += mh) { const r = Math.min(mh, ch - dy); ctx.drawImage(im, 0, sy, sx, r, x, y + sy + dy, sx, r); ctx.drawImage(im, iw - sx, sy, sx, r, x + w - sx, y + sy + dy, sx, r);
      for (let dx = 0; dx < cw; dx += mw) { const q = Math.min(mw, cw - dx); ctx.drawImage(im, sx, sy, q, r, x + sx + dx, y + sy + dy, q, r); } }
    return;
  }
  if (cw) { ctx.drawImage(im, sx, 0, mw, sy, x + sx, y, cw, sy); ctx.drawImage(im, sx, ih - sy, mw, sy, x + sx, y + h - sy, cw, sy); }
  if (ch) { ctx.drawImage(im, 0, sy, sx, mh, x, y + sy, sx, ch); ctx.drawImage(im, iw - sx, sy, sx, mh, x + w - sx, y + sy, sx, ch); }
  if (cw && ch) ctx.drawImage(im, sx, sy, mw, mh, x + sx, y + sy, cw, ch);
}
export function box(ctx, x, y, w, h, fill, edge) {
  ctx.fillStyle = edge; ctx.fillRect(x, y, w, h);
  ctx.fillStyle = fill; ctx.fillRect(x + 1, y + 1, w - 2, h - 2);
}
export function icon(ctx, name, x, y) {
  if (draw(ctx, name, x, y)) return;
  ctx.fillStyle = C.grey; ctx.fillRect(Math.round(x) + 3, Math.round(y) + 3, 10, 10);
}
export const iconW = (name) => spr(name)?.w || 16;

// ---------- träffytor ----------
let regions = [], down = null, scrolls = new Map(), clipStack = [];
export const ui = {
  W: 200, H: 435, S: 6, safeT: 0, safeB: 0, t: 0, ctx: null,
  begin() { regions = []; clipStack = []; },
  hit(x, y, w, h, f, opt = {}) {
    const cl = clipStack[clipStack.length - 1];
    if (cl) { const x0 = Math.max(x, cl[0]), y0 = Math.max(y, cl[1]), x1 = Math.min(x + w, cl[0] + cl[2]), y1 = Math.min(y + h, cl[1] + cl[3]); if (x1 <= x0 || y1 <= y0) return; x = x0; y = y0; w = x1 - x0; h = y1 - y0; }
    regions.push({ x, y, w, h, f, opt });
  },
  block(x = 0, y = 0, w = ui.W, h = ui.H, f = null) { regions.push({ x, y, w, h, f: f || (() => {}), opt: { sound: false, block: true } }); },
  find(px, py) { for (let i = regions.length - 1; i >= 0; i--) { const r = regions[i]; if (px >= r.x && px < r.x + r.w && py >= r.y && py < r.y + r.h) return r; } return null; },
  pointerDown(px, py) { down = ui.find(px, py); return down; },
  tap(px, py) {
    const r = ui.find(px, py);
    if (!r) return false;
    if (r.opt.sound !== false && !r.opt.block) play(r.opt.sound || 'click');
    r.f(px, py);
    return true;
  },
  scroll(id, x, y, w, h, contentH) {
    let s = scrolls.get(id); if (!s) { s = { y: 0, x, y0: y, w, h, max: 0 }; scrolls.set(id, s); }
    Object.assign(s, { x, y0: y, w, h, max: Math.max(0, contentH - h), live: true });
    s.y = Math.max(0, Math.min(s.max, s.y));
    return s;
  },
  scrollAt(px, py) { for (const s of scrolls.values()) if (s.max > 0 && s.live && px >= s.x && px < s.x + s.w && py >= s.y0 && py < s.y0 + s.h) return s; return null; },
  markScrolls() { for (const s of scrolls.values()) s.live = false; },
  resetScroll(id) { const s = scrolls.get(id); if (s) s.y = 0; },
  getScroll: (id) => scrolls.get(id),
  clip(ctx, x, y, w, h) { ctx.save(); ctx.beginPath(); ctx.rect(x, y, w, h); ctx.clip(); clipStack.push([x, y, w, h]); },
  unclip(ctx) { ctx.restore(); clipStack.pop(); },
};
const isDownAt = (x, y, w, h) => !!(down && down.x === x && down.y === y && down.w === w && down.h === h);

// ---------- knappar ----------
const TXT = { green: C.ink, red: C.paper, yellow: C.ink, cream: C.ink, blue: C.paper };
const SHD = { green: null, red: '#74201f', yellow: null, cream: null, blue: '#1f4470' };
const FALL = { green: ['#74ab4f', '#335f35'], red: ['#d8432f', '#74201f'], yellow: ['#f5c242', '#9c6420'], cream: ['#f4ecd6', '#a2916d'], blue: ['#3a7bb8', '#172f52'] };
// button(ctx, x, y, w, h, label, onTap, { color, icon, font, disabled, sub, sound, dot })
export function button(ctx, x, y, w, h, label, onTap, o = {}) {
  x = Math.round(x); y = Math.round(y);
  const color = o.color || 'cream', pressed = isDownAt(x, y, w, h) && !o.disabled;
  nine(ctx, 'btn_' + color + (pressed ? '_down' : ''), x, y, w, h, (c, X, Y, W, H) => { const [f, e] = FALL[color]; box(c, X, Y, W, H, f, e); });
  const dy = pressed ? 2 : 0, font = o.font || (h >= 26 ? 'big' : 'med');
  const ic = o.icon ? iconW(o.icon) + (label ? 3 : 0) : 0, lw = label ? tw(label, font) : 0;
  let cx = x + ((w - ic - lw) >> 1);
  const midY = y + ((h - 4) >> 1) + dy - (o.sub ? 4 : 0);        // 4 px «tjocklek» nedtill
  if (o.icon) { icon(ctx, o.icon, cx, midY - (iconW(o.icon) >> 1)); cx += ic; }
  if (label) text(ctx, label, cx, midY - (capH(font) >> 1), { font, color: o.disabled ? C.grey : TXT[color], shadow: o.disabled ? null : SHD[color] });
  if (o.sub) text(ctx, o.sub, x + (w >> 1), y + h - 14 + dy, { font: 'small', align: 'center', color: TXT[color] });
  if (o.disabled) { ctx.fillStyle = 'rgba(244,241,222,0.45)'; ctx.fillRect(x + 1, y + 1, w - 2, h - 2); }
  if (o.dot) draw(ctx, 'dot', x + w - 6, y - 2) || (ctx.fillStyle = C.red, ctx.fillRect(x + w - 5, y - 1, 5, 5));
  const pad = Math.max(0, Math.min(3, Math.ceil((27 - h) / 2)));   // träffytan minst ~44 punkter hög
  if (onTap) ui.hit(x, y - pad, w, h + 2 * pad, () => { if (o.disabled) { play('fel'); o.onDisabled?.(); return; } onTap(); }, { sound: o.disabled ? false : (o.sound || 'click') });
}
// rund ikonknapp
export function roundButton(ctx, x, y, name, onTap, o = {}) {
  x = Math.round(x); y = Math.round(y);
  const size = 24, pressed = isDownAt(x, y, size, size);
  draw(ctx, 'btn_round' + (pressed ? '_down' : ''), x, y) || box(ctx, x, y, size, size, C.cream, C.ink);
  icon(ctx, name, x + 4, y + 3 + (pressed ? 2 : 0));
  if (o.dot) draw(ctx, 'dot', x + size - 7, y - 1) || (ctx.fillStyle = C.red, ctx.fillRect(x + size - 6, y, 5, 5));
  if (o.badge !== undefined && o.badge !== null) {
    const s = String(o.badge), bw = Math.max(11, tw(s, 'small') + 6);
    ctx.fillStyle = C.ink; ctx.fillRect(x + size - bw + 3, y + size - 9, bw, 9); ctx.fillStyle = o.badgeColor || C.blue2; ctx.fillRect(x + size - bw + 4, y + size - 8, bw - 2, 7);
    text(ctx, s, x + size - bw / 2 + 3, y + size - 7, { font: 'small', align: 'center', color: C.paper });
  }
  if (onTap) ui.hit(x - 2, y - 2, size + 4, size + 4, onTap, { sound: o.sound });
}
// panel med rubrikskylt och stängknapp → inre rektangel
export function panel(ctx, x, y, w, h, title, onClose, kind = 'panel_sail') {
  x = Math.round(x); y = Math.round(y);
  nine(ctx, kind, x, y, w, h);
  ui.block(x, y, w, h);
  let top = y + 8;
  if (title) {
    const tw0 = Math.min(w - 30, tw(title, 'big') + 22);
    nine(ctx, 'panel_plank', x + ((w - tw0) >> 1), y - 9, tw0, 24, (c, X, Y, W, H) => box(c, X, Y, W, H, '#ad7a45', C.warm));
    text(ctx, title, x + (w >> 1), y - 3, { font: 'big', align: 'center', color: C.paper, shadow: C.warm });
    top = y + 20;
  }
  if (onClose) roundButton(ctx, x + w - 19, y - 9, 'close', onClose, { sound: 'close' });
  return { x: x + 9, y: top, w: w - 18, h: y + h - top - 9 };
}
export function bar(ctx, x, y, w, v, h = 8, gold = false) {
  x = Math.round(x); y = Math.round(y);
  nine(ctx, 'bar_bg', x, y, w, h, (c, X, Y, W, H) => box(c, X, Y, W, H, C.cream2, C.ink));
  const f = Math.round((w - 2) * Math.max(0, Math.min(1, v)));
  if (f >= 4) nine(ctx, gold ? 'bar_fill_gold' : 'bar_fill', x + 1, y, f, h, (c, X, Y, W, H) => { c.fillStyle = gold ? C.sun : C.blue; c.fillRect(X, Y + 1, W, H - 2); });
}
export function stars(ctx, x, y, n, big = false) {
  const sz = big ? 24 : 16;
  for (let i = 0; i < 3; i++) icon(ctx, (big ? 'star_big' : 'star') + (i < n ? '' : '_empty'), x + i * (sz + 1), y);
}
export const dim = (ctx, a = 0.5) => { ctx.fillStyle = `rgba(14,24,40,${a})`; ctx.fillRect(0, 0, ui.W, ui.H); };
export const fmtTime = (s) => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, '0')}`;
