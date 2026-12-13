// Spelets data: lasten, båtarna, öarna, varvet. Ren data utan DOM (används också av proven i Node).
// Lastens storlekar och former följer docs/GRAFIK-SPEC.md B2: bildens storlek är kollisionsformen.

// form i bildens egna koordinater (övre vänstra hörnet = 0,0):
//   rect [x, y, w, h] · circle [cx, cy, r] · poly [[x,y]…] (konvex) · parts [{…}, …] (sammansatt)
// m = massa, f = friktion, v = lön i mynt (före öns tillägg)
export const CARGO = {
  crate: { w: 16, h: 16, shape: { rect: [0, 0, 16, 16] }, m: 1.0, f: 0.8, v: 20, sv: 'Låda', en: 'Crate' },
  crate_long: { w: 28, h: 12, shape: { rect: [0, 0, 28, 12] }, m: 1.3, f: 0.8, v: 30, sv: 'Långlåda', en: 'Long crate' },
  sack: { w: 16, h: 12, shape: { rect: [0, 0, 16, 12] }, m: 0.8, f: 1.1, v: 20, sv: 'Postsäck', en: 'Mail sack', soft: true },
  milkcan: { w: 10, h: 16, shape: { rect: [0, 0, 10, 16] }, m: 0.8, f: 0.6, v: 25, sv: 'Mjölkkanna', en: 'Milk churn' },
  haybale: { w: 22, h: 14, shape: { rect: [0, 0, 22, 14] }, m: 1.0, f: 1.1, v: 30, sv: 'Höbal', en: 'Hay bale', soft: true },
  plant: { w: 12, h: 22, shape: { rect: [0, 0, 12, 22] }, m: 0.8, f: 0.8, v: 35, sv: 'Krukväxt', en: 'Potted plant' },
  chair: { w: 16, h: 20, shape: { parts: [{ rect: [0, 0, 4, 20] }, { rect: [0, 10, 16, 10] }] }, m: 0.6, f: 0.7, v: 30, sv: 'Stol', en: 'Chair' },
  fishbox: { w: 24, h: 10, shape: { rect: [0, 0, 24, 10] }, m: 0.9, f: 0.5, v: 30, sv: 'Fisklåda', en: 'Fish box' },
  goat: { w: 22, h: 18, shape: { rect: [0, 4, 22, 14] }, m: 1.3, f: 0.9, v: 60, sv: 'Get', en: 'Goat', frames: 4, live: true },
  cake: { w: 18, h: 14, shape: { poly: [[0, 14], [18, 14], [14, 0], [4, 0]] }, m: 0.5, f: 0.35, v: 50, sv: 'Tårta', en: 'Cake' },
  barrel: { w: 14, h: 14, shape: { circle: [7, 7, 7] }, m: 1.1, f: 0.6, v: 30, sv: 'Tunna', en: 'Barrel', round: true },
  lens: { w: 16, h: 20, shape: { poly: [[4, 0], [12, 0], [16, 5], [16, 15], [12, 20], [4, 20], [0, 15], [0, 5]] }, m: 1.2, f: 0.5, v: 120, sv: 'Fyrlins', en: 'Lighthouse lens' },
  tuba: { w: 18, h: 20, shape: { rect: [0, 0, 18, 20] }, m: 0.9, f: 0.5, v: 70, sv: 'Tuba', en: 'Tuba' },
  clock: { w: 10, h: 30, shape: { rect: [0, 0, 10, 30] }, m: 1.5, f: 0.7, v: 90, sv: 'Golvur', en: 'Grandfather clock' },
  piano: { w: 32, h: 26, shape: { rect: [0, 0, 32, 26] }, m: 4.5, f: 0.8, v: 150, sv: 'Piano', en: 'Piano', heavy: true },
  bathtub: { w: 30, h: 14, shape: { rect: [0, 0, 30, 14] }, m: 2.2, f: 0.6, v: 100, sv: 'Badkar', en: 'Bathtub', heavy: true },
};

// Båtarna (sidan, fören åt höger). Delarna är 40 px höga, däcket på rad 22, vattenlinjen på rad 31 (GRAFIK-SPEC B1).
// mids = antal mittbitar (8 px) från början, k = rätande moment (stabilitet), damp = dämpning, cab = styrhyttens
// ruta i akterns bild [x, y, w, h] (lasten kan landa på taket), lip = kant i fören (px), dbl = dubbla mynt
export const BOATS = {
  tug: { stern: 30, bow: 22, mids: 6, k: 900, damp: 0.34, cab: [4, 8, 22, 14], chim: [12, 0], sv: 'Tuffis', en: 'Tuffis', desc: 'Skärgårdens lilla röda bogserbåt.', descEn: 'The little red tug of the islands.' },
  barge: { stern: 18, bow: 14, mids: 10, k: 1150, damp: 0.46, cab: [3, 12, 12, 10], sv: 'Pråmen', en: 'The Barge', desc: 'Lång och platt. Rymmer mycket men är trög.', descEn: 'Long and flat. Holds a lot, but slow to settle.', fleet: true },
  cat: { stern: 22, bow: 18, mids: 8, k: 1450, damp: 0.24, cab: [3, 10, 14, 12], sv: 'Katamaranen', en: 'The Catamaran', desc: 'Två skrov. Krängar nästan inte alls.', descEn: 'Two hulls. Hardly heels at all.', fleet: true },
  steam: { stern: 34, bow: 22, mids: 7, k: 1250, damp: 0.6, cab: [4, 6, 24, 16], chim: [20, 0], sv: 'Ångbåten', en: 'The Steamer', desc: 'Tung köl och lugn gång i höga vågor.', descEn: 'Heavy keel, calm in high waves.', fleet: true },
};
export const BOAT_ORDER = ['tug', 'barge', 'cat', 'steam'];

// Varvet: tre delar i tre nivåer. Byggtiden gör att varvet «bygger klart över natten» (retention + notis).
export const PARTS = {
  deck: { sv: 'Bredare däck', en: 'Wider deck', icon: 'deck', cost: [300, 1000, 2400], min: [5, 60, 240], desc: '+2 plank på däck', descEn: '+2 planks of deck' },
  keel: { sv: 'Köl med barlast', en: 'Ballast keel', icon: 'keel', cost: [400, 1200, 2800], min: [5, 60, 240], desc: 'Båten krängar mindre', descEn: 'The boat heels less' },
  rope: { sv: 'Rep och reling', en: 'Ropes and rail', icon: 'rope', cost: [200, 700, 1600], min: [5, 45, 180], desc: 'Högre kant, lasten glider mindre', descEn: 'Higher rail, cargo slides less' },
};
export const PART_ORDER = ['deck', 'keel', 'rope'];

// ---------- öarna: 30 öar i tre skärgårdar ----------
export const ARCHS = [
  { id: 1, sv: 'Ljusskären', en: 'The Bright Skerries', from: 1, to: 10 },
  { id: 2, sv: 'Kobbarna', en: 'The Rocky Isles', from: 11, to: 20 },
  { id: 3, sv: 'Stormskären', en: 'The Storm Skerries', from: 21, to: 30 },
];
// [namn sv, namn en, vad ön väntar på (alltid med i lasten)]
const NAMES = [
  ['Kajholmen', 'Quay Islet', 'crate'], ['Säckö', 'Sack Isle', 'sack'], ['Getholmen', 'Goat Islet', 'goat'],
  ['Mjölkö', 'Milk Isle', 'milkcan'], ['Skarpö', 'Sharp Isle', 'lens'], ['Blomskär', 'Flower Skerry', 'plant'],
  ['Höö', 'Hay Isle', 'haybale'], ['Stolö', 'Chair Isle', 'chair'], ['Tårtholmen', 'Cake Islet', 'cake'],
  ['Fiskarö', 'Fisher Isle', 'fishbox'],
  ['Fyrskär', 'Lighthouse Skerry', 'lens'], ['Tunnö', 'Barrel Isle', 'barrel'], ['Måsskär', 'Gull Skerry', 'fishbox'],
  ['Pianoholmen', 'Piano Islet', 'piano'], ['Klockö', 'Clock Isle', 'clock'], ['Hällskär', 'Slab Skerry', 'crate_long'],
  ['Tubaö', 'Tuba Isle', 'tuba'], ['Vindö', 'Windy Isle', 'goat'], ['Sjöbodskär', 'Boathouse Skerry', 'barrel'],
  ['Ytterskär', 'Outer Skerry', 'piano'],
  ['Kyrkö', 'Church Isle', 'clock'], ['Badö', 'Bath Isle', 'bathtub'], ['Norrskär', 'North Skerry', 'lens'],
  ['Åskö', 'Thunder Isle', 'tuba'], ['Valö', 'Whale Isle', 'fishbox'], ['Svartskär', 'Black Skerry', 'piano'],
  ['Långö', 'Long Isle', 'bathtub'], ['Midsommarö', 'Midsummer Isle', 'cake'], ['Ankarö', 'Anchor Isle', 'clock'],
  ['Fyrön', 'Beacon Isle', 'piano'],
];
const POOL = [
  ['crate', 'crate', 'sack', 'crate_long', 'milkcan', 'haybale', 'plant', 'chair', 'fishbox', 'goat', 'cake'],
  ['crate', 'crate_long', 'sack', 'barrel', 'goat', 'cake', 'lens', 'tuba', 'clock', 'fishbox', 'plant', 'piano'],
  ['crate', 'crate_long', 'barrel', 'goat', 'cake', 'lens', 'tuba', 'clock', 'piano', 'bathtub', 'chair', 'plant'],
];
// slumptal med frö (samma lastlista för alla, på alla enheter)
export function rng(seed) { let s = seed >>> 0 || 1; return () => { s ^= s << 13; s >>>= 0; s ^= s >>> 17; s ^= s << 5; s >>>= 0; return s / 4294967296; }; }

// de fem första är handgjorda (guiden), resten byggs ur skärgårdens lastpool
const HAND = [
  ['crate', 'crate', 'crate'],
  ['crate', 'sack', 'crate', 'sack'],
  ['crate', 'crate_long', 'goat', 'crate'],
  ['crate', 'milkcan', 'crate', 'sack', 'milkcan'],
  ['crate', 'crate_long', 'lens', 'crate', 'sack'],
];
export const ISLANDS = NAMES.map(([sv, en, want], i) => {
  const n = i + 1, arch = n <= 10 ? 1 : n <= 20 ? 2 : 3;
  let cargo;
  if (i < HAND.length) cargo = HAND[i].slice();
  else {
    const R = rng(7919 * n + 13), pool = POOL[arch - 1], count = Math.min(14, 4 + Math.floor(n * 0.36));
    cargo = [want];
    while (cargo.length < count) {
      const id = pool[Math.floor(R() * pool.length)];
      if ((id === 'piano' || id === 'bathtub') && cargo.filter((x) => CARGO[x].heavy).length >= 1 + (n > 24 ? 1 : 0)) continue;
      cargo.push(id);
    }
    // tungt först är snällt (det ska ligga lågt), men inte alltid: blanda och lägg ett tungt i första halvan
    for (let k = cargo.length - 1; k > 0; k--) { const j = Math.floor(R() * (k + 1)); [cargo[k], cargo[j]] = [cargo[j], cargo[k]]; }
  }
  return {
    n, sv, en, want, arch, cargo,
    wave: +(0.034 + 0.0046 * n).toFixed(4),        // vågornas krängning (radianer, toppvärde)
    gust: arch >= 2 ? 0.25 + 0.05 * (n - 11) : 0,    // vindbyar från Kobbarna
    swell: arch === 3,                               // långa dyningar i Stormskären
    pay: +(1 + 0.08 * (n - 1)).toFixed(2),
  };
});
export const ISLAND_COUNT = ISLANDS.length;
export const VOYAGE_S = 15;

// dagens last: samma för alla (frö = dagnumret)
export function dailyIsland(no) {
  const R = rng(104729 * (no + 11)), pool = [...POOL[0], ...POOL[1], ...POOL[2]], cargo = [];
  while (cargo.length < 9) { const id = pool[Math.floor(R() * pool.length)]; if (CARGO[id].heavy && cargo.some((x) => CARGO[x].heavy)) continue; cargo.push(id); }
  return { n: 0, daily: no, sv: 'Dagens last', en: "Today's cargo", want: cargo[0], arch: 1 + (no % 3), cargo, wave: 0.1, gust: 0.3, swell: no % 2 === 1, pay: 1.5 };
}
// veckans storm: lördag och söndag (telefonens datum), hög lön
export const isStormDay = (ms = Date.now()) => { const d = new Date(ms).getDay(); return d === 6 || d === 0; };
export function stormIsland(weekNo) {
  const R = rng(15485863 * (weekNo + 3)), pool = POOL[2], cargo = [];
  while (cargo.length < 10) { const id = pool[Math.floor(R() * pool.length)]; if (CARGO[id].heavy && cargo.filter((x) => CARGO[x].heavy).length >= 2) continue; cargo.push(id); }
  return { n: 0, storm: weekNo, sv: 'Stormturen', en: 'The Storm Run', want: 'lens', arch: 3, cargo, wave: 0.15, gust: 0.9, swell: true, pay: 3 };
}
