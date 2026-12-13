# -*- coding: utf-8 -*-
"""Lastlistans ikoner ic_<id> 12x12, ritade för hand (färg i rutnätet, konturen läggs runt med outline)."""
from lib import *

TC1, TC2, TC3 = mix('r1', 'w1', 0.45), mix('r2', 'w2', 0.5), mix('r3', 'w3', 0.55)

ICONS = {
    'crate': (['..........', 'aaaaaaaaab', 'abbbbbbbdc', 'abbbbbbdbc', 'abbbbbdbbc', 'abbbbdbbbc', 'abbbdbbbbc',
               'abbdbbbbbc', 'abdbbbbbbc', 'ccccccccdc'],
              {'a': 'w1', 'b': 'w2', 'c': 'w4', 'd': 'w3'}, 'inkwarm'),
    'crate_long': (['aarraaarra', 'abrrbbbrrc', 'adrrdddrrc', 'abrrbbbrrc', 'ccrrcccrrc'],
                   {'a': 'w1', 'b': 'w2', 'c': 'w4', 'd': 'w3', 'r': 'c3'}, 'inkwarm'),
    'barrel': (['...iiii...', '.iIwwwwIi.', '.Iwbdbbdi.', 'iwbbdbbdbi', 'iwbbdbbdbi', 'iwbbdkbdbi', 'iwbbdbbdbi',
                '.Ibbdbbdi.', '.iIbbbbIi.', '...iiii...'],
               {'i': 'i3', 'I': 'i2', 'w': 'w1', 'b': 'w2', 'd': 'w4', 'k': 'w6'}, 'ink'),
    'goat': (['......h.h.', '......wwww', 'w.....wewn', 'wwwwwwwww.', 'wbbwwwwws.', 'wbwwwwwwg.', 'swwwwwwss.',
              '.ss...ss..', '.ss...ss..', '.kk...kk..'],
             {'w': 'c1', 's': 'c3', 'b': 'k2', 'h': 'c4', 'e': 'ink2', 'n': 'p3', 'g': 'c2', 'k': 'n2'}, 'inkwarm'),
    'piano': (['NNNNNNNNNN', 'nnnnnnnnnn', 'nyddddddyn', 'nnnnnnnnnn', 'wkwkkwkwkw', 'wwwwwwwwww', 'nnnnnnnnnn',
               'nddddddddn', 'nnnnyynnnn', 'nn......nn'],
              {'N': 'n1', 'n': 'n2', 'd': 'n3', 'y': 'y3', 'w': 'c1', 'k': 'n3'}, 'ink2'),
    'cake': (['.....r....', '...pPPq...', '...PwPq...', '.pPPPPPPq.', '.PwPPwPPq.', '.PPPwPPPq.', '.qqqqqqqq.',
              'iiiiiiiiii'],
             {'r': 'r3', 'p': 'p1', 'P': 'p2', 'q': 'p3', 'w': 'c1', 'i': 'i1'}, 'inkwarm'),
    'lens': (['..yyyyyy..', '.YYYYYYYY.', 'cwcYcwYcwb', 'bbbYbbYbbb', 'wwwYwwYwwc', 'wwwYwwYwwc', 'bbbYbbYbbb',
              'cwcYcwYcwb', '.YYYYYYYY.', '..yyyyyy..'],
             {'y': 'y2', 'Y': 'y4', 'c': 'y1', 'w': 'white', 'b': 'b2'}, 'ink'),
    'plant': (['...gGg....', '..gGGGGd..', '.gGgGGGGd.', '.GGGGGgGd.', '.dGGGGGdd.', '..ddGddd..', '....w.....',
               '..aaaaaa..', '...abbc...', '...abbc...'],
              {'g': 'g2', 'G': 'g3', 'd': 'g5', 'w': 'w4', 'a': TC1, 'b': TC2, 'c': TC3}, 'inkgreen'),
    'chair': (['.ww.......', '.wc.......', '.ww.......', '.wc.......', '.ww.......', '.wwwwwwww.', '.cccccccc.',
               '.wc....wc.', '.wc....wc.', '.wc....wc.'],
              {'w': 'c1', 'c': 'c3'}, 'ink'),
    'milkcan': (['...ii...', '..aiic..', '..iiii..', '...ii...', '.aiiiic.', 'aWiiiiic', 'aWccccic', 'aWiiiiic',
                 'aWccccic', 'aiiiiiic'],
                {'i': 'i2', 'a': 'i1', 'W': 'white', 'c': 'i3'}, 'ink'),
    'haybale': (['yyyyryyyry', 'yYdYrYdYrd', 'yYYYrYYYrd', 'ydYYrYYdrd', 'yYYYrdYYrd', 'dddrdddrdd'],
                {'y': 'y2', 'Y': 'y3', 'd': 'y4', 'r': 'r4'}, 'inkwarm'),
    'clock': (['.dddd.', 'dYccYd', 'dckcYd', 'dYccYd', '.dnnd.', '.dynd.', '.dnnd.', 'dddddd', 'dDDDDd', 'dddddd'],
              {'d': 'w5', 'D': 'w4', 'Y': 'y3', 'c': 'c1', 'k': 'ink2', 'n': 'n2', 'y': 'y3'}, 'inkwarm'),
    'fishbox': (['.s.s..s.s.', '..s....s..', 'wwbwwbwwbw', 'bBBBBBBBBc', 'bBkkBBkkBc', 'cccccccccc'],
                {'s': 'i2', 'w': 'c1', 'b': 'b4', 'B': 'b5', 'c': 'b6', 'k': 'b7'}, 'ink'),
    'sack': (['..lllll...', '.lsssssl.u', 'lssssssswu', 'lssdsssswu', 'sssssssswu', 'ssdssrrs.u', '.dddddrd..'],
             {'l': 's1', 's': 's2', 'd': 's3', 'w': 'w4', 'u': 's2', 'r': 'r3'}, 'inkwarm'),
    'bathtub': (['WWWWWWWWWW', 'wWwwwwwwwc', '.wwwwwwwc.', '..cccccc..', '.yy....yy.'],
                {'W': 'white', 'w': 'c1', 'c': 'c3', 'y': 'y3'}, 'ink'),
    'tuba': (['.....yyyy.', '....yeeeeY', '....yeddeY', '.I.I.yeddeY'[:10], '.i.i.YeeeY', 'YYYYYYYYY.',
              'Y.....YY..', 'Y.....Y...', 'YY...YY...', '.YYYYY....'],
             {'y': 'y1', 'Y': 'y3', 'd': 'y5', 'e': 'y4', 'I': 'i1', 'i': 'i2'}, 'inkwarm'),
}


def icon(name):
    rows, legend, ink = ICONS[name]
    w = max(len(r) for r in rows); hh = len(rows)
    assert w <= 10 and hh <= 10, (name, w, hh)
    im = new(12, 12)
    x0 = 1 + (10 - w) // 2
    y0 = 11 - hh          # nederst (konturen på rad 11)
    grid(im, x0, y0, rows, legend)
    outline(im, ink)
    return im
