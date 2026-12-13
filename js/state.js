// Sparningen (localStorage 'tipsytug.save'): mynt, stjärnor per ö, varvets delar, båtarna, ångra-drag och bojar.
// Köp, notiser, sviten, vännerna och betygsfrågan sparas för sig, så att «Börja om» aldrig tar bort dem.
import { ISLANDS, ISLAND_COUNT, PARTS, CARGO, BOATS } from './data.js';
import { kop, owns } from './kop.js';

const KEY = 'tipsytug.save';
const fresh = () => ({
  v: 1, coins: 0, stars: {}, best: {}, boat: 'tug', up: { deck: 0, keel: 0, rope: 0 }, build: null,
  undos: 3, buoys: 0, wins: 0, trips: 0, days: [], tut: {}, sessions: 0, offer: {}, daily: {}, storm: {}, sent: {},
  lostTrips: 0, earned: 0, delivered: 0,
});
function read() { try { const s = JSON.parse(localStorage.getItem(KEY) || 'null'); return s && s.v === 1 ? { ...fresh(), ...s, up: { ...fresh().up, ...(s.up || {}) } } : fresh(); } catch { return fresh(); } }
export const save = read();
export function persist() { try { localStorage.setItem(KEY, JSON.stringify(save)); } catch { /* full eller privat */ } }
export function resetSave() {
  const f = fresh(); f.sent = save.sent || {}; f.sessions = save.sessions; f.days = save.days;   // statistikens engångssteg skickas inte om
  for (const k of Object.keys(save)) delete save[k]; Object.assign(save, f); persist();
}

// ---------- öarna ----------
export const islandStars = (n) => save.stars[n] | 0;
export const islandOpen = (n) => n === 1 || islandStars(n - 1) > 0;
export function nextIsland() { for (let n = 1; n <= ISLAND_COUNT; n++) if (!islandStars(n)) return islandOpen(n) ? n : n - 1; return ISLAND_COUNT; }
export const totalStars = () => Object.values(save.stars).reduce((a, b) => a + (b | 0), 0);
export const islandsDone = () => Object.values(save.stars).filter((s) => s > 0).length;
export const getIsland = (n) => ISLANDS[n - 1];

// ---------- båtarna (Kaptensflottan ger de tre andra) ----------
export const boatOwned = (id) => id === 'tug' || owns('fleet');
export const coinMul = () => (owns('fleet') ? 2 : 1);
export function setBoat(id) { if (BOATS[id] && boatOwned(id)) { save.boat = id; persist(); } }
export const curBoat = () => (boatOwned(save.boat) ? save.boat : 'tug');

// ---------- varvet: en del åt gången, byggtid i minuter (nivå 1 går fort, nivå 3 tar några timmar) ----------
export const partLevel = (p) => save.up[p] | 0;
export const partCost = (p) => PARTS[p].cost[partLevel(p)] ?? null;
export function buildLeft(now = Date.now()) { return save.build ? Math.max(0, save.build.done - now) : 0; }
// → del som just blev klar (för belöningsrutan), annars null
export function tickBuild(now = Date.now()) {
  const b = save.build;
  if (!b || now < b.done) return null;
  save.up[b.part] = Math.max(partLevel(b.part), b.lvl); save.build = null; persist();
  return b.part;
}
// → 'ok' | 'busy' | 'max' | 'coins'
export function startBuild(p, now = Date.now()) {
  if (save.build) return 'busy';
  const lvl = partLevel(p), cost = partCost(p);
  if (cost === null) return 'max';
  if (save.coins < cost) return 'coins';
  save.coins -= cost;
  save.build = { part: p, lvl: lvl + 1, done: now + PARTS[p].min[lvl] * 60000, start: now };
  persist();
  return 'ok';
}
// klar direkt (Varvspaketet)
export function finishBuildNow() { if (save.build) save.build.done = 0; return tickBuild(); }

// ---------- resultat i hamnen ----------
// delivered/lost = listor med last-id. → { pay, lostPay, stars, first, gainedStars }
export function tripResult(isl, delivered, lost, left = 0) {
  const total = isl.cargo.length;
  const val = (ids) => ids.reduce((a, id) => a + CARGO[id].v, 0);
  const mul = isl.pay * coinMul();
  const gross = Math.round(val(delivered) * mul), lostPay = Math.round(val(lost) * 0.5 * mul);
  const pay = Math.max(0, gross - lostPay);
  const ratio = delivered.length / total;
  const stars = ratio >= 1 ? 3 : ratio >= 0.75 ? 2 : ratio >= 0.5 ? 1 : 0;
  return { pay, gross, lostPay, stars, ratio, total, left };
}
export function recordTrip(isl, r) {
  save.trips++; save.coins += r.pay; save.earned += r.pay; save.delivered += r.deliveredN | 0;
  if (r.lostN) save.lostTrips++;
  let first = false, gained = 0;
  if (isl.n) {
    const prev = islandStars(isl.n);
    if (r.stars > prev) { save.stars[isl.n] = r.stars; gained = r.stars - prev; }
    first = !prev && r.stars > 0;
    save.best[isl.n] = Math.max(save.best[isl.n] | 0, r.deliveredN | 0);
  }
  if (r.stars > 0) save.wins++;
  persist();
  return { first, gained };
}

// ---------- dagens last (samma för alla: dagnumret räknas på telefonens datum) ----------
const EPOCH = Date.UTC(2026, 11, 1);
export function dayNo(ms = Date.now()) { const d = new Date(ms); return Math.floor((Date.UTC(d.getFullYear(), d.getMonth(), d.getDate()) - EPOCH) / 864e5); }
export const weekNo = (ms = Date.now()) => Math.floor((dayNo(ms) + 1) / 7);   // 1 dec 2026 var en tisdag: veckan börjar på måndag
export const dailyDone = (no = dayNo()) => save.daily[no] || null;
export function recordDaily(no, deliveredN, value) {
  const p = save.daily[no];
  if (!p || deliveredN > p.n || (deliveredN === p.n && value > p.v)) save.daily[no] = { n: deliveredN, v: value };
  for (const k of Object.keys(save.daily)) if (+k < no - 30) delete save.daily[k];
  persist();
}
// stormturen ger trippel lön en gång per helg
export const stormPaid = (w = weekNo()) => !!save.storm[w];
export function markStorm(w = weekNo()) { save.storm[w] = 1; persist(); }

// ---------- erbjudandena (konceptets betalplan) ----------
// Varvspaketet: startpaket från tredje sessionen, i 72 timmar
export function yardOffer(now = Date.now()) {
  if (owns('yard')) return null;
  if (save.sessions < 3 && !save.offer.yardFrom) return null;
  if (!save.offer.yardFrom) { save.offer.yardFrom = now; persist(); }
  const left = save.offer.yardFrom + 72 * 3600e3 - now;
  return left > 0 ? left : null;
}
// Räddningsbojen: från ö 5, i hamnrutan efter en tur där något ramlade i
export const buoyOfferOk = (isl, lostN) => lostN > 0 && (isl.n >= 5 || !isl.n) && !save.offer.buoyNow;

export { kop };
