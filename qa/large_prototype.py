"""Native-size (large) Pokemon prototype measurements (docs/anima-native-sizes.md).

Needs a ROM built with the private overlay (`make` with data/sprites/large_private.asm present).
Emulator-only evidence (PyBoy); nothing here proves behaviour on hardware.

  python3 -m qa.large_prototype walk   [--map ROUTE_29] [--steps 70]   population/OAM/scanline/pacing per scenario
  python3 -m qa.large_prototype turns                                  direction-change cost and latency
  python3 -m qa.large_prototype shots OUTDIR                           labelled screenshots of the cases

Scenarios: small follower (baseline), Charizard follower, Charizard follower + wild Charizards offered
(each is planted as a dormant record 6-8 tiles out, as the dormant cache would hold it).
"""
import os
import json
import random
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
from qa.gb import fixtures as F, wildpop
from qa.gb.budget import LagMeter, oam_budget
from qa.gb.consts import C, map_ids
from qa.gb.emu import Game
from qa.tests import test_slice0 as T
from qa.tests.test_wild_density import walk_map

OBJECT_LENGTH = 34
WILD_SPRITE = 0xe9
FLAG_LARGE = 0x80


def boot(lead, form=1):
    """A game continued from a cached save with `lead` as the only Pokemon (the same way the other QA tests start)."""
    from qa.gb import saves
    from qa.gb.emu import default_rom

    def build(g):
        F.give_mon(g, C[lead], 50, form)
    build.__doc__ = 'lead %s level 50 (form %d)' % (lead, form)
    rom = default_rom()
    path = saves.fixture('large_' + lead.lower(), build, rom=rom)
    g = Game(rom=rom, sav=path, workdir='/tmp/large_prototype')
    saves.boot_continue(g, saves.fixture_meta(path)['where'])
    return g


def structs(g):
    out = []
    for i in range(13):
        base = i * OBJECT_LENGTH
        if g.rd('wObjectStructs', base + 1) != 255:
            out.append((i, g.rd('wObjectStructs', base), g.rd('wObjectStructs', base + 1), g.rd('wObjectStructs', base + 5)))
    return out


def large_k():
    """Structs per record, from the private species table (record order)."""
    import re
    path = os.path.join(ROOT, 'data', 'sprites', 'large_private.asm')
    if not os.path.exists(path):
        return []
    return [int(m.group(1)) for m in re.finditer(r'^\tdb \w+, \w+, (\d+), ', open(path).read(), re.M)]


def heads(g):
    """Object structs heading a large actor's span: (struct, sprite, record, k)."""
    ks = large_k()
    out = []
    for s in structs(g):
        if 1 <= s[0] <= 11 and s[3] & FLAG_LARGE:
            rec = g.rd('wLargeRec', s[0])
            out.append((s[0], s[1], rec, ks[rec] if rec < len(ks) else 0))
    return out


def large_state(g):
    """(a large actor is out, one is the follower, one is a wild one) - counts of each in the last two."""
    hs = heads(g)
    return (len(hs), sum(1 for h in hs if h[1] == 0xed), sum(1 for h in hs if h[1] == WILD_SPRITE))


class Planter:
    """Offers a wild Charizard now and then: a dormant record on a walkable tile just outside the view."""
    def __init__(self, g, rng, species=('CHARIZARD',), every=48):
        self.g, self.rng, self.planted, self.every = g, rng, 0, every
        self.species = species
        self.frame = 0
        g.frame_hooks.append(self.on_frame)

    def on_frame(self, g):
        self.frame += 1
        if self.frame % self.every:
            return
        records = wildpop.dormant_records(g)
        ids = [C[n] & 0xff for n in self.species]
        have = [r[0] for r in records if r[0] in ids]
        want = [i for i in ids if i not in have]
        if not want:
            return
        px, py = g.rd('wXCoord'), g.rd('wYCoord')
        from qa.gb import collision
        spots = [(x, y) for x in range(px - 8, px + 9) for y in range(py - 7, py + 8)
                 if max(abs(x - px), abs(y - py)) >= 6 and collision.walkable(g, x, y)]
        if not spots:
            return
        x, y = self.rng.choice(spots)
        slot = next((i for i in range(16) if not g.rd('wWildDormant', i * 14)), None)
        if slot is None:
            return
        rec = [self.rng.choice(want), 1, 0, 50, 0, C['HABITAT_FLOOR'], 0, 0, x + 4, y + 4, x + 4, y + 4,
               g.rd('wMapGroup'), g.rd('wMapNumber')]
        for i, v in enumerate(rec):
            g.wr('wWildDormant', v, slot * 14 + i)
        self.planted += 1


def run_walk(label, lead, planted, const, steps):
    g = boot(lead)
    lag = LagMeter(g)
    large_frames = {'frames': 0, 'large': 0, 'follower': 0, 'wild': 0, 'max_oam': 0, 'max_line': 0, 'line_over10': 0}
    planter = Planter(g, random.Random(5)) if planted else None

    def watch(g):
        large_frames['frames'] += 1
        L, F_, W = large_state(g)
        large_frames['large'] += L
        large_frames['follower'] += F_
        large_frames['wild'] += W
    g.frame_hooks.append(watch)
    drops = {'n': 0}
    if 'InitSprites.full' in g.sym:
        g.hook('InitSprites.full', lambda _: drops.__setitem__('n', drops['n'] + 1))
    samp, rows = walk_map(None, g, const, steps)
    s = samp.summary()
    out = {'scenario': label, 'map': const, 'summary': {k: s.get(k) for k in (
        'samples', 'visible_mean', 'visible_max', 'active_mean', 'empty_pct', 'sprites_max', 'over10_lines', 'line_max')},
        'frames': large_frames, 'lag_pct': round(lag.percent, 3), 'spawns': len(rows)}
    if planter:
        out['wild_charizards_planted'] = planter.planted
    out['oam_full_events'] = drops['n']
    out['oam_ge36_samples'] = sum(1 for x in samp.samples if x['sprites'] >= 36)
    out['oam_max'] = max(x['sprites'] for x in samp.samples)
    out['line_max'] = max(x['line'] for x in samp.samples)
    out['over10_samples'] = sum(1 for x in samp.samples if x['line'] > 10)
    out['visible_mean_all'] = round(sum(x['visible'] for x in samp.samples) / len(samp.samples), 3)
    out['active_mean_all'] = round(sum(x['active'] for x in samp.samples) / len(samp.samples), 3)
    out['samples_n'] = len(samp.samples)
    out['oam_mean'] = round(sum(x['sprites'] for x in samp.samples) / len(samp.samples), 2)
    out['line_mean'] = round(sum(x['line'] for x in samp.samples) / len(samp.samples), 2)
    g.close()
    return out


def run_turns(lead, cycles=12):
    """Zig-zag steps (right, down, left, up ...) on open ground: VRAM requests, tiles requested, frame pacing and how
    long the follower's facing takes to follow a heading change."""
    g = boot(lead)
    F.teleport(g, *map_ids('NEW_BARK_TOWN'), 8, 8, settle=240)
    lag = LagMeter(g)
    req = {'calls': 0, 'tiles': 0}

    def on_req(_):
        req['calls'] += 1
        req['tiles'] += g.reg.C
    for lab in ('Request2bpp', 'Copy2bpp'):
        if lab in g.sym:
            g.hook(lab, on_req)
    fac = {'changes': []}
    headings = ['right', 'down', 'left', 'up']
    start = (req['calls'], req['tiles'], lag.frames, lag.lag)
    steps = 0
    for c in range(cycles):
        for d in headings:
            before = None
            t0 = g.frame
            g.hold(d, 16)
            steps += 1
            g.wr('wRepelEffect', 250)
            g.tick(8)
    end = (req['calls'], req['tiles'], lag.frames, lag.lag)
    out = {'lead': lead, 'steps': steps, 'vram_requests': end[0] - start[0], 'tiles_requested': end[1] - start[1],
           'frames': end[2] - start[2], 'lag_frames': end[3] - start[3], 'large_present': large_state(g)}
    g.close()
    return out


class Recorder:
    """Every frame to an mp4 (x3, labelled). Footage of the private art stays out of the repository."""
    def __init__(self, g, path, label):
        import subprocess
        self.g, self.label = g, label
        self.proc = subprocess.Popen(
            ['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '480x468', '-r', '60', '-i', '-',
             '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', path], stdin=subprocess.PIPE)
        g.frame_hooks.append(self.on_frame)
        self.n = 0

    def on_frame(self, g):
        from PIL import Image, ImageDraw
        im = g.pb.screen.image.convert('RGB').resize((480, 432), Image.NEAREST)
        canvas = Image.new('RGB', (480, 468), (16, 16, 16))
        canvas.paste(im, (0, 36))
        d = ImageDraw.Draw(canvas)
        large = large_state(g)
        sp, ln = oam_budget(g)
        d.text((6, 4), self.label, fill=(255, 255, 255))
        d.text((6, 20), 'OAM %2d/40  max/line %2d/10  large:%s' % (sp, ln, 'follower' if large[1] else 'wild' if large[2] else '-'),
               fill=(255, 220, 120))
        self.proc.stdin.write(canvas.tobytes())
        self.n += 1

    def close(self):
        self.g.frame_hooks.remove(self.on_frame)
        self.proc.stdin.close()
        self.proc.wait()


def clip(out, name, label, lead, setup):
    g = boot(lead)
    rec = None
    try:
        setup(g, lambda: Recorder(g, '%s/%s.mp4' % (out, name), label))
    finally:
        g.close()


def clips(out):
    import os
    from qa.gb import collision
    from qa.gb.wildpop import Sampler
    os.makedirs(out, exist_ok=True)

    def route_walk(mode, plant):
        def setup(g, mk):
            F.teleport(g, *map_ids('ROUTE_29'), 10, 8, settle=180)
            g.wr('wRepelEffect', 250)
            if mode == 'bike':
                g.wr('wPlayerState', C['PLAYER_BIKE'])
                g.tick(30)
            planter = Planter(g, random.Random(9)) if plant else None
            if planter:
                planter.every = 24
            rec = mk()
            samp = Sampler(g, seed=3, mode='bike' if mode == 'bike' else 'walk')
            samp.walk(34)
            rec.close()
        return setup

    def doors(g, mk):
        from qa.tests.test_warps import warp_targets
        F.teleport(g, *map_ids('NEW_BARK_TOWN'), 6, 8, settle=180)
        rec = mk()
        for direction, n in (('up', 3), ('right', 3), ('down', 3), ('left', 3), ('up', 2)):
            for _ in range(n):
                g.hold(direction, 16)
                g.tick(6)
        g.tick(60)
        rec.close()

    def turns(g, mk):
        F.teleport(g, *map_ids('NEW_BARK_TOWN'), 8, 8, settle=180)
        rec = mk()
        for _ in range(3):
            for d in ('right', 'down', 'left', 'up'):
                g.hold(d, 16)
                g.tick(10)
        rec.close()

    clip(out, 'follower_walk', 'Charizard follower: Route 29 walking (PyBoy)', 'CHARIZARD', route_walk('walk', False))
    clip(out, 'follower_cycle', 'Charizard follower: Route 29 cycling (PyBoy)', 'CHARIZARD', route_walk('bike', False))
    clip(out, 'follower_turns', 'Charizard follower: turning every step (PyBoy)', 'CHARIZARD', turns)
    clip(out, 'follower_town', 'Charizard follower: New Bark Town (PyBoy)', 'CHARIZARD', doors)
    clip(out, 'follower_plus_wild', 'Charizard follower + wild Charizards offered: the second stays dormant (PyBoy)', 'CHARIZARD', route_walk('walk', True))
    clip(out, 'wild_charizard', 'Small follower + wild Charizards (PyBoy)', 'PIDGEY', route_walk('walk', True))


def run_sameboy(lead, plant, model='CGB-E', out=None):
    """The same scripted zig-zag on SameBoy (hardware-style 10-per-line limit, VRAM access blocking)."""
    from qa.gb import saves
    from qa.gb.emu import default_rom
    from qa.gb.sameboy import SBGame
    rom = default_rom()
    path = saves.fixture('large_' + lead.lower(), None, rom=rom)
    g = SBGame(rom=rom, sav=path, workdir='/tmp/large_sb', model=model, seed=1)
    saves.boot_continue(g, saves.fixture_meta(path)['where'])
    F.teleport(g, *map_ids('ROUTE_29'), 10, 8, settle=180)
    lag = LagMeter(g)
    planter = Planter(g, random.Random(9)) if plant else None
    if planter:
        planter.every = 24
    drops = {'n': 0}
    g.hook('InitSprites.full', lambda _: drops.__setitem__('n', drops['n'] + 1))
    mx, ml, frames, lg = 0, 0, {'large': 0, 'follower': 0, 'wild': 0, 'n': 0}, 0
    seq = ['right', 'right', 'down', 'down', 'left', 'left', 'up', 'up'] * 6
    for i, d in enumerate(seq):
        g.hold(d, 16)
        g.wr('wRepelEffect', 250)
        for _ in range(4):
            g.tick(4)
            c, l = oam_budget(g)
            mx, ml = max(mx, c), max(ml, l)
            L, Fo, W = large_state(g)
            frames['n'] += 1
            frames['large'] += L
            frames['follower'] += Fo
            frames['wild'] += W
        if out and i in (3, 9, 21, 33):
            g.screenshot('%s/sb_%s_%s_%d' % (out, lead.lower(), 'wild' if plant else 'plain', i))
    res = {'backend': 'SameBoy ' + model, 'lead': lead, 'wild_offered': bool(plant), 'oam_max': mx, 'line_max': ml,
           'oam_full_events': drops['n'], 'lag_pct': round(lag.percent, 3), 'samples': frames,
           'planted': planter.planted if planter else 0}
    g.close()
    return res


def invariant_ok(g):
    """LARGE_ACTOR marks only a following or wild Pokemon; each span stays inside one VRAM bank below struct 12,
    and no other object sits in a span's later structs."""
    live = {s[0]: s for s in structs(g)}
    for h, sprite, rec, k in heads(g):
        if sprite not in (0xed, WILD_SPRITE) or k < 1:
            return False
        if h + k - 1 > 11 or (h < 8 <= h + k - 1):
            return False
        if any(i in live for i in range(h + 1, h + k)):
            return False
    return True


def run_battle(lead, wild):
    """A wild Pokemon is put beside the player (the engine's own ActivateWildMon), the player faces it and presses A,
    runs from the battle, and the objects are checked afterwards: the large follower is back, the block is consistent."""
    from qa.gb import collision
    g = boot(lead)
    F.teleport(g, *map_ids('ROUTE_29'), 10, 8, settle=180)
    g.wr('wRepelEffect', 0)
    bad = []
    g.frame_hooks.append(lambda g: bad.append(g.frame) if not invariant_ok(g) else None)
    for _ in range(3):
        g.hold('left', 16)
        g.hold('right', 16)
    g.tick(30)
    px, py = g.rd('wXCoord'), g.rd('wYCoord')
    res = {'lead': lead, 'wild': wild, 'before': large_state(g)}
    # clear the wild residents so the slot and block are ours
    for sl in wildpop.active_slots(g):
        g.call('RemoveWildMon', a=sl)
    g.tick(20)
    spot = next(((x, py) for x in (px + 1, px - 1) if collision.walkable(g, x, py)), None)
    face = 'right' if spot and spot[0] > px else 'left'
    if spot is None:
        res['error'] = 'no free tile beside the player'
        g.close()
        return res
    ident = [C[wild] & 0xff, 1, 0, 30, 0, C['HABITAT_FLOOR'], 0, 0]
    slot = 5
    for i, v in enumerate(ident):
        g.wr('wWildMons', v, slot * 8 + i)
    g.wr('wWildMonSpawnSlot', slot)
    g.call('ActivateWildMon', de=((spot[0] + 4) << 8) | (spot[1] + 4))
    g.tick(30)
    res['wild_active'] = large_state(g)
    g.hold(face, 4)
    g.tick(20)
    g.press('a', 4, 30)
    for _ in range(600):
        g.tick(1)
        if g.in_battle():
            break
    res['battle_started'] = bool(g.in_battle())
    for i in range(60):
        if not g.in_battle():
            break
        for b in ('a', 'down', 'right', 'a', 'a'):
            g.press(b, 4, 24)
            if not g.in_battle():
                break
    res['battle_left'] = not g.in_battle()
    g.tick(240)
    for _ in range(3):
        g.hold('left', 16)
        g.hold('right', 16)
    g.tick(60)
    res['after'] = large_state(g)
    res['invariant_violations'] = len(bad)
    g.close()
    return res


def main(argv):
    cmd = argv[0] if argv else 'walk'
    if cmd == 'sameboy':
        import os
        out = argv[1] if len(argv) > 1 else None
        if out:
            os.makedirs(out, exist_ok=True)
        for lead, plant in (('PIDGEY', False), ('CHARIZARD', False), ('CHARIZARD', True), ('PIDGEY', True)):
            print(json.dumps(run_sameboy(lead, plant, out=out)), flush=True)
        return
    if cmd == 'battles':
        for lead, wild in (('CHARIZARD', 'PIDGEY'), ('PIDGEY', 'CHARIZARD'), ('CHARIZARD', 'CHARIZARD')):
            print(json.dumps(run_battle(lead, wild)), flush=True)
        return
    if cmd == 'clips':
        return clips(argv[1])
    if cmd == 'turns':
        for lead in ('PIDGEY', 'CHARIZARD'):
            print(json.dumps(run_turns(lead)), flush=True)
        return
    if cmd == 'walk':
        const = argv[argv.index('--map') + 1] if '--map' in argv else 'ROUTE_29'
        steps = int(argv[argv.index('--steps') + 1]) if '--steps' in argv else 70
        res = []
        for label, lead, planted in (('small follower (baseline)', 'PIDGEY', False),
                                     ('Charizard follower', 'CHARIZARD', False),
                                     ('Charizard follower + wild Charizards', 'CHARIZARD', True),
                                     ('small follower + wild Charizards', 'PIDGEY', True)):
            r = run_walk(label, lead, planted, const, steps)
            print(json.dumps(r), flush=True)
            res.append(r)
        return res


if __name__ == '__main__':
    main(sys.argv[1:])
