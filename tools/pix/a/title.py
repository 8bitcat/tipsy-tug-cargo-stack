# -*- coding: utf-8 -*-
"""A5 – startskärmens bild (assets/title/title_bg.png, 240×300): morgonhamn utan båt."""
from shapes import *

W, H = 240, 300
HOR = 204          # vattenytan / horisonten


def title_bg(reg):
    im = new(W, H)
    # himmel: sky_1 sträckt över 204 rader (lugn överst: logotypen ligger i översta 100 px)
    s = reg.images['sky_1']
    sk = s.crop((0, 260 - HOR, 8, 260))
    for x in range(0, W, 8):
        im.alpha_composite(sk, (x, 0))
    # sol och moln, lågt och i kanten så att logotypen får vara ifred
    paste(im, reg.images['sun'], 196, 104)
    paste(im, reg.images['cloud_a'], 150, 128)
    paste(im, reg.images['cloud_c'], 84, 138)
    # öar i horisonten
    isl = reg.images['isles_1']
    paste(im, isl, -20, HOR - 40); paste(im, isl, 140, HOR - 40)
    # närmare ö till höger med fyr (Kobbarna), beskuren av högerkanten
    near = reg.images['isles_near_2']
    paste(im, near, 118, HOR - 56)
    # vattnet: djupare nedåt, ordnad dithering mellan banden
    wat = new(W, H - HOR)
    dgrad(wat, 0, 0, W, H - HOR, ['b4', 'b5', 'b6', 'b7'], stops=[0, 0.3, 0.7, 1.0])
    im.alpha_composite(wat, (0, HOR))
    # ljusa vågstreck i vattnet
    rnd = random.Random(7)
    for i in range(70):
        y = HOR + 6 + int((rnd.random() ** 1.6) * (H - HOR - 10))
        x = rnd.randint(0, W - 1)
        L = rnd.randint(2, 6) if y < HOR + 40 else rnd.randint(3, 9)
        c = 'b3' if y < HOR + 30 else ('b4' if y < HOR + 70 else 'b5')
        hl(im, x, x + L, y, c)
    # solens glittergata under solen
    g = reg.images['glint']
    for i in range(16):
        y = HOR + 4 + i * 5 + rnd.randint(0, 2)
        x = 206 + rnd.randint(-10 - i, 6 + i // 2)
        f = rnd.randint(0, 3)
        paste(im, g.crop((f * 7, 0, f * 7 + 7, 3)), x - 3, y)
    for i in range(10):
        f = rnd.randint(1, 2)
        paste(im, g.crop((f * 7, 0, f * 7 + 7, 3)), rnd.randint(80, 220), HOR + 10 + rnd.randint(0, 80))
    # vågkrön längs ytan
    wt = reg.images['wave_tile'].crop((0, 0, 32, 6))
    for x in range(0, W, 32):
        paste(im, wt, x, HOR - 2)
    # hamnen till vänster: pakthus, kaj, kran
    qx, qy = -6, HOR - 92                      # kajens vattenlinje (rad 92) på horisonten
    deck = qy + 56
    paste(im, reg.images['warehouse'], -14, deck - 48)
    q = reg.images['quay'].crop((0, 0, 72, 98))  # bara lite under ytan, resten döljs av vattnet
    paste(im, q, qx, qy)
    # kran: fot, hytt direkt på foten (så att hytten hamnar under rad 100), bom ut över vattnet
    cx = 44
    foot(im, reg.images['crane_base'], cx, deck)
    y = deck - 40
    cy = y - 28 + 1
    by = cy + 9
    x = cx + 16
    while x < 166:
        paste(im, reg.images['crane_boom'], x, by); x += 16
    paste(im, reg.images['crane_boom_end'], x, by)
    paste(im, reg.images['crane_cab'], cx - 16, cy)
    hx = 134
    paste(im, reg.images['crane_trolley'], hx - 8, by + 9)
    vl(im, hx, by + 17, by + 30, 'i4')
    paste(im, reg.images['crane_hook'], hx - 6, by + 30)
    # vågkrön framför kajens fot
    for xx in range(0, 70, 32):
        paste(im, wt, xx, HOR - 2)
    return im


def build(reg):
    reg.add('title_bg', title_bg(reg), 'title')


def previews(reg):
    im = reg.images['title_bg'].copy()
    mark = im.copy()
    for x in range(0, W):
        if x % 2 == 0:
            px(mark, x, 100, 'r3')
    for y in range(0, H):
        if y % 2 == 0:
            px(mark, 20, y, 'r3'); px(mark, 220, y, 'r3')
    sheet = new(W * 2 + 10, H)
    sheet.alpha_composite(im, (0, 0)); sheet.alpha_composite(mark, (W + 10, 0))
    save_prev('a_title', sheet, scale=2)
