# -*- coding: utf-8 -*-
"""C4: logotypen (TIPSY TUG + CARGO STACK) och appikonen (1024 och 180, utan alfa)."""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cutil import *
import fonts as F

SPR = {}

GOAT = ['....ww.ww....',
        '...wTw.wTw...',
        '....wWWWw....',
        '...wWWWWWw...',
        '..wWkWWWkWw..',
        '..wWWWWWWWw..',
        '...wWmmWWw...',
        '....wEWEw....',
        '.....wEw.....']
# hel get i sidled (till appikonen och logotypen): huvud åt höger
GOAT_SIDE = ['...........w.w.',
             '..........wTwTw',
             '..........wWWWw',
             '...wwwwwwwWkWWw',
             '..wWWWWWWWWWWEw',
             '.wWWWWWWWWWWWw.',
             'wWWWWWWWWWWWw..',
             'wEWWWWWWWWWEw..',
             '.wEEEEEEEEEw...',
             '.wEw.wEw.wEw...',
             '.wFw.wFw.wFw...',
             '.ww..ww..ww....']
GLEG = {'w': 'inkwarm', 'W': 'c1', 'E': 'c3', 'F': 'c4', 'T': 'w3', 'k': 'ink', 'm': 'p2'}


def letter_mask(ch, sc=2):
    f = F.load('font_big')
    dy, rows = f.g[ch]
    m = set()
    for j, r in enumerate(rows):
        for i, c in enumerate(r):
            if c == '#':
                for a in range(sc):
                    for b in range(sc):
                        m.add((i * sc + a, (dy + j) * sc + b))
    return m


def rot_mask(m, deg):
    """Vrid en mask (närmsta granne, utan hål)."""
    xs = [p[0] for p in m]; ys = [p[1] for p in m]
    w = max(xs) + 1; hh = max(ys) + 1
    im = Image.new('L', (w, hh), 0)
    for p in m:
        im.putpixel(p, 255)
    r = im.rotate(deg, resample=Image.NEAREST, expand=True)
    out = {(x, y) for y in range(r.height) for x in range(r.width) if r.getpixel((x, y)) > 0}
    ox = (r.width - w) // 2; oy = (r.height - hh) // 2
    return {(x - ox, y - oy) for (x, y) in out}


def block_letters(im, word, x0, y0, sc, angles, dys, gap=4, depth=3):
    """Krämfärgade «lastbokstäver» med mörkblå djupkant och kontur. Returnerar masker per bokstav."""
    placed = []
    x = x0
    for k, ch in enumerate(word):
        if ch == ' ':
            x += 5 * sc
            continue
        m = letter_mask(ch, sc)
        w = max(p[0] for p in m) + 1
        m = rot_mask(m, angles[k])
        m = shift(m, x, y0 + dys[k])
        placed.append(m)
        x += w + gap
    allf = set().union(*placed)
    # djup (åt höger-nedåt) och kontur, sedan ytorna
    depthm = set()
    for d in range(1, depth + 1):
        depthm |= shift(allf, d, d)
    full = allf | depthm
    paint(im, grow(full, 1, diag=True) - full, 'ink')
    paint(im, depthm - allf, 'b6')
    paint(im, {(x, y) for (x, y) in depthm - allf if (x - 1, y - 1) not in allf and (x - 2, y - 2) not in allf}, 'b7')
    for m in placed:
        # varje bokstav får egen kontur mot grannarna
        paint(im, (grow(m, 1) - m) & allf, 'ink')
    for m in placed:
        inner = m - (grow(set().union(*[o for o in placed if o is not m]), 1) & m)
        ys = [p[1] for p in m]; top = min(ys); bot = max(ys)
        paint(im, inner, 'c1')
        paint(im, {p for p in inner if p[1] > top + (bot - top) * 0.62}, 'c2')
        paint(im, edge(inner, 'b') | edge(inner, 'r'), 'c3')
        paint(im, edge(inner, 't') | edge(inner, 'l'), 'white')
    return placed, x


def banner(im, text, cx, y, fill=('r2', 'r3', 'r4', 'r5')):
    f = F.load('font_big')
    tw = f.width(text)
    W = tw + 16
    x0 = cx - W // 2
    hh = 17
    # svansar
    for side in (0, 1):
        tx = x0 - 8 if side == 0 else x0 + W - 4
        t = poly([(0, 0), (12, 0), (12, 14), (0, 14), (4, 7)])
        if side:
            t = {(11 - a, b) for (a, b) in t}
        t = shift(t, tx, y + 5)
        paint(im, t, fill[2])
        paint(im, {p for p in t if p[1] == y + 5}, fill[1])
        paint(im, {p for p in t if p[1] >= y + hh and (x0 <= p[0] < x0 + 4 or x0 + W - 4 <= p[0] < x0 + W)}, fill[3])
        paint(im, grow(t, 1) - t - rr(x0, y, W, hh, 3), 'ink')
    b = rr(x0, y, W, hh, 3)
    paint(im, b, fill[1])
    paint(im, {p for p in b if p[1] <= y + 3}, fill[0])
    paint(im, {p for p in b if p[1] >= y + hh - 4}, fill[2])
    paint(im, erode(b) - erode(b, 2), 'c1')
    paint(im, b - erode(b), 'ink')
    tx = x0 + (W - tw) // 2
    f.draw(im, tx, y + 4, text, 'r5')
    f.draw(im, tx, y + 3, text, 'c1')


def logo():
    W, H = 180, 90
    final = new(W, H)
    im = new(W, H + 40)
    word = 'TIPSY TUG'
    angles = [4, -5, 3, -4, 6, 0, -3, 5, -4]
    dys = [2, -2, 1, -1, 3, 0, 1, -2, 2]
    # bredd först (provritning)
    tmp = new(400, 120)
    placed, xe = block_letters(tmp, word, 0, 20, 2, angles, dys)
    xs = [p[0] for m in placed for p in m]
    ww = max(xs) - min(xs) + 6
    x0 = (W - ww) // 2 + 1
    y0 = 18
    placed, xe = block_letters(im, word, x0, y0, 2, angles, dys)
    # geten står på I:et
    mI = placed[1]
    top = min(p[1] for p in mI)
    cx = (min(p[0] for p in mI) + max(p[0] for p in mI)) // 2
    gt = [r for r in GOAT_SIDE]
    grid(im, cx - 8, top - len(gt), gt, GLEG)
    # en liten krok som hänger över P:et
    mP = placed[2]
    px_ = (min(p[0] for p in mP) + max(p[0] for p in mP)) // 2
    topP = min(p[1] for p in mP)
    for yy in range(0, topP - 9):
        px(im, px_, yy, 'i4')
    grid(im, px_ - 3, topP - 9, ['.kkkkk.',
                                 'kYooOOk',
                                 'kooOOuk',
                                 '.kkkkk.',
                                 '...kk..',
                                 '..k..k.',
                                 '.k...k.',
                                 '.k..k..',
                                 '..kk...'],
         {'k': 'ink', 'Y': 'y1', 'o': 'y3', 'O': 'y4', 'u': 'y5'})
    bot = max(p[1] for m in placed for p in m)
    banner(im, 'CARGO STACK', W // 2, bot + 1)
    # centrera allt lodrätt (kroklinan får gå ända upp)
    bb = im.getbbox()
    hook_top = 0
    cont = im.crop((0, 0, W, bb[3]))
    body_top = min(p[1] for m in placed for p in m) - len(GOAT_SIDE)
    body_h = bb[3] - body_top
    oy = (H - body_h) // 2 - body_top
    final.alpha_composite(cont, (0, oy)) if oy >= 0 else final.alpha_composite(cont.crop((0, -oy, W, cont.height)), (0, 0))
    # förläng kroklinan upp till kanten
    for yy in range(0, max(0, oy) + 1):
        px(final, px_, yy, 'i4')
    im = final
    save(im, 'logo/logo.png')
    SPR['logo'] = (im, {'file': 'logo/logo.png', 'w': W, 'h': H})
    return im


# ------------------------------------------------------------------ appikonen
def icon64():
    S = 64
    im = new(S, S, col('b2'))
    # himmel: lodrät gradient med dithering (b3 upptill -> b1 vid horisonten)
    for y in range(44):
        t = y / 43
        for x in range(S):
            if t < 0.35:
                c = 'b3' if (t < 0.18 or (x + y) % 2) else 'b2'
            elif t < 0.75:
                c = 'b2' if (t < 0.6 or (x + y) % 2) else 'b1'
            else:
                c = 'b1'
            px(im, x, y, c)
    # sol
    paint(im, disc(52, 11, 8.5), 'y1')
    paint(im, disc(52, 11, 6.5), 'y2')
    paint(im, disc(52, 11, 5.0), 'y3')
    paint(im, {p for p in disc(52, 11, 5.0) if p[0] + p[1] < 60}, 'y2')
    # moln
    cl = disc(10, 18, 3.5) | disc(15, 16, 4.5) | disc(20, 18, 3.2) | rr(7, 18, 16, 4, 1)
    paint(im, cl, 'c1'); paint(im, {p for p in cl if p[1] >= 20}, 'b1')
    # avlägsna öar vid horisonten
    isl = disc(6, 46, 6) | disc(14, 47, 5) | disc(58, 46, 5)
    paint(im, {p for p in isl if p[1] <= 44}, mix('b3', 'g3', 0.4))
    # havet
    for y in range(44, S):
        for x in range(S):
            d = y - 44
            c = 'b4' if d < 5 else 'b5' if d < 12 else 'b6'
            if d in (5, 12) and (x + y) % 2:
                c = 'b4' if d == 5 else 'b5'
            px(im, x, y, c)
    for y in range(44, 46):
        for x in range(S):
            if (x // 3 + y) % 4 == 0:
                px(im, x, y, 'b3')
    # båten med lasten, ritad upprätt och sedan lutad
    bt = new(50, 54)
    hull = poly([(1, 39), (45, 39), (49, 34.5), (48, 41), (43, 49), (7, 49), (2, 45)])
    paint(bt, hull, 'r3')
    paint(bt, {p for p in hull if p[1] <= 40}, 'r2')
    paint(bt, {p for p in hull if 42 <= p[1] <= 43}, 'c1')
    paint(bt, {p for p in hull if p[1] >= 46}, 'b8')
    paint(bt, {p for p in hull if p[1] == 45}, 'r4')
    paint(bt, edge(hull, 'r') & {p for p in hull if p[1] < 45}, 'r4')
    for fx in (12, 22, 32):
        paint(bt, ring(fx, 42.5, 0.9, 2.2), 'n2')
    paint(bt, disc(46, 39.5, 2.5), 'n2')
    # styrhytt och skorsten
    cab = rr(4, 27, 14, 12, (3, 3, 0, 0))
    paint(bt, cab, 'c2'); paint(bt, edge(cab, 't') | edge(cab, 'l'), 'c1'); paint(bt, edge(cab, 'r'), 'c3')
    paint(bt, {p for p in cab if p[1] == 27}, 'r4')
    for wx in (7, 12):
        paint(bt, rr(wx - 1, 31, 4, 4, 1), 'c4')
        paint(bt, rr(wx, 32, 2, 2, 0), 'b3'); px(bt, wx, 32, 'b1')
    fun = rr(8, 13, 6, 14, 0)
    paint(bt, fun, 'n2'); paint(bt, {p for p in fun if p[0] == 8}, 'n1')
    paint(bt, {p for p in fun if 16 <= p[1] <= 18}, 'r3')
    paint(bt, rr(7, 12, 8, 2, 0), 'n1')
    # pianot på däck
    pia = rr(21, 25, 21, 14, (1, 1, 0, 0))
    paint(bt, pia, 'n2'); paint(bt, edge(pia, 't') | edge(pia, 'l'), 'n1')
    paint(bt, rr(22, 30, 19, 3, 0), 'c1')
    for kx in range(23, 40, 3):
        paint(bt, {(kx, 30), (kx, 31)}, 'n3')
    paint(bt, {(28, 36), (34, 36)}, 'y3')
    paint(bt, rr(22, 37, 3, 2, 0), 'n3'); paint(bt, rr(38, 37, 3, 2, 0), 'n3')
    # lådan, lite snett
    cr = rr(25, 13, 13, 12, 0)
    cr = rot_mask(cr, -7)
    paint(bt, cr, 'w2')
    paint(bt, edge(cr, 't') | edge(cr, 'l'), 'w1')
    paint(bt, edge(cr, 'b') | edge(cr, 'r'), 'w4')
    for (x, y) in cr:
        if (x - y) % 7 == 0:
            px(bt, x, y, 'w3')
    # geten överst
    grid(bt, 24, 1, GOAT_SIDE, GLEG)
    outline(bt, 'ink')
    bt = bt.rotate(-8, resample=Image.NEAREST, expand=True)
    im.alpha_composite(bt, (5, 6))
    # vågor framför skrovet
    for y in range(52, S):
        for x in range(S):
            wv = 58 + int(1.5 * math.sin(x / 4.0 + 1.0))
            if y >= wv:
                d = y - wv
                c = 'c1' if d == 0 else 'b3' if d == 1 else 'b4' if d < 5 else 'b5'
                px(im, x, y, c)
    for x in range(0, S, 2):
        y = 62 + int(1.2 * math.sin(x / 3.0))
        px(im, x, y, 'b3')
    # kranens krok i överkanten
    for y in range(0, 2):
        px(im, 35, y, 'i4'); px(im, 36, y, 'i4')
    grid(im, 31, 1, ['.kkkkkkk.',
                     'kyYoooOuk',
                     'kkkkkkkkk',
                     '...kok...',
                     '..koOk...',
                     '.koOk.kk.',
                     '.koOk.kok',
                     '.kooOkoOk',
                     '..kOOOOk.',
                     '...kkkk..'],
         {'k': 'ink', 'y': 'y1', 'Y': 'y2', 'o': 'y3', 'O': 'y4', 'u': 'y5', 'r': 'r3'})
    return im


def app_icon():
    small = icon64()
    big = small.resize((1024, 1024), Image.NEAREST).convert('RGB')
    p = os.path.join(ASSETS, 'logo', 'icon_1024.png')
    os.makedirs(os.path.dirname(p), exist_ok=True)
    big.save(p)
    s180 = small.resize((192, 192), Image.NEAREST).resize((180, 180), Image.LANCZOS).convert('RGB')
    s180.save(os.path.join(ASSETS, 'logo', 'icon_180.png'))
    small.convert('RGB').resize((256, 256), Image.NEAREST).save(os.path.join(PREV, 'c_icon_256.png'))
    return big


def build():
    SPR.clear()
    logo()
    app_icon()
    return SPR


def previews():
    im = SPR['logo'][0]
    for name, bg in (('c_logo', 'b3'), ('c_logo_light', 'b1')):
        out = new(im.width + 8, im.height + 8, col(bg))
        out.alpha_composite(im, (4, 4))
        out.resize((out.width * 4, out.height * 4), Image.NEAREST).convert('RGB').save(os.path.join(PREV, name + '.png'))


if __name__ == '__main__':
    build()
    previews()
    print('ok')
