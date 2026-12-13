# -*- coding: utf-8 -*-
"""A2 – hamnen och kranen (assets/harbor/)."""
from shapes import *

YEL = ['y1', 'y2', 'y3', 'y4', 'y5']
UNDER = mix('b5', 'inkgreen', 0.35)       # färgen sten/trä tonas mot under vattnet


def underwater(im, y0, t=0.5, c=UNDER):
    """Tona allt under rad y0 mot vattnets blågröna (det ligger under ytan)."""
    p = im.load(); cc = col(c)
    for y in range(y0, im.height):
        for x in range(im.width):
            r, g, b, a = p[x, y]
            if a:
                p[x, y] = (int(r + (cc[0] - r) * t), int(g + (cc[1] - g) * t), int(b + (cc[2] - b) * t), 255)


def stone_wall(im, x0, y0, x1, y1, ramp=('s1', 's2', 's3', 's4', 's5'), rowh=(8, 9, 8, 10, 9, 8, 9, 10), seed=1):
    """Kajmur av huggna granitblock i förband. Ljus kant upptill/vänster, mörk fog nedtill/höger."""
    rnd = random.Random(seed)
    y = y0; r = 0
    while y <= y1:
        hgt = rowh[r % len(rowh)]
        off = (r % 2) * 7 + rnd.randint(-2, 2)
        x = x0 - 14 + off
        while x <= x1:
            w = rnd.randint(11, 18)
            bx0 = max(x0, x); bx1 = min(x1, x + w - 1)
            by0 = y; by1 = min(y1, y + hgt - 1)
            tone = rnd.choice([0, 0, 1])
            for yy in range(by0, by1 + 1):
                for xx in range(bx0, bx1 + 1):
                    if yy == by1 or xx == bx1:
                        c = ramp[4] if yy == by1 else ramp[3]        # fog
                    elif yy == by0 or xx == bx0:
                        c = ramp[0 + tone]                             # ljus kant
                    elif yy == by1 - 1 or xx == bx1 - 1:
                        c = ramp[2 + (1 if tone and bay(xx, yy) > 0.5 else 0)]
                    else:
                        c = ramp[1 + tone] if bay(xx * 3 + r, yy) > 0.12 else ramp[2]
                    px(im, xx, yy, c)
            # avslagna hörn
            px(im, bx0, by0, ramp[1 + tone])
            x += w
        y += hgt; r += 1


def tire(im, x, y, w=7, hh=11):
    """Gammalt bildäck som fender, hänger lodrätt sett från sidan."""
    lay = new(im.width, im.height)
    ball(lay, x + w / 2 - 0.5, y + hh / 2 - 0.5, w / 2, hh / 2, ['n1', 'n1', 'n2', 'n3'], dith=0.6)
    # mönster: tvärgående räfflor
    for yy in range(y + 2, y + hh - 1, 2):
        px(lay, x + w // 2, yy, 'n3')
        px(lay, x + w // 2 + 1, yy, 'n3')
    px(lay, x + 1, y + 2, 'i3'); px(lay, x + 1, y + 3, 'i4')
    outline(lay, 'ink')
    im.alpha_composite(lay)


def coil(im, cx, by, r=5):
    """Hoprullad tross (hampa) på däck sedd från sidan: tre varv staplade, tvinnade, med en lös ända."""
    lay = new(im.width, im.height)
    w = 2 * r + 1; x0 = int(cx - r)
    for k, y in enumerate((by - 1, by - 3, by - 5)):
        inset = k
        for x in range(x0 + inset, x0 + w - inset):
            px(lay, x, y, 'c3'); px(lay, x, y - 1, 'c3')
            # tvinning: snedstreck
            if (x + y) % 3 == 0:
                px(lay, x, y, 'c4')
            if (x + y) % 3 == 1:
                px(lay, x, y - 1, 'c2')
        px(lay, x0 + inset, y, 'c4'); px(lay, x0 + w - inset - 1, y - 1, 'c5'); px(lay, x0 + w - inset - 1, y, 'c5')
    # hålet i mitten syns som en mörk springa överst
    hl(lay, int(cx) - 1, int(cx) + 1, by - 6, 'c5')
    # lös ända som ringlar ut på däcket
    for i, (dx, dy) in enumerate(((r + 1, 0), (r + 2, 0), (r + 3, 0), (r + 4, -1))):
        px(lay, int(cx) + dx, by + dy, 'c3' if i % 2 == 0 else 'c4')
    outline(lay, 'inkwarm')
    im.alpha_composite(lay)


def bollard_img():
    im = new(8, 8)
    lay = new(8, 8)
    grid(lay, 0, 0, [
        '........',
        '..abbc..',
        '.abbbcc.',
        '..abcc..',
        '..bbcc..',
        '..bbcc..',
        '.abbbcc.',
        '........'], {'a': 'i3', 'b': 'n1', 'c': 'n2'})
    outline(lay, 'ink')
    im.alpha_composite(lay)
    return im


def lantern(im, x, by, hh=34):
    """Gammal hamnlykta på en gjutjärnsstolpe."""
    lay = new(im.width, im.height)
    top = by - hh
    rect(lay, x - 1, by - 2, 4, 3, 'i5')                 # fot
    vl(lay, x, top + 7, by - 2, 'i4'); vl(lay, x + 1, top + 7, by - 2, 'i5')
    hl(lay, x - 1, x + 2, top + 12, 'i4')                 # krage
    # lyktan
    hl(lay, x - 2, x + 3, top + 7, 'n2')
    rect(lay, x - 2, top + 2, 6, 5, 'y2')
    vl(lay, x - 2, top + 2, top + 6, 'n2'); vl(lay, x + 3, top + 2, top + 6, 'n2')
    px(lay, x - 1, top + 3, 'c1'); px(lay, x - 1, top + 4, 'y1'); px(lay, x + 2, top + 5, 'y3')
    hl(lay, x - 2, x + 3, top + 1, 'n1'); hl(lay, x - 1, x + 2, top, 'n2')
    px(lay, x, top - 1, 'n1'); px(lay, x + 1, top - 1, 'n1')
    outline(lay, 'ink')
    im.alpha_composite(lay)


def seaweed(im, x0, x1, wl, seed=3):
    rnd = random.Random(seed)
    for x in range(x0, x1 + 1):
        # våt, grönaktig rand strax ovanför vattnet
        for y in range(wl - 2, wl + 1):
            if im.getpixel((x, y))[3] and (y >= wl - 1 or (x * 7) % 5 == 0):
                px(im, x, y, 'g5' if y < wl else 'inkgreen')
        if rnd.random() < 0.45:
            L = rnd.randint(2, 6)
            for t in range(L):
                c = 'g4' if t < 2 else ('g5' if t < 4 else 'inkgreen')
                px(im, x + (1 if t in (2, 3) and x % 2 else 0), wl + 1 + t, c)


# ---------------------------------------------------------------- kajen
def quay():
    W, H = 72, 120
    DECK = H - 64      # 56: däckets överkant
    WL = H - 28        # 92: vattenlinjen
    im = new(W, H)
    # stenmur
    wall = new(W, H)
    stone_wall(wall, 0, DECK + 5, 67, H - 1, seed=4)
    # en rad kantsten (kraftigare block) under däcket
    for x in range(0, 68):
        px(wall, x, DECK + 5, 's1' if x % 13 else 's3')
    outline(wall, 'ink')
    im.alpha_composite(wall)
    # trädäck: plankändar mot betraktaren, bjälke under
    lay = new(W, H)
    rect(lay, 0, DECK, 71, 1, 'w1')
    rect(lay, 0, DECK + 1, 71, 2, 'w2')
    rect(lay, 0, DECK + 3, 71, 1, 'w3')
    rect(lay, 0, DECK + 4, 70, 1, 'w5')
    for x in range(5, 71, 9):
        px(lay, x, DECK + 1, 'w3'); px(lay, x, DECK + 2, 'w4')
        px(lay, x + 1, DECK + 1, 'w1')
    # bjälkände i kanten
    rect(lay, 66, DECK + 4, 4, 3, 'w4'); px(lay, 66, DECK + 4, 'w3')
    outline(lay, 'inkwarm')
    im.alpha_composite(lay)
    # vattenlinje: tång, våt sten, under vattnet blågrönt
    seaweed(im, 0, 67, WL)
    underwater(im, WL + 1, 0.55)
    # fendrar (gamla däck) på rep från däckskanten
    for fy in (DECK + 14, WL - 13):
        vl(im, 68, DECK + 5, fy, 'w3')
        tire(im, 63, fy, 7, 11)
    # pollare, tross och lykta på däck
    b = bollard_img()
    paste(im, b, 56, DECK - 8 + 1)
    coil(im, 36, DECK - 1, 5)
    lantern(im, 9, DECK, 36)
    # en kätting från pollaren ner längs kanten (dekoration)
    return im


# ---------------------------------------------------------------- kranen
def lattice_v():
    """Lodrätt fackverk 16×16, kaklas lodrätt. Balkarna får kontur, kryssen är tunna (luftigt mot himlen)."""
    W, T = 16, 16
    beams = new(W, T * 3)
    for y in range(T * 3):
        px(beams, 1, y, 'y1'); px(beams, 2, y, 'y3')
        px(beams, 13, y, 'y3'); px(beams, 14, y, 'y4')
    outline(beams, 'ink')
    for k in range(3):
        y0 = k * T
        hl(beams, 3, 12, y0, 'ink'); hl(beams, 3, 12, y0 + 1, 'y3'); hl(beams, 3, 12, y0 + 2, 'ink')
        px(beams, 2, y0 + 1, 'y5'); px(beams, 13, y0 + 1, 'y5')
        line(beams, 3, y0 + 4, 12, y0 + 15, 'y5')
        line(beams, 3, y0 + 3, 12, y0 + 14, 'y3')
        line(beams, 12, y0 + 4, 3, y0 + 15, 'y5')
        line(beams, 12, y0 + 3, 3, y0 + 14, 'y4')
    return beams.crop((0, T, W, 2 * T))


def lattice_h():
    """Vågrätt fackverk 16×10 (bommen), kaklas vågrätt. Över- och underram med kontur, tunna diagonaler."""
    W, H = 16, 10
    lay = new(W * 3, H)
    for x in range(W * 3):
        px(lay, x, 1, 'y1'); px(lay, x, 2, 'y3')
        px(lay, x, 7, 'y3'); px(lay, x, 8, 'y4')
    outline(lay, 'ink')
    for k in range(3):
        x0 = k * W
        line(lay, x0 + 1, 4, x0 + 7, 6, 'y3'); line(lay, x0 + 1, 3, x0 + 7, 5, 'y2')
        line(lay, x0 + 9, 6, x0 + 15, 4, 'y4'); line(lay, x0 + 9, 5, x0 + 15, 3, 'y3')
        vl(lay, x0 + 8, 3, 6, 'y4'); vl(lay, x0 + 0, 3, 6, 'y3')
        px(lay, x0, 1, 'y5'); px(lay, x0 + 8, 8, 'y5')
    return lay.crop((W, 0, 2 * W, H))


def crane_base():
    W, H = 32, 40
    lay = new(W, H)
    # bottenplatta med varningsrand
    rect(lay, 2, 34, 28, 5, 'y3')
    hl(lay, 2, 29, 34, 'y2')
    for x in range(2, 30):
        for y in (36, 37):
            if ((x + y) // 3) % 2 == 0:
                px(lay, x, y, 'n2')
    hl(lay, 2, 29, 38, 'y5')
    # sockel (lite avsmalnande)
    for y in range(10, 34):
        t = (y - 10) / 23
        hw = 6 + t * 3
        x0 = int(round(15.5 - hw)); x1 = int(round(15.5 + hw))
        for x in range(x0, x1 + 1):
            u = (x - x0) / max(1, x1 - x0)
            k = 1 if u < 0.2 else (2 if u < 0.62 else (3 if u < 0.9 else 4))
            if u < 0.08:
                k = 0
            px(lay, x, y, YEL[k])
    # nitar på sockeln
    for y in range(13, 33, 5):
        for x in (12, 19):
            px(lay, x, y, 'y5')
    # lucka
    rect(lay, 13, 21, 6, 8, 'y4'); hl(lay, 13, 18, 21, 'y5'); vl(lay, 13, 21, 28, 'y5'); px(lay, 17, 25, 'n2')
    # vridkrans (ring med kuggar)
    rect(lay, 4, 5, 24, 5, 'y3')
    hl(lay, 4, 27, 5, 'y2'); hl(lay, 4, 27, 9, 'y5')
    for x in range(5, 27, 3):
        px(lay, x, 7, 'y5'); px(lay, x + 1, 7, 'y4')
    rect(lay, 8, 1, 16, 4, 'y4'); hl(lay, 8, 23, 1, 'y2'); hl(lay, 8, 23, 2, 'y3')
    outline(lay, 'ink')
    return lay


def crane_cab():
    W, H = 32, 28
    lay = new(W, H)
    # vridbord
    rect(lay, 7, 23, 18, 4, 'y4'); hl(lay, 7, 24, 23, 'y3'); hl(lay, 7, 24, 26, 'y5')
    for x in range(8, 24, 4):
        px(lay, x, 25, 'y5')
    # hytten
    rect(lay, 2, 7, 24, 16, 'y3')
    vl(lay, 2, 7, 22, 'y2'); vl(lay, 3, 7, 22, 'y2')
    vl(lay, 25, 7, 22, 'y4'); hl(lay, 2, 25, 22, 'y4')
    # fönster framåt (mot bommen) och på sidan
    rect(lay, 15, 9, 9, 7, 'b3')
    hl(lay, 15, 23, 9, 'b2'); px(lay, 16, 10, 'c1'); px(lay, 17, 10, 'b1'); px(lay, 16, 11, 'b1')
    hl(lay, 15, 23, 15, 'b4'); vl(lay, 19, 9, 15, 'y4')
    rect(lay, 5, 9, 6, 7, 'b3'); hl(lay, 5, 10, 9, 'b2'); px(lay, 6, 10, 'c1'); hl(lay, 5, 10, 15, 'b4')
    # nitar/list
    hl(lay, 2, 25, 18, 'y4'); hl(lay, 2, 25, 17, 'y2')
    for x in range(4, 25, 4):
        px(lay, x, 20, 'y5')
    # tak med utsprång
    rect(lay, 0, 4, 28, 3, 'r3'); hl(lay, 0, 27, 4, 'r2'); hl(lay, 0, 27, 6, 'r4')
    # lampa
    rect(lay, 5, 1, 3, 3, 'r2'); px(lay, 5, 1, 'r1'); px(lay, 6, 1, 'y1'); hl(lay, 4, 8, 3, 'n2')
    # bomfäste till höger, mitt på (rad 14)
    rect(lay, 26, 10, 6, 9, 'y4'); hl(lay, 26, 31, 10, 'y3'); hl(lay, 26, 31, 18, 'y5')
    ell(lay, 28.5, 14, 1.6, 1.6, 'i4'); px(lay, 28, 13, 'i2')
    outline(lay, 'ink')
    return lay


def boom_end():
    W, H = 10, 12
    lay = new(W, H)
    # plåtnos som fortsätter bommens över- och underram (rad 1–8)
    for y in range(1, 9):
        x1 = 6 if y < 3 else 8
        hl(lay, 0, x1, y, 'y3' if y > 2 else 'y2')
    hl(lay, 0, 8, 8, 'y4')
    # trissa (hjul) nedtill
    ball(lay, 5, 8, 3.2, 3.2, ['i1', 'i2', 'i3', 'i4'], dith=0.4)
    px(lay, 5, 8, 'n2'); px(lay, 4, 7, 'i1')
    outline(lay, 'ink')
    return lay


def trolley():
    W, H = 16, 9
    lay = new(W, H)
    # hjulen löper på underramen; en sidoplåt täcker nedre halvan av hjulen
    for cx in (4, 11):
        ell(lay, cx, 1.5, 1.6, 1.6, 'i3'); px(lay, cx - 1, 1, 'i1')
    rect(lay, 1, 3, 14, 2, 'i3'); hl(lay, 1, 14, 3, 'i2')
    for x in (4, 11):
        px(lay, x, 3, 'i5')
    rect(lay, 3, 5, 10, 3, 'y3'); hl(lay, 3, 12, 5, 'y2'); hl(lay, 3, 12, 7, 'y5'); vl(lay, 12, 5, 7, 'y4')
    vl(lay, 3, 5, 7, 'y2')
    px(lay, 7, 8, 'i4'); px(lay, 8, 8, 'i4')     # linans utgång
    outline(lay, 'ink')
    return lay


def hook():
    W, H = 12, 14
    lay = new(W, H)
    # blocket: rundad järnkropp, trissan syns uppe, varningsrand nertill
    grid(lay, 2, 0, [
        '.aaaaaa.',
        'abbbbbbc',
        'abdeedbc',
        'abdeedbc',
        'abbbbbbc',
        'rwwrrwwr',
        '.cccccc.'], {'a': 'i1', 'b': 'i2', 'c': 'i4', 'd': 'i3', 'e': 'i5', 'r': 'r3', 'w': 'c1'})
    # skaft och krok (J öppen åt vänster)
    grid(lay, 2, 7, [
        '...ab...',
        '...ab...',
        '....ab..',
        'a...ab..',
        'ab..ab..',
        '.abbb...',
        '..bb....'], {'a': 'i2', 'b': 'i4'})
    px(lay, 6, 9, 'i1')
    outline(lay, 'ink')
    return lay


def warehouse():
    W, H = 56, 48
    lay = new(W, H)
    wl, wr = 4, 51
    eave = 20
    # gavelväggen med stående panel
    for y in range(eave, H):
        for x in range(wl, wr + 1):
            c = 'r3' if (x - wl) % 3 else 'r4'
            if x > wr - 4:
                c = 'r4' if (x - wl) % 3 else 'r5'
            px(lay, x, y, c)
    # gavelröstet
    peak = 3
    for y in range(peak, eave):
        t = (y - peak) / (eave - peak)
        hw = t * (wr - wl) / 2
        x0 = int(round(27.5 - hw)); x1 = int(round(27.5 + hw))
        for x in range(x0, x1 + 1):
            px(lay, x, y, 'r3' if (x - wl) % 3 else 'r4')
    # taket: mörka vindskivor (svart papptak syns i kanten)
    for y in range(peak - 1, eave + 1):
        t = (y - peak + 1) / (eave - peak + 1)
        hw = t * (wr - wl + 6) / 2
        x0 = int(round(27.5 - hw)); x1 = int(round(27.5 + hw))
        for dx in (0, 1):
            px(lay, x0 + dx, y, 'c1' if dx else 'c2')
            px(lay, x1 - dx, y, 'c3' if dx else 'c4')
    # knutar
    for x, c in ((wl, 'c1'), (wl + 1, 'c2'), (wr - 1, 'c3'), (wr, 'c3')):
        vl(lay, x, eave, H - 1, c)
    # stor port
    px0, px1, py0 = 17, 38, 26
    rect(lay, px0, py0, px1 - px0 + 1, H - py0, 'c2')
    rect(lay, px0 + 2, py0 + 2, px1 - px0 - 3, H - py0 - 2, 'r4')
    vl(lay, 27, py0 + 2, H - 1, 'c3'); vl(lay, 28, py0 + 2, H - 1, 'c2')
    for (a0, a1) in ((px0 + 2, 26), (29, px1 - 2)):
        line(lay, a0, py0 + 2, a1, H - 1, 'c2')
        line(lay, a1, py0 + 2, a0, H - 1, 'c2')
    for x in range(px0 + 2, px1 - 1):
        if lay.getpixel((x, py0 + 2))[:3] == col('r4')[:3]:
            px(lay, x, py0 + 2, 'r5')
    # vindslucka och lyftbom
    rect(lay, 23, 11, 10, 8, 'c2'); rect(lay, 25, 13, 6, 6, 'r5'); vl(lay, 27, 13, 18, 'c3'); vl(lay, 28, 13, 18, 'r4')
    hl(lay, 26, 35, 7, 'w3'); hl(lay, 26, 35, 8, 'w5'); vl(lay, 34, 9, 12, 'i4'); px(lay, 34, 13, 'i3')
    # små fönster
    for x in (8, 42):
        rect(lay, x, 28, 6, 6, 'c1'); rect(lay, x + 1, 29, 4, 4, 'b3'); px(lay, x + 1, 29, 'b1')
        hl(lay, x + 1, x + 4, 31, 'c1'); vl(lay, x + 3, 29, 32, 'c1')
    # sockel
    hl(lay, wl, wr, H - 1, 's3'); hl(lay, wl, wr, H - 2, 's2')
    outline(lay, 'inkwarm')
    return lay


def dock_island():
    W, H = 64, 88
    DECK = H - 40      # 48
    WL = H - 16        # 72
    im = new(W, H)
    # ön (granit med gräs) till höger
    rock = new(W, H)
    rock_profile(rock, [34, 40, 50, 63], [H - 1, DECK - 1, DECK - 4, DECK - 6], H - 1, ['s1', 's2', 's3', 's4'], seed=9)
    rect(rock, 40, DECK - 7, 24, 1, CLEAR)
    for x in range(38, 64):
        top = next((y for y in range(H) if rock.getpixel((x, y))[3]), None)
        if top is None:
            continue
        for y in range(top, top + 2):
            px(rock, x, y, 'g3' if y == top else 'g4')
        if x % 3 == 0:
            px(rock, x, top - 1, 'g2')
    outline(rock, 'ink')
    im.alpha_composite(rock)
    # boden på berget
    shed = new(W, H)
    bx = 46; bby = DECK - 5
    rect(shed, bx, bby - 13, 16, 14, 'r3')
    for x in range(bx, bx + 16, 3):
        vl(shed, x, bby - 13, bby, 'r4')
    vl(shed, bx, bby - 13, bby, 'c1'); vl(shed, bx + 15, bby - 13, bby, 'c3')
    rect(shed, bx + 3, bby - 8, 5, 9, 'r5'); vl(shed, bx + 3, bby - 8, bby, 'c2'); hl(shed, bx + 3, bx + 7, bby - 8, 'c2')
    rect(shed, bx + 10, bby - 10, 4, 4, 'b3'); px(shed, bx + 10, bby - 10, 'b1')
    for j in range(6):
        hl(shed, bx - 2 + j, bx + 17 - j, bby - 14 - j, 'i4')
        px(shed, bx + 17 - j, bby - 14 - j, 'i5')
    hl(shed, bx - 2, bx + 17, bby - 14, 'i5')
    outline(shed, 'inkwarm')
    im.alpha_composite(shed)
    # bryggan på stolpar
    lay = new(W, H)
    for x in (2, 13, 24, 35):
        rect(lay, x, DECK + 3, 3, H - DECK - 3, 'w4'); vl(lay, x, DECK + 3, H - 1, 'w3'); vl(lay, x + 2, DECK + 3, H - 1, 'w5')
    # strävor
    for x in (2, 24):
        line(lay, x + 3, DECK + 4, x + 10, DECK + 14, 'w5')
    rect(lay, 0, DECK, 44, 1, 'w1'); rect(lay, 0, DECK + 1, 44, 1, 'w2'); rect(lay, 0, DECK + 2, 44, 1, 'w4')
    for x in range(4, 44, 7):
        px(lay, x, DECK + 1, 'w3')
    outline(lay, 'inkwarm')
    im.alpha_composite(lay)
    # fender i bryggans ände
    tire(im, 0, DECK + 4, 6, 9)
    # brevlåda på stolpe
    mb = new(W, H)
    vl(mb, 9, DECK - 9, DECK - 1, 'w4'); vl(mb, 10, DECK - 9, DECK - 1, 'w5')
    rect(mb, 6, DECK - 14, 7, 5, 'b5'); hl(mb, 6, 12, DECK - 14, 'b4'); px(mb, 6, DECK - 13, 'b4')
    hl(mb, 7, 11, DECK - 15, 'b5'); px(mb, 12, DECK - 13, 'y3'); px(mb, 12, DECK - 12, 'y3')
    outline(mb, 'ink')
    im.alpha_composite(mb)
    # flaggstång (vit) med vimpel
    fp = new(W, H)
    vl(fp, 30, 3, DECK - 1, 'c1'); vl(fp, 31, 3, DECK - 1, 'c3')
    rect(fp, 30, 1, 2, 2, 'y2')
    for i, (y0, y1) in enumerate(((4, 7), (4, 7), (5, 7), (5, 6), (5, 6), (5, 6), (6, 6), (6, 6))):
        for y in range(y0, y1 + 1):
            px(fp, 32 + i, y, 'c1' if i < 2 else ('r2' if y == y0 else 'r3'))
    outline(fp, 'ink')
    im.alpha_composite(fp)
    seaweed(im, 0, 63, WL)
    underwater(im, WL + 1, 0.55)
    return im


def flag():
    fr = []
    for f in range(4):
        lay = new(12, 16)
        vl(lay, 1, 1, 15, 'c1')
        px(lay, 1, 0, 'y2')
        for i in range(9):
            x = 2 + i
            L = 9
            hw = 3.2 * (1 - i / L) + 0.6
            cy = 4 + math.sin(f * math.pi / 2 - i * 0.75) * (0.3 + i * 0.16)
            y0 = int(round(cy - hw)); y1 = int(round(cy + hw))
            for y in range(y0, y1 + 1):
                # vit närmast stången, röd svans (ingen landsflagga)
                white = i < 3
                c = 'c1' if white else 'r3'
                if y == y0 and not white:
                    c = 'r2'
                # skugga i vecken
                if math.cos(f * math.pi / 2 - i * 0.75) < -0.45:
                    c = 'c3' if white else 'r4'
                px(lay, x, y, c)
        outline(lay, 'ink')
        fr.append(lay)
    return fr


def build(reg):
    reg.add('quay', quay(), 'harbor')
    reg.add('crane_base', crane_base(), 'harbor')
    reg.add('crane_mast', lattice_v(), 'harbor')
    reg.add('crane_cab', crane_cab(), 'harbor')
    reg.add('crane_boom', lattice_h(), 'harbor')
    reg.add('crane_boom_end', boom_end(), 'harbor')
    reg.add('crane_trolley', trolley(), 'harbor')
    reg.add('crane_hook', hook(), 'harbor')
    reg.add('warehouse', warehouse(), 'harbor')
    reg.add('dock_island', dock_island(), 'harbor')
    reg.add('bollard', bollard_img(), 'harbor')
    reg.add('flag', strip(flag()), 'harbor', frames=4, fps=6)
    # ankarpunkter som spelkoden behöver
    reg.sprites['quay'].update({'deck': 56, 'water': 92})
    reg.sprites['dock_island'].update({'deck': 48, 'water': 72})
    reg.sprites['crane_cab'].update({'boom_y': 9})
    reg.sprites['crane_mast']['tile'] = True
    reg.sprites['crane_boom']['tile'] = True


def crane_scene(reg, W=240, H=260, boom_to=200, hook_x=150, hook_y=150, masts=4):
    """Ihopsatt hamn för granskning: kaj, pakthus, kran med bom, löpkatt och krok."""
    im = new(W, H)
    q = reg.images['quay']
    qy = H - 120
    deck = qy + 56
    paste(im, reg.images['warehouse'], 10, deck - 48)
    paste(im, q, 0, qy)
    cx = 42                                      # kranens mittlinje
    foot(im, reg.images['crane_base'], cx, deck)
    y = deck - 40
    for i in range(masts):
        y -= 16
        paste(im, reg.images['crane_mast'], cx - 8, y)
    cab = reg.images['crane_cab']
    cy = y - 28 + 1
    by = cy + 9
    x = cx - 16 + 32
    while x < boom_to:
        paste(im, reg.images['crane_boom'], x, by); x += 16
    paste(im, reg.images['crane_boom_end'], x, by)
    paste(im, cab, cx - 16, cy)
    paste(im, reg.images['crane_trolley'], hook_x - 8, by + 9)
    vl(im, hook_x, by + 17, hook_y, 'i4')
    paste(im, reg.images['crane_hook'], hook_x - 6, hook_y)
    return im


def previews(reg):
    names = ['crane_base', 'crane_mast', 'crane_cab', 'crane_boom', 'crane_boom_end', 'crane_trolley', 'crane_hook', 'bollard']
    preview('a_harbor_parts', [reg.images[n] for n in names], scale=6, cols=8)
    preview('a_harbor_big', [reg.images['quay'], reg.images['warehouse'], reg.images['dock_island']], scale=4, cols=3)
    sc = crane_scene(reg)
    bg = new(sc.width, sc.height)
    s = reg.images['sky_1']
    for x in range(0, sc.width, 8):
        bg.alpha_composite(s, (x, 0))
    paste(bg, reg.images['isles_1'], 0, sc.height - 28 - 40); paste(bg, reg.images['isles_1'], 160, sc.height - 28 - 40)
    for y in range(sc.height - 28, sc.height):
        hl(bg, 0, sc.width - 1, y, 'b4' if y < sc.height - 20 else 'b5')
    bg.alpha_composite(sc)
    paste(bg, reg.images['dock_island'], sc.width - 64, sc.height - 88 + 12)
    save_prev('a_harbor_scene', bg, scale=3)
    gif('flag', frames_of(reg.images['flag'], 12), scale=8, ms=160, bg='#8fcbe6')
