// Fysiken: Matter.js (MIT, js/vendor/matter.min.js) för lasten, och en egen rörelseekvation för båtens krängning.
// Ren logik utan DOM: spelet (play.js) och proven i Node (tools/fysik.mjs) använder samma kod.
//
// Fast tidssteg (1/60 s) och fast slumpfrö per ö: samma drag ger samma resultat på alla enheter, så att dagens last
// och topplistan blir rättvisa (konceptets risk nr 2).
//
// Båten är en statisk sammansatt kropp som flyttas varje steg (med hastighet, så att friktionen bär lasten). Lasten
// som vilar på båten (direkt eller på annan last, sökt genom kontakterna) ger ett vridmoment kring båtens rullaxel:
//   I·θ'' = Σ m·g·(x − axel) + vågor + vindbyar − k·θ − c·θ'
// En hög, tung stapel flyttar sig åt sidan när båten lutar och gör den ostadigare – det kommer av sig självt.
import { CARGO, BOATS } from './data.js';

const M = () => globalThis.Matter;
export const STEP = 1000 / 60;
export const DECK_ROW = 22, WL_ROW = 31;           // båtbildernas däck och vattenlinje (GRAFIK-SPEC B1)
const AXIS = WL_ROW - DECK_ROW;                     // rullaxeln ligger i vattenlinjen, 9 px under däck
const MAXA = 0.6;

// båtens mått och egenskaper efter varvets uppgraderingar
export function boatSpec(id, up = {}) {
  const B = BOATS[id] || BOATS.tug;
  const mids = B.mids + 2 * (up.deck | 0);
  const L = B.stern + mids * 8 + B.bow;
  return { id, B, mids, L, k: B.k + 230 * (up.keel | 0), damp: B.damp, lip: 2 + (up.rope | 0), fric: 0.08 * (up.rope | 0) };
}

function partBody(sh, ox, oy, opt) {
  const { Bodies } = M();
  if (sh.rect) { const [x, y, w, h] = sh.rect; return Bodies.rectangle(ox + x + w / 2, oy + y + h / 2, w, h, opt); }
  if (sh.circle) { const [x, y, r] = sh.circle; return Bodies.circle(ox + x, oy + y, r, opt, 16); }
  if (sh.poly) return Bodies.fromVertices(ox, oy, [sh.poly.map(([x, y]) => ({ x, y }))], opt), sh.poly;
  return null;
}
function polyBody(sh, ox, oy, opt) {
  // fromVertices centrerar på tyngdpunkten: flytta tillbaka så att bildens hörn hamnar på ox, oy
  const { Bodies, Body, Vertices } = M();
  const vs = sh.poly.map(([x, y]) => ({ x: ox + x, y: oy + y }));
  const c = Vertices.centre(vs);
  const b = Bodies.fromVertices(c.x, c.y, [vs], opt);
  Body.setPosition(b, c);
  return b;
}
// en lastkropp med bildens övre vänstra hörn i (0,0); → { body, dx, dy } där (dx, dy) = bildens hörn från kroppens läge
function cargoBody(id, fricBonus = 0) {
  const { Body } = M();
  const C = CARGO[id];
  const opt = { friction: Math.min(1.5, C.f + fricBonus), frictionStatic: 1.2 + fricBonus, restitution: 0.02, frictionAir: 0.004, slop: 0.04, label: id };
  const mk = (sh) => (sh.poly ? polyBody(sh, 0, 0, opt) : partBody(sh, 0, 0, opt));
  let body;
  if (C.shape.parts) body = Body.create({ parts: C.shape.parts.map(mk), ...opt });
  else body = mk(C.shape);
  Body.setMass(body, C.m);
  if (C.shape.circle) Body.setInertia(body, body.inertia * 1.6);   // tunnan rullar lite trögare
  return { body, dx: -body.position.x, dy: -body.position.y };
}

export function makeSim(o) {
  const { Engine, Composite, Bodies, Body } = M();
  const spec = boatSpec(o.boat || 'tug', o.up || {});
  const wl = o.wl, cx = o.cx;
  const engine = Engine.create({ gravity: { x: 0, y: 1, scale: 0.0012 }, positionIterations: 10, velocityIterations: 8, enableSleeping: false });
  const world = engine.world;

  // ---------- båten: delarna i båtens egna koordinater (origo = däckets mitt på däckhöjd) ----------
  const L = spec.L, B = spec.B, half = L / 2;
  const opt = { isStatic: true, friction: 0.9 + spec.fric, frictionStatic: 1.4, restitution: 0, label: 'boat' };
  const parts = [Bodies.rectangle(0, 7, L - 4, 14, opt)];                          // skrovet, däcket överst
  const [cx0, cy0, cw, ch] = B.cab;                                                  // styrhytten i aktern
  parts.push(Bodies.rectangle(-half + cx0 + cw / 2, cy0 - DECK_ROW + ch / 2, cw, ch, opt));
  parts.push(Bodies.rectangle(half - 3, -spec.lip / 2, 4, spec.lip + 0.01, opt));    // kanten i fören (repen)
  const boat = Body.create({ parts, isStatic: true, label: 'boat', friction: opt.friction });
  const com = { x: boat.position.x, y: boat.position.y };                            // tyngdpunkten i båtens koordinater
  Composite.add(world, boat);
  const I = (spec.k / 12);
  const st = { a: 0, w: 0, heave: 0, x: cx, t: 0, mode: 'load', vt: 0, env: 0, kick: 0 };

  function place(dtS) {
    const c = Math.cos(st.a), s = Math.sin(st.a);
    // rullaxeln (AXIS under däck) ligger i vattenlinjen; däckets mitt ligger AXIS ovanför den, roterat
    const ox = st.x + s * AXIS, oy = wl + st.heave - c * AXIS;
    const px = ox + c * com.x - s * com.y, py = oy + s * com.x + c * com.y;
    Body.setAngle(boat, st.a, true);
    Body.setPosition(boat, { x: px, y: py }, true);
  }
  place(0);

  // ---------- vågor (fast frö) ----------
  const isl = o.island || { wave: 0.05, gust: 0, swell: false };
  let seed = (o.seed >>> 0) || 1;
  const R = () => { seed ^= seed << 13; seed >>>= 0; seed ^= seed >>> 17; seed ^= seed << 5; seed >>>= 0; return seed / 4294967296; };
  const W = {
    p1: R() * 6.28, p2: R() * 6.28, p3: R() * 6.28, w1: 2.1 + R() * 0.5, w2: 3.3 + R() * 0.7, w3: 1.6 + R() * 0.4,
    gusts: [], storm: o.stormMul || 1,
  };
  if (isl.gust) { let t = 2.5 + R() * 2; while (t < 13.5) { W.gusts.push({ t, dir: R() < 0.5 ? -1 : 1, s: isl.gust * (0.6 + R() * 0.6) }); t += 2.4 + R() * 3; } }
  const VOY = o.voyageS || 15;

  const items = [];          // { id, body, dx, dy, state: 'fall'|'board'|'lost'|'saved', order }
  let order = 0;
  const onBoard = new Set();
  const events = [];         // ljud och effekter för spelet: { e: 'land'|'splash'|'save', it, v }

  function supported() {
    // allt som vilar på båten, direkt eller via annan last (kontakter som är aktiva just nu)
    const adj = new Map();
    for (const p of engine.pairs.list) {
      if (!p.isActive || p.isSensor) continue;
      const a = p.bodyA.parent, b = p.bodyB.parent;
      if (!adj.has(a)) adj.set(a, []); if (!adj.has(b)) adj.set(b, []);
      adj.get(a).push(b); adj.get(b).push(a);
    }
    const seen = new Set([boat]), q = [boat];
    while (q.length) { const x = q.pop(); for (const y of adj.get(x) || []) if (!seen.has(y)) { seen.add(y); q.push(y); } }
    seen.delete(boat);
    return seen;
  }

  function waves(t) {
    if (st.mode !== 'voyage') return { tq: 0, hv: 0, sx: 0 };
    const env = Math.min(1, t / 2) * Math.min(1, Math.max(0, (VOY - t) / 2.5));
    st.env = env;
    const A = isl.wave * W.storm;
    let tq = spec.k * A * (Math.sin(W.w1 * t + W.p1) + 0.45 * Math.sin(W.w2 * t + W.p2)) * env;
    let hv = (2.2 + 30 * A) * Math.sin(W.w3 * 1.3 * t + W.p3) * env;
    if (isl.swell) { tq += spec.k * A * 0.6 * Math.sin(0.9 * t + W.p2) * env; hv += 5 * Math.sin(0.8 * t + W.p1) * env; }
    for (const g of W.gusts) { const d = t - g.t; if (d > 0 && d < 0.8) tq += g.dir * g.s * spec.k * 0.12 * Math.sin(Math.PI * d / 0.8) * env; }
    return { tq, hv };
  }

  function step() {
    const dt = STEP / 1000;
    st.t += dt;
    if (st.mode === 'voyage') st.vt += dt;
    // last som vilar på båten → vridmoment
    const sup = supported();
    let tq = 0, mass = 0;
    for (const it of items) {
      if (it.state === 'lost' || it.state === 'saved') continue;
      const on = sup.has(it.body);
      if (on) {
        tq += it.body.mass * (it.body.position.x - st.x);
        mass += it.body.mass;
        if (it.state === 'fall') {
          it.state = 'board';
          const v = Math.abs(it.body.velocity.y);
          events.push({ e: 'land', it, v });
          // stöten när något landar: en liten knuff åt det håll det landade
          st.w += it.body.mass * Math.min(6, v) * (it.body.position.x - st.x) * 0.0016 / Math.max(1, I / 60);
        }
      }
      it.on = on;
    }
    const wv = waves(st.vt);
    const Ieff = I * (1 + 0.05 * mass);
    const c = 2 * spec.damp * Math.sqrt(spec.k * Ieff);
    const acc = (tq * 1.0 + wv.tq - spec.k * st.a - c * st.w) / Ieff;
    st.w += acc * dt;
    st.a = Math.max(-MAXA, Math.min(MAXA, st.a + st.w * dt));
    if (Math.abs(st.a) >= MAXA) st.w *= 0.5;
    st.heave = wv.hv || 0;
    place(dt);
    Engine.update(engine, STEP);
    // det som hamnat i sjön
    for (const it of items) {
      if (it.state === 'lost' || it.state === 'saved') continue;
      const p = it.body.position;
      if (p.y > wl + 6 + (it.on ? 30 : 0) || p.x < -60 || p.x > o.W + 60) {
        Composite.remove(world, it.body);
        if (st.mode === 'voyage' && o.buoys?.() > 0 && !st.savedOne) { st.savedOne = true; it.state = 'saved'; o.useBuoy?.(); events.push({ e: 'save', it }); }
        else { it.state = 'lost'; events.push({ e: 'splash', it, x: p.x }); }
        it.lostAt = { x: p.x, y: Math.min(p.y, wl), a: it.body.angle };
      }
    }
  }

  return {
    engine, spec, boat, st, items, events, com, wl,
    get angle() { return st.a; },
    // en sak från kroken: bildens mitt i (x, y), vriden rot radianer
    drop(id, x, y, rot = 0) {
      const { body, dx, dy } = cargoBody(id, spec.fric);
      const C = CARGO[id];
      // bildens mitt relativt kroppens läge (i kroppens koordinater)
      const mx = dx + C.w / 2, my = dy + C.h / 2;
      const c = Math.cos(rot), s = Math.sin(rot);
      Body.setAngle(body, rot);
      Body.setPosition(body, { x: x - (c * mx - s * my), y: y - (s * mx + c * my) });
      Composite.add(world, body);
      const it = { id, body, dx, dy, state: 'fall', order: order++, born: st.t };
      items.push(it);
      return it;
    },
    // ångra: senaste saken bort (från däck eller ur sjön)
    undo() {
      for (let i = items.length - 1; i >= 0; i--) {
        const it = items[i];
        if (it.state !== 'lost' && it.state !== 'saved') Composite.remove(world, it.body);
        items.splice(i, 1);
        return it.id;
      }
      return null;
    },
    step,
    setMode(m) { st.mode = m; if (m === 'voyage') { st.vt = 0; st.savedOne = false; } },
    // allt på däck har lagt sig (för «Kasta loss» och för att räkna i hamnen)
    settled() { return items.every((it) => it.state === 'lost' || it.state === 'saved' || (it.state === 'board' && Math.hypot(it.body.velocity.x, it.body.velocity.y) < 0.25)); },
    falling() { return items.some((it) => it.state === 'fall'); },
    // högsta punkten på lasten (minsta y), för kroken
    top() { let y = wl - 14; for (const it of items) if (it.state === 'board' || it.state === 'fall') y = Math.min(y, it.body.bounds.min.y); return y; },
    counts() { let board = 0, lost = 0, saved = 0; for (const it of items) { if (it.state === 'lost') lost++; else if (it.state === 'saved') saved++; else if (it.on) board++; } return { board, lost, saved }; },
    // båtdelarnas läge för ritningen: däckets mitt (origo) i världen
    deckOrigin() { const c = Math.cos(st.a), s = Math.sin(st.a); return { x: st.x + s * AXIS, y: wl + st.heave - c * AXIS, a: st.a }; },
    destroy() { Composite.clear(world, false); Engine.clear(engine); },
  };
}
