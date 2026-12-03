#!/usr/bin/env python3
"""Convert large atlas entries to native-size overlay data (private output, git-ignored).

usage: make_large.py NAME [NAME ...]   (needs the private art; run from anywhere)

Writes, for the given NAMEs together:
  gfx/followers_large_private/<name>.png   8 px wide tile strip: the species' tile pool
  data/sprites/large_private.asm           LargeSpeciesTable (one 8-byte record per species)
  data/sprites/large_gfx_private.asm       per-species sections: the six facing blocks
                                           (down, up, left; two frames each) and the pool
All of these paths are in .gitignore.

Frame order follows the game's facings: down, up, left, right with frames 0 and 2 standing and
1 and 3 walking. Right is the left art mirrored; the engine mirrors the entries when drawing.
Frames are anchored bottom-centre on the one logical 16x16 cell: art taller than 16 rises above
it, wider than 16 spreads equally to both sides (x -> 8 - x mirrors a frame). Nothing is scaled.

The pool is deduplicated, treating a tile and its horizontal/vertical mirror images as one. Pool
tile p < 12k is addressed as standing tile p of the span and p >= 12k as walking tile p - 12k, so
any frame can use any tile; k = ceil(pool / 24) structs.
With the OBJ16 build flag (8x16 overworld OBJs, docs/obj16-feasibility.md) every species is also packed into
vertical tile pairs: per 8-px column each run of non-blank tiles is cut into pairs (an odd run leaves one blank
half), pairs are deduplicated under h/v mirroring (a flipped pair swaps its halves), and the file carries both
flavours behind IF DEF(OBJ16): the 8x16 blocks the game draws in 8x16 frames, and 8x8 blocks for the same pool
(used when a frame has to be drawn with 8x8 OBJs).
Colours: outline = darkest, the lighter of the two body colours = light shade, the other = dark.
"""
import json, os, sys
import numpy as np
from PIL import Image
import blocks as B

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
MAX_K = 4                   # structs 8-11 (struct 12 keeps the big NPC sprites' tiles)
MAX_ENTRIES = 36
atlas = json.load(open(os.path.join(HERE, 'atlas.json')))
_nat = os.path.join(HERE, 'atlas_native.json')
if os.path.exists(_nat):    # frame rectangles of the rest of the native-size species (native_spec.py)
    for _n, _e in json.load(open(_nat))['native'].items():
        atlas.setdefault(_n, {'gen': _e['gen'], 'form': None, 'dirs': _e['dirs']})
DIRS = ['down', 'up', 'left']
FORMMAX = {}                # species name -> highest form with this art (default: the plain form)


def shade_map(cols):
    lum = lambda c: 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]
    cols = sorted(cols, key=lum)
    m = {cols[0]: 0}                       # outline -> shade 3 (png 0)
    for c in cols[1:]:
        m[c] = 85
    if len(cols) > 2:
        m[cols[-1]] = 170
    return m


def variants(g):
    """(array, xflip, yflip) for the four mirror images of a tile."""
    return [(g, 0, 0), (g[:, ::-1], 1, 0), (g[::-1, :], 0, 1), (g[::-1, ::-1], 1, 1)]


def build(name):
    e = atlas[name]
    im = B.load(e['gen'], 2)
    a = np.array(im)
    ecols = set()
    for d in DIRS:
        for r, c, w, h in e['dirs'][d][:2]:
            sub = a[r * 16:(r + h) * 16, c * 16:(c + w) * 16].reshape(-1, 4)
            ecols |= {tuple(p[:3]) for p in sub if p[3]}
    assert len(ecols) <= 3, ('more than 3 colours', ecols)
    sm = shade_map(ecols)
    pool = []                  # unique tiles (shade arrays, 255 = transparent)
    index = {}                 # bytes of any mirror image -> (pool index, xflip, yflip) that gives it
    frames = {}                # (dir, frame) -> (w, h, [(tx, ty, pool index, xflip, yflip)])
    for d in DIRS:
        for f in (0, 1):
            r, c, w, h = e['dirs'][d][f]
            ents = []
            for ty in range(h * 2):
                for tx in range(w * 2):
                    t = a[(r * 2 + ty) * 8:(r * 2 + ty) * 8 + 8, (c * 2 + tx) * 8:(c * 2 + tx) * 8 + 8]
                    if not t[:, :, 3].any():
                        continue
                    g = np.full((8, 8), 255, np.uint8)
                    for y in range(8):
                        for x in range(8):
                            if t[y, x, 3]:
                                g[y, x] = sm[tuple(t[y, x, :3])]
                    key = g.tobytes()
                    if key not in index:
                        pool.append(g)
                        for v, xf, yf in variants(g):
                            # drawing pool tile p with these flips gives variant v
                            index.setdefault(v.tobytes(), (len(pool) - 1, xf, yf))
                    p, xf, yf = index[key]
                    ents.append((tx, ty, p, xf, yf))
            frames[(d, f)] = (w * 2, h * 2, ents)
    # trim empty tile columns per facing (the union of its two frames keeps the animation steady) so that art which sits
    # off-centre in a wide rectangle is centred on the cell like the rest
    for d in DIRS:
        txs = [tx for f in (0, 1) for tx, ty, p, xf, yf in frames[(d, f)][2]]
        if not txs: continue
        lo, hi = min(txs), max(txs)
        for f in (0, 1):
            w0, h0, ents = frames[(d, f)]
            frames[(d, f)] = (hi - lo + 1, h0, [(tx - lo, ty, p, xf, yf) for tx, ty, p, xf, yf in ents])
    # facing: the sheet's side rows face either way; the tracked sprite of the species decides (orient.py)
    import orient
    fw, fh, ents0 = frames[('left', 0)]
    m = np.zeros((fh * 8, fw * 8), bool)
    for tx, ty, p, xf, yf in ents0:
        t = tile_img(pool, p, xf, yf) != 255
        m[ty * 8:ty * 8 + 8, tx * 8:tx * 8 + 8] = t
    dk = sum(int((t == 85).sum()) for t in pool); lt = sum(int((t == 170).sum()) for t in pool)
    e['swapped_shades'] = False
    if orient.swap_polarity(name, dk, lt):        # keep the tracked sprite's body/accent shade for the game's palette pair
        e['swapped_shades'] = True
        for t in pool:
            m85, m170 = t == 85, t == 170
            t[m85] = 170; t[m170] = 85
    e['flipped_left'] = False
    if orient.flip_left(name, m):
        e['flipped_left'] = True
        for f in (0, 1):
            w2, h2, ents = frames[('left', f)]
            frames[('left', f)] = (w2, h2, [(w2 - 1 - tx, ty, p, 1 - xf, yf) for tx, ty, p, xf, yf in ents])
    return e, pool, frames


BLANK = np.full((8, 8), 255, np.uint8)


def tile_img(pool, p, xf, yf):
    g = pool[p]
    if xf:
        g = g[:, ::-1]
    if yf:
        g = g[::-1, :]
    return g


def pair_variants(a, b):
    """(key, xflip, yflip) of the four images the pair (top a, bottom b) can be drawn as from a stored pair;
    flipping vertically swaps the halves."""
    h = lambda t: t[:, ::-1]
    v = lambda t: t[::-1, :]
    return [((a.tobytes(), b.tobytes()), 0, 0), ((h(a).tobytes(), h(b).tobytes()), 1, 0),
            ((v(b).tobytes(), v(a).tobytes()), 0, 1), ((h(v(b)).tobytes(), h(v(a)).tobytes()), 1, 1)]


def build16(pool, frames):
    """Pair-pack a species: -> (stored pairs [(top, bottom)], cuts) with cuts[(dir, f)] = list of
    (tx, ty, has_top, has_bottom, stored index, xflip, yflip), ty = the pair's first tile row."""
    stored, index, cuts = [], {}, {}
    for key, (w, h, ents) in frames.items():
        grid = {(tx, ty): tile_img(pool, p, xf, yf) for tx, ty, p, xf, yf in ents}
        out = []
        for tx in range(w):
            ty = 0
            while ty < h:
                if (tx, ty) not in grid:
                    ty += 1
                    continue
                run = 0
                while (tx, ty + run) in grid:
                    run += 1
                y, left = ty, run
                while left:
                    if left >= 2:
                        a, b, used, ht, hb = grid[(tx, y)], grid[(tx, y + 1)], 2, True, True
                    else:
                        a, b, used, ht, hb = grid[(tx, y)], BLANK, 1, True, False
                        hit_bot = any(v[0] in index for v in pair_variants(a, BLANK))
                        hit_top = any(v[0] in index for v in pair_variants(BLANK, a))
                        if hit_top and not hit_bot:
                            a, b, ht, hb = BLANK, grid[(tx, y)], False, True
                            y -= 1  # the pair starts a row higher; its top half is blank
                    hit = None
                    for vk, xf, yf in pair_variants(a, b):
                        if vk in index:
                            hit = (index[vk], xf, yf)
                            break
                    if hit is None:
                        stored.append((a, b))
                        for vk, xf, yf in pair_variants(a, b):
                            index.setdefault(vk, len(stored) - 1)
                        hit = (len(stored) - 1, 0, 0)
                    out.append((tx, y, ht, hb) + hit)
                    y += used + (1 if not ht else 0)
                    left -= used
                ty = y
        cuts[key] = out
    return stored, cuts


def emit(name, pool, frames):
    npool = len(pool)
    k = -(-npool // 24)
    assert 1 <= k <= MAX_K, (name, 'pool', npool, 'needs', k, 'structs')
    stand = 12 * k
    pad = [np.full((8, 8), 255, np.uint8)] * ((k * 24) - npool)
    sheet = np.concatenate(pool + pad, axis=0) if pool else np.zeros((0, 8), np.uint8)
    out = os.path.join(ROOT, 'gfx', 'followers_large_private')
    os.makedirs(out, exist_ok=True)
    Image.fromarray(sheet, 'L').save(os.path.join(out, name + '.png'))
    maxents = 0
    lab = name
    lines = ['SECTION "Large %s", ROMX' % name.capitalize(), 'LargeData_%s::' % lab,
             '\tdw LargeGFX_%s' % lab]
    order = [(d, f) for d in DIRS for f in (0, 1)]
    for d, f in order:
        lines.append('\tdw .%s%d' % (d, f))
    for d, f in order:
        w, h, ents = frames[(d, f)]
        assert len(ents) <= MAX_ENTRIES, (name, d, f, len(ents))
        maxents = max(maxents, len(ents))
        x0 = -((w * 8 - 16) // 2)
        y0 = 16 - h * 8
        lines.append('.%s%d: ; %d tiles, %dx%d px' % (d, f, len(ents), w * 8, h * 8))
        lines.append('\tdb %d' % len(ents))
        for tx, ty, p, xf, yf in ents:
            attrs = []
            if ty == h - 1:
                attrs.append('RELATIVE_ATTRIBUTES')
            if xf:
                attrs.append('OAM_XFLIP')
            if yf:
                attrs.append('OAM_YFLIP')
            tile = p if p < stand else 0x80 | (p - stand)
            lines.append('\tdb %d, %d, %s, $%02x' % (y0 + ty * 8, x0 + tx * 8, ' | '.join(attrs) or '0', tile))
    lines.append('LargeGFX_%s:' % lab)
    lines.append('\tINCBIN "gfx/followers_large_private/%s.2bpp.lzp"' % name)
    lines.append('')
    return lines, (name.upper(), FORMMAX.get(name, 'PLAIN_FORM'), k, maxents, npool, lab)


def emit16(name, stored, cuts, frames):
    """The OBJ16 flavour of a species section's body, and its table numbers (k, widest 8x16 entries, pool tiles)."""
    npool = len(stored) * 2
    k = -(-npool // 24)
    assert 1 <= k <= MAX_K, (name, 'pair pool', npool, 'needs', k, 'structs')
    stand = 12 * k
    tile = lambda q: q if q < stand else 0x80 | (q - stand)
    tiles = []
    for a, b in stored:
        tiles += [a, b]
    tiles += [BLANK] * (k * 24 - npool)
    out = os.path.join(ROOT, 'gfx', 'followers_large_private')
    Image.fromarray(np.concatenate(tiles, axis=0), 'L').save(os.path.join(out, name + '_p16.png'))
    order = [(d, f) for d in DIRS for f in (0, 1)]
    lab = name
    lines = ['LargeData_%s::' % lab, '\tdw LargeGFX_%s_p16' % lab]
    for d, f in order:
        lines.append('\tdw .%s%d' % (d, f))
    for d, f in order:
        lines.append('\tdw .p%s%d' % (d, f))
    maxents = 0
    max8 = 0
    for d, f in order:
        w, h, _ = frames[(d, f)]
        x0 = -((w * 8 - 16) // 2)
        y0 = 16 - h * 8
        fl = lambda xf, yf: ' | '.join(['RELATIVE_ATTRIBUTES'] + (['OAM_XFLIP'] if xf else []) + (['OAM_YFLIP'] if yf else []))
        e8 = []
        for tx, ty, ht, hb, idx, xf, yf in cuts[(d, f)]:
            if ht:
                e8.append((ty, tx, 2 * idx + (1 if yf else 0), xf, yf))
            if hb:
                e8.append((ty + 1, tx, 2 * idx + (0 if yf else 1), xf, yf))
        assert len(e8) <= MAX_ENTRIES, (name, d, f, len(e8))
        max8 = max(max8, len(e8))
        lines.append('.%s%d: ; 8x8 forms of the pairs: %d tiles' % (d, f, len(e8)))
        lines.append('\tdb %d' % len(e8))
        for ty, tx, q, xf, yf in e8:
            attrs = ([] if ty != h - 1 else ['RELATIVE_ATTRIBUTES']) + (['OAM_XFLIP'] if xf else []) + (['OAM_YFLIP'] if yf else [])
            lines.append('\tdb %d, %d, %s, $%02x' % (y0 + ty * 8, x0 + tx * 8, ' | '.join(attrs) or '0', tile(q)))
    for d, f in order:
        cs = cuts[(d, f)]
        maxents = max(maxents, len(cs))
        w, h, _ = frames[(d, f)]
        x0 = -((w * 8 - 16) // 2)
        y0 = 16 - h * 8
        lines.append('.p%s%d: ; %d 8x16 OBJs' % (d, f, len(cs)))
        lines.append('\tdb %d' % len(cs))
        for tx, ty, ht, hb, idx, xf, yf in cs:
            attrs = ['RELATIVE_ATTRIBUTES'] + (['OAM_XFLIP'] if xf else []) + (['OAM_YFLIP'] if yf else [])
            lines.append('\tdb %d, %d, %s, $%02x' % (y0 + ty * 8, x0 + tx * 8, ' | '.join(attrs), tile(2 * idx)))
    lines.append('LargeGFX_%s_p16:' % lab)
    lines.append('\tINCBIN "gfx/followers_large_private/%s_p16.2bpp.lzp"' % name)
    return lines, (k, maxents, npool, max8)


def main():
    names = sys.argv[1:]
    assert names, __doc__
    hdr = '; Generated by utils/followers/anima/make_large.py from private art. Do not commit.'
    gfx, table = [hdr, ''], [hdr, '', 'LargeSpeciesTable::']
    max8s = []
    for name in names:
        e, pool, frames = build(name)
        lines, (sp, fm, k, maxents, npool, lab) = emit(name, pool, frames)
        stored, cuts = build16(pool, frames)
        lines16, (k16, max16, npool16, max8) = emit16(name, stored, cuts, frames)
        max8s.append(max8)
        # the first line of `lines` is the SECTION; the flavours share it
        gfx += [lines[0], 'IF DEF(OBJ16)'] + lines16 + ['ELSE'] + lines[1:] + ['ENDC', '']
        table += ['IF DEF(OBJ16)',
                  '\tdb %s, %s, %d, %d, %d, BANK(LargeData_%s)' % (sp, fm, k16, max16, npool16, lab),
                  'ELSE',
                  '\tdb %s, %s, %d, %d, %d, BANK(LargeData_%s)' % (sp, fm, k, maxents, npool, lab),
                  'ENDC', '\tdw LargeData_%s' % lab]
        raw = sum(len(v[2]) for v in frames.values())
        print('%-12s 8x8: pool %3d (of %3d drawn) k=%d widest %2d | 8x16: %2d pairs (%3d tiles) k=%d widest %2d OBJs'
              % (name, npool, raw, k, maxents, len(stored), npool16, k16, max16))
    table += ['\tdb 0 ; end', '',
              '; OBJ16 builds: the most 8x8 OAM entries any pose of each species needs, per record (the 8x8 frame budget of InitSprites)',
              'LargeMax8Table::'] + ['\tdb %d' % m for m in max8s] + ['']
    open(os.path.join(ROOT, 'data', 'sprites', 'large_private.asm'), 'w').write('\n'.join(table))
    open(os.path.join(ROOT, 'data', 'sprites', 'large_gfx_private.asm'), 'w').write('\n'.join(gfx))


if __name__ == "__main__":
    main()
