# -*- coding: utf-8 -*-
"""A4 – varvet (assets/yard/): bakgrund med slip, skjul, bockkran, plank, tunnor och en sovande katt."""
from shapes import *

GY = 134          # slipens yta (stöttorna ställs här, båten vilar på dem)
WATER = 141       # vattenytan nere till höger


def barrel(im, x, by, w=12, hh=15):
    lay = new(im.width, im.height)
    top = by - hh + 1
    for j in range(hh):
        y = top + j
        bulge = math.sin(math.pi * (j + 0.5) / hh) * 1.2
        x0 = int(round(x - bulge)); x1 = int(round(x + w - 1 + bulge))
        for xx in range(x0, x1 + 1):
            u = (xx - x0) / max(1, x1 - x0)
            k = 0 if u < 0.2 else (1 if u < 0.55 else (2 if u < 0.85 else 3))
            px(lay, xx, y, ['w1', 'w2', 'w3', 'w4'][k])
        if j in (2, hh - 3):
            hl(lay, x0, x1, y, 'i4'); px(lay, x0 + 1, y, 'i2')
    # locket (ellips-kant)
    hl(lay, x, x + w - 1, top, 'w3'); hl(lay, x + 1, x + w - 2, top, 'w4')
    outline(lay, 'inkwarm')
    im.alpha_composite(lay)
    return top


def sleeping_cat(im, x, by):
    """Hoprullad orange katt som sover på tunnan, huvudet till vänster. x = vänsterkant, by = raden den ligger på."""
    lay = new(im.width, im.height)
    grid(lay, x, by - 8, [
        '.a..a.........',
        'aba.ba........',
        'abbbba.aaaaa..',
        'abeebbaabcbbba',
        'abbbbbbbbcbbcb',
        '.dbbbbbcbbbcbb',
        '.ddbbbbbbbbbbb',
        '..ttttttttttb.'], {'a': 'y3', 'b': 'y4', 'c': 'w3', 'd': 'c1', 'e': 'inkwarm', 't': 'w3'})
    px(lay, x + 2, by - 4, 'p2')
    outline(lay, 'inkwarm')
    im.alpha_composite(lay)


def plank_pile(im, x, by, w, rows, seed=1):
    lay = new(im.width, im.height)
    rnd = random.Random(seed)
    y = by
    for r in range(rows):
        off = rnd.randint(-3, 3)
        x0 = x + off + r; x1 = x + w - 1 + off - rnd.randint(0, 4)
        hl(lay, x0, x1, y - 1, 'w1'); hl(lay, x0, x1, y, 'w3')
        px(lay, x1, y - 1, 'w4'); px(lay, x1, y, 'w5')
        # strö (mellanläggslister)
        if r % 2 == 1:
            for sx in (x0 + 2, x1 - 3):
                px(lay, sx, y + 1, 'w5') if False else None
        y -= 2
        if r % 3 == 2:
            for sx in (x0 + 3, (x0 + x1) // 2, x1 - 4):
                px(lay, sx, y, 'w5')
            y -= 1
    outline(lay, 'inkwarm')
    im.alpha_composite(lay)


def shed(im):
    """Rött verkstadsskjul till vänster med öppen port, verktyg på bakväggen och en lampa."""
    lay = new(im.width, im.height)
    L, R = 0, 46
    eave = 64; peak = 40
    # gavel
    for y in range(peak, GY + 1):
        if y < eave:
            t = (y - peak) / (eave - peak)
            hw = t * (R - L + 2) / 2
            x0 = int(round((L + R) / 2 - hw)); x1 = int(round((L + R) / 2 + hw))
        else:
            x0, x1 = L, R
        for x in range(max(L, x0), min(R, x1) + 1):
            c = 'r3' if (x - L) % 3 else 'r4'
            if x >= R - 3:
                c = 'r4' if (x - L) % 3 else 'r5'
            px(lay, x, y, c)
    # vindskivor och knutar
    for y in range(peak - 1, eave + 1):
        t = (y - peak + 1) / (eave - peak + 1)
        hw = t * (R - L + 8) / 2
        x0 = int(round((L + R) / 2 - hw)); x1 = int(round((L + R) / 2 + hw))
        px(lay, x0, y, 'c2'); px(lay, x0 + 1, y, 'c1'); px(lay, x1, y, 'c3'); px(lay, x1 - 1, y, 'c2')
    vl(lay, R, eave, GY, 'c3'); vl(lay, R - 1, eave, GY, 'c2')
    # vindsglugg
    rect(lay, 19, 48, 9, 8, 'c2'); rect(lay, 20, 49, 7, 6, 'b3'); hl(lay, 20, 26, 51, 'c2'); vl(lay, 23, 49, 54, 'c2'); px(lay, 20, 49, 'b1')
    # öppen port: mörkt inre med bakvägg, verktyg och lampa
    dx0, dx1, dy0 = 8, 38, 78
    rect(lay, dx0, dy0, dx1 - dx0 + 1, GY - dy0 + 1, 'c2')
    rect(lay, dx0 + 2, dy0 + 2, dx1 - dx0 - 3, GY - dy0 - 1, 'w6')
    for x in range(dx0 + 2, dx1 - 1):
        if x % 4 == 0:
            vl(lay, x, dy0 + 2, GY - 1, 'w5')
    # lampan i taket och ljuskägla (lite ljusare bakvägg)
    vl(lay, 23, dy0 + 2, dy0 + 5, 'n2'); hl(lay, 21, 25, dy0 + 6, 'i4'); hl(lay, 22, 24, dy0 + 7, 'y2')
    # verktyg på väggen: såg, hammare, skiftnyckel, hoprullad slang, sågbock
    tools_y = dy0 + 10
    # såg: handtag till vänster, bladet smalnar mot spetsen, tänder nedåt
    grid(lay, 11, tools_y, [
        'hhh........',
        'h.haaaaaaaa',
        'hhhaaaaaaa.',
        'hh.aaaaaa..',
        '...tttttt..'], {'h': 'w2', 'a': 'i1', 't': 'i3'})
    for i in range(6):
        if i % 2 == 0:
            px(lay, 14 + i, tools_y + 4, CLEAR) if False else px(lay, 14 + i, tools_y + 4, 'w6')
    # hammare
    grid(lay, 25, tools_y - 1, [
        'iiii',
        'iiii',
        '.w..',
        '.w..',
        '.w..',
        '.w..',
        '.w..'], {'i': 'i3', 'w': 'w2'})
    # skiftnyckel
    grid(lay, 31, tools_y - 1, [
        'a.a',
        'aaa',
        '.a.',
        '.a.',
        '.a.',
        '.a.',
        'aaa'], {'a': 'i2'})
    # arbetsbänk med skruvstycke
    hl(lay, dx0 + 2, dx1 - 2, GY - 14, 'w2'); hl(lay, dx0 + 2, dx1 - 2, GY - 13, 'w4')
    for x in (dx0 + 4, dx1 - 4):
        vl(lay, x, GY - 12, GY, 'w4')
    rect(lay, 14, GY - 17, 4, 3, 'i3'); px(lay, 14, GY - 17, 'i1')
    # burk och trasa på bänken
    rect(lay, 28, GY - 17, 3, 3, 'b4'); px(lay, 28, GY - 17, 'b2')
    # taket (tjärpapp) syns som tjock kant
    outline(lay, 'inkwarm')
    im.alpha_composite(lay)


def gantry(im):
    """Liten bockkran av blåmålat stål till höger: A-bock + utliggare med kättingtalja."""
    lay = new(im.width, im.height)
    B = ['b4', 'b5', 'b6']
    # A-bocken
    line(lay, 186, GY, 191, 58, B[1], 2)
    line(lay, 199, GY, 194, 58, B[2], 2)
    line(lay, 188, 104, 197, 104, B[1])
    line(lay, 189, 84, 196, 84, B[1])
    line(lay, 188, 104, 196, 84, B[2]); line(lay, 189, 84, 195, 64, B[2])
    # bommen
    rect(lay, 146, 54, 54, 4, B[1]); hl(lay, 146, 199, 54, B[0]); hl(lay, 146, 199, 57, B[2])
    for x in range(150, 199, 6):
        px(lay, x, 55, 'b6')
    # stag
    line(lay, 160, 58, 186, 76, B[2])
    # talja och kätting
    rect(lay, 154, 58, 6, 3, 'i3'); hl(lay, 154, 159, 58, 'i2')
    for y in range(61, 70):
        px(lay, 157 if y % 2 else 156, y, 'i2')
    grid(lay, 154, 70, [
        '.aa.',
        'a..a',
        '...a',
        '..a.'], {'a': 'i3'})
    outline(lay, 'ink')
    im.alpha_composite(lay)


def slip_and_ground(im):
    # bakgrund: havet bakom med avlägsna holmar (diset), sedan stranden
    far = new(im.width, im.height)
    for y in range(104, GY + 1):
        t = (y - 104) / (GY - 104)
        c = 'b3' if t < 0.35 else ('b4' if t < 0.8 else 'b4')
        hl(far, 0, 199, y, c)
    for x in range(0, 200):
        if (x // 3) % 4 == 0:
            px(far, x, 106 + (x // 13) % 3, 'b2')
        if (x // 5) % 5 == 1:
            px(far, x, 114 + (x // 17) % 4, 'b2')
    dome(far, 92, 104, 40, 9, ['g2', 'g3', 'g4', 'g5'])
    dome(far, 150, 104, 26, 6, ['g2', 'g3', 'g4', 'g5'])
    for x, r in ((70, 3.5), (78, 4.5), (100, 4), (108, 3)):
        leafy(far, x, 104 - 7 + abs(x - 92) // 6, r, th=1)
    cottage(far, 86, 96, 6, 4)
    haze(far, 'b2', 0.4)
    im.alpha_composite(far)
    # bortre strandkant med gräs (bakom slipen)
    lay = new(im.width, im.height)
    for x in range(0, 200):
        top = GY - 6 - int(2 * math.sin(x * 0.07) + 1.5 * math.sin(x * 0.19 + 1))
        if x > 168:
            top = max(top, GY - 2 + (x - 168) // 4)
        for y in range(top, GY + 1):
            c = 'g3' if y - top < 2 else ('g4' if y - top < 4 else 's3')
            px(lay, x, y, c)
        if x % 4 == 0:
            px(lay, x, top - 1, 'g2')
    outline(lay, 'inkgreen')
    im.alpha_composite(lay)
    # vatten nere till höger
    wat = new(im.width, im.height)
    for y in range(WATER, 150):
        for x in range(150, 200):
            c = 'b4' if y < WATER + 3 else 'b5'
            px(wat, x, y, c)
    for x in range(150, 200):
        if x % 6 in (0, 1, 2):
            px(wat, x, WATER, 'b2')
    im.alpha_composite(wat)
    # slipen: syll av trä, två räler, sluttar ner i vattnet till höger
    sl = new(im.width, im.height)
    def sy(x):
        return GY if x < 162 else GY + (x - 162) * 0.42
    for x in range(44, 200):
        y = int(round(sy(x)))
        hl(sl, x, x, y, 'i2'); px(sl, x, y + 1, 'i4')               # räl
        if x % 7 == 0:
            rect(sl, x - 1, y + 2, 4, 2, 'w3'); px(sl, x - 1, y + 2, 'w2')   # sliprar
        px(sl, x, y + 2, 'w5') if x % 7 not in (6, 0, 1, 2) else None
    # mark under: grus och stenkant
    for x in range(0, 200):
        y0 = int(round(sy(x))) + 4 if x >= 44 else GY + 1
        for y in range(y0, 150):
            if x >= 150 and y >= WATER and x > 160:
                continue
            c = 's3' if (x * 7 + y * 3) % 9 else 's4'
            if y == y0:
                c = 's2'
            if (x * 13 + y * 5) % 23 == 0:
                c = 's1'
            px(sl, x, y, c)
    outline(sl, 'ink')
    im.alpha_composite(sl)
    underwater_tint(im, WATER + 1)


def underwater_tint(im, y0):
    p = im.load(); cc = col('b5')
    for y in range(y0, im.height):
        for x in range(160, im.width):
            r, g, b, a = p[x, y]
            if a and (r, g, b) not in (col('b4')[:3], col('b5')[:3], col('b2')[:3]):
                p[x, y] = (int(r + (cc[0] - r) * 0.5), int(g + (cc[1] - g) * 0.5), int(b + (cc[2] - b) * 0.5), 255)


def yard_bg():
    W, H = 200, 150
    im = new(W, H)
    # träd bakom skjulet
    trees = new(W, H)
    for x, r, by in ((6, 9, 92), (22, 11, 84), (42, 8, 94)):
        leafy(trees, x, by, r, ramp=('g2', 'g3', 'g4', 'g5'), th=10)
    outline(trees, 'inkgreen')
    slip_and_ground(im)
    im.alpha_composite(trees)
    shed(im)
    gantry(im)
    # tunnor med katten framför skjulets hörn
    t1 = barrel(im, 34, GY, 11, 15)
    barrel(im, 45, GY + 1, 10, 13)
    sleeping_cat(im, 33, t1 - 1)
    # plankhögar
    plank_pile(im, 2, 147, 40, 6, seed=3)
    plank_pile(im, 172, GY - 1, 26, 4, seed=5)
    # verktygslåda och en hink nere vid slipen
    box = new(W, H)
    rect(box, 52, 143, 10, 5, 'r3'); hl(box, 52, 61, 143, 'r2'); hl(box, 55, 58, 141, 'i3'); px(box, 55, 142, 'i3'); px(box, 58, 142, 'i3')
    hl(box, 52, 61, 147, 'r4')
    outline(box, 'ink')
    im.alpha_composite(box)
    return im


def blocks():
    W, H = 24, 10
    lay = new(W, H)
    # överst ett långt underlag (lite kilformat), under två korslagda stöttor
    rect(lay, 1, 1, 22, 2, 'w2'); hl(lay, 1, 22, 1, 'w1'); hl(lay, 1, 22, 2, 'w3')
    for x0 in (2, 15):
        rect(lay, x0, 3, 7, 3, 'w3'); hl(lay, x0, x0 + 6, 3, 'w2'); hl(lay, x0, x0 + 6, 5, 'w4')
        px(lay, x0 + 3, 4, 'w5')                  # ändträ
    rect(lay, 1, 6, 22, 3, 'w3'); hl(lay, 1, 22, 6, 'w2'); hl(lay, 1, 22, 8, 'w4')
    for x in (4, 11, 18):
        px(lay, x, 7, 'w4')
    outline(lay, 'inkwarm')
    return lay


def sparks():
    fr = []
    pats = [
        [(4, 4, 'white'), (3, 4, 'y1'), (5, 4, 'y1'), (4, 3, 'y1'), (4, 5, 'y1')],
        [(4, 4, 'white'), (3, 3, 'y1'), (5, 5, 'y1'), (5, 3, 'y1'), (3, 5, 'y1'), (2, 2, 'y2'), (6, 6, 'y2'), (6, 2, 'y2'), (1, 4, 'y2'), (7, 4, 'y3')],
        [(4, 4, 'y1'), (1, 1, 'y2'), (7, 2, 'y2'), (6, 7, 'y3'), (1, 6, 'y3'), (4, 0, 'y2'), (0, 4, 'r1')],
        [(0, 0, 'y3'), (7, 1, 'r1'), (7, 7, 'r2'), (0, 7, 'r1')],
    ]
    for pt in pats:
        im = new(8, 8)
        for x, y, c in pt:
            px(im, x, y, c)
        fr.append(im)
    return fr


def scaffold():
    W, H = 40, 48
    lay = new(W, H)
    # stolpar
    for x in (2, 19, 36):
        vl(lay, x, 0, H - 1, 'w3'); vl(lay, x + 1, 0, H - 1, 'w4')
    # tvärslåer och plattformar av plank
    for y in (14, 32):
        rect(lay, 0, y, W, 2, 'w2'); hl(lay, 0, W - 1, y, 'w1'); hl(lay, 0, W - 1, y + 2, 'w4')
        for x in range(4, W, 9):
            px(lay, x, y + 1, 'w3')
    hl(lay, 1, 38, 1, 'w3')
    # diagonalstag
    line(lay, 4, 30, 18, 17, 'w4'); line(lay, 21, 46, 35, 35, 'w4'); line(lay, 21, 12, 35, 3, 'w4')
    # stege
    for y in range(17, 47):
        px(lay, 26, y, 'w2'); px(lay, 30, y, 'w2')
        if y % 3 == 0 and y not in (32, 33, 34):
            hl(lay, 27, 29, y, 'w3')
    # fotplattor
    for x in (2, 19, 36):
        hl(lay, x - 1, x + 2, H - 1, 'w5')
    outline(lay, 'inkwarm')
    return lay


def build(reg):
    reg.add('yard_bg', yard_bg(), 'yard')
    reg.sprites['yard_bg']['ground'] = GY
    reg.add('yard_blocks', blocks(), 'yard')
    reg.add('yard_spark', strip(sparks()), 'yard', frames=4, fps=12)
    reg.add('yard_scaffold', scaffold(), 'yard')


def previews(reg):
    im = new(200, 150)
    s = reg.images['sky_1']
    for x in range(0, 200, 8):
        im.alpha_composite(s, (x, -80))
    im.alpha_composite(reg.images['yard_bg'])
    plain = im.copy()
    # markera den tomma mitten (50–180, 70–125) på en kopia
    mark = im.copy()
    for x in range(50, 181):
        if x % 2 == 0:
            px(mark, x, 70, 'r3'); px(mark, x, 125, 'r3')
    for y in range(70, 126):
        if y % 2 == 0:
            px(mark, 50, y, 'r3'); px(mark, 180, y, 'r3')
    # båtsilhuett och stöttor som prov
    paste(plain, reg.images['yard_blocks'], 80, GY - 10)
    paste(plain, reg.images['yard_blocks'], 130, GY - 10)
    rect(plain, 72, 100, 92, 24, 'r3'); rect(plain, 120, 84, 20, 16, 'c2')
    paste(plain, reg.images['yard_scaffold'], 112, GY - 10 - 48 + 4)
    paste(plain, reg.images['yard_spark'].crop((8, 0, 16, 8)), 138, 96)
    sheet = new(410, 150)
    sheet.alpha_composite(mark, (0, 0)); sheet.alpha_composite(plain, (210, 0))
    save_prev('a_yard', sheet, scale=3)
    preview('a_yard_parts', [reg.images['yard_blocks'], reg.images['yard_spark'], reg.images['yard_scaffold']], scale=6, cols=3)
    gif('yard_spark', frames_of(reg.images['yard_spark'], 8), scale=10, ms=80, bg='#333e52')
