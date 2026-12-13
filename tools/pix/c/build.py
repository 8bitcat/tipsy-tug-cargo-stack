# -*- coding: utf-8 -*-
"""Gränssnittsgrafiken (C) för Tipsy Tug: Cargo Stack. Gör om allt: python tools/pix/c/build.py

C1 typsnitt  -> assets/ui/font_small|font_med|font_big.png
C2 paneler   -> assets/ui/*.png
C3 ikoner    -> assets/icons/*.png
C4 logotyp   -> assets/logo/logo.png, icon_1024.png, icon_180.png
Manifest     -> assets/manifest-c.json, översiktsbilder i assets/_preview/c_*.png
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import fonts, panels, icons, logo
from cutil import alpha_ok, stretch_bad


def main():
    font_man = fonts.build()
    fonts.previews()
    sprites = {}
    for mod in (panels, icons, logo):
        spr = mod.build()
        mod.previews()
        for k, (im, d) in spr.items():
            if k in sprites:
                raise ValueError('dubbelt namn ' + k)
            if not alpha_ok(im):
                print('VARNING: halvgenomskinliga pixlar i', k)
            if 'slice' in d and not d.get('tile'):
                bad = stretch_bad(im, d['slice'])
                if bad and k not in ('hud_coin', 'hud_star'):
                    print('VARNING: %s tål inte utdrag: %s' % (k, bad))
            sprites[k] = d
    # appikonen: kontrollera att den saknar alfa
    from PIL import Image
    for n in ('icon_1024.png', 'icon_180.png'):
        im = Image.open(os.path.join(ASSETS, 'logo', n))
        assert im.mode == 'RGB', n + ' har alfa'
    p = write_manifest('c', {'sprites': sprites, 'fonts': font_man})
    print('%d sprites, %d typsnitt -> %s' % (len(sprites), len(font_man), p))


if __name__ == '__main__':
    main()
