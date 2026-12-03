"""SameBoy cross-check of the hybrid 8x8/8x16 renderer (emulator evidence only, no hardware claim).

  python3 -m qa.obj16_sameboy STD_ROM OBJ16_ROM [out.json] [--shots DIR]

Scenario A (plain): Charizard follower walks NEW_BARK_TOWN / ROUTE_29 with the same inputs on both ROMs, nothing
planted. Per-frame RGB is compared (identical states are expected apart from timing).
Scenario B (wild): wild Charizards offered (qa.large_prototype.Planter) on the obj16 ROM only: per-frame LCDC bit 2 versus
the OAM written, mode flips, VBlank-end scanline, frames that missed VBlank.
Shares fixtures with the other QA scripts; set QA_ROM to pick the ROM the fixture is built for."""
import json
import os
import random
import sys

import numpy as np

from qa.gb import fixtures as F, saves
from qa.gb.consts import map_ids
from qa.gb.sameboy import SBGame
import qa.large_prototype as P


def ready(g, path):
    """Continue from the save. Without the initial idle frames SameBoy was left with four title-screen sprite
    animations live, which force 8x8 and are not part of what is being measured (PyBoy never has them)."""
    g.tick(300)
    saves.boot_continue(g, saves.fixture_meta(path)['where'])
    assert not any(g.rd('wSpriteAnimationStructs', 16 * i) for i in range(10)), 'stale sprite animations'


def start(rom, where, x, y, workdir):
    os.environ['QA_ROM'] = rom
    path = saves.fixture('large_charizard', lambda g: F.give_mon(g, P.C['CHARIZARD'], 50, 1), rom=rom)
    g = SBGame(rom=rom, sav=path, workdir=workdir, seed=1)
    ready(g, path)
    F.teleport(g, *map_ids(where), x, y, settle=180)
    return g


# turns in place (a short press turns without stepping) and a few real steps: both ROMs then revisit the same states
PLAN = ([('down', 2), ('right', 2), ('up', 2), ('left', 2)] * 6 + [('down', 16), ('up', 16)]) * 6


def plain(rom, fixture_rom, where='ROUTE_29', every=2):
    """Same inputs from the same save; (state key, RGB) every `every` frames and the OBJ size bit per sample."""
    os.environ['QA_ROM'] = fixture_rom
    path = saves.fixture('large_charizard', lambda g: F.give_mon(g, P.C['CHARIZARD'], 50, 1), rom=fixture_rom)
    g = SBGame(rom=rom, sav=path, workdir='/tmp/sb_plain', seed=1)
    ready(g, path)
    F.teleport(g, *map_ids(where), 10, 8, settle=120)
    frames, bits, n = [], [], {'f': 0}

    def on(g):
        n['f'] += 1
        if n['f'] % every == 0:
            ps = g.sym['wPlayerStruct'][1]
            key = (g.rd('wMapGroup'), g.rd('wMapNumber'), g.rd('wXCoord'), g.rd('wYCoord'),
                   tuple(g.read(ps + 34 * i + o) for i in range(2) for o in (0, 0x0b, 0x0c, 0x0d, 0x17, 0x18)),
                   g.rd('wPlayerBGMapOffsetX'), g.rd('wPlayerBGMapOffsetY'), g.rd('hSCY'), g.rd('hSCX'))
            frames.append((key, g.frame_rgb()))
            bits.append((g.read(0xff40) >> 2) & 1)
    g.frame_hooks.append(on)
    g.frame_hooks.append(lambda g: g.wr('wRepelEffect', 255))
    for d, k in PLAN:
        g.hold(d, k)
    g.close()
    return frames, bits


def paired(fa, fb, out=None):
    box = (slice(40, 104), slice(40, 120))
    ka = {}
    for key, im in fa:
        ka.setdefault(key, im)
    seen, bad = set(), []
    for key, im in fb:
        if key in seen or key not in ka:
            continue
        seen.add(key)
        px = int((ka[key][box] != im[box]).any(axis=2).sum())
        if px:
            bad.append(px)
            if out and len(bad) <= 400:
                from PIL import Image
                d = (ka[key][box] != im[box]).any(axis=2)
                t = np.concatenate([ka[key][box], im[box], np.where(d[..., None], 255, 0).astype(np.uint8).repeat(3, 2)], 1)
                os.makedirs(out, exist_ok=True)
                Image.fromarray(t).resize((t.shape[1] * 3, t.shape[0] * 3), Image.NEAREST).save('%s/d_%04d_%d.png' % (out, len(bad), px))
    return {'paired_states': len(seen), 'identical': len(seen) - len(bad), 'different': len(bad),
            'worst_px': max(bad, default=0)}


def wild(rom, tag):
    g = start(rom, 'ROUTE_29', 10, 8, '/tmp/sb_w_' + tag)
    g.enable_av(audio_seconds=1)
    pl = P.Planter(g, random.Random(9))
    pl.every = 24
    bad = flips = 0
    last = None
    n = 0
    seq = ['right', 'right', 'down', 'down', 'left', 'left', 'up', 'up'] * 6
    for d in seq:
        g.hold(d, 16)
        g.wr('wRepelEffect', 250)
        for _ in range(16):
            g.tick(1)
            n += 1
            lcdc16 = (g.read(0xff40) >> 2) & 1
            mode = (g.rd('hOBJ16') >> 1) & 1 if 'hOBJ16' in g.sym else 0
            managed = g.rd('hOBJ16') & 1 if 'hOBJ16' in g.sym else 0
            if managed and lcdc16 != mode:
                bad += 1
            if last is not None and mode != last:
                flips += 1
            last = mode
    lines = g.vblank_lines()
    g.close()
    return {'frames': n, 'lcdc_vs_committed_mismatch': bad, 'flips': flips,
            'vblank_end_lines': {str(k): v for k, v in sorted(lines.items())}, 'planted': pl.planted}


def ab(rom, where='ROUTE_29', samples=60, spacing=12, plant=True):
    """Same ROM, same state: a snapshot is run three frames with the automatic mode and again with 8x8 forced
    (B is cleared where InitSprites commits). Identical RAM and timing, so any pixel difference is the OBJ mode."""
    g = start(rom, where, 10, 8, '/tmp/sb_ab')
    pl = P.Planter(g, random.Random(9)) if plant else None
    if pl:
        pl.every = 24
    seq = ['right', 'right', 'down', 'down', 'left', 'left', 'up', 'up'] * 20
    box = (slice(0, 144), slice(0, 160))
    res = {'samples': 0, 'sample_in_8x16': 0, 'identical': 0, 'different': 0, 'worst_px': 0, 'diffs': []}
    force = {'on': False}

    def clear8(game):
        if force['on']:
            game._regs[1] &= ~0x0100
    g.exec_hook('InitSprites.obj16_decided', clear8)
    n = 0
    for d in seq:
        g.hold(d, 16)
        g.wr('wRepelEffect', 250)
        for _ in range(spacing // 4):
            g.tick(4)
            n += 1
            if res['samples'] >= samples:
                break
            snap = g.snap()
            force['on'] = False
            g.tick(3)
            ia = g.frame_rgb()
            mode_a = (g.rd('hOBJ16') >> 1) & 1
            cnt_a = g.rd('hOBJ16Cnt')
            used_a = g.rd('hUsedOAMIndex')
            oam_a = bytes(g.oam())
            g.unsnap(snap)
            force['on'] = True
            g.tick(3)
            ib = g.frame_rgb()
            used_b = g.rd('hUsedOAMIndex')
            force['on'] = False
            g.unsnap(snap)
            res['samples'] += 1
            res['sample_in_8x16'] += mode_a
            if not mode_a:
                continue
            px = int((ia[box] != ib[box]).any(axis=2).sum())
            if px:
                res['different'] += 1
                res['worst_px'] = max(res['worst_px'], px)
                res['diffs'].append((n, px, cnt_a, used_a // 4, used_b // 4))
                if os.environ.get('DIFFS') and res['different'] <= 12:
                    from PIL import Image
                    dm = (ia[box] != ib[box]).any(axis=2)
                    t = np.concatenate([ia, ib, np.where(dm[..., None], 255, 0).astype(np.uint8).repeat(3, 2)], 1)
                    os.makedirs(os.environ['DIFFS'], exist_ok=True)
                    Image.fromarray(t).resize((t.shape[1] * 2, t.shape[0] * 2), Image.NEAREST).save('%s/ab_%03d_%d.png' % (os.environ['DIFFS'], n, px))
            else:
                res['identical'] += 1
    g.close()
    return res


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    shots = None
    std, o16 = args[0], args[1]
    if os.environ.get('AB'):
        r = {w: ab(o16, w) for w in os.environ['AB'].split(',')}
        print(json.dumps(r, indent=1))
        if len(args) > 2:
            json.dump(r, open(args[2], 'w'), indent=1)
        return
    fa, _ = plain(std, std)
    fb, bits = plain(o16, std)
    res = {'plain': dict(paired(fa, fb, os.environ.get('DIFFS')), obj16_frames=sum(bits), obj8_frames=len(bits) - sum(bits))}
    if not os.environ.get('SKIP_WILD'):
        res['wild_obj16'] = wild(o16, 'o16')
        res['wild_std'] = wild(std, 'std')
    print(json.dumps(res, indent=1))
    if len(args) > 2:
        json.dump(res, open(args[2], 'w'), indent=1)


if __name__ == '__main__':
    main()
