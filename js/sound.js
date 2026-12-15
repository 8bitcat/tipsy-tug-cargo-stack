// Ljud och musik: filer gjorda med vår lokala AI (Stable Audio Open för effekterna, ACE-Step för musiken, se
// audio/README.md), spelade med WebAudio. Filerna laddas i bakgrunden efter första trycket. Tills en fil finns, eller
// om den inte går att ladda, spelas det gamla syntljudet som reserv. Inga köpta ljud, inget från molnet.
let ac = null, master = null, sfxBus = null, musicBus = null, muted = false;
const MASTER = 0.9;
// ljud och musik av/på var för sig (inställningarna) – sparas i telefonen
const LJUD_KEY = 'tipsytug.ljud', MUSIK_KEY = 'tipsytug.musik';
let musicOff = false;
try { muted = localStorage.getItem(LJUD_KEY) === 'av'; musicOff = localStorage.getItem(MUSIK_KEY) === 'av'; } catch { /* ingen lagring */ }

// ---------- tabellerna ----------
// spelets namn → { f: fil i audio/sfx/, v: volym 0..1, j: slumpad tonhöjd ±, med: [[annat ljud, fördröjning s]] }
const SFX = {
  click: { f: 'klick', v: 0.5, j: 0.05 },         // knappar och val
  open: { f: 'oppna', v: 0.45, j: 0.03 },         // en ruta öppnas (segelduk)
  close: { f: 'stang', v: 0.4, j: 0.03 },
  fel: { f: 'fel', v: 0.5, j: 0.03 },             // går inte
  buy: { f: 'kop', v: 0.55, j: 0 },
  gift: { f: 'gava', v: 0.55, j: 0 },
  star: { f: 'stjarna', v: 0.5, j: 0.04 },
  crane: { f: 'kran', v: 0.35, j: 0.08 },         // kroken hämtar nästa sak
  release: { f: 'slapp', v: 0.5, j: 0.08 },       // kroken släpper
  land_wood: { f: 'landa_tra', v: 0.6, j: 0.1 },  // trä mot däck
  land_soft: { f: 'landa_mjuk', v: 0.6, j: 0.1 }, // säck, hö, tårta
  land_heavy: { f: 'landa_tung', v: 0.7, j: 0.05 },
  creak: { f: 'gnissel', v: 0.4, j: 0.12 },       // båten krängar
  splash: { f: 'plask', v: 0.65, j: 0.08 },
  splash_small: { f: 'plask_litet', v: 0.5, j: 0.1 },
  goat: { f: 'get', v: 0.55, j: 0.1 },
  whistle: { f: 'vissla', v: 0.5, j: 0.02 },      // KASTA LOSS
  wave: { f: 'vag', v: 0.4, j: 0.1 },
  buoy: { f: 'boj', v: 0.6, j: 0.05 },
  arrive: { f: 'framme', v: 0.6, j: 0 },
  coins: { f: 'mynt', v: 0.5, j: 0.05 },
  sad: { f: 'synd', v: 0.45, j: 0 },
  yard: { f: 'varv', v: 0.5, j: 0.03 },
  gull: { f: 'mas', v: 0.3, j: 0.1 },
  bell: { f: 'klocka', v: 0.45, j: 0.02 },
  thunder: { f: 'aska', v: 0.5, j: 0.05 },
};
const LOOPS = { harbor: { f: 'hamn', v: 0.22 }, sea: { f: 'hav', v: 0.28 } };
const MUSIC = { meny: { f: 'meny', v: 0.3 }, lasta: { f: 'lasta', v: 0.26 }, resa: { f: 'resa', v: 0.28 } };

// ---------- laddning ----------
const buf = {};            // nyckel → AudioBuffer (null = gick inte att ladda)
const pending = {};
const url = (p) => new URL(p, document.baseURI).href;
function decode(ab) {      // Safari äldre än 14.1 har bara callback-varianten
  return new Promise((res, rej) => { const p = ac.decodeAudioData(ab, res, rej); if (p && p.then) p.then(res, rej); });
}
function load(key, path) {
  if (key in buf) return Promise.resolve(buf[key]);
  if (pending[key]) return pending[key];
  // iPhone: Capacitors filserver svarar ljudfiler med status 0 (ok = false) fast filen kom (APPLE-FEL.md, Beacon Beat 5c97e93).
  return (pending[key] = fetch(url(path)).then((r) => { if ((!r.ok && r.status !== 0)) throw new Error(r.status); return r.arrayBuffer(); })
    .then(decode).then((b) => (buf[key] = b)).catch(() => (buf[key] = null)));
}
const sfxKey = (f) => 's_' + f, musKey = (f) => 'm_' + f;
const loadSfx = (f) => load(sfxKey(f), `audio/sfx/${f}.m4a`);
const loadMusic = (n) => load(musKey(MUSIC[n].f), `audio/music/${MUSIC[n].f}.m4a`);
function preload() {
  // önskad låt och ångans slinga först, sedan effekterna en i taget, sist den andra låten; inget blockerar spelet
  const first = want && MUSIC[want] ? loadMusic(want) : Promise.resolve();
  first.then(() => Promise.all(Object.values(LOOPS).map((l) => loadSfx(l.f))))
    .then(() => [...new Set(Object.values(SFX).map((s) => s.f))].reduce((p, f) => p.then(() => loadSfx(f)), Promise.resolve()))
    .then(() => Promise.all(Object.keys(MUSIC).map(loadMusic)));
}

// ---------- grund ----------
export function unlockAudio() {
  try {
    if (!ac) {
      const AC = window.AudioContext || window.webkitAudioContext;
      if (!AC) return;
      ac = new AC();
      master = ac.createGain(); master.gain.value = muted ? 0 : MASTER; master.connect(ac.destination);
      sfxBus = ac.createGain(); sfxBus.gain.value = 0.36; sfxBus.connect(master);   // som förut (0,32) med volymtabellen
      musicBus = ac.createGain(); musicBus.gain.value = musicOff ? 0 : 1; musicBus.connect(master);
      preload();
      if (want) { const w = want; want = null; curName = null; music(w); }
    }
    if (ac.state === 'suspended' && !document.hidden) ac.resume();
  } catch { /* inget ljud */ }
}
export function setMuted(m) {
  muted = !!m;
  try { localStorage.setItem(LJUD_KEY, muted ? 'av' : 'pa'); } catch { /* ingen lagring */ }
  if (master) master.gain.setTargetAtTime(muted ? 0 : MASTER, ac.currentTime, 0.03);
}
export const isMuted = () => muted;
export function setMusicOff(m) {
  musicOff = !!m;
  try { localStorage.setItem(MUSIK_KEY, musicOff ? 'av' : 'pa'); } catch { /* ingen lagring */ }
  if (musicBus) musicBus.gain.setTargetAtTime(musicOff ? 0 : 1, ac.currentTime, 0.05);
}
export const isMusicOff = () => musicOff;
// i bakgrunden (appen lämnad, skärmen släckt) ska inget låta
document.addEventListener('visibilitychange', () => {
  if (!ac) return;
  try { if (document.hidden) ac.suspend(); else ac.resume(); } catch { /* ok */ }
});

// ---------- syntljuden (reserv) ----------
function tone(f0, f1, dur, type = 'square', vol = 0.5, delay = 0) {
  if (!ac || muted) return;
  const t0 = ac.currentTime + delay, o = ac.createOscillator(), g = ac.createGain();
  o.type = type; o.frequency.setValueAtTime(f0, t0);
  if (f1 !== f0) o.frequency.exponentialRampToValueAtTime(Math.max(20, f1), t0 + dur);
  g.gain.setValueAtTime(0.0001, t0); g.gain.exponentialRampToValueAtTime(vol, t0 + 0.008); g.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
  o.connect(g); g.connect(sfxBus); o.start(t0); o.stop(t0 + dur + 0.02);
}
function noise(dur, vol = 0.3, hp = 800, delay = 0) {
  if (!ac || muted) return;
  const t0 = ac.currentTime + delay, n = Math.floor(ac.sampleRate * dur), b = ac.createBuffer(1, n, ac.sampleRate), d = b.getChannelData(0);
  for (let i = 0; i < n; i++) d[i] = (Math.random() * 2 - 1) * (1 - i / n);
  const s = ac.createBufferSource(), f = ac.createBiquadFilter(), g = ac.createGain();
  s.buffer = b; f.type = 'highpass'; f.frequency.value = hp; g.gain.value = vol;
  s.connect(f); f.connect(g); g.connect(sfxBus); s.start(t0);
}
const N = { c5: 523, d5: 587, e5: 659, g5: 784, a5: 880, c6: 1047, d6: 1175, e6: 1319, g6: 1568 };
const SYNTH = {
  click: () => tone(520, 420, 0.05, 'triangle', 0.3),
  open: () => { noise(0.06, 0.1, 2500); tone(523, 784, 0.08, 'triangle', 0.18); },
  close: () => { noise(0.05, 0.08, 2000); tone(600, 400, 0.07, 'triangle', 0.15); },
  fel: () => { tone(200, 160, 0.14, 'triangle', 0.3); tone(150, 120, 0.16, 'sine', 0.25, 0.05); },
  buy: () => { tone(N.g5, N.g5, 0.1, 'sine', 0.22); tone(N.c6, N.c6, 0.1, 'sine', 0.22, 0.08); tone(N.e6, N.e6, 0.3, 'sine', 0.2, 0.16); },
  gift: () => [N.e5, N.g5, N.c6, N.e6].forEach((f, i) => tone(f, f, 0.25, 'sine', 0.22, i * 0.1)),
  star: () => { tone(N.g6, N.g6, 0.1, 'sine', 0.22); tone(N.c6 * 2, N.c6 * 2, 0.25, 'sine', 0.14, 0.07); },
  crane: () => { tone(180, 240, 0.25, 'sawtooth', 0.05); noise(0.2, 0.04, 3000); },
  release: () => { tone(900, 600, 0.05, 'square', 0.1); noise(0.03, 0.12, 2500); },
  land_wood: () => { noise(0.06, 0.35, 300); tone(180, 120, 0.09, 'triangle', 0.35); },
  land_soft: () => { noise(0.08, 0.25, 200); tone(120, 90, 0.1, 'sine', 0.3); },
  land_heavy: () => { noise(0.12, 0.4, 120); tone(110, 70, 0.2, 'triangle', 0.4); tone(N.c5 / 2, N.c5 / 2, 0.5, 'sine', 0.1, 0.02); },
  creak: () => { tone(320, 260, 0.35, 'sawtooth', 0.03); tone(340, 300, 0.3, 'sawtooth', 0.02, 0.1); },
  splash: () => { noise(0.5, 0.35, 600); tone(300, 90, 0.25, 'sine', 0.15); },
  splash_small: () => { noise(0.25, 0.22, 900); tone(500, 200, 0.12, 'sine', 0.12); },
  goat: () => { tone(420, 380, 0.25, 'sawtooth', 0.08); tone(440, 360, 0.2, 'square', 0.04, 0.02); },
  whistle: () => { tone(620, 620, 0.9, 'sine', 0.18); tone(930, 930, 0.9, 'sine', 0.08); },
  wave: () => noise(0.6, 0.08, 400),
  buoy: () => { tone(300, 500, 0.12, 'sine', 0.2); noise(0.15, 0.12, 900, 0.05); },
  arrive: () => [N.c5, N.e5, N.g5, N.c6, N.e6].forEach((f, i) => { tone(f, f, 0.4, 'triangle', 0.18, i * 0.1); tone(f / 2, f / 2, 0.3, 'sine', 0.1, i * 0.1); }),
  coins: () => { tone(N.e6, N.e6, 0.06, 'square', 0.08); tone(N.g6, N.g6, 0.08, 'square', 0.06, 0.05); },
  sad: () => { tone(220, 200, 0.25, 'triangle', 0.2); tone(196, 170, 0.4, 'triangle', 0.2, 0.25); },
  yard: () => { noise(0.05, 0.35, 400); noise(0.05, 0.35, 400, 0.25); tone(800, 800, 0.05, 'square', 0.06, 0.5); },
  gull: () => { tone(1800, 1300, 0.18, 'sawtooth', 0.04); tone(1700, 1200, 0.15, 'sawtooth', 0.03, 0.22); },
  bell: () => { tone(N.a5, N.a5, 0.9, 'sine', 0.2); tone(N.a5 * 2.4, N.a5 * 2.4, 0.5, 'sine', 0.05); },
  thunder: () => noise(1.5, 0.3, 60),
};

// ---------- effekter ----------
const last = {};
function playFile(name, delay) {   // true om filen spelades (eller ljudet är av), annars tar syntljudet över
  const s = SFX[name]; if (!s) return false;
  const b = buf[sfxKey(s.f)]; if (!b) return false;
  if (muted) return true;
  const now = ac.currentTime; if (last[name] && now - last[name] < 0.04) return true; last[name] = now;
  const src = ac.createBufferSource(), g = ac.createGain();
  src.buffer = b; src.playbackRate.value = 1 + (Math.random() * 2 - 1) * (s.j || 0); g.gain.value = s.v;
  src.connect(g); g.connect(sfxBus); src.start(now + delay);
  for (const [n, d] of s.med || []) play(n, { delay: delay + d });
  return true;
}
// play('deg') … ; opts.delay i sekunder
export function play(name, opts = {}) {
  try {
    if (!ac || muted) return;
    const d = opts.delay || 0;
    if (playFile(name, d)) return;
    if (d > 0) setTimeout(() => { try { SYNTH[name]?.(); } catch { /* inget ljud */ } }, d * 1000);
    else SYNTH[name]?.();
  } catch { /* inget ljud */ }
}

// ---------- slingor ----------
const loops = {};          // namn → { src, g, synth }
function trimLoop(src, b) { // AAC kan ha tystnad i början/slutet; hoppa över den så att slingan inte klickar
  const x = b.getChannelData(0), eps = 1e-4; let a = 0, e = x.length - 1;
  while (a < e && Math.abs(x[a]) < eps) a++; while (e > a && Math.abs(x[e]) < eps) e--;
  if (e - a > b.sampleRate * 0.5) { src.loopStart = a / b.sampleRate; src.loopEnd = (e + 1) / b.sampleRate; }
  return src.loopStart || 0;
}
function synthCrackle() {  // reserv för hamnens bakgrundssus: mycket lågt brus
  const sr = ac.sampleRate, b = ac.createBuffer(1, sr * 2, sr), x = b.getChannelData(0); let y = 0;
  for (let i = 0; i < x.length; i++) { y = 0.97 * y + 0.03 * (Math.random() * 2 - 1); x[i] = y * 3 + (Math.random() < 0.0008 ? (Math.random() - 0.5) : 0); }
  return b;
}
// loop('anga', 1) medan mjölken ångas, loop('anga', 0) annars
export function loop(name, level = 1) {
  if (!ac) return;
  const L0 = LOOPS[name]; if (!L0) return;
  let L = loops[name];
  const b = buf[sfxKey(L0.f)];
  if (!L && level <= 0) return;
  if (!L || (L.synth && b)) {   // starta, eller byt reserven mot filen när den har laddats
    const g = L?.g || ac.createGain();
    if (!L) { g.gain.value = 0; g.connect(sfxBus); }
    if (L?.src) try { L.src.stop(ac.currentTime + 0.05); } catch { /* ok */ }
    const src = ac.createBufferSource(); src.buffer = b || synthCrackle(); src.loop = true; src.connect(g);
    src.start(0, b ? trimLoop(src, b) : 0);
    L = loops[name] = { src, g, synth: !b };
  }
  const v = Math.max(0, Math.min(1, level)) * (L.synth ? 0.012 : L0.v);
  if (L.lv !== v) { L.g.gain.setTargetAtTime(v, ac.currentTime, 0.15); L.lv = v; }
}
function quietLoops() { for (const n in loops) loop(n, 0); }

// ---------- musik ----------
let want = null, cur = null, curName = null, token = 0;
const FADE = 1.2;
// music('dag') i skolan, music('meny') i menyerna; byter med övertoning och slingar utan glapp
export function music(name) {
  if (name && !MUSIC[name]) name = null;
  if (!ac) { want = name; return; }
  if (name === curName) return;
  curName = name; const my = ++token, t = ac.currentTime;
  if (cur) {
    const o = cur; o.g.gain.cancelScheduledValues(t); o.g.gain.setValueAtTime(o.g.gain.value, t); o.g.gain.linearRampToValueAtTime(0, t + FADE);
    try { o.src.stop(t + FADE + 0.05); } catch { /* ok */ }
    cur = null;
  }
  if (!name) return;
  loadMusic(name).then((b) => {
    if (!b || my !== token) return;
    const src = ac.createBufferSource(), g = ac.createGain(), t0 = ac.currentTime;
    src.buffer = b; src.loop = true;
    g.gain.setValueAtTime(0, t0); g.gain.linearRampToValueAtTime(MUSIC[name].v, t0 + FADE);
    src.connect(g); g.connect(musicBus); src.start(t0, trimLoop(src, b)); cur = { src, g };
  });
}

// för testerna: vilka filer som laddats och vilka som inte gick
window.__ttSound = {
  status: () => ({
    ctx: !!ac, muted, musicOff, music: curName, master: master ? master.gain.value : 0,
    loaded: Object.keys(buf).filter((k) => buf[k]), failed: Object.keys(buf).filter((k) => !buf[k]),
    loops: Object.fromEntries(Object.entries(loops).map(([n, L]) => [n, L.lv || 0])),
    loopSynth: Object.fromEntries(Object.entries(loops).map(([n, L]) => [n, L.synth])),
  }),
};
