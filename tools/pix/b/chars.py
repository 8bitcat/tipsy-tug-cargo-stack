# -*- coding: utf-8 -*-
"""B3: figurerna – hamnkapten Kajsa (24x36 + porträtt 40x40), tre öbor (14x22) och måsar."""
from lib import *

OUT = 'inkwarm'
HAIR = (mix('r4', 'w4', 0.4), mix('r3', 'w3', 0.5), mix('r5', 'w5', 0.5))   # rödbrun fläta: ljus, bas, mörk


def thick(L_, p0, p1, r, c):
    n = int(max(abs(p1[0] - p0[0]), abs(p1[1] - p0[1])) * 2) + 2
    for k in range(n + 1):
        t = k / n
        x = p0[0] + (p1[0] - p0[0]) * t; y = p0[1] + (p1[1] - p0[1]) * t
        ell(L_, x, y, r, r, c)


def arm(W, Hh, sh, el, hand, sleeve=('y2', 'y3', 'y4'), skin='k1', r=1.3, hr=1.2, cuff=None):
    L_ = new(W, Hh)
    thick(L_, sh, el, r, sleeve[1])
    thick(L_, el, hand, r, sleeve[1])
    shade(L_, sleeve[0], sleeve[1], sleeve[2])
    if cuff:
        ell(L_, hand[0] * 0.8 + el[0] * 0.2, hand[1] * 0.8 + el[1] * 0.2, r, r, cuff)
    ell(L_, hand[0], hand[1], hr, hr, skin)
    return L_


def layer_comp(dst, layers, ink=OUT):
    for l in layers:
        if l is None:
            continue
        outline(l, ink)
        dst.alpha_composite(l)
    return dst


# ================================================================== Kajsa
KW, KH = 24, 36


def kajsa_head(dy=0, dx=0, mood='smile', look=0):
    L_ = new(KW, KH)
    cx = 11.5 + dx
    # ansiktet
    ell(L_, cx, 11.6 + dy, 4.7, 4.3, 'k1')
    # öron
    px(L_, int(cx - 5), 11 + dy, 'k2'); px(L_, int(cx + 6), 11 + dy, 'k2')
    # hår under mössan
    for x in range(int(cx - 4), int(cx + 5)):
        px(L_, x, 8 + dy, HAIR[1])
    for y in (9, 10):
        px(L_, int(cx - 4), y + dy, HAIR[1]); px(L_, int(cx + 5), y + dy, HAIR[1])
    px(L_, int(cx - 3), 9 + dy, HAIR[2]); px(L_, int(cx + 4), 9 + dy, HAIR[2])
    # skepparmössan
    for y in range(3, 8):
        hw = 5.6 if y >= 5 else (4.6 if y == 4 else 3.6)
        for x in range(int(round(cx - hw)), int(round(cx + hw)) + 1):
            c = 'b5'
            if x <= cx - hw + 1.5:
                c = 'b4'
            if x >= cx + hw - 1.5:
                c = 'b6'
            if y == 3:
                c = 'b4'
            px(L_, x, y + dy, c)
    hline(L_, int(cx - 5), int(cx + 6), 7 + dy, 'b7')                  # band
    hline(L_, int(cx - 5), int(cx + 6), 8 + dy, 'b8')                  # skärm
    pts(L_, [(int(cx), 5 + dy), (int(cx) + 1, 5 + dy)], 'y3'); px(L_, int(cx), 5 + dy, 'y1')  # märke
    hline(L_, int(cx - 2), int(cx + 3), 4 + dy, 'b4')
    # ansiktsdrag
    ex0, ex1 = int(cx - 2) + look, int(cx + 3) + look
    ey = 10 + dy
    if mood == 'blink':
        hline(L_, ex0 - 1, ex0, ey + 1, 'ink2'); hline(L_, ex1, ex1 + 1, ey + 1, 'ink2')
    elif mood in ('joy',):
        pts(L_, [(ex0 - 1, ey + 1), (ex0, ey), (ex0 + 1, ey + 1)], 'ink2')
        pts(L_, [(ex1 - 1, ey + 1), (ex1, ey), (ex1 + 1, ey + 1)], 'ink2')
    else:
        vline(L_, ex0, ey, ey + 1, 'ink2'); vline(L_, ex1, ey, ey + 1, 'ink2')
        px(L_, ex0, ey, 'ink'); px(L_, ex1, ey, 'ink')
    if mood == 'worry':
        px(L_, ex0 - 1, ey - 1, 'w5'); px(L_, ex0, ey - 2 if False else ey - 1, HAIR[2])
        px(L_, ex1 + 1, ey - 1, 'w5'); px(L_, ex1, ey - 1, HAIR[2])
    # kinder + näsa
    px(L_, ex0 - 1, ey + 2, 'p2'); px(L_, ex1 + 1, ey + 2, 'p2')
    px(L_, int(cx) + look, ey + 2, 'k2')
    m = int(cx); my = 13 + dy
    if mood in ('smile', 'blink'):
        pts(L_, [(m - 1, my), (m, my + 1), (m + 1, my + 1), (m + 2, my)], 'inkwarm')
    elif mood in ('open', 'joy'):
        pts(L_, [(m - 1, my), (m, my), (m + 1, my), (m + 2, my), (m - 1, my + 1), (m + 2, my + 1), (m, my + 2), (m + 1, my + 2)], 'inkwarm')
        pts(L_, [(m, my + 1), (m + 1, my + 1)], 'r2')
    elif mood == 'worry':
        pts(L_, [(m, my), (m + 1, my), (m, my + 1), (m + 1, my + 1)], 'inkwarm')
    return L_


def kajsa_braid(dy=0):
    L_ = new(KW, KH)
    for y in range(11, 23):
        x = 5 if y > 13 else 6
        c = HAIR[0] if (y % 3 == 0) else (HAIR[1] if y % 3 == 1 else HAIR[2])
        px(L_, x + dx_braid(y), y + dy, c); px(L_, x + 1 + dx_braid(y), y + dy, HAIR[1] if c != HAIR[1] else HAIR[2])
    pts(L_, [(5, 23 + dy), (6, 23 + dy)], 'b4')                      # snodd
    pts(L_, [(5, 24 + dy), (6, 24 + dy), (5, 25 + dy)], HAIR[1])
    return L_


def dx_braid(y):
    return 0


def kajsa_body(dy=0, mood='smile'):
    L_ = new(KW, KH)
    cx = 11.5
    # stövlar (står still i alla rutor: foten hoppar aldrig)
    # stora gröna gummistövlar med ljus kant upptill
    for x0, w_ in ((6, 5), (13, 5)):
        rect(L_, x0, 29, w_, 6, 'g5')
        vline(L_, x0, 30, 33, 'g4'); px(L_, x0 + 1, 30, 'g4')
        vline(L_, x0 + w_ - 1, 30, 33, 'g6')
        hline(L_, x0, x0 + w_ - 1, 29, 'g3')
        hline(L_, x0, x0 + w_ - 1, 34, 'n2')
    # byxben
    rect(L_, 8, 28, 3, 1, 'b6'); rect(L_, 13, 28, 3, 1, 'b6')
    # regnrocken (A-linje)
    for y in range(16 + dy, 29):
        t = (y - 16 - dy) / 12.0
        hw = 4.6 + 2.0 * t if y > 16 + dy else 4.0
        for x in range(int(round(cx - hw)), int(round(cx + hw)) + 1):
            c = 'y3'
            if x <= cx - hw + 1.2:
                c = 'y2'
            elif x >= cx + hw - 1.2:
                c = 'y4'
            px(L_, x, y, c)
    hline(L_, 5, 18, 28, 'y4')
    # mittkant + knappar
    vline(L_, 12, 18 + dy, 28, 'y4')
    for y in (20, 23, 26):
        px(L_, 11, y + (dy if y < 21 else 0), 'w4')
    # krage
    pts(L_, [(9, 16 + dy), (10, 17 + dy), (14, 16 + dy), (13, 17 + dy)], 'y2')
    pts(L_, [(11, 16 + dy), (12, 16 + dy)], 'k2')                       # halsen
    # fickor
    hline(L_, 7, 9, 24, 'y4'); hline(L_, 14, 16, 24, 'y4')
    # visselpipa i snöre
    pts(L_, [(10, 17 + dy), (10, 18 + dy), (11, 19 + dy)], 'r4')
    pts(L_, [(12, 19 + dy), (13, 19 + dy), (13, 20 + dy)], 'i1'); px(L_, 14, 19 + dy, 'i3')
    return L_


def kajsa(pose, f):
    W, Hh = KW, KH
    dy = 0; mood = 'smile'; look = 0; hdx = 0
    shL, shR = (7.0, 18.0), (16.0, 18.0)
    back = []; front = []
    if pose == 'idle':
        dy = (0, 0, 1, 1)[f]
        mood = 'blink' if f == 3 else 'smile'
        front = [arm(W, Hh, (shL[0], shL[1] + dy), (5.2, 21.5 + dy), (5.2, 25.0 + dy * 0.5)),
                 arm(W, Hh, (shR[0], shR[1] + dy), (17.8, 21.5 + dy), (17.8, 25.0 + dy * 0.5))]
    elif pose == 'wave':
        mood = 'open' if f in (1, 2) else 'smile'
        hx = (19.5, 21.0, 19.5, 18.0)[f]
        back = []
        front = [arm(W, Hh, shL, (5.2, 21.5), (5.2, 25.0)),
                 arm(W, Hh, shR, (19.5, 14.5), (hx, 9.0))]
    elif pose == 'point':
        look = 1; mood = 'open' if f == 1 else 'smile'
        front = [arm(W, Hh, shL, (5.2, 21.5), (5.2, 25.0)),
                 arm(W, Hh, shR, (19.0, 17.0), (21.5, 16.0 + f * 0.0))]
    elif pose == 'cheer':
        dy = (0, 1, 0, 1)[f]
        mood = 'joy'
        hy = (6.0, 7.5, 6.0, 7.5)[f]
        front = [arm(W, Hh, (shL[0], shL[1] + dy), (4.5, 13.0 + dy), (4.0, hy)),
                 arm(W, Hh, (shR[0], shR[1] + dy), (18.5, 13.0 + dy), (19.0, hy))]
    elif pose == 'worry':
        mood = 'worry'; hdx = (0, 0)[f]
        dy = f
        front = [arm(W, Hh, (shL[0], shL[1] + dy), (5.0, 20.0 + dy), (7.4, 13.6 + dy)),
                 arm(W, Hh, (shR[0], shR[1] + dy), (18.0, 20.0 + dy), (15.6, 13.6 + dy))]
    im = new(W, Hh)
    body = kajsa_body(dy, mood)
    head = kajsa_head(dy, hdx, mood, look)
    braid = kajsa_braid(dy)
    layer_comp(im, back + [body, head, braid] + front)
    # pekfinger
    if pose == 'point':
        px(im, 23, 16, 'k1'); px(im, 23, 15, OUT); px(im, 23, 17, OUT)
    return im


KAJSA_ANIMS = [('idle', 4, 4), ('wave', 4, 6), ('point', 2, 3), ('cheer', 4, 8), ('worry', 2, 4)]


# ------------------------------------------------------------------ porträtt 40x40
def portrait(mood):
    im = new(40, 40)
    cx = 19.5
    # axlar / regnrock (nederst)
    R = new(40, 40)
    for y in range(31, 40):
        hw = 13 + (y - 31) * 0.8
        for x in range(int(cx - hw), int(cx + hw) + 1):
            px(R, x, y, 'y3')
    shade(R, 'y2', 'y3', 'y4')
    for y in range(31, 40):
        px(R, int(cx), y, 'y4'); px(R, int(cx) + 1, y, 'y5')
    # krage
    for k in range(5):
        pts(R, [(int(cx) - 6 + k, 30 + k), (int(cx) + 7 - k, 30 + k)], 'y2')
    pts(R, [(15, 36), (16, 37), (17, 38), (18, 38)], 'r4')               # snöret
    rect(R, 18, 37, 3, 2, 'i1'); px(R, 20, 38, 'i3')                     # visselpipa
    # hals
    N = new(40, 40)
    rect(N, 16, 27, 8, 5, 'k2')
    # ansikte
    F = new(40, 40)
    ell(F, cx, 20.5, 10.2, 9.6, 'k1')
    shade(F, 'k1', 'k1', 'k2')
    ell(F, cx - 10.4, 21, 1.5, 2.2, 'k2'); ell(F, cx + 10.4, 21, 1.5, 2.2, 'k2')
    # hår (rödbrunt) under mössan + flätan över axeln
    Hr = new(40, 40)
    for x in range(9, 31):
        for y in range(11, 15):
            if y < 13 or x < 13 or x > 26:
                px(Hr, x, y, HAIR[1])
    for y in range(11, 21):
        px(Hr, 9, y, HAIR[1]); px(Hr, 30, y, HAIR[1])
    for y in range(13, 19):
        px(Hr, 10, y, HAIR[2]); px(Hr, 29, y, HAIR[2])
    for y in range(18, 38):
        x = 6 + (1 if y > 26 else 0)
        c = (HAIR[0], HAIR[1], HAIR[2])[(y // 2) % 3]
        rect(Hr, x, y, 3, 1, c)
        px(Hr, x + ((y // 2) % 2) * 2, y, HAIR[2])
    rect(Hr, 6, 35, 4, 1, 'b4')
    # mössa
    Cp = new(40, 40)
    for y in range(2, 12):
        hw = 12.5 if y >= 6 else (10.5 if y >= 4 else 8.0)
        for x in range(int(round(cx - hw)), int(round(cx + hw)) + 1):
            px(Cp, x, y, 'b5')
    shade(Cp, 'b4', 'b5', 'b6')
    hline(Cp, 8, 31, 10, 'b7'); hline(Cp, 8, 31, 11, 'b8'); hline(Cp, 9, 30, 12, 'b8')
    hline(Cp, 12, 27, 4, 'b4')
    rect(Cp, 18, 6, 4, 3, 'y3'); px(Cp, 18, 6, 'y1'); px(Cp, 21, 8, 'y4')
    im2 = new(40, 40)
    layer_comp(im2, [R, N, Hr, F, Cp])
    # ansiktsdrag
    e0, e1 = 15, 24
    ey = 18
    def eyes(open_=True, big=False):
        for ex in (e0, e1):
            if open_:
                rect(im2, ex, ey, 2, 3 + big, 'ink2')
                px(im2, ex, ey, 'white')
            else:
                pts(im2, [(ex - 1, ey + 1), (ex, ey), (ex + 1, ey), (ex + 2, ey + 1)], 'ink2')
    if mood == 'neutral':
        eyes()
        hline(im2, 18, 21, 26, 'inkwarm'); px(im2, 17, 25, 'inkwarm'); px(im2, 22, 25, 'inkwarm')
    elif mood == 'happy':
        eyes(False)
        rect(im2, 17, 25, 6, 2, 'inkwarm'); hline(im2, 18, 21, 27, 'inkwarm')
        hline(im2, 18, 21, 26, 'r2'); px(im2, 16, 24, 'inkwarm'); px(im2, 23, 24, 'inkwarm')
        hline(im2, 18, 21, 25, 'white')
    elif mood == 'wow':
        eyes(True, True)
        pts(im2, [(e0 - 1, ey - 3), (e0, ey - 3), (e0 + 1, ey - 3), (e1, ey - 3), (e1 + 1, ey - 3), (e1 + 2, ey - 3)], HAIR[2])
        rect(im2, 18, 25, 4, 4, 'inkwarm'); rect(im2, 19, 26, 2, 2, 'r4')
    elif mood == 'worry':
        eyes()
        pts(im2, [(e0 - 1, ey - 2), (e0, ey - 3), (e0 + 1, ey - 3), (e1, ey - 3), (e1 + 1, ey - 3), (e1 + 2, ey - 2)], HAIR[2])
        pts(im2, [(17, 27), (18, 26), (19, 26), (20, 26), (21, 26), (22, 27)], 'inkwarm')
        px(im2, 28, 16, 'b3'); px(im2, 28, 17, 'b2')                      # svettdroppe
    # kinder, näsa, fräknar
    if mood != 'worry':
        rect(im2, 12, 22, 2, 1, 'p2'); rect(im2, 26, 22, 2, 1, 'p2')
    pts(im2, [(19, 22), (20, 22)], 'k2'); px(im2, 20, 23, 'k3')
    for x, y in ((13, 21), (15, 22), (25, 22), (27, 21)):
        px(im2, x, y, 'k3')
    return im2


# ================================================================== öborna 14x22
ISL = {
    #       tröja (ljus, bas, mörk),      ben,   skor,  hud
    'a': (('b5', 'b6', 'b7'), 'i4', 'n2'),     # fiskare: sydväst, blå tröja, grått skägg
    'b': (('r2', 'r3', 'r4'), 'r4', 'w5'),     # dam: röd klänning, vitt förkläde, grå knut
    'c': (('c1', 'c2', 'c3'), 'b6', 'r4'),     # barn: randig tröja, röd keps
}


def islander(kind, pose, f):
    W, Hh = 14, 22
    (cl, cb, cd), legs, shoes = ISL[kind]
    child = kind == 'c'
    jump = 2 if (pose == 'cheer' and f == 0) else 0
    sad = pose == 'sad'
    hd = 1 if sad else 0
    top = 6 if child else 2                 # barnet är kortare
    hy = top + 4 + hd                       # huvudets mitt
    b0 = hy + 4                             # kroppens översta rad
    by = 20                                 # skornas rad
    L_ = new(W, Hh)
    # ben + skor
    for x0 in (5, 7):
        vline(L_, x0, by - 2, by - 1, legs); vline(L_, x0 + 1, by - 2, by - 1, legs)
        hline(L_, x0, x0 + 1, by, shoes)
    px(L_, 4, by, shoes); px(L_, 9, by, shoes)
    # kropp
    for y in range(b0, by - 2):
        t = (y - b0) / max(1, (by - 3) - b0)
        hw = 2.4 + (1.4 * t if kind == 'b' else 0.4 * t)
        for x in range(int(round(6.5 - hw)), int(round(6.5 + hw)) + 1):
            c = cb
            if x <= 6.5 - hw + 0.6:
                c = cl
            elif x >= 6.5 + hw - 0.6:
                c = cd
            if kind == 'c' and (y - b0) % 2 == 1:
                c = 'b5' if c != cd else 'b6'
            px(L_, x, y, c)
    if kind == 'b':                          # vitt förkläde
        for y in range(b0 + 2, by - 2):
            hline(L_, 5, 7, y, 'c1'); px(L_, 8, y, 'c2')
        hline(L_, 4, 9, b0 + 2, 'c1')
    if kind == 'a':                          # gul oljerockskant nertill
        hline(L_, 4, 9, by - 3, 'y3')
    # armar (1 px ärm + hand), ritade i samma lager så att konturen blir en
    skin = 'k1'
    sl = cl if kind != 'c' else 'c1'
    if pose == 'cheer':
        k = f                                 # armarna lite olika högt i rutorna
        for (x, y) in ((3, b0), (2, b0 - 1), (2, b0 - 2 + k)):
            px(L_, x, y, sl)
        for (x, y) in ((10, b0), (11, b0 - 1), (11, b0 - 2 + k)):
            px(L_, x, y, cd if kind != 'c' else 'c2')
        px(L_, 2, b0 - 3 + k, skin); px(L_, 11, b0 - 3 + k, skin)
    else:
        drop = 1 if sad else 0
        vline(L_, 3, b0 + drop, b0 + 3, sl); px(L_, 3, b0 + 4, skin)
        if pose == 'idle' and f == 1:         # vinkar lite med ena handen
            pts(L_, [(10, b0), (11, b0 - 1)], cd if kind != 'c' else 'c2'); px(L_, 11, b0 - 2, skin)
        else:
            vline(L_, 10, b0 + drop, b0 + 3, cd if kind != 'c' else 'c2'); px(L_, 10, b0 + 4, skin)
    # huvud
    ell(L_, 6.5, hy, 3.2, 3.4, 'k1')
    px(L_, 3, hy, 'k2'); px(L_, 10, hy, 'k2')
    if kind == 'a':      # sydväst
        hline(L_, 4, 9, hy - 4, 'y2'); hline(L_, 3, 10, hy - 3, 'y3'); hline(L_, 2, 11, hy - 2, 'y4')
        px(L_, 11, hy - 1, 'y4'); px(L_, 2, hy - 1, 'y4')
        pts(L_, [(4, hy + 2), (5, hy + 2), (8, hy + 2), (9, hy + 2), (5, hy + 3), (6, hy + 3), (7, hy + 3), (8, hy + 3), (6, hy + 4), (7, hy + 4)], 's1')
        px(L_, 9, hy + 3, 's2')
    elif kind == 'b':    # grå knut
        hline(L_, 4, 9, hy - 3, 's1'); hline(L_, 3, 10, hy - 2, 's2')
        px(L_, 3, hy - 1, 's2'); px(L_, 10, hy - 1, 's3')
        ell(L_, 6.5, hy - 4.6, 1.6, 1.2, 's2'); px(L_, 6, hy - 5, 's1')
    else:                # röd keps, skärmen åt höger
        hline(L_, 4, 9, hy - 3, 'r2'); hline(L_, 3, 9, hy - 2, 'r3')
        hline(L_, 8, 12, hy - 1, 'r4')
        px(L_, 3, hy - 1, HAIR[1]); px(L_, 3, hy, HAIR[1])
    if f == 1 and pose == 'cheer':
        pass
    L_ = shift(L_, 0, -jump)
    outline(L_, 'inkwarm')
    im = L_
    hy -= jump
    # ansikte
    ex0, ex1, ey = 5, 8, hy
    if pose == 'cheer':
        for ex in (ex0, ex1):
            pts(im, [(ex - 1, ey), (ex, ey - 1), (ex + 1, ey)] if False else [(ex, ey - 1), (ex - 1, ey), (ex + 1, ey)], 'ink2')
        if kind != 'a':
            pts(im, [(6, hy + 2), (7, hy + 2)], 'r4')
        else:
            pts(im, [(6, hy + 2), (7, hy + 2)], 'r4')
    elif sad:
        px(im, ex0, ey, 'ink2'); px(im, ex1, ey, 'ink2')
        px(im, ex0 - 1, ey - 1, 'ink2'); px(im, ex1 + 1, ey - 1, 'ink2')
        if kind != 'a':
            pts(im, [(6, hy + 2), (7, hy + 2)], 'k3')
        if f == 1:
            px(im, ex1, ey + 1, 'b3'); px(im, ex1, ey + 2, 'b2')
    else:
        px(im, ex0, ey, 'ink2'); px(im, ex1, ey, 'ink2')
        if kind != 'a':
            px(im, 6, hy + 2, 'k3'); px(im, 7, hy + 2, 'k3')
    if kind != 'a':
        px(im, ex0 - 1, ey + 1, 'p2'); px(im, ex1 + 1, ey + 1, 'p2')
    return im


ISL_ANIMS = [('idle', 2, 2), ('cheer', 2, 6), ('sad', 2, 2)]


# ================================================================== måsar
GULL_BODY = {3: '...........hh...', 4: '..........hhehy.', 5: '...cwwwwwwwhhh..', 6: '..ccwwwwwwwwww..', 7: '....ssssssss....'}
GULL_WINGS = [
    {0: '...kg...........', 1: '....gg..i.......', 2: '....ggg.ii......', 3: '.....gggi.......', 4: '......ggg.......'},
    {3: '..kgg...........', 4: '...ggggg........', 5: '.....ggg........'},
    {5: '......gg........', 6: '.....ggg........', 7: '....ggg.........', 8: '..kgg...........'},
    {3: '..kgg...........', 4: '...ggggg........', 5: '.....ggg........'},
]
GULL_LEG = {'k': 'n2', 'g': 'i2', 'i': 'i3', 'w': 'c1', 'h': 'c1', 'c': 'c2', 's': 'c3', 'e': 'ink2', 'y': 'y3'}


def gull_fly(f):
    im = new(16, 10)
    rows = [GULL_BODY.get(y, '') for y in range(10)]
    grid(im, 0, 0, rows, GULL_LEG)
    wing = [GULL_WINGS[f].get(y, '') for y in range(10)]
    grid(im, 0, 0, wing, GULL_LEG)
    outline(im, 'ink')
    return im


def gull_sit(f):
    im = new(12, 10)
    L_ = new(12, 10)
    ell(L_, 5.0, 5.5, 3.6, 2.3, 'c1')                              # kropp
    ell(L_, 7.6, 3.0, 1.8, 1.7, 'c1')                              # huvud
    for x in range(1, 7):                                          # vinge (grå) med svart spets
        px(L_, x, 5, 'i2'); px(L_, x, 4 if x < 6 else 5, 'i2')
    pts(L_, [(1, 5), (0, 5), (1, 4)], 'n2')
    shade(L_, 'white', 'c1', 'c2', only='c1')
    pts(L_, [(4, 8), (6, 8)], 'y4')                                # fötter
    outline(L_, 'ink')
    im.alpha_composite(L_)
    pts(im, [(10, 3), (11, 3)], 'y3'); px(im, 10, 4, 'r3')
    if f == 0:
        px(im, 8, 2, 'ink2')
    else:
        px(im, 8, 2, 'c2')
    return im


def build(put):
    fr = []
    anims = {}
    for name, n, fps in KAJSA_ANIMS:
        anims[name] = [len(fr), n, fps]
        fr += [kajsa(name, k) for k in range(n)]
    assert len(fr) == 16
    put('kajsa', strip(fr), 'chars', 24, 36, frames=16, anims=anims)
    strip_preview('b_kajsa', fr, scale=6, perrow=8)
    for name, n, fps in KAJSA_ANIMS:
        a = anims[name]
        gif('b_kajsa_%s' % name, fr[a[0]:a[0] + a[1]], scale=6, fps=fps)
    pp = []
    for m in ('neutral', 'happy', 'wow', 'worry'):
        im = portrait(m)
        put('kajsa_face_' + m, im, 'chars')
        pp.append(im)
    preview('b_kajsa_faces', pp, scale=6, cols=4, bg='#f4ecd6')
    allisl = []
    for kind in 'abc':
        fr = []; anims = {}
        for name, n, fps in ISL_ANIMS:
            anims[name] = [len(fr), n, fps]
            fr += [islander(kind, name, k) for k in range(n)]
        put('islander_' + kind, strip(fr), 'chars', 14, 22, frames=len(fr), anims=anims)
        allisl += fr
        gif('b_islander_%s_cheer' % kind, fr[2:4], scale=8, fps=6)
    strip_preview('b_islanders', allisl, scale=8, perrow=6)
    g = [gull_fly(k) for k in range(4)]
    put('gull', strip(g), 'chars', 16, 10, frames=4, fps=8)
    gs = [gull_sit(k) for k in range(2)]
    put('gull_sit', strip(gs), 'chars', 12, 10, frames=2, fps=2)
    strip_preview('b_gulls', g + gs + [new(16, 10)], scale=10)
    gif('b_gull', g, scale=8, fps=8)
