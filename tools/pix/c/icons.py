# -*- coding: utf-8 -*-
"""C3: ikoner 16×16 (star_big 24×24) och små 10×10. Formerna byggs av masker, skuggas uppifrån vänster
och får mörk kontur (ink) runtom."""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cutil import *

SPR = {}
LEG = {'k': 'ink', 'w': 'inkwarm', 'C': 'c1', 'D': 'c2', 'E': 'c3', 'F': 'c4', 'G': 'c5', 'W': 'white',
       'y': 'y1', 'Y': 'y2', 'o': 'y3', 'O': 'y4', 'u': 'y5', 'p': 'r1', 'P': 'r2', 'r': 'r3', 'R': 'r4', 'q': 'r5',
       '1': 'b1', '2': 'b2', '3': 'b3', '4': 'b4', '5': 'b5', '6': 'b6', '7': 'b7',
       'a': 'i1', 'b': 'i2', 'c': 'i3', 'd': 'i4', 'e': 'i5', 'g': 'g2', 'h': 'g3', 'H': 'g4', 'j': 'g5',
       't': 'w1', 'T': 'w2', 'v': 'w3', 'V': 'w4', 'x': 'w5', 'X': 'w6', 'n': 'n2', 'm': 'p2', 'M': 'p3'}


import common as _common, cutil as _cutil
_orig_col = _common.col


def _col(c):
    """Tillåt teckenförklaringens enbokstavsnamn (LEG) överallt där en färg anges."""
    if isinstance(c, str) and len(c) == 1 and c in LEG:
        return _orig_col(LEG[c])
    return _orig_col(c)


_common.col = _col
_cutil.col = _col
col = _col


def reg(name, im, folder='icons'):
    rel = '%s/%s.png' % (folder, name)
    save(im, rel)
    SPR[name] = (im, {'file': rel, 'w': im.width, 'h': im.height})
    return im


def arc(cx, cy, r1, r2, t0, t1):
    """Ringbåge; vinklar i grader medurs från rakt upp, t0 -> t1 (medurs)."""
    m = set()
    span = (t1 - t0) % 360 or 360
    for y in range(int(cy - r2 - 2), int(cy + r2 + 3)):
        for x in range(int(cx - r2 - 2), int(cx + r2 + 3)):
            dx, dy = x + 0.5 - cx, y + 0.5 - cy
            d = math.hypot(dx, dy)
            if r1 <= d <= r2:
                a = math.degrees(math.atan2(dx, -dy)) % 360
                if (a - t0) % 360 <= span:
                    m.add((x, y))
    return m


def star_pts(cx, cy, ro, ri, n=5, rot=0):
    pts = []
    for k in range(n * 2):
        a = math.radians(rot + k * 180 / n)
        r = ro if k % 2 == 0 else ri
        pts.append((cx + math.sin(a) * r, cy - math.cos(a) * r))
    return pts


def light(m, cx, cy, tones, bias=0.0):
    """Tonindelning efter läge: ljust uppe till vänster, mörkt nere till höger (tones: ljus..mörk)."""
    out = {}
    if not m:
        return out
    xs = [p[0] for p in m]; ys = [p[1] for p in m]
    s = max(max(xs) - min(xs), max(ys) - min(ys), 1)
    for (x, y) in m:
        v = ((x - cx) + (y - cy)) / s + bias
        n = len(tones)
        i = int((v + 0.7) / 1.4 * n)
        out[(x, y)] = tones[max(0, min(n - 1, i))]
    return out


def put(im, d):
    for (x, y), c in d.items():
        px(im, x, y, c)


def body(im, m, hi, base, lo, hi2=None):
    """Fyll + kantskuggning: överkant/vänster ljus, underkant/höger mörk."""
    paint(im, m, base)
    paint(im, edge(m, 'b') | edge(m, 'r'), lo)
    paint(im, edge(m, 't') | edge(m, 'l'), hi)
    if hi2:
        paint(im, edge(m, 't') & edge(m, 'l'), hi2)


def done(im, name, c='ink', folder='icons'):
    outline(im, c)
    return reg(name, im, folder)


def G(im, x, y, rows):
    grid(im, x, y, rows, LEG)


# ------------------------------------------------------------------ mynt och stjärnor
def coin(S=16, name='coin'):
    im = new(S, S)
    c = S / 2
    r = S / 2 - 1.2
    m = disc(c, c, r)
    body(im, m, 'y2', 'y3', 'y4', 'y1')
    inner = disc(c, c, r - 2.2)
    paint(im, (inner - erode(inner)) & {(x, y) for (x, y) in inner if x + y >= S}, 'y2')
    paint(im, (inner - erode(inner)) & {(x, y) for (x, y) in inner if x + y < S}, 'y4')
    # präglat ankare
    k = int(c)
    if S >= 16:
        G(im, k - 3, k - 4, ['..u..',
                             '.u.u.',
                             '..u..',
                             'uuuuu',
                             '..u..',
                             'u.u.u',
                             '.uuu.'])
    else:
        G(im, k - 1, k - 2, ['.u.', 'uuu', '.u.', 'uuu'])
    return done(im, name)


def star(S=16, name='star', empty=False, small=False):
    im = new(S, S)
    c = S / 2
    ro = S / 2 - 1.0
    ri = ro * 0.45
    m = poly(star_pts(c, c + S * 0.04, ro, ri))
    if empty:
        body(im, m, 'i2', 'i3', 'i4')
        paint(im, erode(m, 2 if S > 16 else 1) - erode(m, 3 if S > 16 else 2), 'i4')
    else:
        put(im, light(m, c, c, ['y1', 'y2', 'y3', 'y3', 'y4']))
        paint(im, edge(m, 'b') | edge(m, 'r'), 'y4')
        paint(im, edge(m, 't') & edge(m, 'l'), 'y1')
        if S > 16:
            # blänk
            for (x, y) in ((int(c) - 3, int(c) - 2), (int(c) - 2, int(c) - 3), (int(c) - 3, int(c) - 1)):
                px(im, x, y, 'white')
    return done(im, name)


# ------------------------------------------------------------------ pilar
def rot_arrow(name, ccw=False, colr=('r1', 'r3', 'r4'), coin_mid=False):
    im = new(16, 16)
    cx, cy = 8, 8.5
    m = arc(cx, cy, 3.0, 5.7, 120, 352)
    head = poly([(7.2, -0.2), (7.2, 8.4), (12.6, 4.1)])
    m |= head
    m = {p for p in m if 1 <= p[0] <= 14 and 0 <= p[1] <= 14}
    body(im, m, colr[0], colr[1], colr[2])
    if coin_mid:
        c = disc(8, 9, 1.9)
        im = outline(im)
        paint(im, grow(c) - c, 'ink')
        body(im, c, 'y2', 'y3', 'y4')
    if ccw:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    return done(im, name)


def undo(name='undo', S=16):
    im = new(S, S)
    if S == 16:
        m = arc(9.5, 8.5, 2.4, 5.0, 0, 180) | rr(5, 4, 5, 3, 0) | rr(5, 11, 5, 3, 0)
        m |= poly([(0.6, 5.5), (6.2, 0.8), (6.2, 10.2)])
    else:
        m = arc(6, 5.5, 1.4, 3.2, 0, 180) | rr(3, 2, 3, 2, 0) | rr(2, 7, 4, 2, 0)
        m |= poly([(0.5, 3.0), (3.6, 0.2), (3.6, 5.8)])
    body(im, m, 'r1', 'r3', 'r4')
    return done(im, name)


def arrow(name, d):
    im = new(16, 16)
    m = rr(5, 6, 9, 4, 0) | poly([(1.2, 8), (7.6, 1.6), (7.6, 14.4)])
    body(im, m, 'white', 'c1', 'c3')
    if d == 'r':
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    return done(im, name)


def back():
    im = new(16, 16)
    # krokig «tillbaka»-pil (vänster), mässing
    m = poly([(1.2, 8), (7.2, 2.2), (7.2, 5.8), (14, 5.8), (14, 10.2), (7.2, 10.2), (7.2, 13.8)])
    body(im, m, 'r1', 'r3', 'r4')
    return done(im, 'back')


def drop():
    im = new(16, 16)
    a = rr(6, 1, 4, 5, 0) | poly([(2.6, 5.6), (13.4, 5.6), (8, 10.6)])
    body(im, a, 'g1', 'g2', 'g4')
    bx = rr(3, 11, 10, 4, 1)
    body(im, bx, 'w1', 'w2', 'w4')
    px(im, 7, 12, 'w4'); px(im, 8, 13, 'w4'); px(im, 7, 13, 'w3')
    for x in (3, 12):
        px(im, x, 12, 'w5'); px(im, x, 13, 'w5')
    im = outline(im)
    # skilj pilen från lådan
    return reg('drop', im)


def play():
    im = new(16, 16)
    m = poly([(3.2, 1.6), (14.2, 8), (3.2, 14.4)])
    body(im, m, 'g1', 'g3', 'g4', 'g1')
    return done(im, 'play')


def pause():
    im = new(16, 16)
    for x in (3, 9):
        m = rr(x, 2, 4, 12, 1)
        body(im, m, 'b3', 'b5', 'b6')
    return done(im, 'pause')


def xmark(name, tones):
    im = new(16, 16)
    m = set()
    for i in range(10):
        m |= rr(2 + i, 2 + i, 3, 3, 0) | rr(11 - i, 2 + i, 3, 3, 0)
    m = {p for p in m if 1 <= p[0] <= 14 and 1 <= p[1] <= 14}
    body(im, m, tones[0], tones[1], tones[2])
    return done(im, name)


def check(name='check', S=16):
    im = new(S, S)
    if S == 16:
        m = set()
        for i in range(4):
            m |= rr(2 + i, 7 + i, 3, 3, 0)
        for i in range(8):
            m |= rr(5 + i, 10 - i - 0, 3, 3, 0)
        m = {p for p in m if 1 <= p[0] <= 14 and 1 <= p[1] <= 14}
    else:
        m = set()
        for i in range(3):
            m |= rr(1 + i, 4 + i, 2, 2, 0)
        for i in range(5):
            m |= rr(3 + i, 6 - i, 2, 2, 0)
        m = {p for p in m if 1 <= p[0] <= 8 and 1 <= p[1] <= 8}
    body(im, m, 'g1', 'g3', 'g4')
    return done(im, name)


def plus():
    im = new(16, 16)
    m = rr(6, 2, 4, 12, 1) | rr(2, 6, 12, 4, 1)
    body(im, m, 'g1', 'g3', 'g4')
    return done(im, 'plus')


# ------------------------------------------------------------------ saker
def gear():
    im = new(16, 16)
    m = disc(8, 8, 5.2)
    for k in range(8):
        a = math.radians(k * 45)
        tx, ty = 8 + math.sin(a) * 5.6, 8 - math.cos(a) * 5.6
        m |= disc(tx, ty, 1.6)
    m -= disc(8, 8, 2.1)
    m = {p for p in m if 1 <= p[0] <= 14 and 1 <= p[1] <= 14}
    put(im, {p: col(LEG[v]) for p, v in light(m, 7.5, 7.5, ['a', 'b', 'b', 'c', 'd']).items()})
    paint(im, (grow(disc(8, 8, 2.1)) & m), 'd')
    return done(im, 'gear')


def shop():
    im = new(16, 16)
    G(im, 1, 2, ['....oYo.......',
                 '..oYyYo.oo....',
                 '.oyYoOoYyYo...',
                 '..OoOOoYoOo...'])
    lid = rr(1, 6, 14, 3, (2, 2, 0, 0))
    body(im, lid, 'w2', 'w3', 'w4')
    put(im, {p: col('w1') for p in lid if p[1] == 6})
    put(im, {p: col('w3') for p in lid if p[1] == 7})
    put(im, {p: col('w4') for p in lid if p[1] == 8})
    box = rr(1, 9, 14, 6, (0, 0, 1, 1))
    body(im, box, 'w2', 'w3', 'w4')
    for x in (3, 12):
        for y in range(6, 15):
            px(im, x, y, 'y4' if y in (8, 14) else 'y3')
    paint(im, {(x, 9) for x in range(1, 15)}, 'w5')
    G(im, 7, 9, ['oo', 'uu'])
    return done(im, 'shop')


def gift():
    im = new(16, 16)
    box = rr(2, 7, 12, 8, (0, 0, 1, 1))
    body(im, box, 'r2', 'r3', 'r4')
    lid = rr(1, 5, 14, 3, 1)
    body(im, lid, 'r1', 'r2', 'r4')
    paint(im, {(x, y) for x in (7, 8) for y in range(5, 15)}, 'y3')
    paint(im, {(7, y) for y in range(5, 15)}, 'y2')
    G(im, 3, 1, ['.oo....oo.',
                 'oYyo..oyYo',
                 '.oYOooOYo.',
                 '...oOOo...'])
    return done(im, 'gift')


def calendar():
    im = new(16, 16)
    pg = rr(1, 3, 14, 12, 1)
    body(im, pg, 'white', 'c1', 'c3')
    hd = {p for p in pg if p[1] <= 6}
    body(im, hd, 'r2', 'r3', 'r4')
    for x in (4, 11):
        G(im, x, 1, ['b', 'b', 'c', 'd'])
    for j in range(2):
        for i in range(4):
            px(im, 3 + i * 3, 9 + j * 3, 'c4')
            px(im, 4 + i * 3, 9 + j * 3, 'c4')
    paint(im, {(9, 12), (10, 12)}, 'r3')
    return done(im, 'calendar')


def streak(S=16, name='streak'):
    im = new(S, S)
    if S == 16:
        G(im, 3, 0, ['....r.....',
                     '...rP.....',
                     '...rPr..r.',
                     '..rPopr.Pr',
                     '.rPoyopPor',
                     '.rPoyyoPor',
                     '.rPoyyyoPr',
                     '..rPoyyoPr',
                     '...rPooPr.',
                     '....rrrr..'])
        wave = arc(4.5, 16.5, 2.2, 4.4, 300, 60) | arc(11.5, 16.5, 2.2, 4.4, 300, 60)
        wave = {p for p in wave if p[1] <= 14 and p[1] >= 11}
        body(im, wave, 'b3', 'b4', 'b5')
        for x in range(1, 15):
            if (x, 14) not in wave:
                px(im, x, 14, 'b5')
            px(im, x, 13, 'b4') if (x, 13) not in wave and (x, 13) not in mask_of(im) else None
    else:
        G(im, 2, 0, ['..r...',
                     '.rP.r.',
                     '.rPoPr',
                     'rPoyoP',
                     'rPoyoP',
                     '.rPoP.'])
        G(im, 1, 6, ['.44..44.',
                     '45544555',
                     '55555555'])
    return done(im, name)


def friends():
    im = new(16, 16)
    # två figurer: bakre blå, främre röd
    hb = disc(10.5, 4.5, 2.8)
    bb = rr(6, 8, 9, 6, (3, 3, 0, 0))
    body(im, bb, 'b3', 'b4', 'b6'); body(im, hb, 'k1', 'k2', 'k3')
    im = outline(im)
    hf = disc(5.5, 6.5, 2.8)
    bf = rr(1, 10, 9, 5, (3, 3, 0, 0))
    paint(im, grow(hf | bf) - (hf | bf), 'ink')
    body(im, bf, 'r1', 'r3', 'r4'); body(im, hf, 'k1', 'k2', 'k3')
    paint(im, {(4, 6), (6, 6)}, 'ink'); paint(im, {(9, 4), (11, 4)}, 'ink')
    return done(im, 'friends')


def share():
    im = new(16, 16)
    pts = [(11.5, 3.5), (4, 8), (11.5, 12.5)]
    ln = line(11, 3, 4, 8) | line(4, 8, 11, 12)
    paint(im, thick(ln, 1), 'c3')
    paint(im, ln, 'c4')
    for (x, y) in pts:
        d = disc(x, y, 2.9)
        body(im, d, 'g1', 'g3', 'g4')
    return done(im, 'share')


def trophy():
    im = new(16, 16)
    cup = poly([(3, 1.5), (13, 1.5), (12.4, 6.5), (10.4, 9.4), (5.6, 9.4), (3.6, 6.5)])
    hl = arc(3.3, 4.8, 1.4, 2.6, 180, 0)
    hr = arc(12.7, 4.8, 1.4, 2.6, 0, 180)
    m = cup | hl | hr | rr(7, 9, 2, 3, 0) | rr(4, 12, 8, 3, 1)
    put(im, light(cup | hl | hr | rr(7, 9, 2, 3, 0), 8, 5, ['y1', 'y2', 'y3', 'y3', 'y4']))
    base = rr(4, 12, 8, 3, 1)
    body(im, base, 'w1', 'w3', 'w4')
    paint(im, {(5, 3), (5, 4), (6, 3)}, 'white')
    return done(im, 'trophy')


def crown():
    im = new(16, 16)
    m = poly([(1.5, 4), (5, 8), (8, 2.5), (11, 8), (14.5, 4), (13.5, 13), (2.5, 13)])
    put(im, light(m, 8, 8, ['y1', 'y2', 'y3', 'y3', 'y4']))
    paint(im, {p for p in m if p[1] >= 11}, 'y4')
    paint(im, {p for p in m if p[1] == 11}, 'y3')
    for x, cc in ((4, 'r3'), (8, 'b4'), (11, 'r3')):
        px(im, x, 11, cc); px(im, x + 1 if x != 8 else 7, 11, cc)
    for (x, y) in ((1, 3), (8, 1), (14, 3)):
        px(im, x, y, 'y2')
    return done(im, 'crown')


def lock(S=16, name='lock'):
    im = new(S, S)
    if S == 16:
        sh = arc(8, 7, 2.3, 4.3, 270, 90) | rr(4, 6, 2, 2, 0) | rr(10, 6, 2, 2, 0)
        body(im, sh, 'i1', 'i2', 'i3')
        bd = rr(2, 7, 12, 8, 2)
        body(im, bd, 'y2', 'y3', 'y4', 'y1')
        G(im, 7, 9, ['kk', 'kk', '.k', '.k'])
    else:
        sh = arc(5, 4.5, 1.4, 2.9, 270, 90) | rr(2, 4, 2, 1, 0) | rr(6, 4, 2, 1, 0)
        body(im, sh, 'i1', 'i2', 'i3')
        bd = rr(1, 4, 8, 5, 1)
        body(im, bd, 'y2', 'y3', 'y4')
        px(im, 4, 6, 'ink'); px(im, 5, 6, 'ink')
    return done(im, name)


def music():
    im = new(16, 16)
    m = disc(4.2, 12.2, 2.6) | disc(11.2, 10.8, 2.6) | rr(5, 3, 2, 10, 0) | rr(12, 2, 2, 9, 0)
    m |= poly([(5, 2.2), (14, 0.8), (14, 4.5), (5, 6)])
    m = {p for p in m if 1 <= p[0] <= 14 and 1 <= p[1] <= 14}
    body(im, m, 'v1', 'v2', 'v3')
    return done(im, 'music')


def sound():
    im = new(16, 16)
    sp = rr(1, 6, 3, 5, 0) | poly([(3, 6), (8.4, 1.6), (8.4, 14.4), (3, 10.6)])
    body(im, sp, 'i1', 'i2', 'i3')
    im = outline(im)
    for r1, r2 in ((2.4, 3.6), (4.9, 6.1)):
        w = arc(8.5, 8.5, r1, r2, 40, 140)
        w = {p for p in w if p[0] <= 14}
        paint(im, w, 'c1')
    return done(im, 'sound')


def bell():
    im = new(16, 16)
    m = poly([(8, 1.6), (10.5, 2.6), (11.6, 5), (12, 9.5), (14.4, 12.4), (1.6, 12.4), (4, 9.5), (4.4, 5), (5.5, 2.6)])
    put(im, light(m, 8, 7, ['y1', 'y2', 'y3', 'y3', 'y4']))
    paint(im, {p for p in m if p[1] == 12}, 'y4')
    paint(im, rr(7, 0, 2, 2, 0), 'y4')
    paint(im, rr(6, 13, 4, 2, 1), 'y5')
    paint(im, {(5, 4), (5, 5), (5, 6)}, 'y1')
    return done(im, 'bell')


def globe():
    im = new(16, 16)
    m = disc(8, 8, 6.6)
    put(im, light(m, 8, 8, ['b3', 'b4', 'b4', 'b5', 'b5']))
    G(im, 3, 3, ['..ghh.....',
                 '.ghhhh..g.',
                 '.hhhH..ghh',
                 '..hH...hhH',
                 '...h....hH',
                 '......hh..',
                 '.....ghhH.',
                 '......hH..'])
    G(im, 3, 3, ['..........'])
    for (x, y) in m:
        if x == 8 and (x, y) in m and im.getpixel((x, y))[:3] == col('b4')[:3]:
            px(im, x, y, 'b3')
    return done(im, 'globe')


def restore():
    return rot_arrow('restore', ccw=True, colr=('g1', 'g3', 'g4'), coin_mid=True)


def heart(S=16, name='heart'):
    im = new(S, S)
    if S == 16:
        m = disc(5, 5.5, 3.6) | disc(11, 5.5, 3.6) | poly([(1.5, 6.5), (14.5, 6.5), (8, 14.2)])
    else:
        m = disc(3.2, 3.6, 2.3) | disc(6.8, 3.6, 2.3) | poly([(1, 4.2), (9, 4.2), (5, 8.6)])
    m = {p for p in m if 1 <= p[0] <= S - 2 and 1 <= p[1] <= S - 2}
    put(im, light(m, S / 2, S / 2, ['r1', 'r2', 'r3', 'r3', 'r4']))
    px(im, 3 if S == 16 else 2, 4 if S == 16 else 3, 'white')
    return done(im, name)


def clock(S=16, name='clock'):
    im = new(S, S)
    c = S / 2
    m = disc(c, c, S / 2 - 1.1)
    paint(im, m, 'y3')
    paint(im, edge(m, 't') | edge(m, 'l'), 'y2')
    paint(im, edge(m, 'b') | edge(m, 'r'), 'y4')
    face = erode(m)
    paint(im, face, 'c1')
    paint(im, {p for p in face if p[0] + p[1] > S + 3}, 'c2')
    k = int(c)
    if S == 16:
        paint(im, {(7, y) for y in range(4, 9)} | {(x, 8) for x in range(7, 11)}, 'ink')
        for (x, y) in ((7, 3), (12, 8), (7, 12), (3, 8)):
            px(im, x, y, 'c4')
    else:
        paint(im, {(4, 2), (4, 3), (4, 4), (5, 4), (6, 4)}, 'ink')
    return done(im, name)


def info():
    im = new(16, 16)
    m = disc(8, 8, 6.6)
    put(im, light(m, 8, 8, ['b3', 'b4', 'b5', 'b5', 'b6']))
    G(im, 6, 3, ['.CC.', '.CC.', '....', 'CCC.', '.CC.', '.CC.', '.CC.', 'CCCC'])
    return done(im, 'info')


def more():
    # kattansikte (fler spel)
    im = new(16, 16)
    G(im, 1, 1, ['.oO......oO...',
                 '.ooO....ooO...',
                 '.oyoOOOOOyoO..',
                 'oYoYYYYYYoYoO.',
                 'oYYYYOYOYYYoO.',
                 'oYYYYYYYYYYYO.',
                 'oYYkkYYYkkYYO.',
                 'oYYkCYYYkCYYO.',
                 'oYYYYYmYYYYYO.',
                 'oYOYYkYkYYOYO.',
                 '.oYYYYYYYYYO..',
                 '..OOYYYYYOO...',
                 '....OOOOO.....'])
    im2 = new(16, 16)
    im2.alpha_composite(im, (1, 0))
    return done(im2, 'more')


def chart():
    im = new(16, 16)
    pg = rr(3, 3, 10, 10, 0)
    body(im, pg, 'c1', 'c2', 'c3')
    for y in range(3, 13):
        px(im, 3, y, 'c3')
    # rullar i båda ändar
    for x0 in (1, 12):
        r = rr(x0, 2, 3, 12, 1)
        body(im, r, 'c1', 'c3', 'c4')
    G(im, 5, 5, ['44....',
                 '..4...',
                 '...44.',
                 '.....4',
                 '..r.r.',
                 '...r..',
                 '..r.r.'])
    return done(im, 'chart')


def anchor():
    im = new(16, 16)
    G(im, 1, 0, ['......ab......',
                 '.....a..c.....',
                 '.....b..c.....',
                 '......cc......',
                 '...abbbbbcc...',
                 '......bc......',
                 '......bc......',
                 '......bc......',
                 '.a....bc....c.',
                 'abb...bc...ccd',
                 '.bb...bc...cd.',
                 '..bb..bc..cd..',
                 '...bbbbccccd..',
                 '.....bcccd....'])
    return done(im, 'anchor')


def wrench():
    im = new(16, 16)
    G(im, 1, 1, ['.........ab.ab',
                 '.........ab.bc',
                 '.........ab.bc',
                 '.........abbbc',
                 '........abbcc.',
                 '.......abbc...',
                 '......abbc....',
                 '.....abbc.....',
                 '....abbc......',
                 '...abbc.......',
                 '..abbc........',
                 '.abbc.........',
                 '.bcc..........',
                 '..............'])
    return done(im, 'wrench')


def deck():
    im = new(16, 16)
    G(im, 1, 1, ['..g........g..',
                 '.gg........hh.',
                 'gghhhhhhhhhhhH',
                 '.hh........HH.',
                 '..h........H..'])
    G(im, 1, 8, ['tttttttttttttt',
                 'TTbTTTTTTTTbTT',
                 'vvvvvvvvvvvvvv',
                 'VVVVVVVVVVVVVV',
                 'tttttttttttttt',
                 'TTTTbTTTTbTTTT',
                 'vvvvvvvvvvvvvv'])
    return done(im, 'deck')


def keel():
    im = new(16, 16)
    G(im, 1, 2, ['CCCCCCCCCCCCC.',
                 'rrrrrrrrrrrrrr',
                 '.RRRRRRRRRRRq.',
                 '..66666666667.',
                 '.......bcd....',
                 '......bccd....',
                 '......bcd.....',
                 '.....bccd.....',
                 '.....bcd......',
                 '.abbbbbbccdd..',
                 'abbbbbbbcccdd.',
                 '.ccccccdddde..'])
    return done(im, 'keel')

def rope():
    im = new(16, 16)
    m = disc(8, 8, 6.4)
    paint(im, m, 'w2')
    for k, (r1, r2) in enumerate(((5.0, 6.4), (2.4, 3.6))):
        rg = ring(8, 8, r1, r2)
        for (x, y) in rg:
            v = (x + y) % 3
            px(im, x, y, ['w1', 'w2', 'w3'][v])
    for (x, y) in ring(8, 8, 3.6, 5.0):
        px(im, x, y, 'w4' if (x - y) % 3 == 0 else 'w3')
    paint(im, disc(8, 8, 2.4), 'w5')
    tail = rr(11, 12, 4, 2, 0)
    for (x, y) in tail:
        px(im, x, y, ['w1', 'w2', 'w3'][(x + y) % 3])
    return done(im, 'rope', 'inkwarm')


def buoy(S=16, name='buoy'):
    im = new(S, S)
    c = S / 2
    ro = S / 2 - 1.0
    ri = ro * 0.45
    m = ring(c, c, ri, ro)
    for (x, y) in m:
        a = math.degrees(math.atan2(x + 0.5 - c, -(y + 0.5 - c))) % 360
        seg = int(((a + 22.5) % 360) // 90)
        red = seg % 2 == 0
        dx, dy = x + 0.5 - c, y + 0.5 - c
        r = math.hypot(dx, dy)
        lv = -(dx + dy) / max(r, 0.1)
        if r < (ri + ro) / 2:
            lv = -lv
        if red:
            cc = 'r2' if lv > 0.6 else 'r3' if lv > -0.6 else 'r4'
        else:
            cc = 'white' if lv > 0.6 else 'c1' if lv > -0.6 else 'c3'
        px(im, x, y, cc)
    im = outline(im)
    if S == 16:
        # rep runt bojen
        for a in (45, 135, 225, 315):
            rx = c + math.sin(math.radians(a)) * (ro - 0.3); ry = c - math.cos(math.radians(a)) * (ro - 0.3)
            px(im, int(rx), int(ry), 'w2')
    return reg(name, im)


def boat():
    im = new(16, 16)
    G(im, 0, 0, ['.........kk.....',
                 '........kRRk....',
                 '........kkkk....',
                 '........keek....',
                 '...kkkkkkeek....',
                 '..kCCDDkkeek....',
                 '..kC3D3Dkeekkkk.',
                 '..kCCDDDDDDDkRk.',
                 'kkkkkkkkkkkkkkkk',
                 'kPPPPPPPPPPPPPPk',
                 'kCCCCCCCCCCCCCDk',
                 '.krrrrrrrrrrrrk.',
                 '.kRRRRRRRRRRRRk.',
                 '..k6666666666k..',
                 '...kkkkkkkkkk...',
                 '................'])
    paint(im, {(13, 6)}, 'ink')
    return reg('boat', im)


def storm():
    im = new(16, 16)
    cl = disc(5, 6.5, 3.3) | disc(9.5, 4.8, 3.9) | disc(12.2, 7.4, 2.6) | rr(3, 6, 11, 4, 2)
    cl = {p for p in cl if 1 <= p[0] <= 14 and 1 <= p[1] <= 10}
    put(im, {p: col(LEG[v]) for p, v in light(cl, 8, 5, ['a', 'b', 'b', 'c', 'd']).items()})
    paint(im, {p for p in cl if p[1] == 9}, 'i4')
    im = outline(im)
    G(im, 6, 8, ['..kkkk.',
                 '.koyk..',
                 '.kok...',
                 'koYokk.',
                 'kkkoyk.',
                 '..kok..',
                 '..kk...',
                 '.k.....'])
    return reg('storm', im)


def mail():
    im = new(16, 16)
    env = rr(1, 3, 14, 10, 1)
    body(im, env, 'white', 'c1', 'c3')
    paint(im, line(2, 4, 7, 8) | line(13, 4, 8, 8), 'c4')
    paint(im, line(2, 11, 6, 8) | line(13, 11, 9, 8), 'c3')
    G(im, 6, 7, ['.rr.', 'rPrr', 'rrrR', '.RR.'])
    return done(im, 'mail')


def home():
    im = new(16, 16)
    wall = rr(3, 7, 10, 7, 0)
    body(im, wall, 'c1', 'c2', 'c3')
    roof = poly([(0.6, 8.2), (8, 0.8), (15.4, 8.2)])
    put(im, {p: col(v) for p, v in light(roof, 8, 4, ['r1', 'r2', 'r3', 'r3', 'r4']).items()})
    paint(im, {p for p in roof if p[1] == 7}, 'r4')
    paint(im, rr(7, 9, 3, 5, 0), 'w3'); paint(im, {(7, 9), (7, 10), (7, 11), (7, 12), (7, 13)}, 'w2')
    px(im, 9, 11, 'y3')
    G(im, 4, 9, ['33', '23'])
    return done(im, 'home')


def snow(S=16, name='snow'):
    im = new(S, S)
    G(im, 0, 0, ['.......W.......',
                 '.....W.W.W.....',
                 '......WWW......',
                 '..W....W....W..',
                 '...W...W...W...',
                 '....W..W..W....',
                 '.W...W.W.W...W.',
                 'WWWWWWW2WWWWWWW',
                 '.W...W.W.W...W.',
                 '....W..W..W....',
                 '...W...W...W...',
                 '..W....W....W..',
                 '......WWW......',
                 '.....W.W.W.....',
                 '.......W.......'])
    out = new(S, S)
    out.alpha_composite(im, (0, 0))
    return done(out, name, 'b5')


def whistle():
    im = new(16, 16)
    G(im, 3, 0, ['.....oo......',
                 '....oyYO.....',
                 '...YyyooO....',
                 '...YyooOO....',
                 '...YyooOO....',
                 '...uuuuuu....',
                 '...YyooOO....',
                 '...YyooOO....',
                 '...YyooOO....',
                 '..OYyoooOu...',
                 '..uOOOOOuu...',
                 '.....bc......',
                 '.....bc......',
                 '.....bc......',
                 '.....cd......'])
    im = outline(im)
    G(im, 11, 2, ['.DC.',
                  'DCCD',
                  'CCD.',
                  '.C..'])
    G(im, 13, 5, ['.C', 'CD'])
    return reg('whistle', im)


def box(S=16, name='box'):
    im = new(S, S)
    if S == 16:
        b = rr(1, 2, 14, 12, 1)
        body(im, b, 'w1', 'w2', 'w4')
        for y in (5, 9):
            paint(im, {(x, y) for x in range(2, 14)}, 'w3')
        for x in (3, 12):
            paint(im, {(x, y) for y in range(3, 13)}, 'w3')
        paint(im, line(4, 11, 11, 4), 'w4')
        paint(im, line(4, 12, 12, 4) - line(4, 11, 11, 4), 'w3')
        for (x, y) in ((3, 3), (12, 3), (3, 12), (12, 12)):
            px(im, x, y, 'i3')
        return done(im, name, 'inkwarm')
    b = rr(1, 1, 8, 8, 1)
    body(im, b, 'w1', 'w2', 'w4')
    paint(im, line(2, 7, 7, 2), 'w4')
    paint(im, {(x, 4) for x in range(2, 4)} | {(x, 5) for x in range(6, 8)}, 'w3')
    return done(im, name, 'inkwarm')


def small_star():
    im = new(10, 10)
    G(im, 0, 0, ['....kk....',
                 '...kyok...',
                 'kkkkyookkk',
                 'kYyyooooOk',
                 '.kYoooOOk.',
                 '..koooOk..',
                 '.kooOkOOk.',
                 '.kOOk.kOk.',
                 'kkkk...kkk',
                 '..........'])
    return reg('s_star', im)


def small_coin():
    im = new(10, 10)
    G(im, 0, 0, ['...kkkk...',
                 '.kkYYYokk.',
                 '.kYYoooOk.',
                 'kYYoouooOk',
                 'kYoouuuoOk',
                 'kYooouooOk',
                 'kYoooooOOk',
                 '.kOoooOOk.',
                 '.kkOOOOkk.',
                 '...kkkk...'])
    return reg('s_coin', im)


def small_lock():
    im = new(10, 10)
    G(im, 0, 0, ['...kkkk...',
                 '..kabbck..',
                 '.kbkkkkck.',
                 '.kbk..kck.',
                 'kkkkkkkkkk',
                 'kYyoooooOk',
                 'kYoookoOOk',
                 'kYoookoOOk',
                 'kOOOOOOOuk',
                 'kkkkkkkkkk'])
    return reg('s_lock', im)


def small_clock():
    return clock(10, 's_clock')


def build():
    SPR.clear()
    coin(); star(); star(name='star_empty', empty=True)
    star(24, 'star_big'); star(24, 'star_big_empty', empty=True)
    rot_arrow('rotate'); rot_arrow('rotate_l', ccw=True); undo(); drop(); play(); pause()
    xmark('close', ('b3', 'b5', 'b6')); back(); gear(); shop(); gift(); calendar(); streak(); friends(); share()
    trophy(); crown(); lock(); check(); xmark('cross', ('r1', 'r3', 'r4')); music(); sound(); bell(); globe()
    restore(); heart(); clock(); info(); more(); chart(); anchor(); wrench(); deck(); keel(); rope(); buoy(); boat()
    storm(); mail(); plus(); arrow('arrow_l', 'l'); arrow('arrow_r', 'r'); home(); snow(); whistle(); box()
    small_coin(); small_star(); small_lock(); check('s_check', 10); small_clock()
    streak(10, 's_streak'); buoy(10, 's_buoy'); undo('s_undo', 10); box(10, 's_box')
    return SPR


ORDER16 = None


def previews():
    big = [SPR[k][0] for k in SPR if SPR[k][0].width >= 16]
    small = [SPR[k][0] for k in SPR if SPR[k][0].width < 16]
    sheet('c_icons', big, scale=4, cols=12, bgs=('#c4e6f3', '#f4ecd6', '#1f4470'))
    sheet('c_icons_small', small, scale=6, cols=9, bgs=('#c4e6f3', '#f4ecd6', '#1f4470'))
    # ikonerna i skeppsfönsterknappen, som i spelet
    import panels
    if 'btn_round' not in panels.SPR:
        panels.build()
    rb = panels.SPR['btn_round'][0]
    names = ['rotate', 'rotate_l', 'undo', 'drop', 'pause', 'play', 'gear', 'shop', 'music', 'sound', 'close', 'home']
    out = new(len(names) * 26 + 2, 28, col('b5'))
    for i, n in enumerate(names):
        out.alpha_composite(rb, (2 + i * 26, 2))
        out.alpha_composite(SPR[n][0], (2 + i * 26 + 4, 6))
    out.resize((out.width * 4, out.height * 4), Image.NEAREST).convert('RGB').save(os.path.join(PREV, 'c_icons_buttons.png'))


if __name__ == '__main__':
    build()
    previews()
    for k, (im, d) in SPR.items():
        if not alpha_ok(im):
            print('ALFA!', k)
    print(len(SPR), 'ikoner')
