# -*- coding: utf-8 -*-
"""Hjälpfunktioner för grafiker B (båtar, last, figurer, partiklar). Bygger på common.py (som inte ändras)."""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from common import *  # noqa
from PIL import Image

# Mellantoner (tillåtna enstaka tillägg): blågrönt skrov under vattnet
U1, U2, U3, U4 = '#3d8686', '#2b6670', '#1f4c5a', '#173a48'


def L(w, hh):
    return new(w, hh)


def mix(a, b, t):
    a, b = col(a), col(b)
    return tuple(int(round(a[i] * (1 - t) + b[i] * t)) for i in range(3)) + (255,)


def ell(im, cx, cy, rx, ry, c, clip=None):
    """Fylld ellips (flyttalsmitt). clip = (x0,y0,x1,y1) inklusive."""
    c = col(c)
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            if clip and not (clip[0] <= x <= clip[2] and clip[1] <= y <= clip[3]):
                continue
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                px(im, x, y, c)


def inell(x, y, cx, cy, rx, ry):
    return ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0


def ball(im, cx, cy, rx, ry, hi, mid, lo, clip=None, hl=True):
    """Skuggad ellips: mid som bas, lo längs nedre högra kanten, hi som blänk uppe till vänster."""
    ell(im, cx, cy, rx, ry, mid, clip)
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            if clip and not (clip[0] <= x <= clip[2] and clip[1] <= y <= clip[3]):
                continue
            if not inell(x, y, cx, cy, rx, ry):
                continue
            if not inell(x + 1, y + 1, cx, cy, rx, ry) and (x - cx) + (y - cy) > 0:
                px(im, x, y, lo)
            elif hl and not inell(x - 1, y - 1, cx, cy, rx, ry) and (x - cx) + (y - cy) < -0.5 * (rx + ry) * 0.5:
                px(im, x, y, hi)


def line(im, x0, y0, x1, y1, c):
    x0, y0, x1, y1 = int(round(x0)), int(round(y0)), int(round(x1)), int(round(y1))
    dx, dy = abs(x1 - x0), -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1; sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        px(im, x0, y0, c)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy; x0 += sx
        if e2 <= dx:
            err += dx; y0 += sy


def pts(im, lst, c):
    for x, y in lst:
        px(im, x, y, c)


def hline(im, x0, x1, y, c):
    for x in range(x0, x1 + 1):
        px(im, x, y, c)


def vline(im, x, y0, y1, c):
    for y in range(y0, y1 + 1):
        px(im, x, y, c)


def blit(dst, src, x, y):
    """Klistra in med klippning (x, y får vara negativa)."""
    sx0 = max(0, -x); sy0 = max(0, -y)
    sx1 = min(src.width, dst.width - x); sy1 = min(src.height, dst.height - y)
    if sx1 <= sx0 or sy1 <= sy0:
        return
    dst.alpha_composite(src.crop((sx0, sy0, sx1, sy1)), (x + sx0, y + sy0))


def shift(im, dx, dy):
    out = new(im.width, im.height)
    blit(out, im, dx, dy)
    return out


def opaque(im, x, y):
    return 0 <= x < im.width and 0 <= y < im.height and im.getpixel((x, y))[3] != 0


def inner_outline(im, c='ink', skip_top=False, diagonal=False):
    """Gör kantpixlarna (de som gränsar mot genomskinligt eller bildkanten) till kontur, INNE i formen.
    Bra när saken måste fylla sin ruta exakt."""
    c = col(c)
    src = im.copy(); a = src.load(); out = im.load(); w, hh = im.size
    nb = [(1, 0), (-1, 0), (0, 1), (0, -1)] + ([(1, 1), (-1, 1), (1, -1), (-1, -1)] if diagonal else [])
    for y in range(hh):
        for x in range(w):
            if a[x, y][3] == 0:
                continue
            for dx, dy in nb:
                if skip_top and dy == -1:
                    continue
                xx, yy = x + dx, y + dy
                if not (0 <= xx < w and 0 <= yy < hh) or a[xx, yy][3] == 0:
                    out[x, y] = c
                    break
    return im


def outline_lim(im, c='ink', ymax=None, ymin=None, diagonal=False):
    """Som common.outline men bara på rader ymin..ymax."""
    c = col(c)
    src = im.copy(); w, hh = im.size; a = src.load(); out = im.load()
    nb = [(1, 0), (-1, 0), (0, 1), (0, -1)] + ([(1, 1), (-1, 1), (1, -1), (-1, -1)] if diagonal else [])
    for y in range(hh):
        if ymax is not None and y > ymax:
            continue
        if ymin is not None and y < ymin:
            continue
        for x in range(w):
            if a[x, y][3] != 0:
                continue
            for dx, dy in nb:
                xx, yy = x + dx, y + dy
                if 0 <= xx < w and 0 <= yy < hh and a[xx, yy][3] != 0:
                    out[x, y] = c
                    break
    return im


def recolor(im, mapping):
    """Byt färger (namn -> namn)."""
    m = {col(k)[:3]: col(v) for k, v in mapping.items()}
    out = im.copy(); p = out.load()
    for y in range(out.height):
        for x in range(out.width):
            q = p[x, y]
            if q[3] and q[:3] in m:
                p[x, y] = m[q[:3]]
    return out


def squash(im, row=None, n=1):
    """Ta bort n rader (vid row, annars mitten) och skjut det ovanför nedåt: nederkanten står kvar."""
    hh = im.height
    if row is None:
        row = hh // 2
    out = new(im.width, hh)
    out.alpha_composite(im.crop((0, row + n, im.width, hh)), (0, row + n))
    out.alpha_composite(im.crop((0, 0, im.width, row)), (0, n))
    return out


def fliph(im):
    return im.transpose(Image.FLIP_LEFT_RIGHT)


# ------------------------------------------------------------------ ansikten
def face(im, cx, ey, d, mood='smile', eh=2, ink='ink2', my=None, wide=False, blush=None, look=0):
    """Litet ansikte. cx = mitten, ey = ögonens övre rad, d = ögonens avstånd från mitten."""
    if my is None:
        my = ey + eh + 1
    lx, rx = cx - d + look, cx + d + look
    if mood in ('blink',):
        for x in (lx, rx):
            px(im, x, ey + eh - 1, ink); px(im, x + (1 if x == rx else -1), ey + eh - 1, ink)
    elif mood == 'joy':
        for x in (lx, rx):
            pts(im, [(x - 1, ey + 1), (x, ey), (x + 1, ey + 1)], ink)
    else:
        for x in (lx, rx):
            for k in range(eh):
                px(im, x, ey + k, ink)
    if blush:
        px(im, cx - d - 1, ey + eh, blush); px(im, cx + d + 1, ey + eh, blush)
    if mood in ('smile', 'blink'):
        if wide:
            pts(im, [(cx - 2, my), (cx - 1, my + 1), (cx, my + 1), (cx + 1, my + 1), (cx + 2, my)], ink)
        else:
            pts(im, [(cx - 1, my), (cx, my + 1), (cx + 1, my)], ink)
    elif mood in ('open', 'joy'):
        pts(im, [(cx - 1, my), (cx, my), (cx + 1, my), (cx - 1, my + 1), (cx + 1, my + 1)], ink)
        px(im, cx, my + 1, 'r1')
    elif mood == 'sad':
        pts(im, [(cx - 1, my + 1), (cx, my), (cx + 1, my + 1)], ink)
    elif mood == 'o':
        pts(im, [(cx, my), (cx, my + 1)], ink)


# ------------------------------------------------------------------ granskning
def strip_preview(name, frames, scale=6, bg=('#8fcbe6', '#5aa3d4'), perrow=None):
    """Remsbild: alla rutor intill varandra på omväxlande bakgrund."""
    os.makedirs(PREV, exist_ok=True)
    w, hh = frames[0].size
    n = len(frames)
    perrow = perrow or n
    rows = (n + perrow - 1) // perrow
    sheet = Image.new('RGBA', (w * perrow, hh * rows), h('#1f4470'))
    for i, f in enumerate(frames):
        cxp, cyp = (i % perrow) * w, (i // perrow) * hh
        b = bg[(i % perrow + i // perrow) % len(bg)]
        sheet.paste(Image.new('RGBA', (w, hh), h(b)), (cxp, cyp))
        sheet.alpha_composite(f, (cxp, cyp))
    sheet = sheet.resize((sheet.width * scale, sheet.height * scale), Image.NEAREST)
    p = os.path.join(PREV, name + '.png')
    sheet.convert('RGB').save(p)
    return p


def gif(name, frames, scale=6, fps=6, bg='#8fcbe6'):
    os.makedirs(PREV, exist_ok=True)
    out = []
    for f in frames:
        b = Image.new('RGBA', f.size, h(bg))
        b.alpha_composite(f)
        out.append(b.resize((f.width * scale, f.height * scale), Image.NEAREST).convert('P', palette=Image.ADAPTIVE))
    p = os.path.join(PREV, name + '.gif')
    out[0].save(p, save_all=True, append_images=out[1:], duration=int(1000 / fps), loop=0, disposal=2)
    return p


def check_alpha(im, name=''):
    bad = sum(1 for p in im.getdata() if p[3] not in (0, 255))
    if bad:
        print('VARNING: %s har %d halvgenomskinliga pixlar' % (name, bad))
    return bad


def split(im, w):
    return [im.crop((i * w, 0, (i + 1) * w, im.height)) for i in range(im.width // w)]


def shade(im, lit, base, dark, only=None, rim=1):
    """Skugga en form: blänk där vänster/överkanten är fri, mörkt där höger/underkanten är fri.
    only = färg som ska skuggas (annars alla opaka pixlar)."""
    src = im.copy(); a = src.load(); W, Hh = im.size
    oc = col(only)[:3] if only else None

    def op(x, y):
        return 0 <= x < W and 0 <= y < Hh and a[x, y][3] and (oc is None or a[x, y][:3] == oc)
    for y in range(Hh):
        for x in range(W):
            if not op(x, y):
                continue
            c = base
            if any(not op(x + k, y) for k in range(1, rim + 1)) or any(not op(x, y + k) for k in range(1, rim + 1)):
                c = dark
            elif not op(x - 1, y) or not op(x, y - 1):
                c = lit
            px(im, x, y, c)
    return im


def downscale_mode(im, tw, th):
    """Krymp pixelgrafik: varje målpixel får den vanligaste opaka färgen i sitt block (om blocket är mest opakt)."""
    out = new(tw, th); W, Hh = im.size; a = im.load()
    for ty in range(th):
        for tx in range(tw):
            x0 = int(tx * W / tw); x1 = max(x0 + 1, int((tx + 1) * W / tw))
            y0 = int(ty * Hh / th); y1 = max(y0 + 1, int((ty + 1) * Hh / th))
            cnt = {}; n = 0; tot = 0
            for y in range(y0, y1):
                for x in range(x0, x1):
                    tot += 1
                    if a[x, y][3]:
                        n += 1
                        cnt[a[x, y]] = cnt.get(a[x, y], 0) + 1
            if n * 2 >= tot and cnt:
                out.putpixel((tx, ty), max(cnt.items(), key=lambda kv: kv[1])[0])
    return out
