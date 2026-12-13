# -*- coding: utf-8 -*-
"""C1: bygger de tre typsnitten och provbilderna. Kör: python tools/pix/c/fonts.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fontlib import *
import font_small_data, font_med_data, font_big_data

MODS = {'font_small': font_small_data, 'font_med': font_med_data, 'font_big': font_big_data}
_cache = {}


def load(name):
    if name in _cache:
        return _cache[name]
    mod = MODS[name]
    g = parse(mod.DATA)
    if mod.THICK:
        g = thicken(g)
    if hasattr(mod, 'RAW'):
        for k, v in parse(mod.RAW).items():
            if k in g:
                raise ValueError('%s: %r finns i både DATA och RAW' % (name, k))
            g[k] = v
    mod.accents(g, compose)
    finish(g)
    f = Font(name, g, mod.CAP, mod.BASE, mod.H, mod.LH, mod.SPACE)
    _cache[name] = f
    return f


def all_fonts():
    return [load(n) for n in ('font_small', 'font_med', 'font_big')]


def build():
    man = {}
    for f in all_fonts():
        save(f.strip, 'ui/%s.png' % f.name)
        man[f.name] = f.manifest()
    return man


SAMPLES = [
    'Fyrvaktaren på Skarpö väntar på sin lins!',
    'Load the goat, mind the piano.',
    'KASTA LOSS! Framme på Ljusskären – 3 ★',
    'Åsa, Ärla & Östen: ÅÄÖ åäö Éé Üü «hej»',
    '0O 1lI 5S 8B 2Z 6G rn m cl – 0123456789',
    'Tur 12 • 3/5 ×2 +10% (90°) [OK] 07:45 ¤250',
    'Pack my box with five dozen liquor jugs?',
    'Getter, pianon & tårtor… gungar, ramlar!',
]
CHARLINES = [
    ' !"#%&\'()*+,-./0123456789:;<=>?@',
    'ABCDEFGHIJKLMNOPQRSTUVWXYZ[\\]^_',
    'abcdefghijklmnopqrstuvwxyz{|}~',
    'ÅÄÖåäöÉéÜü«»…–•×°★♥→←↑↓✓¤',
]


def sheet(f, lines, fg, bg, w):
    im = new(w, len(lines) * (f.lh + 1) + 4 + f.top, col(bg))
    y = 2 + f.top
    for t in lines:
        f.draw(im, 3, y, t, fg)
        y += f.lh + 1
    return im


def previews():
    os.makedirs(PREV, exist_ok=True)
    outs = []
    for f in all_fonts():
        w = max(f.width(t) for t in SAMPLES + CHARLINES) + 6
        a = sheet(f, SAMPLES + CHARLINES, 'ink', 'c2', w)
        b = sheet(f, SAMPLES[:4], 'c1', 'b6', w)
        c = sheet(f, SAMPLES[:2], 'ink', 'y3', w)
        im = new(w, a.height + b.height + c.height)
        im.alpha_composite(a, (0, 0)); im.alpha_composite(b, (0, a.height)); im.alpha_composite(c, (0, a.height + b.height))
        im.save(os.path.join(PREV, 'c_%s_1x.png' % f.name))
        sc = 4 if w * 4 <= 1600 else 3
        if w * sc > 1700:
            sc = 2
        big = im.resize((im.width * sc, im.height * sc), Image.NEAREST)
        big.convert('RGB').save(os.path.join(PREV, 'c_%s.png' % f.name))
        outs.append((f.name, w, sc))
    # 1:1 i telefonskala (×3 som på en iPhone i spelet) – alla tre ihop
    return outs


if __name__ == '__main__':
    m = build()
    print(previews())
    for k, v in m.items():
        print(k, {a: b for a, b in v.items() if a != 'glyphs'}, len(v['glyphs']))
