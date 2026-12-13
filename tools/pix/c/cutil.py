# -*- coding: utf-8 -*-
"""Hjälpfunktioner för gränssnittsgrafiken (C): masker, former, skuggning, 9-slice och översiktsbilder."""
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from common import *

# hörnrundning: pixlar som skärs bort per rad från hörnet
ROUND = {0: [], 1: [1], 2: [2, 1], 3: [3, 1, 1], 4: [4, 2, 1, 1], 5: [5, 3, 2, 1, 1], 6: [6, 4, 3, 2, 1, 1],
         7: [7, 5, 3, 2, 2, 1, 1]}


def rr(x, y, w, hh, r=0):
    """Mask (set) för en rundad rektangel. r = int eller (tl, tr, br, bl)."""
    if isinstance(r, int):
        r = (r, r, r, r)
    tl, tr, br, bl = [ROUND[k] for k in r]
    m = set()
    for j in range(hh):
        l = rgt = 0
        if j < len(tl): l = max(l, tl[j])
        if j < len(tr): rgt = max(rgt, tr[j])
        jb = hh - 1 - j
        if jb < len(bl): l = max(l, bl[jb])
        if jb < len(br): rgt = max(rgt, br[jb])
        for i in range(l, w - rgt):
            m.add((x + i, y + j))
    return m


def disc(cx, cy, r):
    """Fylld cirkel; cx/cy får vara halvtal."""
    m = set()
    for y in range(int(cy - r - 2), int(cy + r + 3)):
        for x in range(int(cx - r - 2), int(cx + r + 3)):
            if (x + 0.5 - cx) ** 2 + (y + 0.5 - cy) ** 2 <= r * r:
                m.add((x, y))
    return m


def ring(cx, cy, r1, r2):
    return disc(cx, cy, r2) - disc(cx, cy, r1)


def poly(pts):
    """Fylld polygon (punkter i pixelmittkoordinater)."""
    m = set()
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    for y in range(int(min(ys)) - 1, int(max(ys)) + 2):
        for x in range(int(min(xs)) - 1, int(max(xs)) + 2):
            if inside(x + 0.5, y + 0.5, pts):
                m.add((x, y))
    return m


def inside(x, y, pts):
    c = False
    n = len(pts)
    for i in range(n):
        x1, y1 = pts[i]; x2, y2 = pts[(i + 1) % n]
        if (y1 > y) != (y2 > y):
            xi = x1 + (y - y1) * (x2 - x1) / (y2 - y1)
            if x < xi:
                c = not c
    return c


def line(x0, y0, x1, y1):
    """Bresenham-linje som mask."""
    m = set()
    dx = abs(x1 - x0); dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1; sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        m.add((x0, y0))
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy; x0 += sx
        if e2 <= dx:
            err += dx; y0 += sy
    return m


def thick(m, n=1):
    """Gör en mask tjockare (åt höger och nedåt) n steg."""
    out = set(m)
    for _ in range(n):
        out = out | {(x + 1, y) for x, y in out} | {(x, y + 1) for x, y in out}
    return out


def grow(m, n=1, diag=False):
    nb = [(1, 0), (-1, 0), (0, 1), (0, -1)] + ([(1, 1), (-1, 1), (1, -1), (-1, -1)] if diag else [])
    for _ in range(n):
        m = m | {(x + dx, y + dy) for (x, y) in m for dx, dy in nb}
    return m


def erode(m, n=1):
    for _ in range(n):
        m = {(x, y) for (x, y) in m if (x + 1, y) in m and (x - 1, y) in m and (x, y + 1) in m and (x, y - 1) in m}
    return m


def edge(m, side):
    dx, dy = {'t': (0, -1), 'b': (0, 1), 'l': (-1, 0), 'r': (1, 0),
              'tl': (-1, -1), 'br': (1, 1)}[side]
    return {(x, y) for (x, y) in m if (x + dx, y + dy) not in m}


def shift(m, dx, dy):
    return {(x + dx, y + dy) for (x, y) in m}


def paint(im, m, c):
    c = col(c)
    pp = im.load()
    for (x, y) in m:
        if 0 <= x < im.width and 0 <= y < im.height:
            pp[x, y] = c


def shade(im, m, hi, base, lo, hi2=None, lo2=None):
    """Fyll masken med ljus uppe till vänster och skugga nere till höger (16-bitarsskuggning)."""
    paint(im, m, base)
    paint(im, edge(m, 'b') | edge(m, 'r'), lo)
    paint(im, edge(m, 't') | edge(m, 'l'), hi)
    if lo2:
        paint(im, edge(m, 'b') & edge(m, 'r'), lo2)
    if hi2:
        paint(im, edge(m, 't') & edge(m, 'l'), hi2)


def ol(im, c='ink', diag=False):
    return outline(im, c, diag)


def mask_of(im):
    a = im.load()
    return {(x, y) for y in range(im.height) for x in range(im.width) if a[x, y][3]}


def recolor(im, mp):
    mp = {col(a)[:3]: col(b) for a, b in mp.items()}
    out = im.copy(); p = out.load()
    for y in range(out.height):
        for x in range(out.width):
            c = p[x, y]
            if c[3] and c[:3] in mp:
                p[x, y] = mp[c[:3]]
    return out


def mix(c1, c2, t=0.5):
    a, b = col(c1), col(c2)
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3)) + (255,)


def g(im, x, y, rows, leg):
    grid(im, x, y, rows, leg)


def nine(src, sl, w, hh, tile=False):
    """Dra ut (eller kakla) en 9-slice till w×hh, som spelet gör."""
    out = new(w, hh)
    sw, sh = src.size
    xs = [(0, sl, 0, sl), (sl, sw - sl, sl, w - sl), (sw - sl, sw, w - sl, w)]
    ys = [(0, sl, 0, sl), (sl, sh - sl, sl, hh - sl), (sh - sl, sh, hh - sl, hh)]
    for (sy0, sy1, dy0, dy1) in ys:
        for (sx0, sx1, dx0, dx1) in xs:
            if dx1 <= dx0 or dy1 <= dy0:
                continue
            part = src.crop((sx0, sy0, sx1, sy1))
            if tile:
                for yy in range(dy0, dy1, part.height):
                    for xx in range(dx0, dx1, part.width):
                        p = part.crop((0, 0, min(part.width, dx1 - xx), min(part.height, dy1 - yy)))
                        out.paste(p, (xx, yy))
            else:
                out.paste(part.resize((dx1 - dx0, dy1 - dy0), Image.NEAREST), (dx0, dy0))
    return out


def stretch_bad(src, sl):
    """Rader/kolumner i mittfältet som inte är enfärgade längs utdragsriktningen (förstörs vid utdrag)."""
    sw, sh = src.size; p = src.load(); bad = []
    for y in range(sh):
        if len({p[x, y] for x in range(sl, sw - sl)}) > 1:
            bad.append('rad %d' % y)
    for x in range(sw):
        if len({p[x, y] for y in range(sl, sh - sl)}) > 1:
            bad.append('kol %d' % x)
    return bad


def alpha_ok(im):
    a = im.getchannel('A')
    return set(a.getdata()) <= {0, 255}


def sheet(name, items, scale=4, cols=8, bgs=('#8fcbe6', '#f4ecd6', '#1f4470'), pad=3):
    """Översiktsbild: samma bilder på flera bakgrunder (en rad per bakgrund)."""
    os.makedirs(PREV, exist_ok=True)
    cw = max(i.width for i in items) + pad; ch = max(i.height for i in items) + pad
    n = min(cols, len(items)); rows = (len(items) + cols - 1) // cols
    bw = cw * n + pad; bh = ch * rows + pad
    out = Image.new('RGBA', (bw, bh * len(bgs)))
    for b, bg in enumerate(bgs):
        blk = Image.new('RGBA', (bw, bh), h(bg))
        for k, im in enumerate(items):
            blk.alpha_composite(im, (pad + (k % cols) * cw, pad + (k // cols) * ch))
        out.paste(blk, (0, b * bh))
    out = out.resize((out.width * scale, out.height * scale), Image.NEAREST)
    p = os.path.join(PREV, name + '.png')
    out.convert('RGB').save(p)
    return p
