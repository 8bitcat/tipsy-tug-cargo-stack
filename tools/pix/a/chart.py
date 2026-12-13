# -*- coding: utf-8 -*-
"""A3 – sjökortet (assets/chart/): papper, öar uppifrån, kompassros, markörer, Tuffis och ett snällt sjöodjur."""
from shapes import *

PAPER = ['c2', 'c3']


def paper(tint=0.0, contour_t=0.0, seed=1):
    """64×64 sömlöst papper: kräm med fibrer, svaga djupkurvor och ett tunt rutnät. tint = blåton (0..1)."""
    W = 64
    base = mix('c2', 'b2', tint)
    fleck = mix('c3', 'b3', tint * 0.8)
    light = mix('c1', 'b1', tint)
    grid_c = mix(mix('c2', 'b3', 0.3), 'b4', tint * 0.4)
    cont = mix(mix('c2', 'b3', 0.22 + contour_t), 'b4', tint * 0.45)
    im = new(W, W, base)
    rnd = random.Random(seed)
    # fibrer/fläckar (periodiska: slumpas på torus)
    for _ in range(70):
        x = rnd.randrange(W); y = rnd.randrange(W)
        px(im, x, y, fleck if rnd.random() < 0.7 else light)
        if rnd.random() < 0.3:
            px(im, (x + 1) % W, y, fleck)
    # djupkurvor: nivåkurvor av en periodisk funktion
    def f(x, y):
        a = math.tau * x / W; b = math.tau * y / W
        return math.sin(a) * 0.9 + math.cos(b + 0.6) * 0.8 + 0.45 * math.sin(a + b + 1.3) + 0.3 * math.cos(2 * a - b)
    vals = [[f(x, y) for x in range(W)] for y in range(W)]
    for y in range(W):
        for x in range(W):
            v = vals[y][x]
            for lvl in (-1.1, 0.0, 1.1):
                vr = vals[y][(x + 1) % W]; vd = vals[(y + 1) % W][x]
                if (v - lvl) * (vr - lvl) < 0 or (v - lvl) * (vd - lvl) < 0:
                    # prickad kurva: hoppa över var tredje
                    if (x + y) % 3 == 0:
                        px(im, x, y, cont)
    # tunt rutnät (var 32:a px), prickat korsvis
    for i in range(W):
        if i % 2 == 0:
            px(im, i, 0, grid_c); px(im, i, 32, grid_c)
            px(im, 0, i, grid_c); px(im, 32, i, grid_c)
    return im


def isle_shape(w, hh, seed, lobes=3):
    """Mask för en ö uppifrån: ellips med slumpad, mjuk kant (lite olika form för varje frö)."""
    rnd = random.Random(seed)
    cx = (w - 1) / 2.0; cy = (hh - 1) / 2.0
    rx = w / 2.0 - 3.2; ry = hh / 2.0 - 3.2
    ph = [rnd.uniform(0, math.tau) for _ in range(4)]
    amp = [rnd.uniform(0.08, 0.16), rnd.uniform(0.05, 0.12), rnd.uniform(0.03, 0.08), rnd.uniform(0.02, 0.05)]
    m = [[False] * w for _ in range(hh)]
    for y in range(hh):
        for x in range(w):
            dx = (x - cx) / rx; dy = (y - cy) / ry
            a = math.atan2(dy, dx)
            r = 1 + sum(amp[k] * math.sin((k + 2) * a + ph[k]) for k in range(4))
            if math.hypot(dx, dy) <= r:
                m[y][x] = True
    return m


def chart_isle(w, hh, seed, extra=None):
    lay = new(w, hh)
    m = isle_shape(w, hh, seed)
    inside = lambda x, y: 0 <= x < w and 0 <= y < hh and m[y][x]
    # avstånd till kanten (grovt) för sand/klippor/gräs
    for y in range(hh):
        for x in range(w):
            if not m[y][x]:
                continue
            d = 0
            while d < 6 and all(inside(x + dx, y + dy) for dx, dy in ((d, 0), (-d, 0), (0, d), (0, -d))):
                d += 1
            if d <= 1:
                c = 'w1'                                     # sandkant
                if (x * 5 + y * 3 + seed) % 7 == 0:
                    c = 's2'                                 # klippor i strandkanten
            elif d == 2:
                c = 'g2'
            elif d == 3:
                c = 'g3'
            else:
                c = 'g3' if (x * 3 + y * 5 + seed) % 11 else 'g4'
            px(lay, x, y, c)
    # ljus uppe till vänster på gräset, skugga nere till höger
    p = lay.load()
    for y in range(hh):
        for x in range(w):
            if p[x, y][3] and p[x, y][:3] in (col('g3')[:3], col('g4')[:3]):
                if not inside(x - 2, y - 2) or (x > 0 and y > 0 and p[x - 2, y - 2][:3] == col('w1')[:3]):
                    pass
    # klippor (små grå klumpar) och stugan som en prick
    rnd = random.Random(seed * 7)
    cells = [(x, y) for y in range(hh) for x in range(w) if inside(x, y) and all(inside(x + dx, y + dy) for dx in (-2, 2) for dy in (-2, 2))]
    for _ in range(max(1, len(cells) // 60)):
        x, y = rnd.choice(cells)
        px(lay, x, y, 's2'); px(lay, x + 1, y, 's3'); px(lay, x, y + 1, 's3')
    if cells:
        x, y = cells[len(cells) // 2]
        px(lay, x, y, 'r3'); px(lay, x + 1, y, 'r4'); px(lay, x, y - 1, 'r2'); px(lay, x + 1, y - 1, 'r3')
    # skog: små mörka trädprickar
    for _ in range(max(2, len(cells) // 25)):
        x, y = rnd.choice(cells)
        px(lay, x, y, 'g5'); px(lay, x - 1, y, 'g4')
    outline(lay, 'ink')
    # kustlinje i gammal kortstil: en prickad blå ring utanför konturen
    ring = new(w, hh)
    tmp = lay.copy(); outline(tmp, 'b4')
    q = tmp.load(); r = lay.load()
    for y in range(hh):
        for x in range(w):
            if q[x, y][3] and not r[x, y][3] and (x + y) % 2 == 0:
                ring.putpixel((x, y), col('b4'))
    ring.alpha_composite(lay)
    return ring


def compass():
    W = 40; c = 19.5
    lay = new(W, W)
    # ring
    for y in range(W):
        for x in range(W):
            d = math.hypot(x - c, y - c)
            if 16.2 <= d <= 18.4:
                px(lay, x, y, 'c2' if d > 17.3 else 'c3')
            if 15.4 <= d < 16.2 and (math.degrees(math.atan2(y - c, x - c)) % 22.5 < 4):
                px(lay, x, y, 'w4')
    # åttauddig ros: små diagonala uddar, stora huvududdar
    def point(ang, L, wd, light, dark):
        ux, uy = math.cos(ang), math.sin(ang)
        nx, ny = -uy, ux
        for y in range(W):
            for x in range(W):
                dx = x - c; dy = y - c
                t = dx * ux + dy * uy
                s = dx * nx + dy * ny
                if 0 <= t <= L and abs(s) <= wd * (1 - t / L):
                    px(lay, x, y, light if s < 0 else dark)
    for k in range(4):
        point(math.radians(45 + 90 * k), 11, 2.6, 'c3', 'c5')
    for k, ang in enumerate((90, 0, 180)):            # syd, öst, väst
        point(math.radians(ang), 16, 3.6, 'c1', 'c4')
    point(math.radians(-90), 17, 3.8, 'r2', 'r4')     # nord: röd
    ell(lay, c, c, 1.6, 1.6, 'y3'); px(lay, 19, 19, 'y1')
    outline(lay, 'inkwarm')
    return lay


def mark_done():
    lay = new(12, 14)
    vl(lay, 2, 1, 12, 'w3'); vl(lay, 3, 1, 12, 'w4')
    grid(lay, 4, 1, [
        'aaaaaa',
        'abbbb.',
        'abbb..',
        'abb...',
        'ab....'], {'a': 'r2', 'b': 'r3'})
    px(lay, 4, 5, 'r4'); px(lay, 5, 4, 'r4')
    hl(lay, 1, 4, 12, 'w5')
    outline(lay, 'inkwarm')
    return lay


def mark_next():
    fr = []
    for f, r in enumerate((5.2, 6.2, 7.2, 6.2)):
        lay = new(18, 18)
        c = 8.5
        for y in range(18):
            for x in range(18):
                d = math.hypot(x - c, y - c)
                if r - 1.0 <= d <= r + 0.6:
                    px(lay, x, y, 'y3' if (y - c) > (x - c) * -0.6 else 'y2')
                if f == 2 and r + 0.6 < d <= r + 1.4 and (x + y) % 2 == 0:
                    px(lay, x, y, 'y1')
        outline(lay, 'y5')
        fr.append(lay)
    return fr


def mark_lock():
    lay = new(12, 12)
    # bygel
    for x, y in ((4, 1), (5, 1), (6, 1), (7, 1), (3, 2), (8, 2), (3, 3), (8, 3), (3, 4), (8, 4)):
        px(lay, x, y, 'i2')
    px(lay, 4, 2, 'i1')
    rect(lay, 2, 5, 8, 6, 'y3'); hl(lay, 2, 9, 5, 'y2'); vl(lay, 2, 5, 10, 'y2'); hl(lay, 2, 9, 10, 'y5'); vl(lay, 9, 5, 10, 'y4')
    px(lay, 5, 7, 'n2'); px(lay, 6, 7, 'n2'); px(lay, 5, 8, 'n2')
    outline(lay, 'ink')
    return lay


def storm_icon():
    fr = []
    for f in range(2):
        lay = new(20, 16)
        body = ('i2', 'i3', 'i3', 'i4', 'i5') if f == 0 else ('i1', 'i2', 'i3', 'i4', 'i4')
        cl = cloud(18, 9, [(5, 5.5, 4, 3), (10, 4, 5, 4), (14, 5.5, 3.5, 3), (9, 6, 8, 2.5)], body=body)
        paste(lay, cl, 1, 0)
        grid(lay, 7, 8, [
            '.yy.',
            'yy..',
            'yyyy',
            '..yy',
            '.yy.',
            '.y..'], {'y': 'y2' if f == 0 else 'y1'})
        if f == 1:
            px(lay, 4, 10, 'b3'); px(lay, 3, 12, 'b3'); px(lay, 14, 11, 'b3'); px(lay, 13, 13, 'b3')
        else:
            px(lay, 4, 11, 'b3'); px(lay, 3, 13, 'b3'); px(lay, 14, 10, 'b3'); px(lay, 13, 12, 'b3')
        outline(lay, 'ink')
        fr.append(lay)
    return fr


def chart_tug():
    lay = new(14, 10)
    grid(lay, 0, 0, [
        '..............',
        '....nn........',
        '....rn........',
        '....nn........',
        '...cccc.......',
        '...cbcb.......',
        '.rrrrrrrrrrrr.',
        '.rrrrrrrrrrrr.',
        '..wwwwwwwwww..',
        '..............'], {'n': 'n2', 'r': 'r3', 'c': 'c2', 'b': 'b3', 'w': 'c1'})
    hl(lay, 1, 12, 6, 'r2'); px(lay, 12, 6, 'r2'); px(lay, 12, 7, 'r4')
    hl(lay, 2, 11, 8, 'n1')
    px(lay, 13, 5, 'r3')
    outline(lay, 'ink')
    return lay


def monster():
    """Snäll val i gammal sjökortsstil: rund kropp, ljus buk, glatt öga och leende, stjärtfena upp, vattenkaskad."""
    W, H = 24, 14
    lay = new(W, H)
    ball(lay, 10.5, 8.5, 8.6, 4.3, ['b3', 'b4', 'b5', 'b6'], dith=0.4)
    # stjärten: smalnar av uppåt höger, fena överst
    for i, (x, y0, y1) in enumerate(((18, 6, 9), (19, 5, 8), (20, 4, 7), (21, 3, 5))):
        vl(lay, x, y0, y1, 'b5' if i < 2 else 'b4')
    grid(lay, 19, 0, [
        'a...a',
        'ab.ab',
        '.bbb.',
        '..b..'], {'a': 'b3', 'b': 'b4'})
    # buken med räfflor
    for x in range(4, 16):
        px(lay, x, 11, 'c3' if x % 3 == 0 else 'c2'); px(lay, x, 12, 'c3')
        if 6 <= x <= 14:
            px(lay, x, 10, 'c1')
    outline(lay, 'ink')
    # ansiktet
    px(lay, 5, 7, 'ink'); px(lay, 5, 6, 'c1'); px(lay, 6, 7, 'ink')
    px(lay, 2, 9, 'ink'); px(lay, 3, 10, 'ink'); px(lay, 4, 10, 'ink')
    px(lay, 6, 9, 'p2')
    # vattenkaskad ur blåshålet
    for (x, y, c) in ((7, 3, 'b2'), (7, 2, 'c1'), (6, 1, 'c1'), (8, 1, 'c1'), (5, 2, 'b3'), (9, 2, 'b3'), (5, 0, 'b2'), (9, 0, 'b2')):
        px(lay, x, y, c)
    # krusningar i vattnet
    for x in range(0, W):
        if x % 5 in (0, 1) and not lay.getpixel((x, 13))[3]:
            px(lay, x, 13, 'b4')
    return lay


def build(reg):
    reg.add('chart_paper', paper(0.0, 0.0, seed=1), 'chart')
    reg.sprites['chart_paper']['tile'] = True
    for i, t in enumerate((0.16, 0.3, 0.46), 1):
        n = 'chart_water_%d' % i
        reg.add(n, paper(t, 0.15, seed=1 + i), 'chart')
        reg.sprites[n]['tile'] = True
    sizes = {'a': (20, 18, 3), 'b': (24, 20, 5), 'c': (28, 22, 8), 'd': (34, 26, 12), 'e': (22, 24, 14), 'f': (30, 20, 17)}
    for k, (w, hh, sd) in sizes.items():
        reg.add('chart_isle_' + k, chart_isle(w, hh, sd), 'chart')
    reg.add('chart_compass', compass(), 'chart')
    reg.add('chart_mark_done', mark_done(), 'chart')
    reg.add('chart_mark_next', strip(mark_next()), 'chart', frames=4, fps=6)
    reg.add('chart_mark_lock', mark_lock(), 'chart')
    reg.add('chart_storm', strip(storm_icon()), 'chart', frames=2, fps=3)
    reg.add('chart_tug', chart_tug(), 'chart')
    reg.add('chart_monster', monster(), 'chart')


def previews(reg):
    # kartprov: papper kaklat 3×4, öar längs en slinga, markörer
    W, H = 192, 256
    im = new(W, H)
    for y in range(0, H, 64):
        for x in range(0, W, 64):
            t = reg.images['chart_paper' if y < 64 else 'chart_water_%d' % min(3, max(1, y // 64))]
            im.alpha_composite(t, (x, y))
    pts = [(30, 30), (90, 50), (150, 30), (160, 100), (100, 120), (40, 110), (30, 180), (100, 200), (160, 170), (150, 230)]
    for (a, b) in zip(pts, pts[1:]):
        n = int(math.hypot(b[0] - a[0], b[1] - a[1]) / 3)
        for i in range(n):
            if i % 2 == 0:
                px(im, int(a[0] + (b[0] - a[0]) * i / n), int(a[1] + (b[1] - a[1]) * i / n), 'r4')
    keys = 'abcdefabcd'
    for i, (x, y) in enumerate(pts):
        isl = reg.images['chart_isle_' + keys[i]]
        paste(im, isl, x - isl.width // 2, y - isl.height // 2)
        if i < 4:
            paste(im, reg.images['chart_mark_done'], x - 2, y - isl.height // 2 - 10)
        elif i == 4:
            paste(im, reg.images['chart_mark_next'].crop((0, 0, 18, 18)), x - 9, y - 9)
            paste(im, reg.images['chart_tug'], x - 22, y - 2)
        else:
            paste(im, reg.images['chart_mark_lock'], x - 6, y - 6)
    paste(im, reg.images['chart_compass'], 140, 196 - 120)
    paste(im, reg.images['chart_monster'], 60, 150)
    paste(im, reg.images['chart_storm'].crop((0, 0, 20, 16)), 120, 150)
    save_prev('a_chart_map', im, scale=3)
    names = ['chart_isle_a', 'chart_isle_b', 'chart_isle_c', 'chart_isle_d', 'chart_isle_e', 'chart_isle_f',
             'chart_compass', 'chart_mark_done', 'chart_mark_next', 'chart_mark_lock', 'chart_storm', 'chart_tug', 'chart_monster']
    preview('a_chart_parts', [reg.images[n] for n in names], scale=5, cols=7, bg='#f4ecd6')
    preview('a_chart_paper', [reg.images[n] for n in ('chart_paper', 'chart_water_1', 'chart_water_2', 'chart_water_3')], scale=3, cols=4)
    gif('chart_mark_next', frames_of(reg.images['chart_mark_next'], 18), scale=8, ms=150, bg='#f4ecd6')
    gif('chart_storm', frames_of(reg.images['chart_storm'], 20), scale=8, ms=300, bg='#f4ecd6')
