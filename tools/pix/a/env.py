# -*- coding: utf-8 -*-
"""A1 – himmel, moln, sol, horisontens öar, vågkrön, glitter, skum, regn och blixt (assets/env/)."""
from shapes import *

GREEN = ['g2', 'g3', 'g4', 'g5']
GRAN = ['s1', 's2', 's3', 's4']
GRAN_D = ['s2', 's3', 's4', 's5']
PINE = ('g4', 'g5', 'g6')
HAZE = 'b2'


# ---------------------------------------------------------------- himmel
def sky(keys, stops=None, hh=260):
    im = new(8, hh)
    ramp = smooth_ramp(keys, max(6, len(keys) * 3))
    if stops:
        # stops gäller nyckelfärgerna – räkna om till rampens toner
        n = len(ramp); m = len(keys) - 1
        st = []
        for i in range(n):
            t = i / (n - 1) * m; k = min(m - 1, int(t)); f = t - k
            st.append(stops[k] + (stops[k + 1] - stops[k]) * f)
        dgrad(im, 0, 0, 8, hh, ramp, stops=st)
    else:
        dgrad(im, 0, 0, 8, hh, ramp)
    return im


def skies(reg):
    reg.add('sky_1', sky([mix('b4', 'b3', 0.25), 'b3', 'b2', 'b1', 'c1'], [0, 0.35, 0.68, 0.9, 1.0]), 'env')
    reg.add('sky_2', sky([mix('b4', 'b3', 0.45), mix('b3', 'b2', 0.4), mix('b2', 'y1', 0.35), mix('y1', 'c1', 0.4), 'y1'],
                         [0, 0.3, 0.62, 0.86, 1.0]), 'env')
    reg.add('sky_3', sky(['v3', 'v2', mix('v1', 'p2', 0.5), 'p2', 'r1', 'y2'], [0, 0.25, 0.5, 0.7, 0.86, 1.0]), 'env')
    reg.add('sky_storm', sky([mix('i5', 'ink', 0.3), 'i5', 'i4', mix('i4', 'i3', 0.5), 'i2', 'i3'],
                             [0, 0.25, 0.55, 0.75, 0.9, 1.0]), 'env')


# ---------------------------------------------------------------- moln och sol
def clouds(reg):
    reg.add('cloud_a', cloud(48, 16, [(10, 11, 8, 5), (20, 7, 9, 7), (31, 8, 8, 6), (40, 11, 7, 5), (25, 12, 16, 4)]), 'env')
    reg.add('cloud_b', cloud(32, 12, [(8, 8, 6, 4), (15, 5, 7, 5), (24, 7, 6, 4), (16, 9, 13, 3)]), 'env')
    reg.add('cloud_c', cloud(24, 10, [(7, 6, 5, 4), (14, 4, 5, 4), (19, 7, 4, 3), (12, 7, 10, 3)]), 'env')
    storm = ('i3', 'i4', mix('i4', 'i5', 0.5), 'i5', mix('i5', 'ink', 0.5))
    reg.add('cloud_storm_a', cloud(64, 22, [(10, 15, 9, 6), (22, 9, 11, 9), (36, 8, 12, 8), (50, 12, 10, 7),
                                            (57, 16, 6, 5), (32, 16, 26, 5)], body=storm), 'env')
    reg.add('cloud_storm_b', cloud(40, 16, [(8, 11, 7, 5), (17, 6, 8, 6), (28, 7, 8, 6), (34, 11, 5, 4),
                                            (20, 12, 16, 4)], body=storm), 'env')


def sun():
    im = new(24, 24)
    cx = cy = 11.5
    # mjuk ring: glest dithrad gul glöd
    for y in range(24):
        for x in range(24):
            d = math.hypot(x - cx, y - cy)
            if 9.0 <= d <= 11.2:
                if bay(x, y) < (0.55 if d < 10 else 0.22):
                    px(im, x, y, 'y1')
            elif 8.0 <= d < 9.0:
                px(im, x, y, 'y1')
    ball(im, cx, cy, 7.4, 7.4, ['c1', 'y1', 'y2', 'y3'], dith=0.7, bias=-0.15)
    return im


# ---------------------------------------------------------------- horisontens öar (kaklas)
def holm(im, cx, by, rx, ry, rnd):
    """Låg grön holme med granitstrand."""
    dome(im, cx, by, rx + 2, max(2, ry * 0.45), GRAN, dith=0.5)
    dome(im, cx - 0.5, by - 1, rx, ry, GREEN, dith=0.7, bias=-0.05)


def isles1(W=160, H=40, near=False):
    big = new(W * 3, H); o = W; by = H - 1
    rnd = random.Random(11)
    if not near:
        holm(big, o + 26, by, 30, 10, rnd)
        holm(big, o + 96, by, 40, 15, rnd)
        holm(big, o + 150, by, 14, 5, rnd)
        holm(big, o + 62, by, 8, 3, rnd)
        # träd på stora holmen
        for x, r in ((78, 4.5), (84, 5.5), (112, 4), (118, 5), (124, 3.5)):
            leafy(big, o + x, by - 11 + abs(x - 96) // 6, r, rnd=rnd)
        for x, r in ((14, 3.5), (36, 4)):
            leafy(big, o + x, by - 7, r)
        # stugor
        cottage(big, o + 90, by - 14, 8, 5, wall=('r3', 'r4'), roof=('i4', 'i5'))
        cottage(big, o + 101, by - 14, 6, 4, wall=('c1', 'c3'), roof=('r4', 'r5'), trim=None, win='b4')
        cottage(big, o + 22, by - 9, 6, 4, wall=('r3', 'r4'), roof=('i4', 'i5'))
        flagpole(big, o + 106, by - 13, 11)
        flagpole(big, o + 31, by - 9, 8)
        im = fold(big, W)
        return haze(im, HAZE, 0.42)
    return im


def isles2(W=160, H=40):
    big = new(W * 3, H); o = W; by = H - 1
    # kala rundade hällar
    rock_profile(big, [o + 4, o + 14, o + 30, o + 44, o + 52], [by, by - 9, by - 12, by - 6, by], by, GRAN, seed=2)
    rock_profile(big, [o + 58, o + 70, o + 84, o + 100, o + 116, o + 126], [by, by - 13, by - 18, by - 16, by - 8, by], by, GRAN, seed=3)
    rock_profile(big, [o + 132, o + 142, o + 152, o + 166], [by, by - 7, by - 6, by], by, GRAN, seed=4)
    # en liten fyr
    lx = o + 88; base = by - 18
    for j in range(12):
        y = base - j
        hw = 2 if j < 6 else 1
        for dx in range(-hw, hw + 1):
            c = 'c1' if dx < hw else 'c3'
            if 3 <= j <= 4 or 8 <= j <= 9:
                c = 'r3' if dx < hw else 'r4'
            px(big, lx + dx, y, c)
    rect(big, lx - 1, base - 14, 3, 2, 'y2')     # lyktan
    hl(big, lx - 2, lx + 2, base - 12, 'i5')
    hl(big, lx - 1, lx + 1, base - 15, 'r4'); px(big, lx, base - 16, 'r4')
    # några tallar
    for x, b, hh in ((26, by - 11, 9), (31, by - 11, 7), (106, by - 15, 10), (111, by - 13, 8), (146, by - 6, 6)):
        pine(big, o + x, b, hh, PINE)
    cottage(big, o + 94, by - 17, 5, 3, wall=('c1', 'c3'), roof=('r4', 'r5'), trim=None, win='b4')
    im = fold(big, W)
    return haze(im, HAZE, 0.42)


def church(im, x, by, w, hh, lit='y2', wall=('c1', 'c3'), roof=('i4', 'i5')):
    """Liten vit kyrka: långhus + torn med spira till vänster."""
    cottage(im, x + 4, by, w, hh, wall=wall, roof=roof, trim=None, win=lit, door=False)
    # tornet
    tw = 4; tx = x
    rect(im, tx, by - hh - 4, tw, hh + 5, wall[0])
    vl(im, tx + tw - 1, by - hh - 4, by, wall[1])
    px(im, tx + 1, by - hh - 2, lit)
    # spira
    sh = 7
    for j in range(sh):
        y = by - hh - 5 - j
        hw = max(0, 2 - j * 2 // sh * 1) if j < 2 else (1 if j < 4 else 0)
        for dx in range(-hw, hw + 1):
            px(im, tx + 1 + dx + (1 if hw == 0 else 0) - (0), y, roof[1] if dx >= 0 and hw else roof[0])
    px(im, tx + 1, by - hh - 5 - sh, 'y3')


def isles3(W=160, H=40):
    big = new(W * 3, H); o = W; by = H - 1
    rock_profile(big, [o + 0, o + 8, o + 18, o + 30, o + 40, o + 48], [by, by - 18, by - 24, by - 20, by - 10, by], by, GRAN_D, seed=5)
    rock_profile(big, [o + 54, o + 64, o + 78, o + 96, o + 110, o + 122], [by, by - 16, by - 22, by - 20, by - 14, by], by, GRAN_D, seed=6)
    rock_profile(big, [o + 128, o + 138, o + 150, o + 162], [by, by - 12, by - 14, by], by, GRAN_D, seed=7)
    # täta tallar
    rnd = random.Random(8)
    for x0, x1, base in ((4, 44, 22), (58, 118, 21), (132, 158, 13)):
        tops = {x: next((y for y in range(H) if big.getpixel((o + x, y))[3]), None) for x in range(x0, x1, 3)}
        for x in range(x0, x1, 3):
            col_top = tops[x]
            if col_top is None:
                continue
            if x0 == 58 and 72 <= x <= 92:
                continue  # plats för kyrkan
            pine(big, o + x, col_top + 2, rnd.randint(7, 12), ('g5', 'g6', 'inkgreen'))
    church(big, o + 74, by - 21, 11, 5, lit='y2')
    cottage(big, o + 96, by - 19, 6, 4, wall=('r4', 'r5'), roof=('i5', 'ink'), trim=None, lit='y2')
    cottage(big, o + 22, by - 22, 5, 4, wall=('r4', 'r5'), roof=('i5', 'ink'), trim=None, lit='y2')
    im = fold(big, W)
    return haze(im, mix('b3', 'v1', 0.4), 0.34, skip=['y2', 'y3'])


# ---------------------------------------------------------------- närmare ö (mittplanet)
def edge(im):
    """Mjuk kontur (mörkblå, lite ljusare än ink) runt silhuetten men inte längs vattenlinjen."""
    lay = im.copy()
    outline(lay, mix('ink', 'b6', 0.35))
    return lay

def boathouse(im, x, by, w, hh, wall=('r3', 'r4'), roof=('i4', 'i5'), lit=None):
    """Båthus på stolpar vid vattnet, med en mörk port mot vattnet."""
    top = by - hh + 1
    rect(im, x, top, w, hh - 2, wall[0])
    vl(im, x + w - 1, top, by - 2, wall[1])
    # stående panel (var 2:a px mörkare streck)
    for xx in range(x + 1, x + w - 1, 2):
        vl(im, xx, top + 1, by - 3, wall[1] if wall[0] != 'c1' else 'c3')
    # port
    pw = max(3, w // 3)
    rect(im, x + (w - pw) // 2, by - 2 - (hh // 2), pw, hh // 2, 'ink')
    # tak
    for j in range(w // 2 + 1):
        hl(im, x - 1 + j, x + w - j, top - 1 - j // 1 if False else top - 1 - j // 2, roof[0])
    hl(im, x - 1, x + w, top - 1, roof[1])
    # stolpar
    for xx in range(x, x + w, 4):
        vl(im, xx, by - 1, by, 'w5')
    if lit:
        px(im, x + 2, top + 1, lit)


def jetty(im, x0, x1, y, by):
    hl(im, x0, x1, y, 'w2'); hl(im, x0, x1, y + 1, 'w4')
    for xx in range(x0 + 1, x1, 5):
        vl(im, xx, y + 2, by, 'w5')


def near1():
    W, H = 200, 56; im = new(W, H); by = H - 1
    rnd = random.Random(21)
    dome(im, 104, by, 92, 9, GRAN, dith=0.5)
    dome(im, 100, by - 2, 84, 24, GREEN, dith=0.7, bias=-0.06)
    dome(im, 150, by - 2, 34, 15, GREEN, dith=0.7, bias=0.02)
    # träd i bakkant
    for x, r, yy in ((40, 6, 14), (52, 7.5, 21), (64, 6, 25), (118, 6.5, 24), (130, 8, 21), (143, 6, 17), (160, 5, 13), (28, 5, 8)):
        leafy(im, x, by - yy, r, th=2)
    # stugor
    cottage(im, 74, by - 24, 14, 8, wall=('r3', 'r4'), roof=('i4', 'i5'))
    cottage(im, 94, by - 25, 10, 7, wall=('c1', 'c3'), roof=('r4', 'r5'), trim=None, win='b4')
    flagpole(im, 110, by - 25, 19)
    # båthus och brygga vid vattnet
    boathouse(im, 160, by - 1, 16, 12)
    jetty(im, 176, 196, by - 5, by)
    jetty(im, 6, 24, by - 4, by)
    # syrénbuske
    clump(im, 68, by - 26, 3.5, ['p2', 'p3', 'g4', 'g5'])
    return haze(edge(im), HAZE, 0.2)


def near2():
    W, H = 200, 56; im = new(W, H); by = H - 1
    rock_profile(im, [6, 22, 44, 70, 92, 112, 136, 160, 182, 196], [by, by - 10, by - 16, by - 22, by - 26, by - 24, by - 16, by - 12, by - 6, by], by, GRAN, seed=31)
    # fyren
    lx = 96; base = by - 25
    for j in range(22):
        y = base - j
        hw = 3 if j < 8 else (2 if j < 16 else 1)
        for dx in range(-hw, hw + 1):
            c = 'c1' if dx < hw else 'c3'
            if dx == -hw:
                c = 'white'
            if 5 <= j <= 7 or 13 <= j <= 15:
                c = 'r3' if dx < hw else 'r4'
            px(im, lx + dx, y, c)
    px(im, lx, base - 6, 'ink'); px(im, lx, base - 11, 'ink')
    hl(im, lx - 3, lx + 3, base - 22, 'i5')
    rect(im, lx - 2, base - 26, 5, 4, 'y2'); vl(im, lx - 2, base - 26, base - 23, 'y1'); vl(im, lx + 2, base - 26, base - 23, 'y4')
    for j in range(3):
        hl(im, lx - 3 + j, lx + 3 - j, base - 27 - j, 'r4' if j else 'r5')
    px(im, lx, base - 30, 'i5')
    # vaktstuga
    cottage(im, 106, by - 23, 10, 6, wall=('c1', 'c3'), roof=('r4', 'r5'), trim=None, win='b4')
    # tallar
    tops = {x: next(y for y in range(H) if im.getpixel((x, y))[3]) for x in (40, 46, 54, 130, 138, 166)}
    for x, hh in ((40, 13), (46, 10), (54, 15), (130, 12), (138, 9), (166, 8)):
        top = tops[x]
        pine(im, x, top + 2, hh, PINE)
    boathouse(im, 150, by - 1, 14, 10, wall=('s2', 's3'), roof=('r4', 'r5'))
    jetty(im, 164, 194, by - 5, by)
    return haze(edge(im), HAZE, 0.2)


def near3():
    W, H = 200, 56; im = new(W, H); by = H - 1
    rock_profile(im, [4, 16, 34, 54, 76, 100, 126, 150, 172, 196], [by, by - 20, by - 32, by - 36, by - 30, by - 28, by - 34, by - 24, by - 12, by], by, GRAN_D, seed=41)
    rnd = random.Random(42)
    tops = {x: next((y for y in range(H) if im.getpixel((x, y))[3]), None) for x in range(10, 190, 3)}
    for x in range(10, 190, 3):
        if 80 <= x <= 104:
            continue
        top = tops[x]
        if top is None or top > by - 6:
            continue
        pine(im, x, top + 2, rnd.randint(9, 16), ('g5', 'g6', 'inkgreen'))
    church(im, 82, by - 29, 16, 7, lit='y2')
    cottage(im, 104, by - 28, 9, 5, wall=('r4', 'r5'), roof=('i5', 'ink'), trim=None, lit='y2')
    boathouse(im, 166, by - 1, 16, 11, wall=('r4', 'r5'), roof=('i5', 'ink'), lit='y2')
    jetty(im, 150, 166, by - 5, by)
    return haze(edge(im), mix('b3', 'v1', 0.4), 0.16, skip=['y2', 'y3'])


# ---------------------------------------------------------------- vatten: vågkrön, glitter, skum
def wave_tile():
    W, H = 32, 6; frames = []
    for f in range(4):
        im = new(W, H)
        for x in range(W):
            a = math.tau * x / W
            # stort krön (stilla, gungar lite) + små bubblor som vandrar 2 px per ruta
            crest = 1.6 + 0.9 * math.sin(a + f * math.pi / 2) * 0.35 + 0.8 * math.sin(2 * a + 0.7)
            top = int(round(crest))
            for y in range(top, H):
                d = y - top
                if d == 0:
                    c = 'c1'
                elif d == 1:
                    c = 'b1' if (x + 2 * f) % 8 not in (5, 6) else 'b2'
                elif d == 2:
                    c = 'b2' if (x - 2 * f) % 8 in (0, 1, 2, 4) else 'b3'
                elif d == 3:
                    c = 'b3' if (x + 2 * f) % 8 in (1, 2, 3) else 'b4'
                else:
                    c = 'b4'
                px(im, x, y, c)
            # skumflingor under krönet
        for x in range(W):
            if (x - 2 * f) % 16 == 3:
                px(im, x, 5, 'b3')
            if (x + 2 * f) % 16 == 11:
                px(im, x, 4, 'b2')
        frames.append(im)
    return frames


def glint():
    fr = []
    G = [
        ["...", ],
    ]
    shapes = [
        [(3, 1, 'y1')],
        [(3, 1, 'white'), (2, 1, 'c1'), (4, 1, 'c1')],
        [(3, 1, 'white'), (2, 1, 'white'), (4, 1, 'white'), (1, 1, 'y1'), (5, 1, 'y1'), (0, 1, 'b1'), (6, 1, 'b1'), (3, 0, 'c1'), (3, 2, 'c1')],
        [(3, 1, 'c1'), (2, 1, 'y1'), (4, 1, 'y1'), (1, 1, 'b1'), (5, 1, 'b1')],
    ]
    for s in shapes:
        im = new(7, 3)
        for x, y, c in s:
            px(im, x, y, c)
        fr.append(im)
    return fr


def foam():
    """Skumtofs runt skrovet: bubblig klump som kurrar."""
    fr = []
    sets = [
        [(3, 3, 2.6, 1.8), (7, 2.5, 2.8, 2.0), (10, 3.5, 1.6, 1.3), (1, 3.6, 1.3, 1.1)],
        [(3, 2.6, 2.8, 2.0), (7, 3.2, 2.4, 1.6), (10, 2.8, 1.8, 1.5), (1, 3.8, 1.2, 1.0)],
        [(2.6, 3.2, 2.4, 1.7), (6.5, 2.4, 3.0, 2.1), (10.3, 3.4, 1.6, 1.4)],
        [(3.4, 2.8, 2.6, 1.9), (7.4, 3.0, 2.6, 1.8), (10, 3.0, 1.9, 1.6), (0.8, 3.4, 1.2, 1.2)],
    ]
    for blobs in sets:
        m = new(12, 5)
        for (cx, cy, rx, ry) in blobs:
            ell(m, cx, cy, rx, ry, 'c1')
        im = new(12, 5); p = m.load()
        for y in range(5):
            for x in range(12):
                if not p[x, y][3]:
                    continue
                up = y > 0 and p[x, y - 1][3]
                dn = y < 4 and p[x, y + 1][3]
                c = 'white' if not up else ('b2' if not dn or y == 4 else 'c1')
                if up and dn and bay(x, y) > 0.8:
                    c = 'b1'
                px(im, x, y, c)
        fr.append(im)
    return fr


# ---------------------------------------------------------------- storm: regn och blixt
def rain():
    W, H = 32, 64
    big = new(W * 3, H * 3)
    rnd = random.Random(5)
    drops = []
    for i in range(26):
        drops.append((rnd.randint(0, W - 1), rnd.randint(0, H - 1), rnd.randint(5, 10), rnd.random() < 0.35))
    for (x, y, L, bright) in drops:
        for k in range(3):
            for j in range(3):
                bx = W + x + (k - 1) * W; byy = H + y + (j - 1) * H
                for t in range(L):
                    yy = byy + t; xx = bx - t // 3     # snett av vinden
                    c = A('b1', 150) if bright else A('i1', 105)
                    if t == L - 1 and bright:
                        c = A('white', 190)
                    if 0 <= xx < big.width and 0 <= yy < big.height:
                        big.putpixel((xx, yy), c)
    out = new(W, H)
    src = big.load()
    # vik: ta mittrutan (alla kopior är redan ritade in i den)
    return big.crop((W, H, 2 * W, 2 * H))


def bolt_path(seed, x0=12, y0=0, y1=79, jag=4):
    rnd = random.Random(seed)
    pts = [(x0, y0)]
    y = y0; x = x0
    while y < y1:
        y += rnd.randint(6, 11)
        x += rnd.choice([-1, 1]) * rnd.randint(2, jag)
        x = max(4, min(19, x))
        pts.append((x, min(y, y1)))
    return pts


def lightning():
    main = bolt_path(3)
    branch = [main[3], (main[3][0] + 5, main[3][1] + 7), (main[3][0] + 4, main[3][1] + 15), (main[3][0] + 8, main[3][1] + 22)]
    branch2 = [main[5], (main[5][0] - 5, main[5][1] + 6), (main[5][0] - 7, main[5][1] + 13)]
    fr = []
    for f in range(3):
        im = new(24, 80)
        core = 'white' if f < 2 else 'y1'
        glow = 'y2' if f < 2 else 'y3'
        lay = new(24, 80)
        def stroke(pts, w):
            for a, b in zip(pts, pts[1:]):
                line(lay, a[0], a[1], b[0], b[1], core, w)
        stroke(main, 2 if f == 0 else 1)
        if f in (0, 1):
            stroke(branch, 1)
        if f == 0:
            stroke(branch2, 1)
        if f == 2:
            # efterglöd: bara övre delen kvar
            for y in range(50, 80):
                for x in range(24):
                    lay.putpixel((x, y), CLEAR)
        outline(lay, glow)
        im.alpha_composite(lay)
        fr.append(im)
    return fr


# ---------------------------------------------------------------- bygg
def build(reg):
    skies(reg)
    clouds(reg)
    reg.add('sun', sun(), 'env')
    reg.add('isles_1', isles1(), 'env')
    reg.add('isles_2', isles2(), 'env')
    reg.add('isles_3', isles3(), 'env')
    reg.add('isles_near_1', near1(), 'env')
    reg.add('isles_near_2', near2(), 'env')
    reg.add('isles_near_3', near3(), 'env')
    reg.add('wave_tile', strip(wave_tile()), 'env', frames=4, fps=6)
    reg.add('glint', strip(glint()), 'env', frames=4, fps=8)
    reg.add('foam', strip(foam()), 'env', frames=4, fps=8)
    reg.add('rain', rain(), 'env')
    reg.sprites['rain']['tile'] = True
    for n in ('sky_1', 'sky_2', 'sky_3', 'sky_storm', 'isles_1', 'isles_2', 'isles_3', 'wave_tile'):
        reg.sprites[n]['tile'] = True
    reg.add('lightning', strip(lightning()), 'env', frames=3, fps=12)


def scene(reg, sky_name, isles, near, clouds_=('cloud_a', 'cloud_b', 'cloud_c'), W=240, H=300, hor=200):
    """Provscen för granskning: himmel kaklad, moln, öar två varv, närö, vatten."""
    im = new(W, H)
    s = reg.images[sky_name]
    for x in range(0, W, 8):
        im.alpha_composite(s, (x, hor - 260 if hor < 260 else 0))
    for i, c in enumerate(clouds_):
        paste(im, reg.images[c], 20 + i * 70, 40 + (i % 2) * 30)
    if sky_name != 'sky_storm':
        paste(im, reg.images['sun'], 180, 20)
    isl = reg.images[isles]
    for x in range(-40, W, 160):
        paste(im, isl, x, hor - 40)
    paste(im, reg.images[near], 30, hor - 56 + 4)
    # vatten
    for y in range(hor, H):
        t = (y - hor) / (H - hor)
        c = ['b4', 'b5', 'b6', 'b7', 'b8'][min(4, int(t * 5))]
        hl(im, 0, W - 1, y, c)
    wt = reg.images['wave_tile'].crop((0, 0, 32, 6))
    for x in range(0, W, 32):
        paste(im, wt, x, hor - 2)
    return im


def previews(reg):
    names = ['sky_1', 'sky_2', 'sky_3', 'sky_storm']
    preview('a_env_sky', [reg.images[n].crop((0, 0, 8, 260)).resize((24, 260), Image.NEAREST) for n in names], scale=2, cols=4)
    preview('a_env_clouds', [reg.images[n] for n in ('cloud_a', 'cloud_b', 'cloud_c', 'cloud_storm_a', 'cloud_storm_b', 'sun')], scale=5, cols=3)
    tiled = []
    for n in ('isles_1', 'isles_2', 'isles_3'):
        t = new(320, 40); paste(t, reg.images[n], 0, 0); paste(t, reg.images[n], 160, 0); tiled.append(t)
    preview('a_env_isles', tiled, scale=3, cols=1, bg='#c4e6f3')
    preview('a_env_near', [reg.images[n] for n in ('isles_near_1', 'isles_near_2', 'isles_near_3')], scale=3, cols=1, bg='#c4e6f3')
    preview('a_env_fx', [reg.images[n] for n in ('wave_tile', 'glint', 'foam')], scale=6, cols=1, bg='#3a7bb8')
    preview('a_env_storm', [reg.images['rain'], reg.images['lightning']], scale=4, cols=2, bg='#4f5d73')
    sc = [scene(reg, 'sky_1', 'isles_1', 'isles_near_1'), scene(reg, 'sky_2', 'isles_2', 'isles_near_2'),
          scene(reg, 'sky_3', 'isles_3', 'isles_near_3'),
          scene(reg, 'sky_storm', 'isles_3', 'isles_near_3', clouds_=('cloud_storm_a', 'cloud_storm_b', 'cloud_storm_a'))]
    preview('a_env_scenes', sc, scale=2, cols=4)
    wt = reg.images['wave_tile']
    gif('wave_tile', [t.crop((0, 0, 32, 6)) for t in [wt.crop((i * 32, 0, i * 32 + 32, 6)) for i in range(4)]], scale=6, ms=160, bg='#5aa3d4')
    gif('glint', frames_of(reg.images['glint'], 7), scale=8, ms=120, bg='#3a7bb8')
    gif('foam', frames_of(reg.images['foam'], 12), scale=8, ms=120, bg='#5aa3d4')
    gif('lightning', frames_of(reg.images['lightning'], 24), scale=4, ms=90, bg='#333e52')
