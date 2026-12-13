// Sparningen (localStorage 'tipsytug.save'): stjärnor per bana, tips, tillväxt i växthuset, dagens rabatt.
// Köp, notiser, sviten och betygsfrågan sparas för sig, så att «Börja om» aldrig tar bort dem.
import { BANOR, DAGENS } from './banor.js';
import { unpack } from './puzzle.js';

const KEY = 'tipsytug.save';
export const ROOMS = [
  { id: 'orangery', name: 'Orangeriet', need: 0, plants: 'SFM' },
  { id: 'pond', name: 'Dammrummet', need: 60, plants: 'L' },
  { id: 'orchid', name: 'Orkidéloftet', need: 180, plants: 'O' },
  { id: 'cactus', name: 'Kaktushörnan', need: 0, plants: 'C', paid: 'cactus' },
  // 1.1: fem nya rum med 84 banor i varje. De har ingen egen sal i växthuset (map: true = bara på kartan) och öppnas
  // med stjärnor, eller direkt med Trädgårdsmästarens nyckel («alla rum, nu och framöver»).
  { id: 'meadow', name: 'Tulpanängen', need: 300, plants: 'T', map: true, isNew: true },
  { id: 'nursery', name: 'Plantskolan', need: 450, plants: '', map: true, isNew: true },
  { id: 'winter', name: 'Vinterträdgården', need: 650, plants: 'C', map: true, isNew: true },
  { id: 'palm', name: 'Palmhuset', need: 880, plants: '', map: true, isNew: true },
  { id: 'rooftop', name: 'Takterrassen', need: 1120, plants: '', map: true, isNew: true },
];
export const HINT_MAX = 3, HINT_MS = 30 * 60000;
const fresh = () => ({ v: 1, stars: {}, time: {}, hints: 3, hintT: 0, growth: 0, seenItems: 0, daily: {}, days: [], tut: {}, rare: [], autoX: true, wins: 0, cur: null, shared: 0 });
function read() { try { const s = JSON.parse(localStorage.getItem(KEY) || 'null'); return s && s.v === 1 ? { ...fresh(), ...s } : fresh(); } catch { return fresh(); } }
export const save = read();
export function persist() { try { localStorage.setItem(KEY, JSON.stringify(save)); } catch { /* full eller privat */ } }
export function resetSave() { const f = fresh(); f.sent = save.sent || {};   // statistikens engångssteg skickas inte om
  for (const k of Object.keys(save)) delete save[k]; Object.assign(save, f); persist(); }

// ---------- banorna ----------
export const levelCount = (room) => BANOR[room]?.length || 0;
export const levelStars = (room, i) => save.stars[room]?.[i] | 0;
export const roomStars = (room) => (save.stars[room] || []).reduce((a, b) => a + (b | 0), 0);
export const roomSolved = (room) => (save.stars[room] || []).filter((s) => s > 0).length;
export const totalStars = () => ROOMS.reduce((a, r) => a + roomStars(r.id), 0) + Object.values(save.daily).reduce((a, d) => a + (d.stars | 0), 0);
// en bana är öppen om den förra är löst (de tre första efter den senast lösta är alltid öppna, så att man inte fastnar)
export function levelOpen(room, i) {
  if (i < 3) return true;
  const st = save.stars[room] || [];
  let solvedBefore = 0; for (let k = 0; k < i; k++) if (st[k] > 0) solvedBefore++;
  return solvedBefore >= i - 2;
}
export function nextLevel(room) { const n = levelCount(room); for (let i = 0; i < n; i++) if (!levelStars(room, i)) return i; return -1; }
export const getLevel = (room, i) => unpack(BANOR[room][i]);

// ---------- dagens rabatt (samma för alla: dagnumret räknas på telefonens datum) ----------
const EPOCH = Date.UTC(2026, 11, 1);
export function dayNo(ms = Date.now()) { const d = new Date(ms); return Math.floor((Date.UTC(d.getFullYear(), d.getMonth(), d.getDate()) - EPOCH) / 864e5); }
export const getDaily = (no = dayNo()) => unpack(DAGENS[((no % DAGENS.length) + DAGENS.length) % DAGENS.length]);
export const dailyDone = (no = dayNo()) => save.daily[no] || null;

// ---------- tips: tre åt gången, ett nytt var 30:e minut (nyckeln = utan väntan) ----------
export function tickHints(now = Date.now()) {
  if (save.hints >= HINT_MAX) { save.hintT = 0; return; }
  if (!save.hintT) { save.hintT = now; return; }
  const n = Math.floor((now - save.hintT) / HINT_MS);
  if (n > 0) { save.hints = Math.min(HINT_MAX, save.hints + n); save.hintT = save.hints >= HINT_MAX ? 0 : save.hintT + n * HINT_MS; persist(); }
}
export const hintWait = (now = Date.now()) => (save.hints >= HINT_MAX || !save.hintT ? 0 : Math.max(0, HINT_MS - (now - save.hintT)));

// ---------- resultat ----------
// → { stars, gained (nya stjärnor), first }
export function recordWin(room, i, hintsUsed, secs, double = false) {
  const stars = hintsUsed === 0 ? 3 : hintsUsed === 1 ? 2 : 1;
  let prev;
  if (room === 'daily') { prev = save.daily[i]?.stars | 0; if (!save.daily[i] || stars > prev) save.daily[i] = { stars, t: Math.round(secs), h: hintsUsed }; }
  else {
    const a = (save.stars[room] ||= []); prev = a[i] | 0; if (stars > prev) a[i] = stars;
    const tt = (save.time[room] ||= []); if (!tt[i] || secs < tt[i]) tt[i] = Math.round(secs);
  }
  const gained = Math.max(0, stars - prev);
  save.growth += gained * (double ? 2 : 1);
  save.wins++;
  persist();
  return { stars, gained, first: !prev };
}
