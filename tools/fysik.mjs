// Prov av fysiken i Node (ingen webbläsare): staplar lasten för några öar och kör vågfasen.
//   node tools/fysik.mjs            sammanfattning per ö
//   node tools/fysik.mjs 14 --spar  en ö, med båtens vinkel över tiden
import fs from 'fs';
// matter.min.js är ett vanligt skript (UMD); paketet är "type": "module", så det laddas med Function i stället för require
{ const m = { exports: {} }; new Function('module', 'exports', fs.readFileSync(new URL('../js/vendor/matter.min.js', import.meta.url), 'utf8'))(m, m.exports); globalThis.Matter = m.exports; }
const { makeSim, STEP } = await import('../js/physics.js');
const { ISLANDS, CARGO } = await import('../js/data.js');

const W = 235, WL = 380;
function run(isl, up = {}, boat = 'tug', strategy = 'center') {
  const sim = makeSim({ boat, up, wl: WL, cx: W / 2, W, island: isl, seed: isl.n * 7 + 1, buoys: () => 0 });
  let maxA = 0;
  for (const [k, id] of isl.cargo.entries()) {
    const C = CARGO[id];
    // stapla nära mitten, och vrid saker som är högre än breda
    const rot = C.h > C.w * 1.3 ? Math.PI / 2 : 0;
    const off = strategy === 'center' ? ((k % 3) - 1) * 14 : (k % 2 ? 25 : -25);
    const y = sim.top() - 30;
    sim.drop(id, W / 2 + off, y, rot);
    for (let i = 0; i < 90; i++) { sim.step(); maxA = Math.max(maxA, Math.abs(sim.angle)); }
  }
  for (let i = 0; i < 60; i++) sim.step();
  const before = sim.counts();
  sim.setMode('voyage');
  let maxV = 0; const trace = [];
  for (let i = 0; i < 15 * 60; i++) { sim.step(); maxV = Math.max(maxV, Math.abs(sim.angle)); if (i % 30 === 0) trace.push((sim.angle * 57.3).toFixed(1)); }
  const after = sim.counts();
  sim.destroy();
  return { n: isl.n, items: isl.cargo.length, lastning: before, framme: after, maxLast: (maxA * 57.3).toFixed(1), maxVag: (maxV * 57.3).toFixed(1), trace };
}
const arg = process.argv.slice(2);
const only = arg.find((a) => /^\d+$/.test(a));
const up = arg.includes('--max') ? { deck: 3, keel: 3, rope: 3 } : {};
const boat = arg.find((a) => /^(tug|barge|cat|steam)$/.test(a)) || 'tug';
const t0 = Date.now();
for (const isl of ISLANDS) {
  if (only && isl.n !== +only) continue;
  const r = run(isl, up, boat);
  console.log(`ö ${String(r.n).padStart(2)} ${String(r.items).padStart(2)} saker | på däck ${r.lastning.board} föll ${r.lastning.lost} | framme ${r.framme.board} föll ${r.framme.lost} | max ${r.maxLast}° lastning, ${r.maxVag}° vågor`);
  if (arg.includes('--spar')) console.log('  vinkel:', r.trace.join(' '));
}
console.log(`(${((Date.now() - t0) / 1000).toFixed(1)} s, steg ${STEP.toFixed(2)} ms)`);
