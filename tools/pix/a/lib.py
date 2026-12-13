# -*- coding: utf-8 -*-
"""Egna hjälpfunktioner för miljögrafiken (grafiker A, Tipsy Tug)."""
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from common import *  # noqa
from PIL import Image, ImageDraw

BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]

TERRA = ['r1', 'r2', 'r3', 'r4', 'r5']
WOOD = ['w1', 'w2', 'w3', 'w4', 'w5']
LEAF = ['g2', 'g3', 'g4', 'g5', 'g6']
LEAFL = ['g1', 'g2', 'g3', 'g4', 'g5']
STONE = ['s1', 's2', 's3', 's4']
IRON = ['i3', 'i4', 'i5', 'ink']
STEEL = ['i1', 'i2', 'i3', 'i4']
WATER = ['b2', 'b3', 'b4', 'b5']
GOLD = ['y1', 'y2', 'y3', 'y4']
CREAM = ['c1', 'c2', 'c3', 'c4']


def bay(x, y):
    return (BAYER[y & 3][x & 3] + 0.5) / 16.0


def mix(a, b, t, alpha=255):
    a = col(a); b = col(b)
    return (int(round(a[0] + (b[0] - a[0]) * t)), int(round(a[1] + (b[1] - a[1]) * t)),
            int(round(a[2] + (b[2] - a[2]) * t)), alpha)


def A(c, a):
    c = col(c)
    return (c[0], c[1], c[2], a)


def bl(im, x, y, c, a=None):
    """Lägg en (halv)genomskinlig pixel ovanpå det som finns («over»)."""
    x = int(x); y = int(y)
    if not (0 <= x < im.width and 0 <= y < im.height):
        return
    c = col(c)
    a = c[3] if a is None else a
    if a <= 0:
        return
    d = im.getpixel((x, y))
    if d[3] == 0 or a >= 255:
        im.putpixel((x, y), (c[0], c[1], c[2], a)); return
    sa = a / 255.0; da = d[3] / 255.0
    oa = sa + da * (1 - sa)
    r = (c[0] * sa + d[0] * da * (1 - sa)) / oa
    g = (c[1] * sa + d[1] * da * (1 - sa)) / oa
    b = (c[2] * sa + d[2] * da * (1 - sa)) / oa
    im.putpixel((x, y), (int(round(r)), int(round(g)), int(round(b)), int(round(oa * 255))))


def hl(im, x0, x1, y, c):
    c = col(c)
    for x in range(int(x0), int(x1) + 1):
        px(im, x, int(y), c)


def vl(im, x, y0, y1, c):
    c = col(c)
    for y in range(int(y0), int(y1) + 1):
        px(im, int(x), y, c)


def line(im, x0, y0, x1, y1, c, w=1):
    c = col(c)
    x0 = int(round(x0)); y0 = int(round(y0)); x1 = int(round(x1)); y1 = int(round(y1))
    dx = abs(x1 - x0); dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1; sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        for i in range(w):
            px(im, x0 + i, y0, c)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy; x0 += sx
        if e2 <= dx:
            err += dx; y0 += sy


def curve(im, pts, c, w=1, steps=24):
    """Mjuk kurva genom kontrollpunkter (kvadratisk bezier per tre punkter eller polylinje)."""
    if len(pts) == 3:
        (x0, y0), (x1, y1), (x2, y2) = pts
        prev = None
        for i in range(steps + 1):
            t = i / steps
            x = (1 - t) ** 2 * x0 + 2 * (1 - t) * t * x1 + t * t * x2
            y = (1 - t) ** 2 * y0 + 2 * (1 - t) * t * y1 + t * t * y2
            if prev is not None:
                line(im, prev[0], prev[1], x, y, c, w)
            prev = (x, y)
    else:
        for a, b in zip(pts, pts[1:]):
            line(im, a[0], a[1], b[0], b[1], c, w)


def bez(pts, steps=24):
    (x0, y0), (x1, y1), (x2, y2) = pts
    out = []
    for i in range(steps + 1):
        t = i / steps
        out.append(((1 - t) ** 2 * x0 + 2 * (1 - t) * t * x1 + t * t * x2,
                    (1 - t) ** 2 * y0 + 2 * (1 - t) * t * y1 + t * t * y2))
    return out


def ell(im, cx, cy, rx, ry, c):
    """Fylld ellips (flyttalscentrum, pixelmitt = heltal)."""
    c = col(c)
    if rx <= 0 or ry <= 0:
        return
    for y in range(int(math.floor(cy - ry)), int(math.ceil(cy + ry)) + 1):
        for x in range(int(math.floor(cx - rx)), int(math.ceil(cx + rx)) + 1):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                px(im, x, y, c)


def ball(im, cx, cy, rx, ry, ramp, dith=0.0, lx=-0.55, ly=-0.7, bias=0.0, clip=None):
    """Skuggad ellips: ramp ljus→mörk, ljus uppifrån vänster."""
    n = len(ramp)
    cols = [col(c) for c in ramp]
    for y in range(int(math.floor(cy - ry)), int(math.ceil(cy + ry)) + 1):
        for x in range(int(math.floor(cx - rx)), int(math.ceil(cx + rx)) + 1):
            nx = (x - cx) / rx; ny = (y - cy) / ry
            d = nx * nx + ny * ny
            if d > 1.0:
                continue
            if clip and not clip(x, y):
                continue
            v = nx * lx + ny * ly          # -0.89..0.89, störst mot ljuset
            v += (1 - d) * 0.25            # mitten lite ljusare
            t = (0.95 - v) / 1.9 + bias    # 0 ljus .. 1 mörk
            t = t * n + (bay(x, y) - 0.5) * dith
            i = max(0, min(n - 1, int(t)))
            px(im, x, y, cols[i])


def poly(im, pts, c):
    d = ImageDraw.Draw(im)
    d.polygon([(int(round(x)), int(round(y))) for x, y in pts], fill=col(c))


def frect(im, x, y, w, hh, c):
    rect(im, int(x), int(y), int(w), int(hh), c)


def rrect(im, x, y, w, hh, c, r=1):
    """Rektangel med avrundade hörn (r = 1 eller 2)."""
    rect(im, x, y, w, hh, c)
    cut = [(0, 0)] if r == 1 else [(0, 0), (1, 0), (0, 1)]
    for dx, dy in cut:
        for (ax, ay) in ((x + dx, y + dy), (x + w - 1 - dx, y + dy), (x + dx, y + hh - 1 - dy), (x + w - 1 - dx, y + hh - 1 - dy)):
            if 0 <= ax < im.width and 0 <= ay < im.height:
                im.putpixel((ax, ay), CLEAR)


def layer(im):
    return new(im.width, im.height)


def commit(im, lay, oc='ink', diagonal=False):
    if oc:
        outline(lay, oc, diagonal)
    im.alpha_composite(lay)
    return im


def paste(dst, src, x, y):
    """Säker alpha_composite (klipper mot kanterna)."""
    x = int(x); y = int(y)
    sx0 = max(0, -x); sy0 = max(0, -y)
    sx1 = min(src.width, dst.width - x); sy1 = min(src.height, dst.height - y)
    if sx1 <= sx0 or sy1 <= sy0:
        return
    dst.alpha_composite(src.crop((sx0, sy0, sx1, sy1)), (x + sx0, y + sy0))


def foot(dst, src, x, y, frame=0, fw=None):
    """Lägg en bild med fotpunkten (nederkant mitten) på x,y."""
    if fw:
        src = src.crop((frame * fw, 0, frame * fw + fw, src.height))
    paste(dst, src, x - src.width // 2, y - src.height)


def flipx(im):
    return im.transpose(Image.FLIP_LEFT_RIGHT)


def cyl(im, x0, y0, w, hh, ramp, dith=0.0):
    """Lodrät cylinder: skuggas i sidled (ramp ljus→mörk), blänk till vänster."""
    n = len(ramp)
    for x in range(w):
        t = x / max(1, w - 1)
        # ljusast vid 0.2, mörkast till höger
        v = abs(t - 0.22) * 1.25
        for y in range(hh):
            k = v * n + (bay(x0 + x, y0 + y) - 0.5) * dith
            px(im, x0 + x, y0 + y, ramp[max(0, min(n - 1, int(k)))])


def clump(im, cx, cy, r, ramp):
    """Lövklump: mörk botten, mellanton, ljus hätta uppe till vänster. ramp = 4 toner ljus→mörk."""
    ell(im, cx, cy, r, r * 0.9, ramp[3])
    ell(im, cx - r * 0.12, cy - r * 0.18, r * 0.9, r * 0.78, ramp[2])
    ell(im, cx - r * 0.25, cy - r * 0.32, r * 0.66, r * 0.55, ramp[1])
    if r >= 2.5:
        ell(im, cx - r * 0.42, cy - r * 0.5, r * 0.34, r * 0.26, ramp[0])


def bush(im, cx, cy, rx, ry, ramp, rnd, n=14, rmin=2.5, rmax=4.5, shade=True):
    """Buske/trädkrona av lövklumpar. ramp = 5 toner ljus→mörk (de 4 ljusaste används i ljuset)."""
    pts = []
    for i in range(n):
        a = rnd.uniform(0, math.tau); d = math.sqrt(rnd.uniform(0, 1))
        pts.append((cx + math.cos(a) * d * rx * 0.8, cy + math.sin(a) * d * ry * 0.8, rnd.uniform(rmin, rmax)))
    # kantklumpar så att silhuetten blir bucklig men hel
    m = max(6, int((rx + ry) / 2.2))
    for i in range(m):
        a = math.tau * i / m + rnd.uniform(-0.15, 0.15)
        pts.append((cx + math.cos(a) * rx * 0.8, cy + math.sin(a) * ry * 0.8, rnd.uniform(rmin, rmax)))
    ell(im, cx, cy, rx * 0.85, ry * 0.85, ramp[-1])
    pts.sort(key=lambda p: p[1] + p[0] * 0.3)
    for (x, y, r) in pts:
        nx = (x - cx) / max(1, rx); ny = (y - cy) / max(1, ry)
        dark = shade and (nx * 0.6 + ny * 0.8) > 0.25
        rp = ramp[1:5] if dark else ramp[0:4]
        clump(im, x, y, r, rp)


def leaf(im, x0, y0, x1, y1, wd, c_hi, c_lo, vein=None):
    """Spetsigt blad från (x0,y0) till (x1,y1), bredd wd på mitten. Övre/vänstra halvan ljus."""
    dx = x1 - x0; dy = y1 - y0
    L = math.hypot(dx, dy) or 1
    ux, uy = dx / L, dy / L; nx, ny = -uy, ux
    # ljus sida = den normal som pekar mest upp/vänster
    lit = 1 if (nx * -0.6 + ny * -0.8) > 0 else -1
    minx = int(min(x0, x1) - wd - 1); maxx = int(max(x0, x1) + wd + 1)
    miny = int(min(y0, y1) - wd - 1); maxy = int(max(y0, y1) + wd + 1)
    for y in range(miny, maxy + 1):
        for x in range(minx, maxx + 1):
            t = ((x - x0) * ux + (y - y0) * uy) / L
            if t < 0 or t > 1:
                continue
            s = (x - x0) * nx + (y - y0) * ny
            half = wd * math.sin(math.pi * min(1, t * 0.95 + 0.05)) ** 0.8 + 0.3
            if abs(s) <= half:
                if vein and abs(s) < 0.5:
                    px(im, x, y, vein)
                else:
                    px(im, x, y, c_hi if s * lit > 0 else c_lo)


def pot(im, cx, by, wt, wb, hh, ramp=TERRA, rim=3, soil=True):
    """Kruka: överkant bredd wt (inkl. krage), botten bredd wb, höjd hh, fot på rad by (nedersta raden)."""
    top = by - hh + 1
    for j in range(hh):
        y = top + j
        if j < rim:
            w = wt
        else:
            t = (j - rim) / max(1, hh - rim - 1)
            w = (wt - 2) + (wb - (wt - 2)) * t
        w = int(round(w))
        x0 = int(round(cx - w / 2.0))
        n = len(ramp)
        for i in range(w):
            u = i / max(1, w - 1)
            v = abs(u - 0.25) * 1.2
            k = int(v * (n - 1) + 0.35 + (bay(x0 + i, y) - 0.5) * 0.5)
            k = max(0, min(n - 1, k))
            if j < rim:
                k = max(0, k - 1) if j < rim - 1 else min(n - 1, k + 1)
            elif j == rim:
                k = min(n - 1, k + 1)      # skugga under kragen
            px(im, x0 + i, y, ramp[k])
    if soil:
        x0 = int(round(cx - wt / 2.0))
        hl(im, x0 + 1, x0 + wt - 2, top, 'w5')


def flower(im, x, y, cp, cc='y2', big=False):
    """Liten blomma: fyra kronblad runt en mitt."""
    for dx, dy in ((0, -1), (-1, 0), (1, 0), (0, 1)):
        px(im, x + dx, y + dy, cp)
    if big:
        for dx, dy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
            px(im, x + dx, y + dy, cp)
    px(im, x, y, cc)


def dgrad(im, x0, y0, w, hh, ramp, stops=None):
    """Lodrät gradient med ordnad dithering mellan tonerna i ramp."""
    n = len(ramp)
    cols = [col(c) for c in ramp]
    for j in range(hh):
        t = j / max(1, hh - 1) * (n - 1)
        if stops:
            # stops: lista med (y-andel) per ton
            f = j / max(1, hh - 1)
            t = 0
            for k in range(n - 1):
                if f >= stops[k + 1]:
                    t = k + 1
                elif f >= stops[k]:
                    t = k + (f - stops[k]) / (stops[k + 1] - stops[k])
        for i in range(w):
            k = int(t); fr = min(1.0, max(0.0, (t - k - 0.25) / 0.5))
            if k >= n - 1:
                c = cols[n - 1]
            else:
                c = cols[k + 1] if fr > bay(x0 + i, y0 + j) else cols[k]
            px(im, x0 + i, y0 + j, c)


def alpha_clean(im):
    """Alfa till 0/255 (tröskel 128) – för bilder som ska ha rena pixlar."""
    p = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = p[x, y]
            p[x, y] = (r, g, b, 255) if a >= 128 else (0, 0, 0, 0)
    return im


def gif(name, frames, scale=5, ms=220, bg='#6a9a5b'):
    os.makedirs(PREV, exist_ok=True)
    out = []
    for f in frames:
        b = Image.new('RGBA', f.size, h(bg)); b.alpha_composite(f)
        out.append(b.resize((f.width * scale, f.height * scale), Image.NEAREST).convert('P', palette=Image.ADAPTIVE))
    out[0].save(os.path.join(PREV, name + '.gif'), save_all=True, append_images=out[1:], duration=ms, loop=0, disposal=2)


def frames_of(im, fw):
    return [im.crop((i * fw, 0, i * fw + fw, im.height)) for i in range(im.width // fw)]


def big(im, scale=4, bg=None):
    if bg:
        b = Image.new('RGBA', im.size, h(bg)); b.alpha_composite(im); im = b
    return im.resize((im.width * scale, im.height * scale), Image.NEAREST)


def save_prev(name, im, scale=3, bg=None):
    os.makedirs(PREV, exist_ok=True)
    p = os.path.join(PREV, name + '.png')
    big(im, scale, bg).convert('RGB').save(p)
    return p


class Reg:
    """Samlar sprites till manifestet."""
    def __init__(self):
        self.sprites = {}
        self.images = {}

    def add(self, name, im, folder, frames=1, fps=None, anims=None, slice=None):
        fw = im.width // frames
        rel = save(im, '%s/%s.png' % (folder, name))
        e = {'file': rel, 'w': fw, 'h': im.height}
        if frames > 1:
            e['frames'] = frames
            e['fps'] = fps or 4
        if anims:
            e['anims'] = anims
        if slice:
            e['slice'] = slice
        self.sprites[name] = e
        self.images[name] = im
        return im


def smooth_ramp(keys, n):
    """n toner jämnt fördelade genom nyckelfärgerna (för mjuka himlar med knappt synlig dithering)."""
    out = []
    m = len(keys) - 1
    for i in range(n):
        t = i / float(n - 1) * m
        k = min(m - 1, int(t))
        out.append(mix(keys[k], keys[k + 1], t - k))
    return out
