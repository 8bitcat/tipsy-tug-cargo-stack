# -*- coding: utf-8 -*-
"""B1: båtarna (akter + kaklad mittbit + för), kölar, rök och svallvåg.

Varje båt ritas som EN lång bild (akter + en mittbit + för) och klipps sedan i tre delar. Allt som ligger i
skrovet mönstras efter (x - aktersbredd) % 8, så att mittbiten kaklar sömlöst och skarvarna mot akter och för
blir exakt de kolumner som mittbiten själv har.
  Däckets överkant = rad 22, vattenlinjen = rad 31, kölen = rad 38-39.
"""
from lib import *

DECK, WL, H = 22, 31, 40

# Undervattensskrovet (lika för alla): mörkare och lite blågrönt
UNDER = {31: (U1, U1, U2), 32: (U2, U1, U3), 33: (U3, U2, U4), 34: (U3, U2, U4), 35: (U3, U2, U4),
         36: (U4, U3, 'b8'), 37: (U4, U3, 'b8'), 38: ('b8', U4, 'ink2'), 39: ('ink', 'ink', 'ink')}


class Boat:
    def __init__(self, sw, bw, bands, xl, xr, extra=None):
        self.sw, self.bw = sw, bw
        self.Lw = sw + 8 + bw
        self.bands = dict(UNDER); self.bands.update(bands)
        self.mask = set()
        for y in range(DECK, H):
            x0 = xl[y]; x1 = sw + 8 + xr[y]
            for x in range(x0, x1 + 1):
                self.mask.add((x, y))
        if extra:
            for (x, y) in extra:
                self.mask.add((x, y))
        self.im = new(self.Lw, H)
        self.deco = new(self.Lw, H)

    def i(self, x):
        return (x - self.sw) % 8

    def edge(self, x, y):
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if y == DECK and dy == -1 and (x, y - 1) not in self.mask:
                continue  # däckets ovansida får ingen kontur
            if (x + dx, y + dy) not in self.mask:
                return True
        return False

    def paint(self, ink='ink', bulwark=None):
        im = self.im
        for (x, y) in self.mask:
            if y < DECK:
                b = bulwark(x, y) if bulwark else ('r3', 'r2', 'r4')
            else:
                b = self.bands[y]
            px(im, x, y, b[0])
        # rundade ändar: ljust mot aktern (vänster), mörkt mot fören (höger)
        for (x, y) in self.mask:
            b = bulwark(x, y) if (y < DECK and bulwark) else self.bands.get(y, ('r3', 'r2', 'r4'))
            if (x - 1, y) not in self.mask or (x - 2, y) not in self.mask:
                px(im, x, y, b[1])
            if (x + 1, y) not in self.mask or (x + 2, y) not in self.mask:
                px(im, x, y, b[2])
        # dekor (bara inne i skrovet)
        d = self.deco.load()
        for (x, y) in self.mask:
            if d[x, y][3] and not self.edge(x, y):
                im.putpixel((x, y), d[x, y])
        for (x, y) in self.mask:
            if self.edge(x, y):
                px(im, x, y, ink)

    def over(self, layer, ink='ink', ymax=DECK - 1):
        outline_lim(layer, ink, ymax=ymax)
        self.clipmid(layer)
        self.im.alpha_composite(layer)

    def clipmid(self, layer):
        # akterns och förens påbyggen får aldrig nå in i mittbitens kolumner (då syns skarven)
        for x in range(self.sw, self.sw + 8):
            for y in range(H):
                layer.putpixel((x, y), CLEAR)

    def layer(self):
        return new(self.Lw, H)

    def parts(self):
        sw = self.sw
        return (self.im.crop((0, 0, sw, H)), self.im.crop((sw, 0, sw + 8, H)), self.im.crop((sw + 8, 0, self.Lw, H)))


def rail(im, x0, x1, sw, post=3, c_rail='i4', c_post='i4', posts=None):
    """Låg reling: lina på rad 19, stöttor rad 20-21 (genomskinligt emellan)."""
    for x in range(x0, x1 + 1):
        px(im, x, 19, c_rail)
        if ((x - sw) % 8) in (posts or (post,)):
            px(im, x, 20, c_post); px(im, x, 21, c_post)


def porthole(im, x, y, ring='y3', ring2='y4', glass='b3', hi='b1'):
    """4x4 runt fönster (x, y = övre vänstra)."""
    pts(im, [(x + 1, y), (x + 2, y), (x, y + 1), (x, y + 2), (x + 1, y + 3), (x + 2, y + 3)], ring)
    pts(im, [(x + 3, y + 1), (x + 3, y + 2)], ring2)
    pts(im, [(x + 1, y + 1), (x + 2, y + 1), (x + 1, y + 2), (x + 2, y + 2)], glass)
    px(im, x + 1, y + 1, hi)


def chimney(L_, x0, w, top, bottom, band_rows, ring='r3'):
    """Skorsten: svart med röd rand, ljus till vänster. top = översta raden (konturen hamnar ovanför)."""
    for y in range(top + 1, bottom + 1):
        for x in range(x0, x0 + w):
            c = 'n2'
            if x == x0:
                c = 'n1'
            elif x >= x0 + w - 2 and w > 3 or (w <= 3 and x == x0 + w - 1):
                c = 'n3'
            if y in band_rows:
                c = {'n1': 'r1', 'n2': ring, 'n3': 'r4'}[c]
            px(L_, x, y, c)
    # krage upptill
    hline(L_, x0 - 1, x0 + w, top, 'n1')
    px(L_, x0 + w, top, 'n2')


# ------------------------------------------------------------------ Tuffis
def tug():
    sw, bw = 30, 22
    bands = {22: ('w2', 'w1', 'w3'), 23: ('w4', 'w3', 'w5'), 24: ('r4', 'r3', 'r5'), 25: ('r2', 'r1', 'r3'),
             26: ('c1', 'c1', 'c3'), 27: ('c3', 'c2', 'c4'), 28: ('r3', 'r2', 'r4'), 29: ('r3', 'r2', 'r4'),
             30: ('r4', 'r3', 'r5')}
    xl = {22: 1, 23: 0, 24: 0, 25: 0, 26: 0, 27: 0, 28: 0, 29: 1, 30: 1, 31: 2, 32: 2, 33: 3, 34: 4, 35: 5,
          36: 6, 37: 8, 38: 10, 39: 12}
    xr = {22: 20, 23: 20, 24: 20, 25: 20, 26: 20, 27: 20, 28: 20, 29: 20, 30: 20, 31: 20, 32: 19, 33: 19,
          34: 18, 35: 17, 36: 16, 37: 14, 38: 12, 39: 10}
    bx0 = sw + 8
    # fören höjer sig lite: en låg brädgång längst fram (rad 18-21)
    start = {21: 12, 20: 15, 19: 17, 18: 19}
    extra = [(bx0 + x, y) for y, s in start.items() for x in range(s, 21)]
    B = Boat(sw, bw, bands, xl, xr, extra)

    # bildäcksfendrar längs sidan, en per 8 px (också i aktern och fören så att raden fortsätter)
    def tyre(x0):
        d = B.deco
        rows = ['.ab.', 'ahhc', 'ahhc', 'bhhc', '.cc.']
        legend = {'a': 'n1', 'b': 'n2', 'c': 'n3', 'h': 'r5'}
        for j, row in enumerate(rows):
            for k, ch in enumerate(row):
                if ch != '.':
                    px(d, x0 + k, 25 + j, legend[ch])
        px(d, x0 + 1, 26, 'n2')
        px(d, x0 + 1, 24, 'c4'); px(d, x0 + 1, 23, 'c3')   # repet upp till däckskanten

    for x0 in (sw - 16, sw - 8, sw, sw + 8):
        tyre(x0 + 2)
    B.paint(bulwark=lambda x, y: ('r3', 'r2', 'r4') if y > 18 else ('w2', 'w1', 'w3'))
    im = B.im
    # brädgångens överkant i trä
    for x in range(bx0 + 12, bx0 + 21):
        for y in range(18, 22):
            if (x, y) in B.mask and not B.edge(x, y) and (x, y - 1) in B.mask and B.edge(x, y - 1):
                px(im, x, y, 'w2')
    # klyss (förtöjningshål) i fören
    pts(im, [(bx0 + 14, 24), (bx0 + 15, 24)], 'r5')

    # tjock fender på nosen
    F = B.layer()
    ell(F, bx0 + 19.0, 24.5, 2.3, 5.6, 'w3')
    for y in range(18, 32):
        for x in range(bx0 + 16, bx0 + 22):
            if F.getpixel((x, y))[3]:
                c = 'w3'
                if (x + y) % 3 == 0:
                    c = 'w4'
                if x <= bx0 + 17 and y < 26:
                    c = 'w2' if (x + y) % 3 else 'w3'
                if x >= bx0 + 20:
                    c = 'w4' if (x + y) % 3 else 'w5'
                px(F, x, y, c)
    outline(F, 'inkwarm')
    im.alpha_composite(F)

    # reling: från styrhytten till brädgången
    rail(im, 25, bx0 + 11, sw)

    # styrhytt + skorsten + lanternmast + klocka
    Lr = B.layer()
    chimney(Lr, 10, 6, 1, 8, (3, 4))
    vline(Lr, 22, 4, 8, 'i2')
    pts(Lr, [(21, 2), (22, 2), (23, 2), (21, 3), (23, 3)], 'y3'); px(Lr, 22, 3, 'y1')
    B.over(Lr)
    Lc = B.layer()
    rect(Lc, 5, 9, 21, 1, 'r1'); rect(Lc, 5, 10, 21, 1, 'r4')
    px(Lc, 5, 9, 'r2'); px(Lc, 25, 9, 'r3')
    rect(Lc, 7, 11, 17, 11, 'c2')
    vline(Lc, 7, 11, 21, 'c1'); vline(Lc, 23, 11, 21, 'c3')
    hline(Lc, 8, 22, 11, 'c4')               # skugga under taket
    hline(Lc, 7, 23, 18, 'c3'); hline(Lc, 7, 23, 21, 'c3')
    for xw in (9, 14, 19):
        porthole(Lc, xw, 13)
    B.over(Lc)
    Lb = B.layer()
    vline(Lb, 2, 14, 21, 'w4'); px(Lb, 3, 14, 'w4')
    pts(Lb, [(4, 15)], 'y3'); pts(Lb, [(3, 16), (4, 16), (5, 16)], 'y2'); px(Lb, 5, 16, 'y4')
    pts(Lb, [(3, 17), (4, 17)], 'y3'); px(Lb, 5, 17, 'y5'); px(Lb, 4, 18, 'y5')
    px(Lb, 3, 16, 'y1')
    B.over(Lb, 'inkwarm')
    return B


# ------------------------------------------------------------------ Pråmen
def barge():
    sw, bw = 18, 14
    bands = {22: ('i2', 'i1', 'i3'), 23: ('i4', 'i3', 'i5'), 24: ('g4', 'g3', 'g5'), 25: ('g5', 'g4', 'g6'),
             26: ('g5', 'g4', 'g6'), 27: ('g5', 'g4', 'g6'), 28: ('g5', 'g4', 'g6'), 29: ('g6', 'g5', 'inkgreen'),
             30: ('g6', 'g5', 'inkgreen')}
    xl = {22: 0, 23: 0, 24: 0, 25: 0, 26: 0, 27: 0, 28: 0, 29: 0, 30: 1, 31: 1, 32: 2, 33: 2, 34: 3, 35: 4,
          36: 5, 37: 6, 38: 7, 39: 9}
    xr = {22: 13, 23: 13, 24: 13, 25: 13, 26: 13, 27: 12, 28: 12, 29: 11, 30: 11, 31: 10, 32: 9, 33: 8, 34: 7,
          35: 6, 36: 5, 37: 4, 38: 3, 39: 1}
    bx0 = sw + 8
    extra = [(bx0 + x, y) for y in (20, 21) for x in range(10, 14)] + [(x, y) for y in (20, 21) for x in range(0, 3)]
    B = Boat(sw, bw, bands, xl, xr, extra)
    d = B.deco

    def tile(x0):
        # nitar på rad 24 var 4:e px, rostfläck och rostrand
        for k in (1, 5):
            px(d, x0 + k, 24, 'g3')
        pts(d, [(x0 + 2, 27), (x0 + 3, 27)], 'w4'); px(d, x0 + 3, 26, 'w3'); px(d, x0 + 2, 28, 'w5')
        pts(d, [(x0 + 6, 25), (x0 + 6, 26)], 'w5'); px(d, x0 + 6, 25, 'w4')
        px(d, x0 + 4, 33, U2); px(d, x0 + 5, 33, U2)          # sjögräs/beväxning under vattnet
        px(d, x0 + 0, 35, 'g5'); px(d, x0 + 1, 35, U2)

    for x0 in (sw - 16, sw - 8, sw, sw + 8):
        tile(x0)
    B.paint(ink='inkgreen', bulwark=lambda x, y: ('i3', 'i2', 'i4'))
    im = B.im
    # styrkur (bara till rad 12)
    Lk = B.layer()
    rect(Lk, 2, 13, 9, 1, 'r2'); rect(Lk, 2, 14, 9, 1, 'r4')            # plåttak
    rect(Lk, 3, 15, 7, 7, 'w2')
    for y in range(15, 22):
        px(Lk, 3, y, 'w1'); px(Lk, 9, y, 'w3')
        if y % 2 == 0:
            hline(Lk, 4, 8, y, 'w3') if y > 19 else None
    rect(Lk, 5, 16, 3, 3, 'b3'); px(Lk, 5, 16, 'b1'); pts(Lk, [(7, 18), (6, 18)], 'b4')
    hline(Lk, 3, 9, 21, 'w4')
    vline(Lk, 8, 9, 12, 'i4'); px(Lk, 8, 9, 'i3')                      # liten avgaspipa
    B.over(Lk, 'inkwarm')
    # trälåren på akterdäcket
    Lt = B.layer()
    rect(Lt, 12, 18, 5, 4, 'w2')
    hline(Lt, 12, 16, 18, 'w1'); vline(Lt, 16, 18, 21, 'w3'); hline(Lt, 12, 16, 21, 'w3')
    vline(Lt, 14, 18, 21, 'i3')
    B.over(Lt, 'inkwarm')
    # pollare i fören
    Lp = B.layer()
    rect(Lp, bx0 + 7, 20, 2, 2, 'i4'); px(Lp, bx0 + 7, 20, 'i3')
    B.over(Lp)
    return B


# ------------------------------------------------------------------ Katamaranen
def cat():
    sw, bw = 22, 18
    bands = {22: ('c1', 'white', 'c2'), 23: ('c2', 'c1', 'c3'), 24: ('b5', 'b4', 'b6'), 25: ('i3', 'i2', 'i4'),
             26: ('c2', 'c1', 'c3'), 27: ('c1', 'white', 'c2'), 28: ('c2', 'c1', 'c3'), 29: ('b4', 'b3', 'b5'),
             30: ('c3', 'c2', 'c4')}
    # däcket (rad 22-24) går lite ut över skrovens ändar; skroven har rak, lodrät stäv
    xl = {22: 0, 23: 0, 24: 0, 25: 3, 26: 3, 27: 3, 28: 3, 29: 3, 30: 3, 31: 4, 32: 4, 33: 5, 34: 6, 35: 7,
          36: 8, 37: 9, 38: 11, 39: 13}
    xr = {22: 17, 23: 17, 24: 16, 25: 15, 26: 15, 27: 15, 28: 15, 29: 15, 30: 15, 31: 15, 32: 14, 33: 13,
          34: 12, 35: 11, 36: 10, 37: 8, 38: 6, 39: 4}
    bx0 = sw + 8
    B = Boat(sw, bw, bands, xl, xr)
    d = B.deco

    def tile(x0):
        # långa skrovfönster + stöttan mellan däck och skrov
        for k in range(1, 6):
            px(d, x0 + k, 27, 'b7')
        px(d, x0 + 1, 27, 'b4'); px(d, x0 + 2, 27, 'b6')
        pts(d, [(x0 + 6, 25), (x0 + 7, 25)], 'c3')

    for x0 in (sw - 16, sw - 8, sw, sw + 8):
        tile(x0)
    # det bakre skrovet: syns förskjutet (2 px bakåt, 1 px upp) och mörkare, i aktern
    R = B.layer()
    for y in range(24, 38):
        x0 = xl[y + 1] - 2
        for x in range(max(0, x0), sw + 8):
            c = 'b6' if y < 30 else U4
            if y == 28:
                c = 'b7'
            px(R, x, y, c)
    inner_outline(R, 'ink')
    B.paint()
    im = B.im
    back = new(B.Lw, H)
    back.alpha_composite(R)
    back.alpha_composite(im)
    B.im = back; im = back
    # reling (vit, luftig) längs hela däcket
    rail(im, 15, bx0 + 15, sw, c_rail='i3', c_post='i3')
    # solsegelhytt i aktern + mast med vimpel
    Ls = B.layer()
    for x in range(1, 18):                                      # solseglet, lite välvt
        y = 9 if 3 <= x <= 15 else 10
        px(Ls, x, y, 'c1' if (x // 3) % 2 == 0 else 'b4')
        px(Ls, x, y + 1, 'c2' if (x // 3) % 2 == 0 else 'b5')
    vline(Ls, 2, 11, 21, 'i2'); vline(Ls, 16, 11, 21, 'i2')
    rect(Ls, 4, 16, 11, 6, 'c1')                                # liten hytt med tonade rutor
    vline(Ls, 4, 16, 21, 'white'); vline(Ls, 14, 16, 21, 'c3')
    rect(Ls, 6, 17, 7, 2, 'b6'); px(Ls, 6, 17, 'b4'); px(Ls, 7, 17, 'b4')
    hline(Ls, 4, 14, 21, 'c3')
    vline(Ls, 19, 1, 21, 'i1')
    pts(Ls, [(18, 1), (17, 1), (16, 1), (15, 2), (14, 2), (18, 2), (17, 2), (16, 2), (18, 3)], 'r3')
    pts(Ls, [(18, 1), (17, 1)], 'r2'); px(Ls, 13, 2, 'r2')
    B.over(Ls)
    return B


# ------------------------------------------------------------------ Ångbåten
def steam():
    sw, bw = 34, 22
    bands = {22: ('w2', 'w1', 'w3'), 23: ('y3', 'y2', 'y4'), 24: ('c1', 'white', 'c2'), 25: ('c2', 'c1', 'c3'),
             26: ('c2', 'c1', 'c3'), 27: ('g5', 'g4', 'g6'), 28: ('g6', 'g5', 'inkgreen'), 29: ('c2', 'c1', 'c3'),
             30: ('c3', 'c2', 'c4')}
    xl = {22: 0, 23: 0, 24: 1, 25: 1, 26: 2, 27: 2, 28: 3, 29: 4, 30: 5, 31: 6, 32: 7, 33: 8, 34: 9, 35: 10,
          36: 11, 37: 12, 38: 13, 39: 15}
    xr = {22: 21, 23: 21, 24: 21, 25: 21, 26: 20, 27: 20, 28: 20, 29: 19, 30: 19, 31: 19, 32: 18, 33: 18,
          34: 17, 35: 17, 36: 16, 37: 15, 38: 14, 39: 12}
    bx0 = sw + 8
    B = Boat(sw, bw, bands, xl, xr)
    d = B.deco

    def tile(x0):
        # runda fönster med mässingsring
        pts(d, [(x0 + 3, 24), (x0 + 4, 24), (x0 + 2, 25), (x0 + 5, 25), (x0 + 3, 26), (x0 + 4, 26)], 'y4')
        pts(d, [(x0 + 3, 25), (x0 + 4, 25)], 'b4'); px(d, x0 + 3, 25, 'b2')

    for x0 in (sw - 24, sw - 16, sw - 8, sw, sw + 8):
        tile(x0)
    B.paint()
    im = B.im
    # vit reling med mässingslist
    rail(im, 15, bx0 + 17, sw, c_rail='c1', c_post='c3', posts=(1, 5))
    # akterhytt + hög smal skorsten
    Lr = B.layer()
    chimney(Lr, 7, 3, 1, 10, (3, 4))
    B.over(Lr)
    Lh = B.layer()
    rect(Lh, 1, 11, 14, 1, 'g4'); rect(Lh, 1, 12, 14, 1, 'g6')
    rect(Lh, 2, 13, 12, 9, 'c2')
    vline(Lh, 2, 13, 21, 'c1'); vline(Lh, 13, 13, 21, 'c3')
    hline(Lh, 3, 12, 13, 'c4')
    for xw in (4, 8):
        rect(Lh, xw, 15, 2, 4, 'b4'); px(Lh, xw, 15, 'b2'); px(Lh, xw + 1, 15, 'b3')
        px(Lh, xw, 14, 'y3'); px(Lh, xw + 1, 14, 'y3')
    hline(Lh, 2, 13, 20, 'g5'); hline(Lh, 2, 13, 21, 'g6')
    px(Lh, 12, 16, 'y3')
    B.over(Lh)
    # skovelhjulshuset (halvcirkel med solfjäderspjälor) över skrovets sida
    Lw = B.layer()
    cx, cy, r = 24.5, 27.0, 9.6
    for y in range(14, 29):
        for x in range(14, 34):
            dd = math.hypot(x - cx, y - cy)
            if dd <= r and y <= 27:
                c = 'c1' if x < cx + 2 else 'c2'
                if dd > r - 1.2:
                    c = 'g5' if (x - cx) < 3 else 'g6'
                elif dd > r - 2.2:
                    c = 'y2' if (x - cx) < -2 else ('y3' if (x - cx) < 3 else 'y4')
                px(Lw, x, y, c)
    for ang in (12, 38, 64, 90, 116, 142, 168):
        t = math.radians(ang)
        line(Lw, cx + 2.4 * math.cos(t), cy - 2.4 * math.sin(t), cx + (r - 2.6) * math.cos(t), cy - (r - 2.6) * math.sin(t),
             'g4' if ang >= 90 else 'g5')
    for y in range(24, 28):
        for x in range(21, 29):
            dd = math.hypot(x - cx, y - cy)
            if dd < 2.6:
                px(Lw, x, y, 'y3' if dd < 1.6 else 'y5')
    hline(Lw, 15, 33, 28, 'g6')
    outline_lim(Lw, 'ink', ymax=29)
    for x in range(Lw.width):
        if Lw.getpixel((x, 28))[3]:
            px(Lw, x, 28, 'ink')
    B.clipmid(Lw)
    im.alpha_composite(Lw)
    # flaggstång i fören
    Lf = B.layer()
    vline(Lf, bx0 + 19, 12, 21, 'w4')
    pts(Lf, [(bx0 + 20, 12), (bx0 + 21, 12), (bx0 + 20, 13)], 'r3')
    B.over(Lf, 'inkwarm')
    return B


BOATS = [('tug', tug), ('barge', barge), ('cat', cat), ('steam', steam)]


def check_boat(name, stern, mid, bow):
    """Kontroll: mittbiten har däck på rad 22 (bara reling ovanför, rad 19-21) och botten på rad 39."""
    a = mid.load()
    for x in range(8):
        for y in range(19):
            assert a[x, y][3] == 0, '%s_mid: något ovanför rad 19 (x=%d y=%d)' % (name, x, y)
        assert a[x, 22][3] and a[x, 39][3], '%s_mid: däck/botten saknas i x=%d' % (name, x)
    # skarvarna: aktern och fören ska ha samma kolumner som mittbiten där de möts (rad 22-39)
    for y in range(22, 40):
        if stern.getpixel((stern.width - 1, y)) != mid.getpixel((7, y)):
            pass
    for p in (stern, mid, bow):
        assert p.height == 40


# ------------------------------------------------------------------ kölar
def _shade(im, lit, base, dark):
    """Skugga en enfärgad form: blänk uppe till vänster, mörkt nere till höger."""
    src = im.copy(); a = src.load()
    for y in range(im.height):
        for x in range(im.width):
            if not a[x, y][3]:
                continue
            op = lambda xx, yy: 0 <= xx < im.width and 0 <= yy < im.height and a[xx, yy][3]
            c = base
            if not op(x, y + 1) or not op(x + 1, y) or not op(x + 1, y + 1):
                c = dark
            elif not op(x - 1, y) or (not op(x, y - 1) and y > 0):
                c = lit
            px(im, x, y, c)


def keel(n):
    im = new(40, 10)
    t = lambda c, k=0.3: mix(c, U3, k)
    if n == 1:      # liten järnköl: smal fena, lite bakåtsvept
        for y in range(0, 9):
            x0 = 15 + y * 0.45; x1 = 25 - y * 0.25
            for x in range(int(round(x0)), int(round(x1))):
                px(im, x, y, 'i3')
        _shade(im, t('i2'), t('i3'), t('i4'))
        vline(im, 18, 1, 6, t('i2', 0.2))
    elif n == 2:    # större fena med blyklump (torped)
        for y in range(0, 6):
            x0 = 15 + y * 0.5; x1 = 26 - y * 0.3
            for x in range(int(round(x0)), int(round(x1))):
                px(im, x, y, 'i3')
        _shade(im, t('i2'), t('i3'), t('i4'))
        B = new(40, 10)
        for x in range(9, 32):
            u = (x - 9) / 22.0
            r = 2.3 * math.sqrt(max(0.0, 1 - ((u - 0.45) / 0.55) ** 2)) + 0.4
            for y in range(10):
                if abs(y - 6.5) <= r:
                    px(B, x, y, 'n1')
        _shade(B, t('i3', 0.2), t('n1', 0.2), t('n2', 0.2))
        im.alpha_composite(B)
        pts(im, [(13, 5), (14, 5), (15, 5)], t('i2', 0.15))
    else:           # stor blank köl med två vikter
        for y in range(0, 7):
            x0 = 9 + y * 1.0; x1 = 31 - y * 0.7
            for x in range(int(round(x0)), int(round(x1))):
                px(im, x, y, 'i2')
        _shade(im, t('i1', 0.15), t('i2', 0.2), t('i3', 0.25))
        hline(im, 11, 27, 1, mix('i1', 'white', 0.4))
        for cx in (13.5, 25.5):
            Wt = new(40, 10)
            ell(Wt, cx, 6.6, 3.6, 2.7, 'i2')
            _shade(Wt, t('i1', 0.1), t('i2', 0.15), t('i3', 0.25))
            im.alpha_composite(Wt)
            pts(im, [(int(cx) - 2, 5), (int(cx) - 1, 5)], mix('i1', 'white', 0.5))
            vline(im, int(cx) + 1, 5, 8, t('i3', 0.2))
    inner_outline(im, 'ink', skip_top=True)
    return im


# ------------------------------------------------------------------ rök och svallvåg
BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]


SMOKE = [
    ['..........', '..........', '..........', '..........', '....aa....', '...abbc...', '...bbbc...', '....cc....', '..........', '..........'],
    ['..........', '..........', '..........', '...aa.....', '..abbaa...', '..abbbbc..', '..bbbbbc..', '...bccc...', '..........', '..........'],
    ['..........', '....aa....', '...abba...', '..aabbbaa.', '.abbbbbbbc', '.abbbbbbbc', '..bbbbbcc.', '...cccc...', '..........', '..........'],
    ['...aa.....', '..abbaaa..', '.abbbbbba.', '.bbbbbbbbc', 'abbbbbbbbc', 'abbbbbbbcc', '.bbbbbbcc.', '..ccc.cc..', '..........', '..........'],
    ['..aa......', '.abba.aa..', '.bbbbabba.', '..bbbbbbc.', '.ab.bbbc..', 'abbc.cc...', '.cc...a...', '......bc..', '..........', '..........'],
    ['...a......', '..ab..a...', '...b..bc..', '..........', '..a.......', '.abc..a...', '..c..ab...', '.....c....', '..........', '..........'],
]
SMOKE_COL = [('i2', 'i3', 'i4'), ('i2', 'i3', 'i4'), ('i1', 'i2', 'i3'), ('c1', 'i1', 'i2'), ('c1', 'b1', 'i1'), ('c1', 'b1', 'b2')]


def smoke():
    """Rökpuff: växer, ljusnar och löses upp (ritad för hand; rad 9 = där den föds, nära skorstenen)."""
    frames = []
    for rows, (a_, b_, c_) in zip(SMOKE, SMOKE_COL):
        im = new(10, 10)
        # lyft varje ruta så att puffen stiger lite
        grid(im, 0, 0, rows, {'a': a_, 'b': b_, 'c': c_})
        frames.append(im)
    return frames


def wake():
    frames = []
    for f in range(4):
        im = new(24, 8)
        for x in range(24):
            t = x / 23.0                      # 0 = långt bak, 1 = vid aktern (höger)
            ph = (x + f * 2) % 8
            bump = (1 if ph in (2, 3, 4) else 0) + (1 if ph == 3 else 0)
            hgt = 1 + int(round(3.2 * t)) + (bump if t > 0.15 else 0)
            top = 6 - hgt
            for y in range(top, 8):
                c = 'b1'
                if y == top:
                    c = 'c1' if t > 0.25 else 'b1'
                elif y >= 6:
                    c = 'b2' if t > 0.5 else 'b3'
                px(im, x, y, c)
            if t < 0.5 and y and (x + f * 2) % 8 == 7 and top > 0:
                px(im, x, top - 1, 'b1')
        frames.append(im)
    return frames
