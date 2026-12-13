# -*- coding: utf-8 -*-
"""Gemensamma hjälpmedel för pixelgrafiken i Tipsy Tug: Cargo Stack (alla tre grafiker importerar den här).
ÄNDRA INTE filen (den delas) – lägg egna hjälpfunktioner i din egen mapp (tools/pix/a|b|c).

    import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
    from common import *
"""
import os, json
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
ASSETS = os.path.join(ROOT, 'assets')
PREV = os.path.join(ASSETS, '_preview')


def h(s, a=255):
    s = s.lstrip('#')
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), a)


# ---------- paletten (håll dig till den; enstaka mellantoner får läggas till) ----------
# Konceptets fem: #16243a (natt/kontur) #3a7bb8 (hav) #f4ecd6 (kräm) #d8432f (bogserbåtsrött) #f5c242 (kranens gult)
P = {
    # konturer (aldrig ren svart)
    'ink': '#16243a', 'ink2': '#0e1828', 'inkwarm': '#4a2a22', 'inkgreen': '#1f3a2d',
    # hav och himmel (blått)
    'b1': '#eaf6fb', 'b2': '#c4e6f3', 'b3': '#8fcbe6', 'b4': '#5aa3d4', 'b5': '#3a7bb8', 'b6': '#2a5d93', 'b7': '#1f4470', 'b8': '#172f52',
    # skum / vitt / kräm / segelduk
    'c1': '#fffdf6', 'c2': '#f4ecd6', 'c3': '#e4d7b6', 'c4': '#c9b791', 'c5': '#a2916d',
    # bogserbåtsrött
    'r1': '#f58a6e', 'r2': '#e8603f', 'r3': '#d8432f', 'r4': '#a92f26', 'r5': '#74201f',
    # kranens gult / mässing
    'y1': '#fff2b0', 'y2': '#fbdc72', 'y3': '#f5c242', 'y4': '#d6962a', 'y5': '#9c6420',
    # trä (däck, lådor, brygga)
    'w1': '#ebc58f', 'w2': '#cf9d62', 'w3': '#ad7a45', 'w4': '#86582f', 'w5': '#5e3b22', 'w6': '#3f2718',
    # grönt (öar, krukväxt, tång)
    'g1': '#d6eaa0', 'g2': '#a7d070', 'g3': '#74ab4f', 'g4': '#4f8540', 'g5': '#335f35', 'g6': '#22412a',
    # klippor och sten (granit, lite rosa)
    's1': '#e7ddd6', 's2': '#c4b5ad', 's3': '#9c8b86', 's4': '#74666a', 's5': '#4f4550',
    # järn / grått (kätting, skorsten, kran)
    'i1': '#d5dde3', 'i2': '#a5b2bd', 'i3': '#76869a', 'i4': '#4f5d73', 'i5': '#333e52',
    # rosa / lila (tårta, blommor, kvällshimmel)
    'p1': '#fde0e6', 'p2': '#f7aac0', 'p3': '#e27699', 'p4': '#b24f78', 'v1': '#c7b6ec', 'v2': '#9080cc', 'v3': '#5e4f97',
    # hud / get (ljusbrun) / svart piano
    'k1': '#f9dcc4', 'k2': '#eab896', 'k3': '#c98b6b', 'n1': '#4b4a5a', 'n2': '#2e2d3a', 'n3': '#1c1b26',
    'white': '#ffffff',
}
C = {k: h(v) for k, v in P.items()}
CLEAR = (0, 0, 0, 0)


def new(w, hh, fill=CLEAR):
    return Image.new('RGBA', (w, hh), fill)


def px(im, x, y, c):
    """Sätt en pixel (c = färgnamn ur P, hexsträng eller tuple). Utanför bilden = ingenting."""
    if 0 <= x < im.width and 0 <= y < im.height:
        im.putpixel((x, y), col(c))


def col(c):
    if isinstance(c, tuple):
        return c
    if c in C:
        return C[c]
    return h(c)


def rect(im, x, y, w, hh, c):
    c = col(c)
    for yy in range(max(0, y), min(im.height, y + hh)):
        for xx in range(max(0, x), min(im.width, x + w)):
            im.putpixel((xx, yy), c)


def grid(im, x, y, rows, legend):
    """Rita ett teckenrutnät: rows = lista av strängar, legend = {tecken: färg}; '.' och ' ' = genomskinligt."""
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch in '. ':
                continue
            px(im, x + i, y + j, legend[ch])


def outline(im, c='ink', diagonal=False):
    """Lägg en 1 px kontur runt allt som inte är genomskinligt (ritar bara på genomskinliga pixlar)."""
    c = col(c)
    src = im.copy(); w, hh = im.size; a = src.load(); out = im.load()
    nb = [(1, 0), (-1, 0), (0, 1), (0, -1)] + ([(1, 1), (-1, 1), (1, -1), (-1, -1)] if diagonal else [])
    for y in range(hh):
        for x in range(w):
            if a[x, y][3] != 0:
                continue
            for dx, dy in nb:
                xx, yy = x + dx, y + dy
                if 0 <= xx < w and 0 <= yy < hh and a[xx, yy][3] != 0:
                    out[x, y] = c
                    break
    return im


def strip(frames):
    """Sätt ihop lika stora bildrutor till en vågrät remsa."""
    w, hh = frames[0].size
    out = new(w * len(frames), hh)
    for i, f in enumerate(frames):
        out.alpha_composite(f, (i * w, 0))
    return out


def save(im, rel):
    """Spara under assets/<rel> (skapar mappen)."""
    p = os.path.join(ASSETS, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    im.save(p)
    return rel.replace('\\', '/')


def preview(name, images, scale=4, cols=8, bg='#5aa3d4', pad=4):
    """Översiktsbild assets/_preview/<name>.png: bilderna i ett rutnät, förstorade (titta på den med Read!)."""
    os.makedirs(PREV, exist_ok=True)
    cw = max(i.width for i in images) + pad; ch = max(i.height for i in images) + pad
    rows = (len(images) + cols - 1) // cols
    sheet = Image.new('RGBA', (cw * min(cols, len(images)) + pad, ch * rows + pad), h(bg))
    for n, im in enumerate(images):
        sheet.alpha_composite(im, (pad + (n % cols) * cw, pad + (n // cols) * ch))
    sheet = sheet.resize((sheet.width * scale, sheet.height * scale), Image.NEAREST)
    p = os.path.join(PREV, name + '.png')
    sheet.convert('RGB').save(p)
    return p


def write_manifest(letter, data):
    """assets/manifest-<letter>.json (a = miljö, b = figurer, c = gränssnitt)."""
    p = os.path.join(ASSETS, 'manifest-%s.json' % letter)
    with open(p, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    return p
