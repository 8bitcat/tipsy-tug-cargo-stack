# -*- coding: utf-8 -*-
"""Bygger om all miljögrafik (A) i Tipsy Tug och skriver assets/manifest-a.json.

    python tools/pix/a/build.py            # allt (+ översiktsbilder)
    python tools/pix/a/build.py env chart  # bygger allt, men gör bara översiktsbilder för env och chart
"""
import sys, os, importlib
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa
from lib import *  # noqa

PARTS = ['env', 'harbor', 'chart', 'yard', 'title']


def main():
    want = [a for a in sys.argv[1:] if not a.startswith('-')] or PARTS
    reg = Reg()
    mods = {}
    for p in PARTS:
        try:
            mods[p] = importlib.import_module(p)
        except ModuleNotFoundError as e:
            if e.name != p:
                raise
            continue
        mods[p].build(reg)
    write_manifest('a', {'sprites': reg.sprites})
    for p in want:
        if p in mods and hasattr(mods[p], 'previews'):
            mods[p].previews(reg)
    print('klart: %d sprites' % len(reg.sprites))


if __name__ == '__main__':
    main()
