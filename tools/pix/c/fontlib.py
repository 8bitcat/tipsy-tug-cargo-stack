# -*- coding: utf-8 -*-
"""Typsnittsmotorn för Tipsy Tug (C1).

Glyferna skrivs som teckenrutnät i font_*_data.py:
    >A            rubrik: '>' + tecknet, ev. följt av dy (rader under versaltoppen där rutnätet börjar)
    .###.         '#' = fylld pixel, '.' = tom
Stora typsnittet skrivs som ett 1 px «skelett» som sedan görs tjockt (varje pixel blir 2×2),
så att alla streck blir exakt 2 px och formerna håller ihop.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from common import *

CHARSET = (' !"#%&\'()*+,-./0123456789:;<=>?@ABCDEFGHIJKLMNOPQRSTUVWXYZ[\\]^_'
           'abcdefghijklmnopqrstuvwxyz{|}~ÅÄÖåäöÉéÜü«»…–•×°★♥→←↑↓✓¤')

MIRROR = {')': '(', ']': '[', '}': '{', '>': '<', '»': '«', '←': '→', '\\': '/'}
FLIP = {'↓': '↑'}


def parse(txt):
    out = {}
    cur = None
    for line in txt.split('\n'):
        line = line.rstrip()
        if not line or line.startswith('//'):
            continue
        if line[0] == '>':
            ch = line[1]
            rest = line[2:].strip()
            if ch in out:
                raise ValueError('dubbelt tecken %r' % ch)
            cur = [int(rest) if rest else 0, []]
            out[ch] = cur
        else:
            if set(line) - set('#.'):
                raise ValueError('skräp i rad %r' % line)
            cur[1].append(line)
    for ch, (dy, rows) in out.items():
        if not rows or len(set(len(r) for r in rows)) != 1:
            raise ValueError('ojämna rader i %r' % ch)
    return {k: (v[0], list(v[1])) for k, v in out.items()}


def thicken(glyphs):
    """Skelett -> 2 px streck: varje pixel blir 2×2 (åt höger och nedåt)."""
    out = {}
    for ch, (dy, rows) in glyphs.items():
        w = len(rows[0]); hh = len(rows)
        g = [['.'] * (w + 1) for _ in range(hh + 1)]
        for j, r in enumerate(rows):
            for i, c in enumerate(r):
                if c == '#':
                    for a in (0, 1):
                        for b in (0, 1):
                            g[j + a][i + b] = '#'
        out[ch] = (dy, [''.join(r) for r in g])
    return out


def center(acc, w, shift=0):
    aw = len(acc[0])
    l = max(0, min(w - aw, (w - aw) // 2 + shift))
    return ['.' * l + r + '.' * (w - aw - l) for r in acc]


def compose(glyphs, base, acc, top, shift=0, squeeze=None):
    """Bokstav + accent. acc = rader, top = accentens dy. squeeze = radindex som tas bort ur
    grundbokstaven (bokstaven trycks ihop och flyttas ner 1 px för att få plats)."""
    dy, rows = glyphs[base]
    rows = list(rows)
    if squeeze is not None:
        del rows[squeeze]
        dy += 1
    w = len(rows[0])
    if len(acc[0]) > w:
        raise ValueError('accent bredare än %r' % base)
    a = center(acc, w, shift)
    gap = dy - (top + len(a))
    if gap < 0:
        # accenten får gå ihop med bokstaven (t.ex. ringen på Å): slå ihop raderna
        merged = a[:len(a) + gap]
        over = a[len(a) + gap:]
        for k, r in enumerate(over):
            rows[k] = ''.join('#' if (p == '#' or q == '#') else '.' for p, q in zip(r, rows[k]))
        return (top, merged + rows)
    return (top, a + ['.' * w] * gap + rows)


def finish(glyphs):
    for ch, src in MIRROR.items():
        if ch not in glyphs:
            dy, rows = glyphs[src]
            glyphs[ch] = (dy, [r[::-1] for r in rows])
    for ch, src in FLIP.items():
        if ch not in glyphs:
            dy, rows = glyphs[src]
            # vänd kring mitten av versalhöjden: samma dy om tecknet är centrerat
            glyphs[ch] = (dy, rows[::-1])
    return glyphs


class Font:
    def __init__(self, name, glyphs, cap, base, hh, lh, space):
        self.name, self.g = name, glyphs
        self.cap, self.base, self.h, self.lh, self.space = cap, base, hh, lh, space
        miss = [c for c in CHARSET if c != ' ' and c not in glyphs]
        if miss:
            raise ValueError('%s saknar: %s' % (name, ''.join(miss)))
        self.top = base - cap
        self.pos = {' ': (0, space)}
        x = space + 1
        for ch in CHARSET[1:]:
            dy, rows = glyphs[ch]
            y0 = self.top + dy
            if y0 < 0 or y0 + len(rows) > hh:
                raise ValueError('%s: %r utanför remsan (y %d..%d, h %d)' % (name, ch, y0, y0 + len(rows) - 1, hh))
            self.pos[ch] = (x, len(rows[0]))
            x += len(rows[0]) + 1
        self.strip = new(x - 1, hh)
        p = self.strip.load()
        for ch in CHARSET[1:]:
            dy, rows = glyphs[ch]
            gx = self.pos[ch][0]
            for j, r in enumerate(rows):
                for i, c in enumerate(r):
                    if c == '#':
                        p[gx + i, self.top + dy + j] = (255, 255, 255, 255)

    def manifest(self):
        return {'file': 'ui/%s.png' % self.name, 'h': self.h, 'base': self.base, 'cap': self.cap,
                'lh': self.lh, 'space': self.space,
                'glyphs': {ch: [self.pos[ch][0], self.pos[ch][1]] for ch in CHARSET}}

    def width(self, text):
        w = 0
        for ch in text:
            w += self.pos.get(ch, self.pos['?'])[1] + 1
        return max(0, w - 1)

    def draw(self, im, x, y, text, c='ink', align='l'):
        """Rita som spelet gör: y = versaltoppen (remsans överkant hamnar på y - (base - cap))."""
        c = col(c)
        if align == 'c':
            x -= self.width(text) // 2
        elif align == 'r':
            x -= self.width(text)
        sp = self.strip.load()
        y0 = y - self.top
        for ch in text:
            gx, w = self.pos.get(ch, self.pos['?'])
            if ch != ' ':
                for j in range(self.h):
                    for i in range(w):
                        if sp[gx + i, j][3]:
                            px(im, x + i, y0 + j, c)
            x += w + 1
        return x

    def draw_shadow(self, im, x, y, text, c='c1', sh='ink', align='l', dx=0, dy=1):
        self.draw(im, x + dx, y + dy, text, sh, align)
        return self.draw(im, x, y, text, c, align)

    def draw_outlined(self, im, x, y, text, c='c1', oc='ink', align='l'):
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (1, -1), (-1, 1), (1, 1)):
            self.draw(im, x + ox, y + oy, text, oc, align)
        return self.draw(im, x, y, text, c, align)
