# -*- coding: utf-8 -*-
"""B4: partiklar och små saker (plask, ringar, boj, mynt, stjärna, glitter, damm, not, hjärta, bubbla, konfetti)."""
from lib import *


def drop(im, x, y, big=False):
    x, y = int(round(x)), int(round(y))
    if big:
        pts(im, [(x, y), (x + 1, y), (x, y + 1), (x + 1, y + 1)], 'c1')
        px(im, x, y, 'white'); px(im, x + 1, y + 1, 'b3')
    else:
        px(im, x, y, 'c1')


# ------------------------------------------------------------------ plask
def splash_frame(t, W=28, Hh=22, scale=1.0):
    """t = 0..5. Vattenytan ligger på nedersta raderna."""
    im = new(W, Hh)
    cx = W / 2.0 - 0.5
    base = Hh - 3
    s = scale
    # mittpelaren och kronan
    col_h = [5, 12, 15, 9, 3, 0][t] * s
    crown_w = [3, 5, 7, 8, 9, 0][t] * s
    crown_h = [3, 6, 7, 5, 2, 0][t] * s
    L_ = new(W, Hh)
    if crown_h > 0:
        for side in (-1, 1):
            for k in range(int(crown_h) + 1):
                xx = cx + side * (crown_w * 0.55 + k * 0.45)
                yy = base - k
                ell(L_, xx, yy, 1.3 * s, 1.2, 'b1')
    if col_h > 0:
        for y in range(int(base - col_h), base + 1):
            u = (base - y) / max(1.0, col_h)            # 0 nere, 1 i toppen
            w_ = (2.2 - 1.7 * u) * s
            for x in range(int(round(cx - w_)), int(round(cx + w_)) + 1):
                px(L_, x, y, 'c1')
    # skumvulsten vid ytan
    if t < 5:
        fw = [5, 7, 9, 10, 11, 0][t] * s
        for x in range(int(cx - fw), int(cx + fw) + 1):
            for y in range(base, base + 2):
                px(L_, x, y, 'b1' if y == base else 'b2')
    shade(L_, 'white', 'c1', 'b2', only='c1')
    outline(L_, 'b5')
    im.alpha_composite(L_)
    # droppar (kastbanor)
    drops = [(-0.9, 1.6), (0.8, 1.8), (-1.6, 1.2), (1.5, 1.3), (-0.4, 2.1), (0.3, 2.0), (-2.2, 0.8), (2.1, 0.9)]
    if 1 <= t <= 4:
        tt = t * 1.2
        for k, (vx, vy) in enumerate(drops):
            x = cx + vx * tt * 3.0 * s
            y = base - (vy * tt * 4.2 - 0.55 * (tt ** 2) * 4.2 * 0.75) * s
            if 0 <= y < base:
                drop(im, x, y, big=(k < 4 and s > 0.8))
    # ringar på ytan sist
    if t >= 4:
        rx = (7 if t == 4 else 11) * s
        for x in range(W):
            d = (x - cx) / rx
            if abs(d) <= 1.0:
                y = base + 1 + (0 if abs(d) > 0.6 else 1)
                if abs(d) > 0.55 or t == 5:
                    px(im, x, min(Hh - 1, y), 'c1' if (x + t) % 3 else 'b1')
    return im


def splash():
    return [splash_frame(t) for t in range(6)]


def splash_small():
    out = []
    for t in range(4):
        im = new(14, 10)
        cx = 6.5; base = 8
        L_ = new(14, 10)
        hgt = [3, 5, 3, 0][t]
        if hgt:
            for y in range(base - hgt, base + 1):
                hline(L_, int(cx - 1), int(cx + 1) + (1 if y > base - 2 else 0), y, 'c1')
            for side in (-1, 1):
                ell(L_, cx + side * (2 + t), base - 1 - (1 if t == 1 else 0), 1.0, 1.0, 'b1')
        fw = [3, 4, 5, 6][t]
        hline(L_, int(cx - fw), int(cx + fw), base, 'b1')
        shade(L_, 'white', 'c1', 'b2', only='c1')
        outline(L_, 'b5')
        im.alpha_composite(L_)
        if t in (1, 2):
            for vx, vy in ((-1.0, 1.5), (1.1, 1.4), (-0.3, 2.0)):
                tt = t * 1.3
                y = base - (vy * tt * 2.0 - 0.6 * tt * tt * 1.2)
                drop(im, cx + vx * tt * 2.2, y)
        if t == 3:
            for x in range(14):
                if abs(x - cx) > 3 and abs(x - cx) < 7:
                    px(im, x, base + 1, 'c1')
        out.append(im)
    return out


def ripple():
    out = []
    for t in range(4):
        im = new(20, 5)
        rx, ry = (3.6, 5.6, 7.6, 9.5)[t], (1.0, 1.4, 1.8, 2.0)[t]
        cx, cy = 9.5, 2.0
        front = ('white', 'c1', 'b1', 'b2')[t]
        back = ('b1', 'b2', 'b2', 'b3')[t]
        for x in range(20):
            for y in range(5):
                v = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
                inner = ((x - cx) / max(0.5, rx - 1.3)) ** 2 + ((y - cy) / max(0.5, ry - 0.9)) ** 2
                if v <= 1.0 and inner > 1.0:
                    if t == 3 and x % 4 == 0:
                        continue
                    px(im, x, y, front if y >= cy else back)
        out.append(im)
    return out


# ------------------------------------------------------------------ boj
def buoy():
    out = []
    for f in range(2):
        im = new(14, 14)
        cx, cy = 6.5, 6.0 + f
        for y in range(14):
            for x in range(14):
                r = math.hypot(x - cx, y - cy)
                if 2.6 < r <= 6.0:
                    a = math.degrees(math.atan2(y - cy, x - cx)) % 360
                    red = int(((a + 22.5) % 360) // 45) % 2 == 0
                    q = (x - cx) + (y - cy)
                    if red:
                        c = 'r1' if q < -4 else ('r4' if q > 4 else 'r3')
                    else:
                        c = 'white' if q < -4 else ('c3' if q > 4 else 'c1')
                    px(im, x, y, c)
        # tamp (rep) runt
        for a in (45, 135, 225, 315):
            t = math.radians(a)
            px(im, int(round(cx + 6.0 * math.cos(t))), int(round(cy + 6.0 * math.sin(t))), 'c4')
        outline(im, 'ink')
        out.append(im)
    return out


# ------------------------------------------------------------------ mynt
def coin():
    out = []
    widths = [3.4, 2.2, 0.7, 2.2]
    for f, w in enumerate(widths):
        im = new(8, 8)
        cx, cy = 3.5, 3.5
        for y in range(8):
            for x in range(8):
                if ((x - cx) / max(w, 0.6)) ** 2 + ((y - cy) / 3.4) ** 2 <= 1.0:
                    px(im, x, y, 'y3')
        if w < 1:
            vline(im, 3, 1, 6, 'y4'); vline(im, 4, 1, 6, 'y2')
        shade(im, 'y2', 'y3', 'y4')
        if f == 0:
            # präglat ankare
            pts(im, [(3, 2), (4, 2), (3, 3), (4, 3), (3, 4), (2, 4), (4, 4), (5, 4)], 'y4')
            pts(im, [(3, 2), (3, 3)], 'y5')
            px(im, 2, 1, 'y1')
        if f == 1:
            vline(im, 3, 2, 5, 'y4')
        if f == 3:
            vline(im, 4, 2, 5, 'y4')
        outline(im, 'inkwarm')
        out.append(im)
    return out


# ------------------------------------------------------------------ stjärna
def star_poly(cx, cy, ro, ri, rot):
    p = []
    for k in range(10):
        r = ro if k % 2 == 0 else ri
        a = math.radians(rot - 90 + k * 36)
        p.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return p


def inpoly(x, y, poly):
    c = False
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]; x2, y2 = poly[(i + 1) % n]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            c = not c
    return c


def star_fly():
    """Stjärna som snurrar i bildplanet: 18 grader per ruta (72 = ett varv för en femuddig stjärna)."""
    out = []
    for f in range(4):
        im = new(14, 14)
        poly = star_poly(7.0, 7.3, 6.3, 2.8, f * 18)
        inner = star_poly(7.0, 7.3, 2.6, 1.2, f * 18)
        for y in range(14):
            for x in range(14):
                if inpoly(x + 0.5, y + 0.5, poly):
                    px(im, x, y, 'y3')
        shade(im, 'y1', 'y3', 'y4')
        for y in range(14):
            for x in range(14):
                if inpoly(x + 0.5, y + 0.5, inner) and im.getpixel((x, y))[3]:
                    px(im, x, y, 'y2')
        outline_lim(im, 'inkwarm')
        out.append(im)
    return out


def sparkle():
    out = []
    for f, n in enumerate((1, 3, 4, 2)):
        im = new(9, 9)
        c = 4
        for k in range(1, n + 1):
            col_ = 'white' if k <= 1 else ('y1' if k < 4 else 'y2')
            for (dx, dy) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                px(im, c + dx * k, c + dy * k, col_)
        px(im, c, c, 'white')
        if n >= 3:
            for (dx, dy) in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
                px(im, c + dx, c + dy, 'y1')
        out.append(im)
    return out


def dust():
    out = []
    spec = [
        [(3.5, 6.0, 1.6, 1.2)],
        [(2.2, 5.8, 1.6, 1.3), (5.0, 5.8, 1.6, 1.3)],
        [(1.4, 5.4, 1.5, 1.4), (5.9, 5.4, 1.5, 1.4)],
        [(0.9, 4.8, 1.1, 1.0), (6.4, 4.8, 1.1, 1.0)],
    ]
    cols = [('c1', 'c2', 'c3'), ('c1', 'c2', 'c3'), ('c1', 'c2', 'c3'), ('c2', 'c2', 'c3')]
    chips = [[], [(3, 3)], [(2, 1), (5, 2)], [(1, 0), (6, 1)]]
    for f in range(4):
        im = new(8, 8)
        for cx, cy, rx, ry in spec[f]:
            ell(im, cx, cy, rx, ry, cols[f][1])
        shade(im, cols[f][0], cols[f][1], cols[f][2])
        if f == 3:
            p = im.load()
            for y in range(8):
                for x in range(8):
                    if (x + y) % 2 == 0:
                        p[x, y] = CLEAR
        for x, y in chips[f]:
            px(im, x, y, 'w2'); px(im, x + 1, y, 'w4')
        out.append(im)
    return out


def note():
    im = new(8, 8)
    grid(im, 0, 0, ['...nn...', '...nnn..', '...n.nn.', '...n..n.', '...n....', '.nnn....', 'nnnn....', '.nn.....'],
         {'n': 'ink2'})
    px(im, 1, 5, 'b5'); px(im, 0, 6, 'b6')
    return im


def heart():
    im = new(8, 8)
    grid(im, 0, 0, ['.oo..oo.', 'ohho.rro', 'ohrrrrro', 'orrrrrdo', '.orrrdo.', '..ordo..', '...oo...', '........'],
         {'o': 'r5', 'h': 'r1', 'r': 'r3', 'd': 'r4'})
    px(im, 2, 1, 'white')
    return shift(im, 0, 1)


def bubble_bleat():
    im = new(12, 10)
    grid(im, 0, 0, ['.oooooooooo.', 'occccccccc3o', 'occccrrcccco', 'occccrrcccco', 'occccrrcccco', 'occccccccc3o',
                    'occccrrcc33o', '.ooccooooooo.'[:12], '.ocoo.......', '.oo.........'],
         {'o': 'ink', 'c': 'c1', '3': 'c3', 'r': 'r3'})
    return im


def confetti():
    out = []
    shapes = [['aab.', 'abb.', '....', '....'], ['.a..', 'aab.', '.bb.', '....'], ['....', 'aaab', '....', '....'],
              ['a...', '.ab.', '..bb', '....'], ['.ab.', '.ab.', '..b.', '....'], ['ab..', 'bb..', '....', '....']]
    colsets = [('r2', 'r4'), ('y2', 'y4'), ('b4', 'b6'), ('g2', 'g4'), ('p2', 'p4'), ('v1', 'v3')]
    for f in range(6):
        im = new(4, 4)
        grid(im, 0, 0, shapes[f], {'a': colsets[f][0], 'b': colsets[f][1]})
        out.append(im)
    return out


def build(put):
    sp = splash(); put('splash', strip(sp), 'fx', 28, 22, frames=6, fps=12)
    ss = splash_small(); put('splash_small', strip(ss), 'fx', 14, 10, frames=4, fps=12)
    rp = ripple(); put('ripple', strip(rp), 'fx', 20, 5, frames=4, fps=6)
    bo = buoy(); put('buoy', strip(bo), 'fx', 14, 14, frames=2, fps=2)
    co = coin(); put('coin', strip(co), 'fx', 8, 8, frames=4, fps=10)
    st = star_fly(); put('star_fly', strip(st), 'fx', 14, 14, frames=4, fps=12)
    sk = sparkle(); put('sparkle', strip(sk), 'fx', 9, 9, frames=4, fps=10)
    du = dust(); put('dust', strip(du), 'fx', 8, 8, frames=4, fps=12)
    put('note', note(), 'fx'); put('heart', heart(), 'fx'); put('bubble_bleat', bubble_bleat(), 'fx')
    cf = confetti(); put('confetti', strip(cf), 'fx', 4, 4, frames=6)
    strip_preview('b_fx_splash', sp + ss[:2], scale=6, bg=('#5aa3d4',))
    gif('b_fx_splash', sp, scale=6, fps=10, bg='#5aa3d4'); gif('b_fx_splash_small', ss, scale=8, fps=10, bg='#5aa3d4')
    gif('b_fx_ripple', rp, scale=8, fps=6, bg='#3a7bb8'); gif('b_fx_coin', co, scale=10, fps=10)
    gif('b_fx_star', st, scale=8, fps=12); gif('b_fx_buoy', bo, scale=8, fps=2, bg='#3a7bb8')
    gif('b_fx_dust', du, scale=10, fps=10, bg='#ad7a45'); gif('b_fx_sparkle', sk, scale=10, fps=8)
    small = ss + rp + bo + co + st + sk + du + [note(), heart(), bubble_bleat()] + cf
    preview('b_fx_small', small, scale=8, cols=8, bg='#5aa3d4')
