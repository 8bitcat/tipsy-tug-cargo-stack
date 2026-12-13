# -*- coding: utf-8 -*-
"""Gemensamma motivbitar för A: öar, hus, träd, moln, kaklings-veck och dis."""
from lib import *


def haze(im, c, t, skip=None):
    """Blanda alla synliga pixlar mot färgen c (dis på avstånd). skip = färger som ska lysa igenom (fönsterljus)."""
    p = im.load(); cc = col(c)
    sk = set(col(s)[:3] for s in (skip or []))
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = p[x, y]
            if a == 0 or (r, g, b) in sk:
                continue
            p[x, y] = (int(round(r + (cc[0] - r) * t)), int(round(g + (cc[1] - g) * t)),
                       int(round(b + (cc[2] - b) * t)), 255)
    return im


def fold(big, w):
    """Vik en bred bild (3*w) till w så att det som går över kanterna kommer in från andra sidan (sömlös kakling)."""
    out = new(w, big.height)
    for k in range(big.width // w):
        out.alpha_composite(big.crop((k * w, 0, k * w + w, big.height)))
    return out


def fold2(big, w, hh):
    """Vik i båda led (big = 3w × 3h)."""
    out = new(w, hh)
    for j in range(big.height // hh):
        for k in range(big.width // w):
            out.alpha_composite(big.crop((k * w, j * hh, k * w + w, j * hh + hh)))
    return out


def dome(im, cx, by, rx, ry, ramp, dith=0.6, bias=0.0):
    """Rundad hall/holme: övre halvan av en skuggad ellips med botten på rad by."""
    ball(im, cx, by, rx, ry, ramp, dith=dith, bias=bias, clip=lambda x, y: y <= by)


def rock_profile(im, xs, ys, by, ramp, dith=0.5, seed=1):
    """Klippa med en kantig/rundad överkant genom punkterna (xs, ys) ner till by. Skuggas efter lutning."""
    n = len(ramp)
    rnd = random.Random(seed)
    pts = list(zip(xs, ys))
    tops = {}
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        for x in range(int(x0), int(x1) + 1):
            t = (x - x0) / max(1, (x1 - x0))
            tt = (1 - math.cos(math.pi * t)) / 2
            tops[x] = y0 + (y1 - y0) * tt
    xs_sorted = sorted(tops)

    def slope_at(x):
        # utjämnad lutning: >0 = sluttar ner åt höger (bort från ljuset)
        a = tops.get(x - 3, tops[x]); b = tops.get(x + 3, tops[x])
        return (b - a) / 6.0
    for x in xs_sorted:
        top = tops[x]
        s = slope_at(x)
        for y in range(int(math.ceil(top)), by + 1):
            d = y - top
            # hällen: ljus överkant, mellanton i kroppen, mörkare mot botten; sidor bort från ljuset mörkare
            if d < 1.0:
                v = 0.05 + max(0, s) * 0.9
            elif d < 3.0:
                v = 0.3 + s * 0.6
            else:
                v = 0.5 + s * 0.45 + min(1.0, (d - 3) / 14.0) * 0.28
            # rundade skiktlinjer parallellt med överkanten (graniten spricker i skivor)
            dd = d - 7
            if dd >= 0 and int(dd) % 8 == 0 and (x + int(d)) % 11 < 7:
                v += 0.3
            k = v * n + (bay(x, y) - 0.5) * dith
            px(im, x, y, ramp[max(0, min(n - 1, int(k)))])
    return tops


def pine(im, x, by, hh, ramp=('g4', 'g5', 'g6'), trunk='w5'):
    """Tall/gran: smal stam, våningar av grenar. ramp = ljus, mellan, mörk."""
    vl(im, x, by - 2, by, trunk)
    top = by - hh + 1
    tiers = max(2, hh // 3)
    for y in range(top, by - 1):
        t = (y - top) / max(1, hh - 3)
        # sågtand: varje våning bredast i nederkant
        ph = ((y - top) * tiers / max(1, hh - 2)) % 1.0
        half = 0.5 + t * hh * 0.28 * (0.55 + ph * 0.6)
        hw = int(round(half))
        for dx in range(-hw, hw + 1):
            c = ramp[0] if dx < 0 and dx > -hw else (ramp[2] if dx >= hw - 0 and hw > 0 else ramp[1])
            if dx == -hw and hw > 0:
                c = ramp[1]
            px(im, x + dx, y, c)
    px(im, x, top, ramp[1])


def leafy(im, cx, by, r, ramp=('g2', 'g3', 'g4', 'g5'), trunk='w4', rnd=None, th=None):
    """Lövträd: rund krona på en kort stam."""
    th = th if th is not None else max(1, int(r * 0.6))
    vl(im, cx, by - th, by, trunk)
    cy = by - th - r * 0.85
    clump(im, cx, cy, r, list(ramp))


def cottage(im, x, by, w, hh, wall=('r3', 'r4'), roof=('i4', 'i5'), trim='c1', win='c1', door=True, lit=None, gable=True):
    """Litet hus från sidan: vägg w×hh med fotrad by, sadeltak ovanpå. lit = fönsterfärg i kvällsljus."""
    top = by - hh + 1
    rect(im, x, top, w, hh, wall[0])
    vl(im, x + w - 1, top, by, wall[1])            # skuggsida
    if trim:
        vl(im, x, top, by, trim); vl(im, x + w - 1, top, by, trim)
    # tak: lite utskjutande, sluttar till en nock
    rh = max(2, (w + 2) // 3)
    for j in range(rh):
        x0 = x - 1 + j; x1 = x + w - j
        if x1 < x0:
            break
        hl(im, x0, x1, top - 1 - j, roof[0] if j < rh - 1 or True else roof[1])
        px(im, x1, top - 1 - j, roof[1])
    hl(im, x - 1, x + w, top - 1, roof[1])
    # fönster/dörr
    wc = lit or win
    if w >= 7:
        px(im, x + 2, top + 1, wc); px(im, x + w - 3, top + 1, wc)
        if door and hh >= 4:
            vl(im, x + w // 2, by - 1, by, wall[1] if not lit else 'w5')
    elif w >= 4:
        px(im, x + 1, top + 1, wc)
    return top - rh


def flagpole(im, x, by, hh, pole='c1', flag='r3'):
    vl(im, x, by - hh + 1, by, pole)
    px(im, x + 1, by - hh + 1, flag); px(im, x + 2, by - hh + 1, flag); px(im, x + 1, by - hh + 2, flag)


def despeckle(m, passes=2):
    """Ta bort lösa pixlar (färre än 2 grannar i kors) ur en mask."""
    for _ in range(passes):
        p = m.load(); W, H = m.size; kill = []
        for y in range(H):
            for x in range(W):
                if not p[x, y][3]:
                    continue
                n = sum(1 for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
                        if 0 <= x + dx < W and 0 <= y + dy < H and p[x + dx, y + dy][3])
                if n < 2:
                    kill.append((x, y))
        for x, y in kill:
            p[x, y] = CLEAR
    return m


def cloud(w, hh, blobs, body=('white', 'c1', 'b1', 'b2', 'b3')):
    """Mjukt moln av ellipser med platt botten: vit topp, ljusblå skugga undertill.
    body = (blänk, kropp, ljus skugga, skugga, bottenkant)."""
    m = new(w, hh)
    for (cx, cy, rx, ry) in blobs:
        ell(m, cx, cy, rx, ry, 'c1')
    despeckle(m)
    p = m.load()
    im = new(w, hh)
    on = lambda x, y: 0 <= x < w and 0 <= y < hh and p[x, y][3]
    for x in range(w):
        ys = [y for y in range(hh) if p[x, y][3]]
        if not ys:
            continue
        bot = max(ys)
        for y in ys:
            db = bot - y
            if not on(x, y - 1) and (not on(x - 1, y) or not on(x - 1, y - 1)):
                c = body[0]
            elif not on(x, y - 1) or not on(x, y - 2) and on(x - 1, y - 1) is False:
                c = body[0]
            elif db == 0:
                c = body[4]
            elif db == 1:
                c = body[3]
            elif db == 2:
                c = body[2]
            elif not on(x + 1, y) or not on(x + 2, y):
                c = body[2]
            else:
                c = body[1]
            px(im, x, y, c)
    # inre bucklor: en skuggbåge under varje övre blob (högra halvan)
    for (cx, cy, rx, ry) in blobs:
        for i in range(-1, int(rx * 0.9)):
            ang = i / max(1, rx)
            x = int(round(cx + i)); y = int(round(cy + ry * 0.75 * math.sqrt(max(0, 1 - ang * ang))))
            if on(x, y) and on(x, y + 2) and on(x, y - 2):
                px(im, x, y, body[2])
    return im
