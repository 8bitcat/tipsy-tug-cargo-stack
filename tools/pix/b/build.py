# -*- coding: utf-8 -*-
"""Grafiker B: bygger om allt (båtar, last, figurer, partiklar), manifest-b.json och översiktsbilderna.
    python tools/pix/b/build.py [boats] [cargo] [chars] [fx]
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *

MAN = {'sprites': {}}


def add(name, rel, w, hh, **kw):
    d = {'file': rel, 'w': w, 'h': hh}
    d.update(kw)
    MAN['sprites'][name] = d


def put(name, im, folder, w=None, hh=None, **kw):
    check_alpha(im, name)
    rel = save(im, '%s/%s.png' % (folder, name))
    add(name, rel, w or im.width, hh or im.height, **kw)
    return rel


def assemble(stern, mid, bow, n):
    out = new(stern.width + 8 * n + bow.width, 40)
    out.alpha_composite(stern, (0, 0))
    for k in range(n):
        out.alpha_composite(mid, (stern.width + 8 * k, 0))
    out.alpha_composite(bow, (stern.width + 8 * n, 0))
    return out


def build_boats():
    import boats
    rows6, rows12 = [], []
    for name, fn in boats.BOATS:
        B = fn()
        st, md, bw = B.parts()
        boats.check_boat(name, st, md, bw)
        put(name + '_stern', st, 'boats')
        put(name + '_mid', md, 'boats')
        put(name + '_bow', bw, 'boats')
        rows6.append(assemble(st, md, bw, 6)); rows12.append(assemble(st, md, bw, 12))
    for n in (1, 2, 3):
        put('keel_%d' % n, boats.keel(n), 'boats')
    sm = boats.smoke()
    put('smoke', strip(sm), 'boats', 10, 10, frames=6, fps=8)
    wk = boats.wake()
    put('wake', strip(wk), 'boats', 24, 8, frames=4, fps=8)
    # översikt: varje båt med 6 och 12 mittbitar, på himmel/vatten (vattnet till rad 31) + köl under
    Wd = max(r.width for r in rows12) + 8
    sheet = Image.new('RGBA', (Wd * 2, 64 * len(rows6)), h('#c4e6f3'))
    for k, (a, b) in enumerate(zip(rows6, rows12)):
        for j, im in enumerate((a, b)):
            ox, oy = 4 + j * Wd, k * 64 + 8
            rect(sheet, ox - 4, oy + 31, Wd, 64 - 39, '#5aa3d4')
            sheet.alpha_composite(im, (ox, oy))
            kl = Image.open(os.path.join(ASSETS, 'boats/keel_%d.png' % (k % 3 + 1)))
            sheet.alpha_composite(kl, (ox + im.width // 2 - 20, oy + 40))
    sheet.resize((sheet.width * 4, sheet.height * 4), Image.NEAREST).convert('RGB').save(os.path.join(PREV, 'b_boats_6_12.png'))
    # närbild: delarna isär (en tom kolumn mellan) så att skarvarna syns
    parts = []
    for name, _ in boats.BOATS:
        for p in ('stern', 'mid', 'bow'):
            parts.append(Image.open(os.path.join(ASSETS, 'boats/%s_%s.png' % (name, p))))
    preview('b_boat_parts', parts, scale=6, cols=3, bg='#c4e6f3')
    preview('b_keels', [Image.open(os.path.join(ASSETS, 'boats/keel_%d.png' % n)) for n in (1, 2, 3)], scale=8, cols=3)
    strip_preview('b_smoke', sm, scale=8); gif('b_smoke', sm, scale=8, fps=8)
    strip_preview('b_wake', wk, scale=8, bg=('#3a7bb8',)); gif('b_wake', wk, scale=8, fps=8, bg='#3a7bb8')


def build_cargo():
    import cargo
    cargo.build(put)


def build_chars():
    import chars
    chars.build(put)


def build_fx():
    import fx
    fx.build(put)


if __name__ == '__main__':
    what = sys.argv[1:] or ['boats', 'cargo', 'chars', 'fx']
    mp = os.path.join(ASSETS, 'manifest-b.json')
    if os.path.exists(mp) and sys.argv[1:]:
        MAN = json.load(open(mp, encoding='utf-8'))
    here = os.path.dirname(os.path.abspath(__file__))
    for w_ in ('boats', 'cargo', 'chars', 'fx'):
        if w_ in what:
            mod = {'boats': 'boats', 'cargo': 'cargo', 'chars': 'chars', 'fx': 'fx'}[w_]
            if not os.path.exists(os.path.join(here, mod + '.py')):
                continue
            {'boats': build_boats, 'cargo': build_cargo, 'chars': build_chars, 'fx': build_fx}[w_]()
    write_manifest('b', MAN)
    print('manifest-b.json:', len(MAN['sprites']), 'bilder')
