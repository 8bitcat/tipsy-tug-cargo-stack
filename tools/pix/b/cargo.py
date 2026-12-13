# -*- coding: utf-8 -*-
"""B2: lasten. Varje sak FYLLER sin ruta (nederkant = rad h-1, sidorna ut till kanterna), eftersom spelet
använder bildens storlek som kollisionsform. Konturen ligger därför INNE i rutan (inner_outline).
Remsa med 2 rutor (0 vila, 1 vickar), geten 4. Plus ikon ic_<id> 12x12."""
from lib import *

INKW = 'inkwarm'
TC1, TC2, TC3, TC4 = mix('r1', 'w1', 0.45), mix('r2', 'w2', 0.5), mix('r3', 'w3', 0.55), mix('r4', 'w4', 0.5)


def nail(im, x, y):
    px(im, x, y, 'i3')


# ------------------------------------------------------------------ låda
def crate():
    im = new(16, 16)
    rect(im, 0, 0, 16, 16, 'w2')
    # inre plank (vågräta) med fogar
    for y in (5, 8, 11):
        hline(im, 3, 12, y, 'w4')
    for y in (3, 6, 9, 12):
        hline(im, 3, 12, y, 'w1') if y < 12 else None
    for y in range(3, 13):
        px(im, 12, y, 'w3')
    # ramplank (2 px) runt om
    for k in range(1, 15):
        px(im, k, 1, 'w1'); px(im, k, 2, 'w2')
        px(im, k, 13, 'w2'); px(im, k, 14, 'w3')
        px(im, 1, k, 'w1'); px(im, 2, k, 'w2')
        px(im, 13, k, 'w3'); px(im, 14, k, 'w4')
    hline(im, 3, 12, 3, 'w4'); hline(im, 3, 12, 12, 'w3')
    vline(im, 3, 3, 12, 'w4')
    hline(im, 1, 14, 14, 'w4')
    # spikar
    for x, y in ((2, 2), (13, 2), (2, 13), (13, 13), (2, 7), (13, 7)):
        nail(im, x, y)
    # stämpel: ett litet ankare (bara symbol)
    grid(im, 5, 4, ['..x..', '.xxx.', '..x..', '..x..', 'x.x.x', '.xxx.'], {'x': 'r4'})
    inner_outline(im, INKW)
    for x, y in ((0, 0), (15, 0)):
        px(im, x, y, CLEAR)
    f1 = squash(im, 8)
    return [im, f1]


def crate_long():
    im = new(28, 12)
    rect(im, 0, 0, 28, 12, 'w2')
    for x in range(1, 27):
        px(im, x, 1, 'w1'); px(im, x, 10, 'w4')
    hline(im, 1, 26, 2, 'w2')
    hline(im, 2, 25, 4, 'w4'); hline(im, 2, 25, 5, 'w1')
    hline(im, 2, 25, 7, 'w4'); hline(im, 2, 25, 8, 'w1')
    hline(im, 1, 26, 9, 'w3')
    for y in range(1, 11):
        px(im, 1, y, 'w1'); px(im, 26, y, 'w4')
    for x, y in ((2, 2), (25, 2), (2, 9), (25, 9), (13, 2), (13, 9)):
        nail(im, x, y)
    # repet runt om på två ställen, med knop på det ena
    for rx in (6, 20):
        for y in range(0, 12):
            c = 'c3' if (y % 2 == 0) else 'c2'
            px(im, rx, y, c); px(im, rx + 1, y, 'c4' if y % 2 == 0 else 'c3')
    pts(im, [(8, 3), (8, 4), (9, 4)], 'c3'); px(im, 9, 5, 'c4')
    inner_outline(im, INKW)
    return [im, squash(im, 6)]


# ------------------------------------------------------------------ tunna (cirkel)
def barrel_frame(ang):
    im = new(14, 14)
    cx = cy = 6.5
    a = math.radians(ang)
    for y in range(14):
        for x in range(14):
            r = math.hypot(x - cx, y - cy)
            if r > 7.0:
                continue
            q = (x - cx) + (y - cy)
            if r > 5.3:                                   # järnbandet runt gaveln
                c = 'i2' if q < -2 else ('i4' if q > 3 else 'i3')
            elif r > 4.5:                                 # kimmen (gavelns kant)
                c = 'w5' if q > 0 else 'w4'
            else:
                v = (x - cx) * math.cos(a) + (y - cy) * math.sin(a)
                k = int(math.floor((v + 4.5) / 3.0))      # vilken planka
                c = ('w2', 'w1', 'w2')[k % 3]
                if q > 3:
                    c = 'w3'
                if abs(((v + 4.5) % 3.0)) < 0.7:
                    c = 'w4'
            px(im, x, y, c)
    bx, by = cx + 2.2 * math.cos(a + 1.57), cy + 2.2 * math.sin(a + 1.57)
    px(im, int(round(bx)), int(round(by)), 'w6')
    inner_outline(im, 'ink')
    return im


def barrel():
    return [barrel_frame(0), barrel_frame(-28)]


# ------------------------------------------------------------------ get (22x18, 4 rutor)
def goat_frame(mood):
    L_ = new(22, 18)
    # ben (bakom kroppen): bak 3-4, 6-7; fram 13-14, 16-17
    for x0, sh in ((3, 'c3'), (6, 'c2'), (13, 'c3'), (16, 'c2')):
        rect(L_, x0, 12, 2, 4, sh)
        px(L_, x0 + 1, 13, 'c3' if sh == 'c2' else 'c4')
        hline(L_, x0, x0 + 1, 16, 'n2')
    # kropp
    ell(L_, 9.0, 9.5, 8.0, 3.7, 'c1')
    # svans (uppåt)
    pts(L_, [(1, 7), (1, 6), (2, 6), (2, 7)], 'c1'); px(L_, 1, 5, 'c2')
    # hals
    for y in range(4, 11):
        for x in range(14, 18):
            if x - 14 >= (10 - y) * 0.35 - 0.5:
                px(L_, x, y, 'c1')
    # huvud + mule
    ell(L_, 17.6, 4.6, 2.5, 2.1, 'c1')
    ell(L_, 19.3, 6.0, 1.6, 1.4, 'k1')
    # skägg
    pts(L_, [(18, 8), (18, 9), (19, 8), (18, 10)], 'c2')
    # öra bakåt
    pts(L_, [(14, 4), (13, 5), (14, 5)], 'k2')
    # horn
    pts(L_, [(16, 2), (15, 1), (16, 1)], 'c4'); px(L_, 17, 2, 'c5')
    if mood == 'bleat':
        # huvudet bakåt/uppåt lite, munnen öppen
        pts(L_, [(20, 7), (19, 7)], 'r4'); px(L_, 20, 8, 'k2')
    # skuggning på kroppen (ljust uppe till vänster, mörkt under)
    src = L_.copy(); a = src.load()
    for y in range(18):
        for x in range(22):
            if a[x, y][:3] == col('c1')[:3] and a[x, y][3]:
                below = y + 1 < 18 and a[x, y + 1][3] and a[x, y + 1][:3] == col('c1')[:3]
                above = y > 0 and a[x, y - 1][3]
                if not below and y >= 10:
                    px(L_, x, y, 'c3')
                elif not below:
                    px(L_, x, y, 'c2')
                elif not above:
                    px(L_, x, y, 'white')
    # bruna fläckar
    for x, y in ((6, 8), (7, 8), (5, 9), (6, 9), (7, 9), (6, 10), (11, 7), (12, 7), (11, 8), (16, 3), (17, 3)):
        px(L_, x, y, 'k2')
    px(L_, 7, 10, 'k3'); px(L_, 12, 8, 'k3')
    # ansikte
    if mood == 'blink':
        pts(L_, [(17, 5), (18, 5)], 'inkwarm')
    else:
        px(L_, 18, 4, 'ink2'); px(L_, 18, 5, 'ink2')
    px(L_, 20, 5, 'p3')                         # nosen
    if mood == 'chew':
        pts(L_, [(19, 7), (20, 7)], 'k3'); px(L_, 18, 8, 'c3'); px(L_, 19, 9, 'c2')
    elif mood in ('idle', 'blink'):
        px(L_, 19, 7, 'k3')
    outline(L_, INKW)
    return L_


def goat():
    return [goat_frame(m) for m in ('idle', 'chew', 'bleat', 'blink')]


# ------------------------------------------------------------------ piano
def piano_frame(f):
    im = new(32, 26)
    # lock överst (full bredd)
    rect(im, 0, 0, 32, 3, 'n2'); hline(im, 1, 30, 1, 'n1')
    # övre skåp
    rect(im, 1, 3, 30, 9, 'n2')
    vline(im, 2, 3, 11, 'n1')
    rect(im, 6, 4, 20, 7, 'n3')                       # frontpanel
    hline(im, 7, 24, 5, 'n1'); vline(im, 7, 5, 9, 'n1')
    hline(im, 7, 25, 10, 'n2'); vline(im, 25, 5, 10, 'n2')
    # notställ/ornament
    hline(im, 13, 18, 7, 'y4'); px(im, 15, 6, 'y3'); px(im, 16, 6, 'y3')
    # ljusstakar (mässing) med ljus
    for x0 in (2, 27):
        px(im, x0 + 1, 9, 'y4'); px(im, x0 + 2, 9, 'y3'); px(im, x0, 9, 'y3')
        px(im, x0 + 1, 10, 'y5')
        vline(im, x0 + 1, 6, 8, 'c1')
        fl = (f + (x0 > 10)) % 2
        px(im, x0 + 1, 5, 'y2'); px(im, x0 + 1, 4, 'y1' if fl == 0 else 'y2')
        if fl:
            px(im, x0 + 2, 4, 'y1')
    # klaviatur (sticker ut, full bredd)
    rect(im, 0, 12, 32, 4, 'c1')
    hline(im, 0, 31, 12, 'n1')
    for x in range(1, 31):
        if x % 2 == 0:
            px(im, x, 14, 'c3')
        px(im, x, 15, 'c3' if x % 2 else 'c2')
    for x in range(2, 30):
        if x % 7 in (1, 3, 5, 6):    # svarta tangenter i grupper
            px(im, x, 13, 'n3')
    if f == 1:
        pts(im, [(12, 13), (12, 14)], 'c4')             # en tangent trycks ned
    hline(im, 0, 31, 16, 'n2')
    # nedre skåp + ben
    rect(im, 2, 17, 28, 9, 'n2')
    rect(im, 6, 18, 20, 4, 'n3'); hline(im, 7, 24, 18, 'n1')
    for x0 in (1, 28):
        rect(im, x0, 16, 3, 10, 'n1')
        vline(im, x0 + 2, 16, 25, 'n2')
    # pedaler
    for x in (13, 16, 19):
        px(im, x, 23, 'y2'); px(im, x, 24, 'y4')
    inner_outline(im, 'ink2')
    return im


def piano():
    return [piano_frame(0), piano_frame(1)]


# ------------------------------------------------------------------ tårta (trapets)
def cake_frame(f):
    im = new(18, 14)
    # tårtfat
    rect(im, 0, 12, 18, 2, 'i1'); hline(im, 1, 16, 12, 'white'); hline(im, 3, 14, 13, 'i2')
    # nedre våningen
    rect(im, 1, 6, 16, 6, 'p2')
    # övre våningen
    rect(im, 4, 1, 10, 5, 'p2')
    for (x0, y0, w, hh) in ((1, 6, 16, 6), (4, 1, 10, 5)):
        vline(im, x0 + 1, y0 + 1, y0 + hh - 1, 'p1')
        vline(im, x0 + w - 2, y0 + 1, y0 + hh - 1, 'p3')
        hline(im, x0, x0 + w - 1, y0, 'p1')
        # glasyrkant med droppar
        for x in range(x0, x0 + w):
            if (x * 3) % 5 < 2:
                px(im, x, y0 + 2, 'p1')
        hline(im, x0, x0 + w - 1, y0 + hh - 1, 'p3')
    # vita prickar
    for x, y in ((3, 8), (6, 9), (9, 8), (12, 9), (15, 8), (6, 3), (9, 4), (11, 3)):
        px(im, x, y, 'c1')
    # körsbär
    cx = 9 if f == 0 else 10
    pts(im, [(cx - 1, 0), (cx, 0)], 'r3'); px(im, cx - 1, 0, 'r1')
    px(im, cx + 1, 0, 'g4')
    inner_outline(im, INKW)
    # trapetsens hörn: fatet full bredd, toppen 10 px
    for y in range(0, 1):
        for x in range(18):
            if not (cx - 1 <= x <= cx + 1):
                px(im, x, y, CLEAR)
    if f == 1:
        im = squash(im, 6)
        pts(im, [(cx - 1, 1), (cx, 1)], 'r3'); px(im, cx - 1, 1, 'r1'); px(im, cx + 1, 1, 'g4')
    return im


def cake():
    return [cake_frame(0), cake_frame(1)]


# ------------------------------------------------------------------ fyrlins (åttahörning)
def lens_frame(f):
    im = new(16, 20)
    cut = 4
    for y in range(20):
        d = max(0, cut - y, y - (19 - cut))
        for x in range(d, 16 - d):
            px(im, x, y, 'b1')
    # mässingsringar upptill och nertill
    for y in list(range(0, 3)) + list(range(17, 20)):
        for x in range(16):
            if im.getpixel((x, y))[3]:
                c = 'y3'
                if y in (0, 17):
                    c = 'y2'
                if y in (2, 19):
                    c = 'y4'
                if x <= 5 and y in (0, 17):
                    c = 'y1'
                px(im, x, y, c)
    # glasringar (prismor) som blänker gul-vitt, mittbältet ljusast
    for y in range(3, 17):
        mid = 8 <= y <= 11
        for x in range(16):
            if not im.getpixel((x, y))[3]:
                continue
            ring = (y - 3) % 3
            c = ('c1', 'y1', 'b2')[ring] if not mid else ('white' if y in (9, 10) else 'y1')
            if x >= 12:
                c = {'c1': 'b2', 'y1': 'y2', 'b2': 'b3', 'white': 'y1'}[c]
            if x <= 2 and not mid:
                c = 'white' if ring == 0 else c
            px(im, x, y, c)
    # lodräta mässingsspröjsar mellan facetterna
    for x in (4, 11):
        for y in range(3, 17):
            px(im, x, y, 'y4' if x == 11 else 'y3')
    # blänket som vandrar
    gx = 6 if f == 0 else 8
    for k in range(4):
        px(im, gx + (k // 2), 4 + k * 3, 'white')
    inner_outline(im, 'ink')
    return im


def lens():
    return [lens_frame(0), lens_frame(1)]


# ------------------------------------------------------------------ krukväxt
def plant_frame(f):
    im = new(12, 22)
    # kruka
    rect(im, 0, 14, 12, 2, TC2); hline(im, 0, 11, 14, TC1)
    for y in range(16, 22):
        inset = 1 + (y - 16) // 3
        for x in range(inset, 12 - inset):
            c = TC2
            if x <= inset + 1:
                c = TC1
            if x >= 12 - inset - 2:
                c = TC3
            px(im, x, y, c)
    hline(im, 1, 10, 16, TC4)
    # stam
    vline(im, 5, 9, 13, 'w4'); vline(im, 6, 10, 13, 'w5'); px(im, 4, 10, 'w4')
    # lövverk: klumpar
    L_ = new(12, 22)
    sway = 1 if f == 1 else 0
    for cx, cy, rx, ry in ((5.5, 5.0, 5.4, 4.2), (3.0, 8.5, 2.9, 2.3), (8.4, 8.2, 3.0, 2.4), (6.0, 1.8, 3.4, 1.8)):
        ell(L_, cx + (sway if cy < 6 else 0), cy, rx, ry, 'g3')
    src = L_.copy()
    shade(L_, 'g2', 'g3', 'g5')
    # bladstruktur: små ljusa och mörka blad
    for x, y in ((3, 3), (6, 2), (8, 4), (2, 6), (5, 6), (9, 7), (3, 9), (7, 8), (4, 1), (7, 5)):
        if L_.getpixel((min(11, x + sway if y < 6 else x), y))[3]:
            xx = x + (sway if y < 6 else 0)
            px(L_, xx, y, 'g2'); px(L_, xx + 1, y + 1, 'g4')
    for x, y in ((1, 5), (10, 5), (5, 10), (9, 10)):
        if L_.getpixel((x, y))[3]:
            px(L_, x, y, 'g5')
    im.alpha_composite(L_)
    inner_outline(im, 'inkgreen')
    return im


def plant():
    return [plant_frame(0), plant_frame(1)]


# ------------------------------------------------------------------ stol (ryggstöd 4x20 + sits 16x10)
def chair_frame(f):
    im = new(16, 20)
    # ryggstolpe (x 0-3, hela höjden)
    rect(im, 0, 0, 4, 20, 'c1')
    vline(im, 2, 1, 18, 'c2')
    # ryggens pinnar syns som små tvärslåar
    for y in (4, 7):
        px(im, 1, y, 'c3'); px(im, 2, y, 'c3')
    # sits
    rect(im, 0, 10, 16, 3, 'c1'); hline(im, 1, 14, 10, 'white'); hline(im, 1, 14, 12, 'c3')
    # framben + slå
    lift = 1 if f == 1 else 0
    rect(im, 12, 13, 4, 7 - lift, 'c1'); vline(im, 14, 13, 19 - lift, 'c2')
    hline(im, 3, 12, 16, 'c2')
    rect(im, 3, 15, 10, 3, 'c1'); hline(im, 4, 11, 16, 'c2')
    for x in range(4, 12):
        for y in (15, 17):
            px(im, x, y, CLEAR)
    # luckan mellan benen nertill och mellan rygg och sits ovan
    rect(im, 4, 0, 12, 10, CLEAR)
    rect(im, 4, 18, 8, 2, CLEAR)
    inner_outline(im, 'ink')
    return im


def chair():
    return [chair_frame(0), chair_frame(1)]


# ------------------------------------------------------------------ mjölkkanna
def milkcan_frame(f):
    im = new(10, 16)
    rect(im, 0, 7, 10, 9, 'i2')                    # kroppen
    rect(im, 1, 5, 8, 2, 'i2')                     # axlarna
    rect(im, 2, 3, 6, 2, 'i2')                     # halsen
    dx = 1 if f == 1 else 0
    rect(im, 1 + dx, 2, 8 - dx, 2, 'i1')           # locket
    rect(im, 3 + dx, 0, 4, 2, 'i2')                # knoppen
    if f == 1:
        px(im, 1, 3, 'i1')
    shade(im, 'i1', 'i2', 'i3')
    vline(im, 2, 7, 14, 'white'); vline(im, 3, 8, 13, 'i1')
    hline(im, 1, 8, 9, 'i3'); hline(im, 1, 8, 13, 'i3')
    pts(im, [(0, 7), (9, 7)], 'i4')
    inner_outline(im, 'ink')
    return im


def milkcan():
    return [milkcan_frame(0), milkcan_frame(1)]


# ------------------------------------------------------------------ höbal
def haybale_frame(f):
    im = new(22, 14)
    rect(im, 0, 0, 22, 14, 'y3')
    for x, y in ((0, 0), (21, 0), (0, 13), (21, 13)):
        px(im, x, y, CLEAR)
    shade(im, 'y2', 'y3', 'y4')
    # strån
    for k in range(40):
        x = (k * 7 + (k // 5) * 3) % 20 + 1
        y = (k * 5) % 12 + 1
        c = ('y4', 'y2', 'y5', 'y1')[k % 4]
        if c == 'y1' and (x > 11 or y > 6):
            c = 'y2'
        px(im, x, y, c); px(im, x + 1, y, c) if k % 3 else None
    # snören
    for sx in (6, 15):
        vline(im, sx, 0, 13, 'r4')
        for y in range(0, 14, 3):
            px(im, sx, y, 'r3')
    inner_outline(im, INKW)
    if f == 1:
        im = squash(im, 7)
        px(im, 3, 1, 'y2'); px(im, 18, 1, 'y4')
    return im


def haybale():
    return [haybale_frame(0), haybale_frame(1)]


# ------------------------------------------------------------------ golvur
def clock_frame(f):
    im = new(10, 30)
    rect(im, 0, 1, 10, 9, 'w5')                     # huven
    rect(im, 2, 0, 6, 1, 'w5')                      # krönet
    rect(im, 1, 10, 8, 13, 'w5')                    # midjan
    rect(im, 0, 23, 10, 7, 'w5')                    # foten
    shade(im, 'w4', 'w5', 'w6')
    # urtavla
    ell(im, 4.5, 5.0, 3.0, 3.0, 'y3')
    ell(im, 4.5, 5.0, 2.2, 2.2, 'c1')
    pts(im, [(4, 3), (4, 4), (4, 5), (5, 5)], 'ink2')
    px(im, 3, 3, 'white')
    # glasdörr med pendel
    rect(im, 3, 12, 4, 10, 'n2')
    vline(im, 3, 12, 21, 'n1')
    sw = -1 if f == 0 else 1
    for y in range(12, 19):
        px(im, 4 + (1 if (sw > 0 and y > 15) else 0) - (0), y, 'y4') if sw > 0 else px(im, 5 - (1 if y > 15 else 0), y, 'y4')
    bx = 3 if f == 0 else 5
    rect(im, bx, 18, 2, 2, 'y3'); px(im, bx, 18, 'y1')
    # list och fot
    hline(im, 0, 9, 23, 'w4'); hline(im, 1, 8, 27, 'w6')
    pts(im, [(1, 24), (8, 24)], 'y4')
    inner_outline(im, INKW)
    return im


def clock():
    return [clock_frame(0), clock_frame(1)]


# ------------------------------------------------------------------ fisklåda
def fishtail(im, x, y, c1='i1', c2='i3', tilt=0):
    """Fiskstjärt som sticker upp: V-form, 3 px hög. tilt = -1/0/1."""
    pts(im, [(x - 1 + tilt, y), (x + 1 + tilt, y)], c1)
    pts(im, [(x + (tilt if tilt else 0), y + 1), (x - 1 + tilt, y + 1) if tilt > 0 else (x + 1, y + 1)], c2)
    px(im, x, y + 2, c2)


def fishbox_frame(f):
    im = new(24, 10)
    T = new(24, 10)
    tail = ['s...s', 'ss.ss', '.sss.', '..s..']
    bent = ['ss...', '.ss.s', '.sss.', '..s..']
    for i, x in enumerate((3, 10, 17)):
        rows = bent if (f == 1 and i == 1) else tail
        grid(T, x, 1, rows[:3], {'s': 'i2'})
        px(T, x + (0 if rows is tail else 0), 1, 'i1')
    outline_lim(T, 'ink', ymax=3)
    for y in range(4, 10):
        for x in range(24):
            px(T, x, y, CLEAR)
    rect(im, 0, 4, 24, 6, 'b5')
    hline(im, 0, 23, 4, 'b4'); hline(im, 1, 22, 9, 'b6'); vline(im, 23, 4, 9, 'b6'); vline(im, 1, 5, 8, 'b4')
    for x in range(1, 23):                                   # is ovanpå
        px(im, x, 4, 'c1' if x % 3 else 'b1')
    for x in (5, 12, 19):
        px(im, x, 4, 'i3')                                   # fiskstjärtarnas rot i isen
    rect(im, 3, 6, 3, 1, 'b7'); rect(im, 18, 6, 3, 1, 'b7')
    hline(im, 2, 21, 8, 'b6')
    im.alpha_composite(T)
    inner_outline(im, 'ink')
    return im


def fishbox():
    return [fishbox_frame(0), fishbox_frame(1)]


# ------------------------------------------------------------------ postsäck
def sack_frame(f):
    im = new(16, 12)
    grid(im, 1, 1, ['..........u.u.', '.........uuuu.', '..lllllllltts.', '.lsssssssstwsd', 'lssdsssssswssd',
                    'lsssssssswsssd', 'lssssdssrrrssd', 'lsssssssrRrdsd', '.ssdsssssssdd.', '..dddddddddd..'],
         {'l': 's1', 's': 's2', 'd': 's3', 'u': 'c4', 't': 'w4', 'w': 'w5', 'r': 'r3', 'R': 'r4'})
    px(im, 9, 7, 'r1')
    outline(im, INKW)
    if f == 1:
        im = squash(im, 5)
    return im


def sack():
    return [sack_frame(0), sack_frame(1)]


# ------------------------------------------------------------------ badkar
def bathtub_frame(f):
    im = new(30, 14)
    rect(im, 0, 0, 30, 3, 'white')                  # rullad kant
    for y in range(3, 12):
        k = max(0, y - 8)
        for x in range(1 + k * 2, 29 - k * 2):
            px(im, x, y, 'c1')
    shade(im, 'white', 'c1', 'c3')
    hline(im, 0, 29, 1, 'white'); hline(im, 1, 28, 2, 'c2')
    hline(im, 3, 20, 4, 'white')
    # lejonfötter
    for x0 in (3, 23):
        rect(im, x0, 11, 4, 2, 'y3')
        hline(im, x0 - 1, x0 + 4, 13, 'y4'); px(im, x0 - 1, 13, 'y3'); px(im, x0 + 1, 13, 'y2')
        px(im, x0, 11, 'y2')
    if f == 1:
        # vattnet skvalpar: en stänk över kanten
        pts(im, [(8, 0), (21, 0)], 'b2')
    inner_outline(im, 'ink')
    for x in range(30):
        if im.getpixel((x, 13))[3] == 0:
            pass
    if f == 1:
        im = squash(im, 6)
    return im


def bathtub():
    return [bathtub_frame(0), bathtub_frame(1)]


# ------------------------------------------------------------------ tuba
def tuba_frame(f):
    im = new(18, 20)
    # slingan (ett rör i en ögla), nere till vänster
    for y in range(20):
        for x in range(18):
            d = ((x - 6.5) / 6.4) ** 2 + ((y - 14.0) / 5.6) ** 2
            if d <= 1.0 and d >= 0.30:
                px(im, x, y, 'y3')
    shade(im, 'y2', 'y3', 'y5')
    # ventiler
    for vx in (2, 4, 6):
        vline(im, vx, 5, 9, 'i2'); px(im, vx, 4, 'i1')
    hline(im, 1, 7, 9, 'y4')
    pts(im, [(0, 10), (1, 10)], 'i2')                        # munstycke
    # klockan rakt framifrån (stor rund öppning)
    B = new(18, 20)
    cx, cy = 11.6, 6.3
    for y in range(20):
        for x in range(18):
            r = math.hypot(x - cx, y - cy)
            if r <= 6.4:
                q = (x - cx) + (y - cy)
                if r > 5.0:
                    c = 'y1' if q < -3 else ('y2' if q < 2 else 'y4')
                elif r > 3.6:
                    c = 'y4' if q < 0 else 'y3'
                else:
                    c = 'y5' if r > 1.6 else 'w5'
                px(B, x, y, c)
    sh = f
    pts(B, [(13 + sh, 9), (14 + sh, 8)], 'y3')               # reflex inne i klockan
    px(B, 8 + sh, 2, 'white'); px(B, 7 + sh, 3, 'white')
    im.alpha_composite(B)
    px(im, 2 + sh, 12, 'y1'); px(im, 3 + sh, 11, 'white')
    inner_outline(im, INKW)
    return im


def tuba():
    return [tuba_frame(0), tuba_frame(1)]


CARGO = [
    ('crate', crate, 16, 16), ('crate_long', crate_long, 28, 12), ('barrel', barrel, 14, 14), ('goat', goat, 22, 18),
    ('piano', piano, 32, 26), ('cake', cake, 18, 14), ('lens', lens, 16, 20), ('plant', plant, 12, 22),
    ('chair', chair, 16, 20), ('milkcan', milkcan, 10, 16), ('haybale', haybale, 22, 14), ('clock', clock, 10, 30),
    ('fishbox', fishbox, 24, 10), ('sack', sack, 16, 12), ('bathtub', bathtub, 30, 14), ('tuba', tuba, 18, 20),
]


# ------------------------------------------------------------------ ikoner 12x12
def icon(im):
    """Ikon 12x12 ur ruta 0: krymp innanmätet (utan kontur) till max 10x10 och lägg ny kontur."""
    w, hh = im.size
    s = min(10.0 / w, 10.0 / hh, 1.0)
    tw, th = max(1, int(round(w * s))), max(1, int(round(hh * s)))
    if s >= 1.0:
        small = im.copy()
    else:
        small = downscale_mode(im, tw, th)
    out = new(12, 12)
    blit(out, small, (12 - tw) // 2, 12 - th - 1 if th <= 10 else 0)
    outline(out, 'ink')
    return out


def check_fill(name, fr, w, hh):
    """Kontrollera att saken fyller rutan: nederkant på rad h-1 och sidorna ut till kanterna."""
    for k, im in enumerate(fr):
        assert im.size == (w, hh), (name, im.size)
        bb = im.getbbox()
        if bb != (0, 0, w, hh):
            print('  OBS %s ruta %d: bbox %s (ska vara %s)' % (name, k, bb, (0, 0, w, hh)))


def build(put):
    allfr = []; icons = []
    for name, fn, w, hh in CARGO:
        fr = fn()
        check_fill(name, fr, w, hh)
        n = len(fr)
        if name == 'goat':
            put(name, strip(fr), 'cargo', w, hh, frames=n, anims={'idle': [0, 1, 1], 'chew': [0, 2, 4], 'bleat': [2, 1, 1], 'blink': [3, 1, 1]})
        else:
            put(name, strip(fr), 'cargo', w, hh, frames=n, fps=6)
        import icons as IC
        ic = IC.icon(name)
        put('ic_' + name, ic, 'cargo')
        allfr.append(fr); icons.append(ic)
        gif('b_cargo_%s' % name, fr, scale=8, fps=3)
    preview('b_cargo_f0', [f[0] for f in allfr], scale=6, cols=8, bg='#c4e6f3')
    preview('b_cargo_f1', [f[1] for f in allfr], scale=6, cols=8, bg='#c4e6f3')
    goatfr = allfr[3]
    strip_preview('b_goat', goatfr, scale=10)
    gif('b_goat', [goatfr[0], goatfr[0], goatfr[1], goatfr[0], goatfr[1], goatfr[0], goatfr[2], goatfr[2], goatfr[0], goatfr[3]], scale=8, fps=4)
    preview('b_cargo_icons', icons, scale=8, cols=8, bg='#f4ecd6')
    # staplingsprov: en hög last på Tuffis med 6 mittbitar
    tower(allfr)


def tower(allfr):
    names = [c[0] for c in CARGO]
    F = dict(zip(names, [f[0] for f in allfr]))
    st = Image.open(os.path.join(ASSETS, 'boats/tug_stern.png'))
    md = Image.open(os.path.join(ASSETS, 'boats/tug_mid.png'))
    bw = Image.open(os.path.join(ASSETS, 'boats/tug_bow.png'))
    W = st.width + 8 * 8 + bw.width
    sc = Image.new('RGBA', (W + 20, 150), h('#c4e6f3'))
    rect(sc, 0, 150 - 40 + 31 - 10, sc.width, 30, '#5aa3d4')
    by = 150 - 40 - 10 + 0
    bx = 10
    sc.alpha_composite(st, (bx, by))
    for k in range(8):
        sc.alpha_composite(md, (bx + st.width + 8 * k, by))
    sc.alpha_composite(bw, (bx + st.width + 64, by))
    deck = by + 22
    x = bx + st.width + 1
    stack = [['piano', 'cake'], ['crate', 'goat'], ['barrel', 'haybale', 'lens'], ['milkcan', 'clock'],
             ['fishbox', 'crate_long', 'sack'], ['chair', 'plant', 'tuba'], ['bathtub']]
    # sex staplar bredvid varandra
    cols = [['piano', 'goat', 'cake'], ['crate', 'crate_long', 'lens'], ['bathtub', 'haybale', 'milkcan'],
            ['fishbox', 'sack', 'chair', 'plant'], ['barrel', 'clock', 'tuba']]
    for c in cols:
        y = deck
        wmax = max(F[n].width for n in c)
        for n in c:
            im = F[n]
            y -= im.height
            sc.alpha_composite(im, (x + (wmax - im.width) // 2, y))
        x += wmax + 1
        if x > sc.width - 20:
            break
    sc.resize((sc.width * 4, sc.height * 4), Image.NEAREST).convert('RGB').save(os.path.join(PREV, 'b_cargo_on_tug.png'))
