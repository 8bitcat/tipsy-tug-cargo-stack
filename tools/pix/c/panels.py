# -*- coding: utf-8 -*-
"""C2: paneler, knappar, mätare, krängningsmätaren, dagkort, banderoll, flikar och räknarbrickor."""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cutil import *

SPR = {}


def reg(name, im, rel=None, **kw):
    rel = rel or 'ui/%s.png' % name
    save(im, rel)
    d = {'file': rel, 'w': kw.pop('w', im.width), 'h': im.height}
    d.update(kw)
    SPR[name] = (im, d)
    return im


def layers(m, n=8):
    out = []
    cur = set(m)
    for _ in range(n):
        nxt = erode(cur)
        out.append(cur - nxt)
        cur = nxt
    out.append(cur)
    return out


def along(x, y, W, H):
    """Läge längs närmaste kant (för mönster som går runt en ram)."""
    d = [(y, 't'), (H - 1 - y, 'b'), (x, 'l'), (W - 1 - x, 'r')]
    side = min(d)[1]
    return (x if side in 'tb' else y), side


# ---------------------------------------------------------------- segelduk
def panel_sail():
    W = H = 32
    im = new(W, H)
    m = rr(0, 0, W, H - 1, 6)
    L = layers(m)
    paint(im, shift(m, 0, 1) - m, 'ink')          # liten skugga: tjockare underkant
    paint(im, L[0], 'ink')
    # tunt rep (2 px) med snodd: diagonala parter
    for k in (1, 2):
        for (x, y) in L[k]:
            t, side = along(x, y, W, H - 1)
            v = (x + y + (k - 1)) % 4
            dark = side in 'br'
            c = ['w1', 'w2', 'w2', 'w4'][v] if not dark else ['w2', 'w3', 'w3', 'w5'][v]
            px(im, x, y, c)
    # repets skugga på duken
    for (x, y) in L[3]:
        t, side = along(x, y, W, H - 1)
        px(im, x, y, 'c4' if side in 'tl' else 'c3')
    for k in range(4, len(L)):
        paint(im, L[k], 'c2')
    # duken: lätt vävstruktur
    inner = set().union(*L[5:])
    for (x, y) in inner:
        if (x % 4 == 1 and y % 4 == 3) or (x % 4 == 3 and y % 4 == 1):
            px(im, x, y, 'c3')
    # sydd fåll: streckad söm
    for (x, y) in L[5]:
        t, side = along(x, y, W, H - 1)
        if (t // 2) % 2 == 0:
            px(im, x, y, 'c4')
        else:
            px(im, x, y, 'c2')
    # mässingsmaljor i hörnen
    for (cx, cy) in ((6, 6), (W - 7, 6), (6, H - 8), (W - 7, H - 8)):
        g(im, cx - 1, cy - 1, ['aab', 'a.c', 'bcc'], {'a': 'y2', 'b': 'y3', 'c': 'y5'})
        px(im, cx, cy, 'c4')
    return reg('panel_sail', im, slice=10, tile=True)


# ---------------------------------------------------------------- sjökort
def panel_chart():
    W = H = 32
    im = new(W, H)
    m = rr(0, 0, W, H, 2)
    L = layers(m)
    paint(im, L[0], 'ink')
    paint(im, L[1], 'c1')
    paint(im, L[2], 'b6')
    for (x, y) in L[3]:
        t, side = along(x, y, W, H)
        px(im, x, y, 'b6' if (t // 2) % 2 == 0 else 'c1')
    paint(im, L[4], 'b6')
    for k in range(5, len(L)):
        paint(im, L[k], 'c2')
    paint(im, L[5], 'c3')
    # papperets svaga djupkurvor: glesa prickar
    inner = set().union(*L[7:])
    for (x, y) in inner:
        if (x * 5 + y * 3) % 12 == 0 and y % 3 == 1:
            px(im, x, y, mix('c2', 'b3', 0.35))
    # hörnornament: ruta i ramen + liten kompasstjärna
    for (cx, cy) in ((3, 3), (W - 4, 3), (3, H - 4), (W - 4, H - 4)):
        rect(im, cx - 1, cy - 1, 3, 3, 'b6')
        px(im, cx, cy, 'y3')
    for (cx, cy) in ((7, 7), (W - 8, 7), (7, H - 8), (W - 8, H - 8)):
        for d in ((0, -1), (0, 1), (-1, 0), (1, 0)):
            px(im, cx + d[0], cy + d[1], 'b5')
        px(im, cx, cy, 'r3')
    return reg('panel_chart', im, slice=10, tile=True)


# ---------------------------------------------------------------- träskylt
def panel_plank():
    W = H = 32
    im = new(W, H)
    m = rr(0, 0, W, H, 3)
    L = layers(m)
    paint(im, L[0], 'inkwarm')
    for (x, y) in L[1]:
        t, side = along(x, y, W, H)
        px(im, x, y, 'w4' if side in 'tl' else 'w6')
    paint(im, L[2], 'w5')
    for (x, y) in L[3]:
        t, side = along(x, y, W, H)
        px(im, x, y, 'w6' if side in 'tl' else 'w4')
    inner = set().union(*L[4:])
    for (x, y) in inner:
        r = (y - 4) % 8
        c = {0: 'w1', 6: 'w3', 7: 'w5'}.get(r, 'w2')
        px(im, x, y, c)
    # ådring: korta streck, upprepas var 16:e px (kaklas)
    for (x, y) in inner:
        r = (y - 4) % 8; p = (y - 4) // 8
        xx = (x + p * 5) % 16
        if (r == 3 and 2 <= xx <= 8) or (r == 4 and 10 <= xx <= 13) or (r == 2 and xx == 14):
            px(im, x, y, 'w3')
    # spikar i hörnen
    for (cx, cy) in ((5, 6), (W - 6, 6), (5, H - 7), (W - 6, H - 7)):
        px(im, cx, cy, 'i2'); px(im, cx + 1, cy, 'i4'); px(im, cx, cy + 1, 'i4'); px(im, cx + 1, cy + 1, 'i5')
    return reg('panel_plank', im, slice=8, tile=True)


# ---------------------------------------------------------------- emaljskylt
def panel_navy():
    W = H = 24
    im = new(W, H)
    m = rr(0, 0, W, H, 4)
    L = layers(m)
    paint(im, L[0], 'ink')
    for (x, y) in L[1]:
        t, side = along(x, y, W, H)
        px(im, x, y, 'b6' if side in 'tl' else 'b8')
    for k in range(2, len(L)):
        paint(im, L[k], 'b7')
    paint(im, L[2], 'c1')
    for (x, y) in L[3]:
        t, side = along(x, y, W, H)
        if side == 't':
            px(im, x, y, 'b6')
    for (cx, cy) in ((4, 4), (W - 6, 4), (4, H - 6), (W - 6, H - 6)):
        g(im, cx, cy, ['ab', 'bc'], {'a': 'y1', 'b': 'y3', 'c': 'y5'})
    return reg('panel_navy', im, slice=8)


# ---------------------------------------------------------------- fraktsedel
def panel_label():
    W = H = 32
    im = new(W, H)
    m = rr(0, 0, W, H, 3)
    # avfasade övre hörn (lappens form)
    for j in range(5):
        for i in range(5 - j):
            m.discard((i, j)); m.discard((W - 1 - i, j))
    L = layers(m)
    paint(im, L[0], 'ink')
    for k in range(1, len(L)):
        paint(im, L[k], 'c2')
    for (x, y) in L[1]:
        t, side = along(x, y, W, H)
        px(im, x, y, 'c1' if side in 'tl' else 'c3')
    # tjock röd rand upptill
    band = {(x, y) for (x, y) in set().union(*L[1:]) if 3 <= y <= 8}
    paint(im, band, 'r3')
    paint(im, {(x, y) for (x, y) in band if y == 3}, 'r2')
    paint(im, {(x, y) for (x, y) in band if y == 8}, 'r4')
    paint(im, {(x, y) for (x, y) in set().union(*L[1:]) if y == 9}, 'c3')
    # hål för snöret med förstärkningsring (vänster hörn)
    cx, cy = 7, 6
    paint(im, disc(cx, cy, 3.1), 'c3')
    paint(im, disc(cx - 0.4, cy - 0.4, 2.4) - disc(cx, cy, 1.5), 'c1')
    hole = disc(cx, cy, 1.5)
    paint(im, hole, CLEAR)
    paint(im, edge(grow(hole), 'b') - hole, 'c4')
    # perforering nertill
    for x in range(3, W - 3):
        if x % 2 == 0:
            px(im, x, H - 6, 'c4')
    return reg('panel_label', im, slice=10, tile=True)


# ---------------------------------------------------------------- pratbubbla
def bubble():
    im = new(24, 24)
    m = rr(0, 0, 24, 24, 5)
    L = layers(m)
    paint(im, L[0], 'ink')
    for k in range(1, len(L)):
        paint(im, L[k], 'c1')
    for (x, y) in L[1]:
        t, side = along(x, y, 24, 24)
        if side in 'b':
            px(im, x, y, 'c3')
        elif side == 'r':
            px(im, x, y, 'c2')
    reg('bubble', im, slice=8)
    t = new(8, 6)
    g(t, 0, 0, ['kCCCCCk.',
                '.kCCCDk.',
                '.kCCDk..',
                'kCCDk...',
                'kCDk....',
                'kk......'], {'k': 'ink', 'C': 'c1', 'D': 'c3'})
    # översta raden ligger över bubblans underkant (som är c3 + kontur)
    reg('bubble_tail', t)


# ---------------------------------------------------------------- knappar
RAMPS = {
    'red': ['r1', 'r2', 'r3', 'r4', 'r5'],
    'yellow': ['y1', 'y2', 'y3', 'y4', 'y5'],
    'blue': ['b3', 'b4', 'b5', 'b6', 'b7'],
    'cream': ['white', 'c1', 'c2', 'c4', 'c5'],
    'green': ['g1', 'g2', 'g3', 'g4', 'g5'],
}
INLINE = {'red': 'c1', 'yellow': 'white', 'blue': 'c1', 'cream': 'c4', 'green': 'c1'}


def button(color, down=False):
    W, H = 24, 22
    t = RAMPS[color]
    im = new(W, H)
    y0 = 2 if down else 0
    face = rr(0, y0, W, 18, 4)
    depth = 2 if down else 4
    allm = set(face)
    for d in range(1, depth + 1):
        allm |= shift(face, 0, d)
    side = allm - face
    paint(im, side, t[4])
    paint(im, {(x, y) for (x, y) in side if y == y0 + 18}, t[3])   # kantens ljusare överdel
    FL = layers(face)
    for k in range(len(FL)):
        paint(im, FL[k], t[2])
    # ljus överkant och glans uppe till vänster
    paint(im, {(x, y) for (x, y) in face if y in (y0 + 1, y0 + 2)}, t[1])
    paint(im, edge(erode(face), 't'), t[0])
    paint(im, {(x, y) for (x, y) in edge(erode(face), 'l') if y < 8}, t[1])
    paint(im, {(x, y) for (x, y) in face if y == y0 + 16}, t[3])
    # vit kantlinje (som på en livbåtsskylt)
    paint(im, FL[2], INLINE[color])
    paint(im, edge(allm, 't') | edge(allm, 'l') | edge(allm, 'r') | edge(allm, 'b'), 'ink')
    # mjuk avrundning: konturen följer formen
    name = 'btn_%s%s' % (color, '_down' if down else '')
    return reg(name, im, slice=8)


def btn_round(down=False):
    im = new(24, 24)
    cx = cy = 12
    outer = disc(cx, cy, 12)
    glass = disc(cx, cy, 8)
    paint(im, outer, 'y3')
    # mässingsringen skuggad efter vinkel (ljus uppifrån vänster; nedtryckt = omvänt)
    for (x, y) in outer - glass:
        dx, dy = x + 0.5 - cx, y + 0.5 - cy
        r = math.hypot(dx, dy) or 1
        lval = -(dx + dy) / (r * 1.414)
        if down:
            lval = -lval * 0.6
        # inre kanten (läppen) lutar åt andra hållet
        if r < 9.4:
            lval = -lval
        c = 'y1' if lval > 0.6 else 'y2' if lval > 0.15 else 'y3' if lval > -0.3 else 'y4' if lval > -0.75 else 'y5'
        px(im, x, y, c)
    # nitar runt ringen
    for k in range(8):
        a = math.pi / 8 + k * math.pi / 4
        rx = int(cx + math.cos(a) * 10.3); ry = int(cy + math.sin(a) * 10.3)
        px(im, rx, ry, 'y1' if not down else 'y2'); px(im, rx + 1, ry + 1, 'y5')
    # glaset
    gl = ['b1', 'b2', 'b3'] if not down else ['b2', 'b3', 'b4']
    paint(im, glass, gl[0])
    for (x, y) in glass:
        if (x - cx) + (y - cy) > 7:
            px(im, x, y, gl[1])
    paint(im, edge(glass, 'b') | edge(glass, 'r'), gl[2])
    if not down:
        for (x, y) in ((6, 9), (7, 8), (8, 7), (9, 6), (6, 10), (7, 9)):
            px(im, x, y, 'white')
    paint(im, edge(glass, 't') | edge(glass, 'l'), 'y5')
    paint(im, edge(outer, 't') | edge(outer, 'b') | edge(outer, 'l') | edge(outer, 'r'), 'ink')
    return reg('btn_round_down' if down else 'btn_round', im)


# ---------------------------------------------------------------- små delar
def slots():
    for nxt in (False, True):
        im = new(20, 20)
        m = rr(0, 0, 20, 20, 4)
        L = layers(m)
        paint(im, L[0], 'ink')
        rim = ['y1', 'y2', 'y3', 'y4'] if nxt else ['w1', 'w2', 'w2', 'w4']
        for (x, y) in L[1]:
            t, side = along(x, y, 20, 20)
            px(im, x, y, rim[0] if side in 'tl' else rim[3])
        for (x, y) in L[2]:
            t, side = along(x, y, 20, 20)
            px(im, x, y, rim[1] if side in 'tl' else rim[2])
        if nxt:
            for (x, y) in L[3]:
                px(im, x, y, 'y3')
        floor = set().union(*L[3 + nxt:])
        paint(im, floor, 'c2')
        for (x, y) in L[3 + nxt]:
            t, side = along(x, y, 20, 20)
            px(im, x, y, 'c4' if side in 'tl' else 'c1')
        # papplockets flikar: små veck i hörnen
        o = 3 + nxt
        for (x, y) in ((o + 1, o + 1), (19 - o - 1, o + 1), (o + 1, 19 - o - 1), (19 - o - 1, 19 - o - 1)):
            px(im, x, y, 'c3')
        reg('slot_next' if nxt else 'slot', im)


def badge_dot():
    im = new(12, 12)
    m = disc(6, 6, 6)
    paint(im, m, 'r3')
    inner = erode(erode(m))
    paint(im, erode(m) - inner, 'c1')
    paint(im, {(x, y) for (x, y) in inner if (x - 6) + (y - 6) < -3}, 'r2')
    paint(im, {(x, y) for (x, y) in inner if (x - 6) + (y - 6) > 4}, 'r4')
    paint(im, m - erode(m), 'ink')
    reg('badge', im)
    d = new(7, 7)
    m = disc(3.5, 3.5, 3.6)
    paint(d, m, 'r3')
    paint(d, {(x, y) for (x, y) in m if x + y >= 7}, 'r4')
    px(d, 2, 2, 'r1'); px(d, 3, 2, 'r2'); px(d, 2, 3, 'r2')
    paint(d, m - erode(m), 'ink')
    reg('dot', d)


def bars():
    W, H = 12, 8
    m = rr(0, 0, W, H, 2)
    inner = erode(m)
    im = new(W, H)
    paint(im, inner, 'b8')
    paint(im, {(x, y) for (x, y) in inner if y == 1}, 'b7')
    paint(im, {(x, y) for (x, y) in inner if y == H - 2}, 'ink2')
    paint(im, m - inner, 'ink')
    reg('bar_bg', im, slice=3)
    for name, t in (('bar_fill', ['b2', 'b3', 'b4', 'b5']), ('bar_fill_gold', ['y1', 'y2', 'y3', 'y4'])):
        f = new(W, H)
        paint(f, inner, t[2])
        paint(f, {(x, y) for (x, y) in inner if y == 1}, t[0])
        paint(f, {(x, y) for (x, y) in inner if y == 2}, t[1])
        paint(f, {(x, y) for (x, y) in inner if y == H - 2}, t[3])
        reg(name, f, slice=3)


# ---------------------------------------------------------------- krängningsmätaren
def clino():
    W, H = 64, 36
    cx, cy = 32.0, 32.0
    im = new(W, H)

    def polar(x, y):
        dx, dy = x + 0.5 - cx, y + 0.5 - cy
        r = math.hypot(dx, dy)
        ang = math.degrees(math.atan2(dx, -dy))     # 0 = rakt upp, + = höger
        return r, ang, dx, dy

    for y in range(0, 33):
        for x in range(W):
            r, a, dx, dy = polar(x, y)
            if dy > 0.6:
                continue
            if r <= 31.2:
                if r > 30.2:
                    c = 'ink'
                elif r > 27.8:
                    lv = -(dx * 0.7 + dy * 0.7) / max(r, 1)
                    c = 'y1' if lv > 0.55 else 'y2' if lv > 0.1 else 'y3' if lv > -0.35 else 'y4'
                elif r > 27.0:
                    c = 'y5'
                else:
                    c = 'c1'
                    aa = abs(a)
                    if r > 26.0:
                        c = 'c3' if dx < 0 or dy < -20 else 'c2'
                    if 14.6 <= r <= 25.4 and aa <= 30:
                        if r < 15.5 or r > 24.5 or aa > 28.2:
                            c = 'ink'
                        else:
                            k = 0 if aa <= 8 else 1 if aa <= 18 else 2
                            tones = [('g2', 'g3'), ('y2', 'y3'), ('r2', 'r3')][k]
                            c = tones[1] if r > 22.5 else tones[0]
                px(im, x, y, c)
    def tick(deg, r1, r2, c):
        a = math.radians(deg)
        steps = int((r2 - r1) * 3) + 1
        for s_ in range(steps + 1):
            rr_ = r1 + (r2 - r1) * s_ / steps
            x = int(math.floor(cx + math.sin(a) * rr_)); y = int(math.floor(cy - math.cos(a) * rr_))
            px(im, x, y, c)
    tick(0, 21.5, 25.0, 'ink')
    for d in (-80, -70, -60, -50, -40, 40, 50, 60, 70, 80):
        tick(d, 22.0 if d % 20 else 19.5, 25.5, 'i3')
    # bottenplåt med nitar och nav
    base = rr(1, 30, 62, 6, 2)
    paint(im, base, 'y3')
    paint(im, {(x, y) for (x, y) in base if y == 31}, 'y2')
    paint(im, {(x, y) for (x, y) in base if y == 34}, 'y4')
    paint(im, edge(base, 't') | edge(base, 'b') | edge(base, 'l') | edge(base, 'r'), 'ink')
    for x in (5, 57):
        g(im, x, 32, ['ab', 'bc'], {'a': 'y1', 'b': 'y3', 'c': 'y5'})
    hub = {(x, y) for (x, y) in disc(32, 32, 4.2)}
    paint(im, hub, 'y3')
    paint(im, {(x, y) for (x, y) in hub if (x - 32) + (y - 32) < -2}, 'y1')
    paint(im, {(x, y) for (x, y) in hub if (x - 32) + (y - 32) > 1}, 'y4')
    paint(im, hub - erode(hub), 'ink')
    paint(im, disc(32, 32, 1.5), 'y5')
    return reg('clino', im)


# ---------------------------------------------------------------- dagkort (paketlappar)
def card(kind):
    W, H = 30, 40
    im = new(W, H)
    m = rr(2, 6, 26, 33, 2)
    for j in range(4):
        for i in range(4 - j):
            m.discard((2 + i, 6 + j)); m.discard((27 - i, 6 + j))
    paper = {'card': 'c2', 'card_today': 'c1', 'card_taken': 'c3', 'card_big': 'c1'}[kind]
    hi = {'card': 'c1', 'card_today': 'white', 'card_taken': 'c2', 'card_big': 'white'}[kind]
    lo = {'card': 'c3', 'card_today': 'c2', 'card_taken': 'c4', 'card_big': 'c2'}[kind]
    lc = 'i3' if kind == 'card_taken' else 'ink'
    L = layers(m)
    for k in range(len(L)):
        paint(im, L[k], paper)
    for (x, y) in L[1]:
        t, side = along(x - 2, y - 6, 26, 33)
        px(im, x, y, hi if side in 'tl' else lo)
    if kind in ('card_today', 'card_big'):
        fr = ['y2', 'y3', 'y4'] if kind == 'card_today' else ['y1', 'y3', 'y5']
        for (x, y) in L[1]:
            t, side = along(x - 2, y - 6, 26, 33)
            px(im, x, y, fr[0] if side in 'tl' else fr[1])
        for (x, y) in L[2]:
            t, side = along(x - 2, y - 6, 26, 33)
            px(im, x, y, fr[1] if side in 'tl' else fr[2])
        dash = L[4]
    else:
        dash = L[2]
    # streckad kantlinje (paketlapp)
    for (x, y) in dash:
        t, side = along(x - 2, y - 6, 26, 33)
        if (t // 2) % 2 == 0 and y > 12:
            px(im, x, y, lo if kind != 'card_taken' else 'c4')
    paint(im, L[0], lc)
    if kind == 'card_today':
        glow = grow(m, 1) - m
        paint(im, glow, 'y2')
    # hål med förstärkningsring
    cx, cy = 15, 11
    paint(im, disc(cx, cy, 3.1), lo)
    paint(im, disc(cx, cy, 2.4), 'c3' if kind != 'card_today' else 'y2')
    hole = disc(cx, cy, 1.4)
    paint(im, hole, CLEAR)
    # snöret: en ögla upp genom hålet
    sc = ('w4', 'w2') if kind != 'card_taken' else ('c5', 'c4')
    for (x, y) in (line(14, 10, 11, 2) | line(11, 2, 13, 0) | line(13, 0, 17, 0) | line(17, 0, 19, 2) | line(19, 2, 16, 10)):
        if (x, y) not in hole or y < 10:
            px(im, x, y, sc[0])
    for (x, y) in (line(12, 2, 13, 1) | line(18, 2, 17, 1) | {(14, 1), (15, 1), (16, 1)}):
        px(im, x, y, sc[1])
    if kind == 'card_taken':
        stamp_check(im, 15, 26, 8.0)
    if kind == 'card_big':
        seal(im, 22, 33)
    return reg(kind, im)


def stamp_check(im, cx, cy, r):
    """Röd gummistämpel (ring + bock), lite ojämnt tryck."""
    rg = ring(cx, cy, r - 1.6, r)
    chk = thick(line(cx - 4, cy, cx - 1, cy + 3) | line(cx - 1, cy + 3, cx + 4, cy - 3), 1)
    for k, (x, y) in enumerate(sorted(rg | chk)):
        if (x * 7 + y * 13) % 11 == 0:
            continue                       # ojämnt tryck
        px(im, x, y, 'r3' if (x + y) % 5 else 'r4')


def seal(im, cx, cy):
    """Rosett/sigill i guld och rött (dag 7)."""
    pts = []
    for k in range(16):
        a = math.pi * 2 * k / 16
        rad = 6.6 if k % 2 == 0 else 5.2
        pts.append((cx + math.cos(a) * rad, cy + math.sin(a) * rad))
    m = poly(pts)
    paint(im, m, 'r3')
    paint(im, {(x, y) for (x, y) in m if (x - cx) + (y - cy) > 3}, 'r4')
    paint(im, {(x, y) for (x, y) in m if (x - cx) + (y - cy) < -4}, 'r2')
    inner = disc(cx, cy, 3.6)
    paint(im, inner, 'y3')
    paint(im, {(x, y) for (x, y) in inner if (x - cx) + (y - cy) < -1}, 'y1')
    paint(im, {(x, y) for (x, y) in inner if (x - cx) + (y - cy) > 2}, 'y4')
    star = {(cx, cy - 2), (cx - 1, cy - 1), (cx, cy - 1), (cx + 1, cy - 1), (cx - 2, cy), (cx - 1, cy), (cx, cy),
            (cx + 1, cy), (cx + 2, cy), (cx - 1, cy + 1), (cx + 1, cy + 1)}
    paint(im, star, 'y5')
    o = grow(m) - m
    paint(im, {(x, y) for (x, y) in o if 0 <= x < im.width and 0 <= y < im.height}, 'ink')


# ---------------------------------------------------------------- banderoll
def ribbon():
    W, H = 48, 18
    im = new(W, H)
    tl = poly([(0, 4), (10, 4), (10, 18), (0, 18), (3.5, 11)])
    tr = {(W - 1 - x, y) for (x, y) in tl}
    for t in (tl, tr):
        paint(im, t, 'r4')
        paint(im, {(x, y) for (x, y) in t if y == 5}, 'r3')
        paint(im, {(x, y) for (x, y) in t if y == 16}, 'r5')
    # veck mellan band och svans
    fold_l = poly([(5, 14), (10, 14), (10, 18)])
    fold_r = {(W - 1 - x, y) for (x, y) in fold_l}
    paint(im, fold_l | fold_r, 'r5')
    tails = tl | tr
    paint(im, grow(tails) - tails - rr(4, 0, W - 8, 15, 3), 'ink')
    band = rr(4, 0, W - 8, 15, 3)
    BL = layers(band)
    paint(im, band, 'r3')
    paint(im, BL[0], 'ink')
    paint(im, BL[1], 'c1')
    paint(im, {(x, y) for (x, y) in BL[2] if y <= 3}, 'r2')
    paint(im, {(x, y) for (x, y) in BL[2] if y >= 11}, 'r4')
    # kontur på svansarna där de syns
    for t in (tl, tr):
        paint(im, (grow(t) - t) - band - tails, 'ink')
    return reg('ribbon', im, slice=16)


# ---------------------------------------------------------------- flikar
def tabs():
    W, H = 24, 18
    for sel in (False, True):
        im = new(W, H)
        y0 = 0 if sel else 3
        m = rr(0, y0, W, H - y0, (4, 4, 0, 0))
        L = layers(m)
        face, hi, lo, band, bandhi = (('y3', 'y2', 'y4', 'r3', 'r2') if sel else ('b5', 'b4', 'b6', 'c2', 'c1'))
        paint(im, m, face)
        for (x, y) in L[1]:
            t, side = along(x, y - y0, W, H - y0)
            if side == 't' or side == 'l':
                px(im, x, y, hi)
            elif side == 'r':
                px(im, x, y, lo)
        # signalflaggans rand
        paint(im, {(x, y) for (x, y) in m if y0 + 2 <= y <= y0 + 4 and (x, y) not in L[0]}, band)
        paint(im, {(x, y) for (x, y) in m if y == y0 + 2 and (x, y) not in L[0]}, bandhi)
        outl = edge(m, 't') | edge(m, 'l') | edge(m, 'r')
        paint(im, outl, 'ink')
        if not sel:
            paint(im, {(x, y) for (x, y) in m if y == H - 1}, 'ink')
        reg('tab_sel' if sel else 'tab', im, slice=8)


# ---------------------------------------------------------------- räknarbrickor
def huds():
    W, H = 24, 14
    for kind in ('coin', 'star'):
        im = new(W, H)
        m = rr(0, 0, W, H, 6)
        L = layers(m)
        paint(im, m, 'b7')
        for (x, y) in L[1]:
            t, side = along(x, y, W, H)
            px(im, x, y, 'y2' if side in 'tl' else 'y4')
        for (x, y) in L[2]:
            t, side = along(x, y, W, H)
            px(im, x, y, 'y3' if side in 'tl' else 'y5')
        paint(im, {(x, y) for (x, y) in L[3] if y <= 4}, 'b8')
        paint(im, {(x, y) for (x, y) in L[3] if y >= 9}, 'b6')
        paint(im, L[0], 'ink')
        if kind == 'coin':
            for x in (3, W - 5):
                g(im, x, 6, ['ab', 'bc'], {'a': 'y1', 'b': 'y3', 'c': 'y5'})
        else:
            for x in (3, W - 6):
                g(im, x, 5, ['.a.', 'abb', '.b.'], {'a': 'y1', 'b': 'y3'})
        reg('hud_' + kind, im, slice=6)


def build():
    SPR.clear()
    panel_sail(); panel_chart(); panel_plank(); panel_navy(); panel_label(); bubble()
    for c in ('red', 'yellow', 'blue', 'cream', 'green'):
        button(c); button(c, True)
    btn_round(); btn_round(True)
    slots(); badge_dot(); bars(); clino()
    for k in ('card', 'card_today', 'card_taken', 'card_big'):
        card(k)
    ribbon(); tabs(); huds()
    return SPR


def previews(fonts=None):
    S = SPR
    # 1) alla bitar i originalstorlek
    sheet('c_ui_parts', [S[k][0] for k in S], scale=4, cols=10)
    # 2) utdragna paneler med text
    import fonts as F
    fm = F.load('font_med'); fb = F.load('font_big'); fs = F.load('font_small')
    W, H = 236, 300
    out = new(W, H, col('b3'))
    y = 4

    def put(name, w, hh, x, yy):
        src, d = S[name]
        im = nine(src, d['slice'], w, hh, d.get('tile', False))
        out.alpha_composite(im, (x, yy))
        return im

    put('panel_sail', 110, 60, 4, 4)
    fb.draw(out, 12, 12, 'Lasten', 'ink')
    fm.draw(out, 12, 30, 'Getter: 3', 'ink'); fm.draw(out, 12, 41, 'Pianon: 1', 'ink')
    put('panel_chart', 110, 60, 120, 4)
    fm.draw(out, 128, 14, 'Ljusskären', 'b7'); fs.draw(out, 128, 28, 'Ö 1–10 • 24 ★', 'b7')
    put('panel_plank', 110, 28, 4, 70)
    fb.draw_shadow(out, 59, 78, 'Varvet', 'c1', 'w6', 'c')
    put('panel_navy', 110, 20, 120, 70)
    fm.draw(out, 175, 76, 'Dag 3 av 7', 'c1', 'c')
    put('panel_label', 110, 52, 4, 104)
    fm.draw(out, 12, 120, 'Fraktsedel', 'ink'); fs.draw(out, 12, 132, 'låda ×2  get ×1', 'ink')
    put('bubble', 110, 34, 120, 96)
    src, d = S['bubble_tail']
    out.alpha_composite(src, (130, 129))
    fm.draw(out, 128, 104, 'Ahoj! Lasta', 'ink'); fm.draw(out, 128, 115, 'geten först.', 'ink')
    bx = 4; by = 162
    for c in ('red', 'yellow', 'blue', 'cream', 'green'):
        n = 'btn_' + c
        put(n, 64, 22, bx, by)
        fm.draw(out, bx + 32, by + 6, {'red': 'KASTA LOSS', 'yellow': 'Köp', 'blue': 'Sjökort', 'cream': 'Tillbaka',
                                        'green': 'OK'}[c], 'c1' if c in ('red', 'blue', 'green') else 'ink', 'c')
        put(n + '_down', 64, 22, bx + 68, by)
        fm.draw(out, bx + 100, by + 8, 'tryckt', 'c1' if c in ('red', 'blue', 'green') else 'ink', 'c')
        by += 26
    put('ribbon', 96, 18, 140, 162)
    fb.draw(out, 188, 164, 'Framme!', 'c1', 'c')
    put('tab', 40, 18, 140, 186); put('tab_sel', 40, 18, 182, 186)
    fs.draw(out, 160, 194, 'Butik', 'c1', 'c'); fs.draw(out, 202, 191, 'Varv', 'ink', 'c')
    put('hud_coin', 44, 14, 140, 208); put('hud_star', 40, 14, 188, 208)
    fs.draw(out, 166, 212, '¤ 1250', 'c1', 'c'); fs.draw(out, 208, 212, '★ 36', 'c1', 'c')
    put('bar_bg', 90, 8, 140, 228)
    put('bar_fill', 60, 8, 140, 228)
    put('bar_bg', 90, 8, 140, 240)
    put('bar_fill_gold', 34, 8, 140, 240)
    out.alpha_composite(S['clino'][0], (140, 252))
    out.alpha_composite(S['btn_round'][0], (208, 254)); out.alpha_composite(S['btn_round_down'][0], (208, 278))
    for i, k in enumerate(('slot_next', 'slot', 'slot')):
        out.alpha_composite(S[k][0], (140 + 22 * i, 290 - 2))
    out.alpha_composite(S['badge'][0], (126, 286)); out.alpha_composite(S['dot'][0], (128, 276))
    out = out.resize((W * 3, H * 3), Image.NEAREST)
    out.convert('RGB').save(os.path.join(PREV, 'c_ui_demo.png'))
    # dagkorten i rad
    cards = new(4 * 34 + 4, 48, col('b5'))
    for i, k in enumerate(('card', 'card_today', 'card_taken', 'card_big')):
        cards.alpha_composite(S[k][0], (4 + i * 34, 4))
        fs.draw(cards, 4 + i * 34 + 15, 4 + 16, 'Dag %d' % (i + 1 if i < 3 else 7), 'ink', 'c')
    cards.resize((cards.width * 5, cards.height * 5), Image.NEAREST).convert('RGB').save(os.path.join(PREV, 'c_cards.png'))


if __name__ == '__main__':
    build()
    previews()
    for k, (im, d) in SPR.items():
        if not alpha_ok(im):
            print('ALFA!', k)
        if 'slice' in d and not d.get('tile'):
            b = stretch_bad(im, d['slice'])
            if b:
                print('utdrag', k, b)
    print(len(SPR), 'bitar')
