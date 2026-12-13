// Rutorna som ligger ovanpå scenerna: paus, hamnrutan efter turen, ökortet, butiken, dagens gåva, vänner,
// inställningar, fler spel, frågan om notiser och belöningsrutan. Allt i hamnens formspråk (ui.js + assets/ui).
import { ui, C, text, tw, nine, button, roundButton, panel, bar, stars, dim, para, paraH, wrap, lineH, icon, fit } from './ui.js';
import { draw, spr, animFrame } from './assets.js';
import { play, isMuted, setMuted, isMusicOff, setMusicOff } from './sound.js';
import { t, LANG, setLang } from './i18n.js';
import { CARGO, ARCHS, ISLAND_COUNT, BOATS } from './data.js';
import { save, persist, resetSave, dayNo, dailyDone, islandStars, getIsland, coinMul, buoyOfferOk } from './state.js';
import { PRODUCTS, ORDER, owns } from './kop.js';
import { buy, restore, priceText, canBuy } from './shop.js';
import { CARDS, gv, giftReady, streakNow, claim, freezes, nextMilestone, streakBonus } from './gavor.js';
import { askOnce, declineAsk, notisOn, setNotis, notisAvailable } from './notify.js';
import { V, nameText, addFriend, removeFriend, loadFriends, hello } from './vanner.js';
import { MORE, moreUrl } from './more.js';
import { APP_STORE_ID, VERSION, WEB } from './config.js';
import { cargoIcon } from './draw.js';

const openUrl = (u) => { try { window.open(u, '_blank'); } catch { /* ok */ } };
const nm = (o) => (LANG === 'en' ? o.en : o.sv);
export const seaWord = (w) => (w < 0.07 ? t('Lugnt') : w < 0.1 ? t('Krabb sjö') : w < 0.13 ? t('Grov sjö') : t('Storm'));

export function makeMenus(G) {
  let cur = null, arg = null, t0 = 0, time = 0, msg = null, busy = false;
  const queue = [];
  const M = {
    get open() { return cur; },
    get arg() { return arg; },
    show(name, a = null) {
      if (cur && name === 'reward') { queue.push(a); return; }
      if (cur === 'reward' && arg) queue.unshift(arg);
      cur = name; arg = a; t0 = time; msg = null;
      if (name !== 'harbor') play('open');
      if (name === 'friends') refreshFriends();
      if (name === 'shop') G.st8Once?.('butik_oppnad');
    },
    hide() { cur = null; arg = null; if (queue.length) M.show('reward', queue.shift()); },
    reward(r) { if (cur) queue.push(r); else M.show('reward', r); },
    draw(c, dt) { time += dt; if (cur && DRAW[cur]) { ui.block(); DRAW[cur](c); } },
  };
  const close = () => { play('close'); M.hide(); };
  const center = (w, h) => [Math.round((ui.W - w) / 2), Math.round(ui.safeT + (ui.H - ui.safeT - ui.safeB - h) / 2)];
  const PW = () => Math.min(ui.W - 10, 220);
  const say = (s) => { msg = { s, t: time }; };
  let armed = null;
  const msgLine = (c, x, y, w) => { if (msg && time - msg.t < 4) para(c, msg.s, x, y, w, { align: 'center', color: C.red, font: 'small' }); };
  const buyBtn = (c, k, x, y, w, h = 22) => {
    if (PRODUCTS[k].once && owns(k)) { icon(c, 'check', x + w / 2 - 8, y + 3); return; }
    button(c, x, y, w, h, canBuy() ? (priceText(k) || t('Köp')) : t('I appen'), async () => {
      if (busy) return; busy = true; const r = await buy(k); busy = false;
      if (r === 'ok') { play('buy'); G.onBought(k); } else if (r === 'web') say(t('Köpen finns i iPhone-appen.')); else if (r === 'pending') say(t('Köpet väntar på godkännande.')); else if (r === 'error') say(t('Köpet gick inte igenom. Försök igen.'));
    }, { color: 'yellow', font: 'med' });
  };

  let fr = { loading: false, err: false, code: '', adding: false };
  async function refreshFriends() { fr.loading = true; fr.err = false; await hello(); const r = await loadFriends(dayNo()); fr.loading = false; fr.err = !r.ok; }

  const DRAW = {
    pause(c) {
      dim(c);
      const w = 156, h = 158, [x, y] = center(w, h), p = panel(c, x, y, w, h, t('Paus'), close);
      const b = (i, label, f, o = {}) => button(c, p.x + 4, p.y + 4 + i * 27, p.w - 8, 23, label, f, { font: 'med', ...o });
      b(0, t('Fortsätt'), close, { color: 'green', icon: 'play' });
      b(1, t('Lasta om'), () => { M.hide(); G.scene.retry?.(); }, { icon: 'undo' });
      b(2, t('Inställningar'), () => M.show('settings'), { icon: 'gear' });
      b(3, t('Till sjökortet'), () => { M.hide(); G.goto(G.scene?.isl?.n ? 'chart' : 'start'); }, { color: 'blue', icon: 'chart' });
    },

    // ---------- hamnen: resultatet av turen ----------
    harbor(c) {
      const r = arg, el = time - t0, w = PW(), isl = r.isl;
      const offer = buoyOfferOk(isl, r.lostN) && !owns('buoy_x');
      const daily = isl.daily !== undefined;
      const hasExtra = !!(r.bonus || coinMul() > 1 || isl.storm !== undefined), h = 134 + 12 * ((r.lostN ? 1 : 0) + (r.left ? 1 : 0)) + (hasExtra ? 12 : 0) + (offer ? 56 : 0) + (daily ? 18 : 0), [x, y0] = center(w, h), y = y0 + Math.round(Math.max(0, 1 - el * 4) * 40);
      dim(c, Math.min(0.45, el));
      const p = panel(c, x, y, w, h, null, null, 'panel_label');
      const ok = r.stars > 0;
      nine(c, 'ribbon', x + 16, y - 8, w - 32, 22, (cc, X, Y, W2, H2) => { cc.fillStyle = C.red; cc.fillRect(X, Y, W2, H2); });
      text(c, ok ? t('Framme!') : t('Det mesta hamnade i sjön'), x + w / 2, y - 4, { font: ok ? 'big' : 'med', align: 'center', color: C.paper, shadow: '#74201f' });
      // stjärnorna slår in en i taget
      const sx = x + w / 2 - 37;
      for (let i = 0; i < 3; i++) {
        const on = i < r.stars && el > 0.35 + i * 0.3;
        if (on && !r['s' + i]) { r['s' + i] = 1; play('star'); }
        icon(c, 'star_big' + (on ? '' : '_empty'), sx + i * 25, y + 20 - (on && el < 0.5 + i * 0.3 ? 3 : 0));
      }
      if (!ok && !r.sadPlayed) { r.sadPlayed = 1; play('sad', { delay: 0.3 }); }
      let yy = y + 50;
      const row = (ic, label, val, col = C.ink) => { icon(c, ic, p.x + 2, yy - 1); text(c, label, p.x + 16, yy, { color: C.ink }); text(c, val, p.x + p.w - 2, yy, { align: 'right', color: col }); yy += 12; };
      row('s_box', t('Fram till ön'), t('{0} av {1}', r.deliveredN, r.total));
      if (r.lostN) row('s_buoy', t('I sjön'), `${r.lostN} (-${r.lostPay} ¤)`, C.red);
      if (r.left) row('s_lock', t('Kvar på kajen'), String(r.left), C.grey);
      // lönen räknas upp
      const shown = Math.min(r.pay, Math.round(r.pay * Math.min(1, Math.max(0, el - 0.6) / 1.2)));
      if (shown > 0 && shown < r.pay && Math.floor(el * 12) % 2 === 0 && !r['c' + Math.floor(el * 6)]) { r['c' + Math.floor(el * 6)] = 1; play('coins'); }
      yy += 2;
      icon(c, 'coin', p.x + p.w / 2 - tw('+' + shown, 'big') / 2 - 12, yy - 1);
      text(c, '+' + shown, p.x + p.w / 2 + 8, yy, { font: 'big', align: 'center', color: C.gold, shadow: C.warm });
      yy += 18;
      const extra = [r.bonus ? t('svitbonus +{0}', r.bonus) : '', coinMul() > 1 ? t('dubbla mynt') : '', r.stormDone ? t('stormlönen är redan tagen i helgen') : isl.storm !== undefined ? t('stormlön ×3') : ''].filter(Boolean).join(' • ');
      if (extra) { text(c, fit(extra, p.w, 'small'), p.x + p.w / 2, yy, { font: 'small', align: 'center', color: C.green3 }); yy += 12; }
      if (daily) { const d = dailyDone(isl.daily); text(c, t('Dagens bästa: {0} saker', d?.n ?? r.deliveredN), p.x + p.w / 2, yy, { align: 'center', color: C.blue2 }); yy += 18; }
      // räddningsbojen (konceptet: efter en tur där något ramlade i, från ö 5)
      if (offer) {
        nine(c, 'panel_sail', p.x, yy, p.w, 52, (cc, X, Y, W2, H2) => { cc.fillStyle = C.cream2; cc.fillRect(X, Y, W2, H2); });
        icon(c, 'buoy', p.x + 5, yy + 6);
        text(c, t(PRODUCTS.buoy.name), p.x + 25, yy + 5, { color: C.ink });
        para(c, t('Gör om ett drag, och låt bojen fånga det som ramlar i.'), p.x + 25, yy + 16, p.w - 92, { font: 'small', color: C.grey, lh: 8 });
        buyBtn(c, 'buoy', p.x + p.w - 58, yy + 15, 54);
        if (!r.offerSeen) { r.offerSeen = 1; G.st8Once?.('boj_erbjuden'); }
        yy += 56;
      }
      // knapparna
      const by = y + h - 34;
      const next = isl.n && isl.n < ISLAND_COUNT && islandStars(isl.n) > 0;
      button(c, p.x, by, 32, 24, '', () => { M.hide(); G.afterTrip(r, 'retry'); }, { icon: 'undo' });
      button(c, p.x + 36, by, 32, 24, '', () => { M.hide(); G.afterTrip(r, isl.n ? 'chart' : 'start'); }, { color: 'blue', icon: isl.n ? 'chart' : 'home' });
      button(c, p.x + 72, by, 32, 24, '', () => { M.hide(); G.afterTrip(r, 'yard'); }, { icon: 'wrench', dot: G.yardDot?.() });
      if (daily) button(c, p.x + 108, by, p.w - 108, 24, t('Vänner'), () => { M.hide(); G.afterTrip(r, 'start'); M.show('friends'); }, { color: 'green', icon: 'friends', font: 'med' });
      else button(c, p.x + 108, by, p.w - 108, 24, next ? t('Nästa ö') : ok ? t('Sjökortet') : t('Försök igen'), () => { M.hide(); G.afterTrip(r, next ? 'next' : ok ? 'chart' : 'retry'); }, { color: 'red', font: 'med', icon: next ? 'play' : null });
      msgLine(c, p.x, y + h + 4, p.w);
    },

    // ---------- ökortet (från sjökortet) ----------
    island(c) {
      dim(c);
      const isl = arg, w = PW(), cols = 8, rows = Math.ceil(isl.cargo.length / cols), h = 150 + rows * 15, [x, y] = center(w, h);
      const p = panel(c, x, y, w, h, isl.n ? nm(isl) : nm(isl), close, 'panel_chart');
      const sub = isl.n ? `${t('Ö {0}', isl.n)} • ${nm(ARCHS[isl.arch - 1])}` : isl.storm !== undefined ? t('Lördag och söndag: lön ×3') : t('Samma last för alla i dag');
      text(c, sub, p.x + p.w / 2, p.y, { font: 'small', align: 'center', color: C.grey });
      let yy = p.y + 12;
      if (isl.n) { stars(c, p.x + p.w / 2 - 25, yy, islandStars(isl.n)); yy += 20; }
      if (isl.want && isl.n) { text(c, t('{0} väntar på: {1}', nm(isl), t(CARGO[isl.want].sv)), p.x + p.w / 2, yy, { font: 'small', align: 'center', color: C.ink }); yy += 11; }
      text(c, t('Lastlistan ({0})', isl.cargo.length), p.x, yy, { color: C.ink }); yy += 11;
      isl.cargo.forEach((id, i) => cargoIcon(c, id, p.x + (i % cols) * 15 + Math.round((p.w - cols * 15) / 2), yy + Math.floor(i / cols) * 15));
      yy += rows * 15 + 4;
      icon(c, isl.wave > 0.1 ? 'storm' : 'anchor', p.x, yy - 2);
      text(c, seaWord(isl.wave) + (isl.gust ? ' • ' + t('vindbyar') : '') + (isl.swell ? ' • ' + t('dyning') : ''), p.x + 18, yy + 2, { font: 'small', color: C.ink });
      yy += 16;
      if (isl.n && save.best[isl.n]) text(c, t('Bästa: {0} av {1} fram', save.best[isl.n], isl.cargo.length), p.x, yy, { font: 'small', color: C.green3 });
      button(c, p.x + 10, y + h - 34, p.w - 20, 26, t('Lasta!'), () => { M.hide(); G.goto('play', isl); }, { color: 'red', icon: 'play' });
    },

    // ---------- butiken ----------
    shop(c) {
      dim(c);
      const focus = arg?.focus;
      const w = PW(), RH = (k) => (k === 'fleet' ? 66 : 52), h = 58 + ORDER.reduce((a, k) => a + RH(k), 0) + 44, [x, y] = center(w, h), p = panel(c, x, y, w, h, t('Butiken'), close, 'panel_chart');
      let yy = p.y + 2;
      for (const k of ORDER) {
        const pr = PRODUCTS[k], big = k === 'fleet', rowH = RH(k);
        nine(c, big ? 'panel_plank' : 'panel_sail', p.x, yy, p.w, rowH - 4, (cc, X, Y, W2, H2) => { cc.fillStyle = big ? '#ad7a45' : C.paper; cc.fillRect(X, Y, W2, H2); });
        if (focus === k && Math.floor(time * 3) % 2) { c.strokeStyle = C.sun; c.lineWidth = 1; c.strokeRect(p.x + 0.5, yy + 0.5, p.w - 1, rowH - 5); }
        icon(c, pr.icon, p.x + 6, yy + 6);
        text(c, t(pr.name), p.x + 26, yy + 6, { color: big ? C.paper : C.ink, shadow: big ? C.warm : null });
        para(c, t(pr.desc), p.x + 26, yy + 18, p.w - 90, { font: 'small', color: big ? C.cream : C.blue2, lh: 8 });
        if (k === 'yard' && G.yardOfferLeft?.()) text(c, t('Startpaket: {0} h kvar', Math.ceil(G.yardOfferLeft() / 3600e3)), p.x + 26, yy + rowH - 13, { font: 'small', color: C.red });
        buyBtn(c, k, p.x + p.w - 59, yy + rowH - 33, 54);
        yy += rowH;
      }
      button(c, p.x + 20, yy + 2, p.w - 40, 20, t('Återställ köp'), async () => { const r = await restore(); say(r === 'web' ? t('Köpen finns i iPhone-appen.') : r === 'error' ? t('Det gick inte att nå App Store.') : r > 0 ? t('Dina köp är tillbaka!') : t('Inga köp att återställa.')); if (r > 0) G.onBought(null); }, { icon: 'restore', font: 'med' });
      para(c, t('Engångsköp utom Räddningsbojen. Inga prenumerationer, inga annonser. Köpen följer ditt Apple-konto.'), p.x, yy + 27, p.w, { font: 'small', align: 'center', color: C.grey, lh: 8 });
      msgLine(c, p.x, y + h + 4, p.w);
    },

    // ---------- dagens gåva (sju fraktsedlar) ----------
    gift(c) {
      dim(c);
      const w = PW(), h = 226, [x, y] = center(w, h), p = panel(c, x, y, w, h, t('Dagens gåva'), close);
      const ready = giftReady(), n = ready ? streakNow() : gv.streak;
      icon(c, 'streak', p.x + 2, p.y);
      text(c, n === 1 ? t('1 dag i rad') : t('{0} dagar i rad', n), p.x + 21, p.y + 1, { color: C.ink });
      for (let i = 0; i < freezes(); i++) icon(c, 'snow', p.x + p.w - 17 - i * 15, p.y - 2);
      const ms = nextMilestone(n);
      text(c, ms ? t('Dag {0}: {1}', ms.n, ms.coins ? t('{0} mynt', ms.coins) : ms.buoys ? t('{0} bojar', ms.buoys) : t('{0} ångra-drag', ms.undos)) : t('Sviten ger +5 % lön per dag'), p.x + 21, p.y + 11, { font: 'small', color: C.blue2 });
      const cw = 30, gap = Math.floor((p.w - 4 * cw) / 3), ix = gv.ix % 7;
      CARDS.forEach((cd, i) => {
        const row = i < 4 ? 0 : 1, col = i < 4 ? i : i - 4, bx = p.x + (row ? Math.round((p.w - 3 * cw - 2 * gap) / 2) : 0) + col * (cw + gap), by = p.y + 26 + row * 46;
        const taken = ready ? i < ix : i < ix || (ix === 0 && !ready), today = ready && i === ix;
        const lift = today ? Math.round(Math.sin(time * 4) * 1.5) : 0;
        draw(c, taken ? 'card_taken' : today ? 'card_today' : cd.big ? 'card_big' : 'card', bx, by + lift) || (c.fillStyle = taken ? C.cream2 : today ? C.sun : C.cream, c.fillRect(bx, by, cw, 40));
        if (!taken) {
          const ic = cd.mystery ? 'gift' : cd.buoys ? 'buoy' : cd.undos ? 'undo' : 'coin';
          icon(c, ic, bx + 7, by + 9 + lift);
          text(c, cd.mystery ? '?' : '+' + (cd.coins || cd.buoys || cd.undos), bx + 15, by + 28 + lift, { align: 'center', font: 'small', color: C.ink });
        }
        text(c, String(i + 1), bx + 3, by + 3 + lift, { font: 'small', color: taken ? C.grey : C.blue2 });
      });
      const by = p.y + 26 + 92 + 6;
      if (ready) button(c, p.x + 14, by, p.w - 28, 26, t('Ta emot'), () => {
        const r = claim(); if (!r) return;
        play('gift');
        const bits = [];
        if (r.coins) bits.push(t('{0} mynt', r.coins)); if (r.undos) bits.push(t('{0} ångra-drag', r.undos)); if (r.buoys) bits.push(t('{0} bojar', r.buoys));
        say(bits.join(' • '));
        if (r.usedFreeze) M.reward({ icon: 'snow', title: t('Frysskyddet räddade sviten'), text: t('Du missade en dag, men sviten på {0} dagar är kvar.', r.streak) });
        if (r.milestone) M.reward({ icon: 'streak', title: t('{0} dagar i rad!', r.streak), text: t('Kajsa ger dig en extra gåva: {0}.', bits.join(', ')) });
        G.st8Once?.('gava_tagen');
      }, { icon: 'gift', color: 'yellow' });
      else text(c, t('Kom tillbaka i morgon för nästa fraktsedel!'), p.x + p.w / 2, by + 8, { align: 'center', color: C.blue2 });
      msgLine(c, p.x, by + 30, p.w);
    },

    settings(c) {
      dim(c);
      const rows = [
        [t('Musik'), !isMusicOff(), () => setMusicOff(!isMusicOff()), 'music'],
        [t('Ljud'), !isMuted(), () => setMuted(!isMuted()), 'sound'],
        ...(notisAvailable() ? [[t('Notiser'), notisOn(), () => setNotis(!notisOn()), 'bell']] : []),
      ];
      const w = PW(), h = 40 + rows.length * 24 + 7 * 24 + 16, [x, y] = center(w, h), p = panel(c, x, y, w, h, t('Inställningar'), close);
      let yy = p.y + 2;
      for (const [label, on, f, ic] of rows) {
        icon(c, ic, p.x + 2, yy + 2);
        text(c, label, p.x + 22, yy + 7, { color: C.ink });
        button(c, p.x + p.w - 44, yy, 44, 20, on ? t('På') : t('Av'), f, { color: on ? 'green' : 'cream', font: 'med' });
        yy += 24;
      }
      const b = (label, f, o = {}) => { button(c, p.x + 4, yy, p.w - 8, 20, label, f, { font: 'med', ...o }); yy += 24; };
      b(t('Visa guiden igen'), () => { save.tut.guide = 0; persist(); M.hide(); G.goto('play', getIsland(1)); }, { icon: 'info' });
      b(LANG === 'sv' ? 'English' : 'Svenska', () => setLang(LANG === 'sv' ? 'en' : 'sv'), { icon: 'globe' });
      b(t('Fler spel från 8bitcat'), () => M.show('more'), { icon: 'more' });
      b(t('Betygsätt spelet'), () => openUrl(`https://apps.apple.com/app/id${APP_STORE_ID}?action=write-review`), { icon: 'heart' });
      b(t('Återställ köp'), async () => { const r = await restore(); say(r === 'web' ? t('Köpen finns i iPhone-appen.') : r === 'error' ? t('Det gick inte att nå App Store.') : r > 0 ? t('Dina köp är tillbaka!') : t('Inga köp att återställa.')); if (r > 0) G.onBought(null); }, { icon: 'restore' });
      b(t('Integritet och support'), () => openUrl(WEB + 'privacy.html'), { icon: 'info' });
      b(t('Börja om från början'), () => M.show('confirm'), { icon: 'cross' });
      text(c, 'v' + VERSION, p.x + p.w / 2, yy, { font: 'small', align: 'center', color: C.grey });
      msgLine(c, p.x, y + h + 4, p.w);
    },

    confirm(c) {
      dim(c);
      const w = 170, h = 112, [x, y] = center(w, h), p = panel(c, x, y, w, h, t('Börja om?'), close);
      para(c, t('Alla stjärnor, mynt och båtdelar försvinner. Köp och sviten finns kvar.'), p.x, p.y + 2, p.w, { align: 'center', color: C.ink });
      button(c, p.x, p.y + p.h - 24, (p.w - 4) >> 1, 22, t('Nej'), close, { font: 'med' });
      button(c, p.x + ((p.w + 4) >> 1), p.y + p.h - 24, (p.w - 4) >> 1, 22, t('Börja om'), () => { resetSave(); M.hide(); G.goto('start'); }, { color: 'red', font: 'med' });
    },

    more(c) {
      dim(c);
      const list = MORE.filter((m) => !m.only || m.only === LANG);
      const w = PW(), rowH = 28, vis = Math.min(list.length, Math.floor((ui.H - ui.safeT - ui.safeB - 70) / rowH)), h = 36 + vis * rowH, [x, y] = center(w, h), p = panel(c, x, y, w, h, t('Fler spel'), close);
      const sc = ui.scroll('more', p.x, p.y, p.w, vis * rowH, list.length * rowH);
      ui.clip(c, p.x, p.y, p.w, vis * rowH);
      list.forEach((m, i) => {
        const yy = p.y + i * rowH - Math.round(sc.y);
        if (yy < p.y - rowH || yy > p.y + vis * rowH) return;
        const im = G.moreIcons[m.id];
        if (im) c.drawImage(im, p.x + 2, yy + 2, 24, 24); else { c.fillStyle = C.cream2; c.fillRect(p.x + 2, yy + 2, 24, 24); }
        text(c, fit(m[LANG] || m.en, p.w - 52), p.x + 31, yy + 10, { color: C.ink });
        icon(c, 'arrow_r', p.x + p.w - 18, yy + 6);
        c.fillStyle = C.cream2; c.fillRect(p.x + 30, yy + rowH - 1, p.w - 32, 1);
        ui.hit(p.x, yy, p.w, rowH, () => { G.st8Once?.('flerspel_tryck'); openUrl(moreUrl(m.id)); });
      });
      ui.unclip(c);
    },

    friends(c) {
      dim(c);
      const w = PW(), h = Math.min(ui.H - ui.safeT - ui.safeB - 30, 300), [x, y] = center(w, h), p = panel(c, x, y, w, h, t('Vänner'), close);
      if (fr.adding) return DRAW.friendCode(c, p);
      nine(c, 'panel_navy', p.x, p.y, p.w, 30, (cc, X, Y, W2, H2) => { cc.fillStyle = C.ink; cc.fillRect(X, Y, W2, H2); });
      text(c, V.namn ? nameText(V.namn) : t('Du'), p.x + 6, p.y + 6, { color: C.cream });
      text(c, V.kod ? t('Din vänkod: {0}', V.kod) : t('Ingen kontakt med servern'), p.x + 6, p.y + 18, { font: 'small', color: C.sun2 });
      const done = dailyDone();
      if (done) { icon(c, 's_box', p.x + p.w - 30, p.y + 10); text(c, String(done.n), p.x + p.w - 6, p.y + 11, { align: 'right', color: C.sun2 }); }
      const top = p.y + 36, lh = 22, listH = p.h - 36 - 54;
      const list = V.lista || [];
      text(c, t('Dagens last: flest saker fram'), p.x + 2, top - 3, { font: 'small', color: C.grey });
      if (!list.length) para(c, fr.loading ? t('Hämtar …') : t('Lägg till en vän med vänkoden, så ser ni hur mycket den andra fick fram på dagens last.'), p.x + 4, top + 10, p.w - 8, { align: 'center', color: C.blue2 });
      const sc = ui.scroll('friends', p.x, top + 6, p.w, listH - 6, list.length * lh);
      ui.clip(c, p.x, top + 6, p.w, listH - 6);
      list.forEach((f, i) => {
        const yy = top + 6 + i * lh - Math.round(sc.y);
        c.fillStyle = f.inne ? C.green2 : C.sand; c.fillRect(p.x + 2, yy + 7, 5, 5);
        text(c, fit(nameText(f.namn), p.w - 70), p.x + 11, yy + 3, { color: C.ink });
        text(c, f.svit > 1 ? t('{0} dagar i rad', f.svit) : f.kod, p.x + 11, yy + 13, { font: 'small', color: C.grey });
        if (f.dagens) { icon(c, 's_box', p.x + p.w - 46, yy + 4); text(c, String(f.dagens.n), p.x + p.w - 24, yy + 5, { align: 'right', color: C.ink }); }
        else text(c, '–', p.x + p.w - 24, yy + 6, { align: 'right', color: C.grey });
        ui.hit(p.x + p.w - 20, yy, 22, lh, async () => { if (armed !== f.kod) { armed = f.kod; say(t('Tryck en gång till för att ta bort vännen.')); return; } armed = null; await removeFriend(f.kod); refreshFriends(); }, { sound: 'close' });
        icon(c, 'cross', p.x + p.w - 16, yy + 4);
        c.fillStyle = C.cream2; c.fillRect(p.x + 2, yy + lh - 1, p.w - 4, 1);
      });
      ui.unclip(c);
      const by = p.y + p.h - 50;
      button(c, p.x, by, (p.w - 4) >> 1, 22, t('Lägg till'), () => { fr.adding = true; fr.code = ''; msg = null; }, { icon: 'plus', font: 'med', color: 'green' });
      button(c, p.x + ((p.w + 4) >> 1), by, (p.w - 4) >> 1, 22, t('Bjud in'), () => G.shareInvite(), { color: 'blue', icon: 'share', font: 'med', disabled: !V.kod });
      msgLine(c, p.x, by + 27, p.w);
      if (fr.err && !msg) text(c, t('Ingen kontakt med servern just nu.'), p.x + p.w / 2, by + 30, { font: 'small', align: 'center', color: C.grey });
    },
    friendCode(c, p) {
      text(c, t('Skriv din väns kod'), p.x + p.w / 2, p.y + 2, { align: 'center', color: C.ink });
      const bw = 20;
      for (let i = 0; i < 6; i++) { const bx = Math.round(p.x + p.w / 2 - 3 * (bw + 2) + i * (bw + 2)); nine(c, 'panel_navy', bx, p.y + 16, bw, 24, (cc, X, Y, W2, H2) => { cc.fillStyle = C.ink; cc.fillRect(X, Y, W2, H2); }); if (fr.code[i]) text(c, fr.code[i], bx + bw / 2, p.y + 22, { font: 'big', align: 'center', color: C.sun2 }); }
      const keys = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789', cols = 8, kw = Math.floor(p.w / cols), ky = p.y + 50;
      [...keys].forEach((k, i) => { const kx = p.x + Math.round((p.w - cols * kw) / 2) + (i % cols) * kw, yy = ky + ((i / cols) | 0) * 24; button(c, kx, yy, kw - 1, 22, k, () => { if (fr.code.length < 6) fr.code += k; }, { font: 'med' }); });
      const by = ky + 4 * 24 + 6;
      button(c, p.x, by, 44, 22, '', () => { fr.code = fr.code.slice(0, -1); }, { icon: 'arrow_l' });
      button(c, p.x + 48, by, p.w - 96, 22, t('Lägg till'), async () => {
        if (busy) return; busy = true; const r = await addFriend(fr.code); busy = false;
        if (r.ok) { play('gift'); fr.adding = false; say(t('{0} är nu din vän!', nameText(r.van.namn))); refreshFriends(); }
        else say(r.fel === 'okand_kod' ? t('Den koden finns inte.') : r.fel === 'egen_kod' ? t('Det där är din egen kod.') : r.fel === 'for_manga' ? t('Vänlistan är full.') : t('Ingen kontakt med servern just nu.'));
      }, { disabled: fr.code.length !== 6, font: 'med', color: 'green' });
      button(c, p.x + p.w - 44, by, 44, 22, '', () => { fr.adding = false; }, { color: 'red', icon: 'close' });
      msgLine(c, p.x, by + 28, p.w);
    },

    notis(c) {
      dim(c);
      const w = PW(), s = t('Ska jag säga till när dagens last ligger på kajen och när varvet har byggt klart? Högst två påminnelser om dagen.'), h = 74 + paraH(s, w - 70), [x, y] = center(w, h);
      nine(c, 'bubble', x, y, w, h); ui.block(x, y, w, h);
      if (!draw(c, 'kajsa_face_happy', x + 6, y + 8)) { c.fillStyle = C.sun; c.fillRect(x + 8, y + 10, 34, 34); }
      para(c, s, x + 52, y + 10, w - 62, { color: C.ink });
      button(c, x + 8, y + h - 30, (w - 22) >> 1, 22, t('Inte nu'), () => { declineAsk(); M.hide(); }, { font: 'med' });
      button(c, x + 14 + ((w - 22) >> 1), y + h - 30, (w - 22) >> 1, 22, t('Ja tack'), () => { M.hide(); askOnce(); }, { icon: 'bell', font: 'med', color: 'green' });
    },

    reward(c) {
      dim(c);
      const r = arg, w = 180, h = 134, [x, y] = center(w, h), el = time - t0;
      const p = panel(c, x, y, w, h, null, null, 'panel_label');
      for (let i = 0; i < 6; i++) { const a = i * 1.05 + time * 0.8, rr = 34 + Math.sin(time * 2 + i) * 4; draw(c, 'sparkle', x + w / 2 + Math.cos(a) * rr - 4, y + 34 + Math.sin(a) * 18 - 4, Math.floor(time * 6 + i)); }
      const bob = Math.round(Math.max(0, 1 - el * 3) * -10);
      const rs = r.sprite && spr(r.sprite);
      if (rs) draw(c, r.sprite, x + ((w - rs.w) >> 1), y + 44 - rs.h + bob, Math.floor(time * (rs.fps || 4)));
      else icon(c, r.icon || 'gift', x + w / 2 - 8, y + 22 + bob);
      { const tf = tw(r.title, 'big') > w - 12 ? 'med' : 'big'; text(c, fit(r.title, w - 12, tf), x + w / 2, y + (tf === 'big' ? 52 : 55), { font: tf, align: 'center', color: C.ink }); }
      para(c, r.text || '', p.x, y + 70, p.w, { align: 'center', color: C.blue2 });
      button(c, x + 40, y + h - 30, w - 80, 22, r.go ? t('Visa') : t('Fint!'), () => { M.hide(); r.go?.(); }, { font: 'med', color: 'green' });
    },
  };
  M._ = { fr };
  return M;
}
