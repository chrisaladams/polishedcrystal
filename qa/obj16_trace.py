"""Per-frame hybrid-renderer state alongside a qa.cine scene (emulator evidence only).

  python3 -m qa.obj16_trace SCENE ROM OUT.json [first last]
Records, each frame: scene frame, LCDC OBJ size, hOBJ16 (commit), hOBJ16Work, hOBJ16Cnt, hOAMUpdate, used OAM,
live sprite-animation structs, hVBlankCounter. Prints the window [first, last] (default: all frames with an odd
tile in an 8x16 frame, or more than 10 OBJs on a line)."""
import json
import sys

from qa.cine import core

rows = []
counts = {}
_orig = core.Tracer.sample


def sample(self, g):
    _orig(self, g)
    if not hasattr(g, '_o16_hooked'):
        g._o16_hooked = True
        for lab in ('OBJ16Recompose8', '_UpdateSpritesNow', 'InitSprites'):
            try:
                g.hook(lab, lambda _g, l=lab: counts.__setitem__(l, counts.get(l, 0) + 1))
            except Exception:
                pass
    live = sum(1 for i in range(10) if g.rd('wSpriteAnimationStructs', 16 * i))
    ys = [(g.read(0xfe00 + 4 * i), g.read(0xfe02 + 4 * i)) for i in range(40)]
    bit = (g.read(0xff40) >> 2) & 1
    h = 16 if bit else 8
    lines = {}
    for y, t in ys:
        if 0 < y < 160:
            for ln in range(y - 16, y - 16 + h):
                if 0 <= ln < 144:
                    lines[ln] = lines.get(ln, 0) + 1
    hw_line = max(lines.values(), default=0)
    odd = sum(1 for y, t in ys if 0 < y < 160 and bit and t & 1)
    rows.append(dict(f=len(rows) + 1, lcdc16=bit, commit=g.rd('hOBJ16'), work=g.rd('hOBJ16Work'),
                     cnt=g.rd('hOBJ16Cnt'), force=g.rd('hOBJ16Force'), hits=dict(counts), upd=g.rd('hOAMUpdate'), used=g.rd('hUsedOAMIndex'), anims=live,
                     mixed=int(bool(live and bit)), odd=odd, hw_line=hw_line, hw_n=sum(1 for y, t in ys if 0 < y < 160), vbl=g.rd('hVBlankCounter')))


core.Tracer.sample = sample
if __name__ == '__main__':
    scene, rom, out = sys.argv[1:4]
    from qa.cine import __main__ as M
    sys.argv = ['qa.cine', 'launch', scene, '--rom', rom, '--out', out + '.bundle', '--shot-every', '1000']
    try:
        M.main()
    finally:
        json.dump(rows, open(out, 'w'))
