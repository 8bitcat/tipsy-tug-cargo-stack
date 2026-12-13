// DAGENS BELÖNING och sviten (dagar i rad). Sju fraktsedlar, en per kalenderdag man öppnar spelet. En missad dag tar
// inte bort något: kortserien fortsätter där man var. Sviten är förlåtande: ett frysskydd räddar en missad dag
// (man får ett nytt var sjunde dag i rad, högst två), och 3, 7, 14 och 30 dagar firas. Dagen räknas på telefonens
// lokala datum. Läget sparas för sig (tipsytug.gavor), så att «Börja om» inte tar bort sviten.
import { save, persist } from './state.js';
const KEY = 'tipsytug.gavor';
// coins = mynt, undos = ångra-drag, buoys = räddningsbojar
export const CARDS = [
  { coins: 100 }, { undos: 2 }, { coins: 150 }, { buoys: 1 }, { mystery: true }, { coins: 300 }, { coins: 500, buoys: 2, big: true },
];
export const MILESTONES = [{ n: 3, undos: 3 }, { n: 7, buoys: 2 }, { n: 14, coins: 1500 }, { n: 30, coins: 3000 }];
function read() { try { return { ix: 0, last: '', streak: 0, freeze: 1, best: 0, weeks: 0, ...JSON.parse(localStorage.getItem(KEY) || '{}') }; } catch { return { ix: 0, last: '', streak: 0, freeze: 1, best: 0, weeks: 0 }; } }
export const gv = read();
function persistG() { try { localStorage.setItem(KEY, JSON.stringify(gv)); } catch { /* ingen lagring */ } }

export const dayKey = (ms = Date.now()) => { const d = new Date(ms); return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`; };
const daysBetween = (a, b) => Math.round((Date.parse(b + 'T12:00:00') - Date.parse(a + 'T12:00:00')) / 864e5);

export const giftReady = (now = Date.now()) => gv.last !== dayKey(now);
// sviten som gäller i dag (innan dagens kort tas): bruten först efter fler missade dagar än frysskydden räcker till
export function streakNow(now = Date.now()) {
  if (!gv.last) return 0;
  const gap = daysBetween(gv.last, dayKey(now));
  if (gap <= 1) return gv.streak;
  return gap - 1 <= gv.freeze ? gv.streak : 0;
}
export const freezes = () => gv.freeze;
export const nextMilestone = (n = streakNow()) => MILESTONES.find((m) => m.n > n) || null;
// svitbonus på lönen: +5 % per dag i rad, högst +50 %
export const streakBonus = () => Math.min(0.5, 0.05 * Math.max(0, streakNow() - 1));

// tar emot dagens kort → { card, ix, coins, undos, buoys, streak, usedFreeze, milestone } eller null om redan taget
export function claim(now = Date.now()) {
  if (!giftReady(now)) return null;
  const today = dayKey(now), gap = gv.last ? daysBetween(gv.last, today) : 1;
  let usedFreeze = 0;
  if (gap <= 1) gv.streak += 1;
  else if (gap - 1 <= gv.freeze) { usedFreeze = gap - 1; gv.freeze -= usedFreeze; gv.streak += 1; }
  else gv.streak = 1;
  gv.last = today; gv.best = Math.max(gv.best, gv.streak);
  if (gv.streak % 7 === 0) gv.freeze = Math.min(2, gv.freeze + 1);
  const ix = gv.ix % 7, card = CARDS[ix];
  const out = { card, ix, coins: card.coins || 0, undos: card.undos || 0, buoys: card.buoys || 0, streak: gv.streak, usedFreeze, milestone: null };
  if (card.mystery) {
    let h = 0; for (const c of today) h = (h * 31 + c.charCodeAt(0)) >>> 0;
    if (h % 3 === 0) out.buoys = 2; else if (h % 3 === 1) out.undos = 4; else out.coins = 400;
  }
  if (ix === 6) gv.weeks += 1;
  gv.ix = (gv.ix + 1) % 7;
  const ms = MILESTONES.find((m) => m.n === gv.streak);
  if (ms) { out.milestone = ms; out.coins += ms.coins || 0; out.undos += ms.undos || 0; out.buoys += ms.buoys || 0; }
  save.coins += out.coins; save.undos += out.undos; save.buoys += out.buoys;
  persistG(); persist();
  return out;
}
export const _gavor = { gv, persistG };
