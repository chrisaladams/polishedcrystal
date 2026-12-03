"""Trace of wild-actor crowding on one map (PyBoy; emulator evidence only).

  QA_ROM=<rom> python3 -m qa.obj16_crowd_trace [MAP=ROUTE_36] [seed=1] [scale=1] [lead=VENUSAUR]

The same walk (qa.tests.test_wild_density.walk_map: same map, start tile, hours, sampler seed; natural population,
nothing planted) is run on any ROM that has the wild-Pokemon system, and these are counted from the game's own code
paths (execution hooks at the rejection labels, so ROMs with the same labels are comparable) and from the OAM:

  spawn_rejects  why spawn spots were refused (CheckWildMonSpot / CheckWildMonRoom labels)
  step_*         steps wild Pokemon tried, and those refused by the row rule (CheckWildMonMotionRow) or the
                 neighbour rule (CheckWildMonCoordRoom), split by whether the step was horizontal or vertical
  demand         per frame, the most OAM entries any scanline asked for in the shadow OAM at the limiter call
                 (before it hides anything); frames over 10 are the limiter's work
  episodes       runs of consecutive over-10 frames: length, who was on the crowded rows (player, follower,
                 other objects, wild), how many wild Pokemon stood still and whether the player was moving
"""
import json
import os
import sys

from qa import large_prototype as P
from qa.gb.consts import C, map_ids
from qa.obj16_validate import start
from qa.tests.test_wild_density import walk_map

SPAWN_LABELS = ('CheckWildMonSpot.bounds_rejected', 'CheckWildMonSpot.screen_rejected', 'CheckWildMonSpot.path_rejected',
                'CheckWildMonSpot.terrain_rejected', 'CheckWildMonSpot.preference_rejected', 'CheckWildMonSpot.space_rejected',
                'CheckWildMonSpot.object_rejected', 'CheckWildMonSpot.door_rejected', 'CheckWildMonSpot.scene_rejected',
                'CheckWildMonRoom.row_rejected', 'CheckWildMonRoom.neighbor_rejected', 'CheckWildMonRoom.spacing_rejected')
STEP_LABELS = ('CheckWildMonMotionRow.blocked', 'CheckWildMonCoordRoom.blocked')


class Trace:
    def __init__(self, g, const):
        self.g = g
        self.frames = 0
        self.spawn_rejects = {}
        self.step_blocked = {}
        self.step_tries = {'h': 0, 'v': 0}
        self.in_step = False
        self.limiter_demand = None
        self.demand_frames = {}
        self.over = []                  # frames over 10: dict
        self.hist = {}                  # wild struct -> (pos, since)
        self.player_prev = None
        self.player_moving = 0
        sym = g.sym
        for lab in SPAWN_LABELS:
            if lab in sym:
                g.hook(lab, lambda _c, lab=lab: self.on_spawn_reject(lab))
        if 'CheckWildMonSpot' in sym:
            g.hook('CheckWildMonSpot', lambda _c: setattr(self, 'in_step', False))
        if 'CheckWildMonStepTile' in sym:
            g.hook('CheckWildMonStepTile', self.on_step)
        for lab in STEP_LABELS:
            if lab in sym:
                g.hook(lab, lambda _c, lab=lab: self.on_step_block(lab))
        if 'WeatherSpriteLimitCheck' in sym:
            g.hook('WeatherSpriteLimitCheck', self.on_limiter)
        g.frame_hooks.append(self.on_frame)
        self.first_wild = C.get('FIRST_WILD_OBJECT', C.get('NUM_OBJECTS'))
        self.demand_by_frame = {}
        self.row_cases = {}
        self.grass_fate = {}     # strict land candidates that were on grass: where each was refused
        if 'TrySpawnWildMon.place' in sym:
            g.hook('TrySpawnWildMon.place', self.on_place)

    def on_place(self, _c):
        g = self.g
        if g.rd('wWildSpawnStrict') and g.rd('wWildSpawnClass') == 0:
            from qa.gb import collision
            if (collision.tile_collision(g, g.reg.D - 4, g.reg.E - 4) or 0) in (0x14, 0x18, 0x1c):
                self.grass_fate['PLACED'] = self.grass_fate.get('PLACED', 0) + 1

    def on_spawn_reject(self, lab):
        # (CheckWildMonCoordRoom.blocked is shared with the step rule: only count it under the step flag)
        g = self.g
        key = '%s|%s%s' % (lab, 'strict' if g.rd('wWildSpawnStrict') else 'fallback', '-land' if g.rd('wWildSpawnClass') == 0 else '-other')
        self.spawn_rejects[key] = self.spawn_rejects.get(key, 0) + 1
        if lab == 'CheckWildMonRoom.row_rejected' and key.endswith('strict-land'):
            self.row_detail(g)
        if key.endswith('strict-land'):
            from qa.gb import collision
            if (collision.tile_collision(g, g.reg.D - 4, g.reg.E - 4) or 0) in (0x14, 0x18, 0x1c):
                k2 = lab.split('|')[0].split('.')[1] if '.' in lab else lab
                self.grass_fate[k2] = self.grass_fate.get(k2, 0) + 1

    def row_detail(self, g):
        """A strict land candidate refused by the row rule: what filled the row (the rule's own arithmetic, redone)."""
        from qa.gb import collision
        d, e = g.reg.D, g.reg.E
        grass = (collision.tile_collision(g, d - 4, e - 4) or 0) in (0x14, 0x18, 0x1c)
        n = large = ing = total = wild = 0
        for s in self.structs():
            if s['flags1'] & 1 or s['flags2'] & 0x40:
                continue
            if not (abs(s['y'] - e) < 2 or abs(s['ly'] - e) < 2):
                continue
            n += 1
            w = 2 + (3 if s['flags2'] & 0x80 else 0) + (2 if s['flags2'] & 8 else 0)
            large += bool(s['flags2'] & 0x80)
            ing += bool(s['flags2'] & 8)
            wild += s['mapobj'] != 255 and self.first_wild <= s['mapobj'] < self.first_wild + 6
            total += w
        key = 'cand_grass=%d objs=%d wild=%d large=%d in_grass=%d weight=%d' % (grass, n, wild, large, ing, total)
        self.row_cases[key] = self.row_cases.get(key, 0) + 1

    def on_step(self, _c):
        g = self.g
        self.in_step = True
        # a step heads for the tile in OBJECT_MAP_X/Y; the last tile is OBJECT_LAST_MAP_X/Y (bc = the struct)
        b = g.reg.B << 8 | g.reg.C
        mx, my = g.read(b + C['OBJECT_MAP_X']), g.read(b + C['OBJECT_MAP_Y'])
        lx, ly = g.read(b + C['OBJECT_LAST_MAP_X']), g.read(b + C['OBJECT_LAST_MAP_Y'])
        self.step_tries['v' if ly != my else 'h'] += 1
        self.last_step = ('v' if ly != my else 'h')

    def on_step_block(self, lab):
        if lab == 'CheckWildMonCoordRoom.blocked' and not self.in_step:
            self.on_spawn_reject(lab)
            return
        key = '%s.%s' % (lab.split('.')[0], getattr(self, 'last_step', '?'))
        self.step_blocked[key] = self.step_blocked.get(key, 0) + 1

    def on_limiter(self, _c):
        g = self.g
        h = 16 if ('hOBJ16' in g.sym and g.rd('hOBJ16') & 2) else 8
        base = g.sym['wShadowOAM'][1]
        lines = {}
        for i in range(40):
            y = g.read(base + 4 * i)
            if 0 < y < 160:
                for ln in range(y - 16, y - 16 + h):
                    if 0 <= ln < 144:
                        lines[ln] = lines.get(ln, 0) + 1
        self.limiter_demand = max(lines.values(), default=0)
        self.demand_lines = {k: v for k, v in lines.items() if v > 10}

    def structs(self):
        g = self.g
        out = []
        for i in range(13):
            o = i * P.OBJECT_LENGTH
            sp = g.rd('wObjectStructs', o)
            if not sp:
                continue
            f = lambda name: g.rd('wObjectStructs', o + C[name])
            out.append({'i': i, 'sprite': sp, 'mapobj': f('OBJECT_MAP_OBJECT_INDEX'), 'x': f('OBJECT_MAP_X'), 'y': f('OBJECT_MAP_Y'),
                        'ly': f('OBJECT_LAST_MAP_Y'), 'flags1': f('OBJECT_FLAGS1'), 'flags2': f('OBJECT_FLAGS2'), 'sy': f('OBJECT_SPRITE_Y')})
        return out

    def on_frame(self, g):
        self.frames += 1
        ss = self.structs()
        player = next((s for s in ss if s['i'] == 0), None)
        if player is not None:
            pos = (player['x'], player['y'])
            self.player_moving = pos != self.player_prev
            self.player_prev = pos
        wild = {}
        for s in ss:
            if s['mapobj'] != 255 and s['mapobj'] >= self.first_wild and s['mapobj'] < self.first_wild + 6:
                wild[s['i']] = s
                pos = (s['x'], s['y'])
                old = self.hist.get(s['i'])
                self.hist[s['i']] = (pos, old[1] if old and old[0] == pos else self.frames)
        for i in list(self.hist):
            if i not in wild:
                del self.hist[i]
        d = self.limiter_demand
        self.limiter_demand = None
        if d is None:
            return
        self.demand_frames[d] = self.demand_frames.get(d, 0) + 1
        if d <= 10:
            return
        # who is on the crowded rows: OAM line L is the object's screen row; map rows are compared through the player
        rows = sorted(self.demand_lines)
        near = []
        for s in ss:
            if s['i'] == 0:
                kind = 'player'
            elif s['i'] in wild:
                kind = 'wild'
            elif s['flags2'] & 0x80:
                kind = 'follower'
            else:
                kind = 'other'
            # OBJECT_SPRITE_Y is the screen y of the sprite's top (+16 in OAM terms): overlapping the crowded lines?
            top = s['sy']
            if any(top - 8 <= ln + 16 - 16 <= top + 24 for ln in rows):
                near.append((kind, s['i'], s['x'], s['y']))
        stills = [(i, self.frames - since) for i, (pos, since) in self.hist.items()]
        self.over.append({'frame': self.frames, 'demand': d, 'lines': (rows[0], rows[-1]), 'near': near,
                          'wild_still': [n for i, n in stills if n >= 30], 'player_moving': self.player_moving})

    def episodes(self):
        eps, cur = [], None
        for e in self.over:
            if cur and e['frame'] == cur['end'] + 1:
                cur['end'] = e['frame']
                cur['len'] += 1
                cur['player_moving'] += e['player_moving']
                cur['wild_near'] = max(cur['wild_near'], sum(1 for k in e['near'] if k[0] == 'wild'))
                cur['other_near'] = max(cur['other_near'], sum(1 for k in e['near'] if k[0] in ('other', 'follower', 'player')))
                cur['still_wild'] = max(cur['still_wild'], len(e['wild_still']))
            else:
                if cur:
                    eps.append(cur)
                cur = {'start': e['frame'], 'end': e['frame'], 'len': 1, 'player_moving': int(e['player_moving']),
                       'wild_near': sum(1 for k in e['near'] if k[0] == 'wild'),
                       'other_near': sum(1 for k in e['near'] if k[0] in ('other', 'follower', 'player')),
                       'still_wild': len(e['wild_still']), 'demand': e['demand'], 'kinds': sorted({k[0] for k in e['near']})}
        if cur:
            eps.append(cur)
        return eps


def boot_smoke(tag):
    """The regression's own start (fixture smoke_base: the lead and clock wild_density_land walks with)."""
    from qa.gb import saves
    from qa.gb.emu import Game, default_rom
    from qa.tests.test_map_smoke import build
    rom = default_rom()
    path = saves.fixture('smoke_base', build, rom=rom)
    g = Game(rom=rom, sav=path, workdir='/tmp/crowd_trace_' + tag)
    saves.boot_continue(g, saves.fixture_meta(path)['where'])
    return g


def run(const, seed, scale, lead):
    os.environ['QA_HAB_SEED'] = str(seed)
    os.environ['QA_HAB_SCALE'] = str(scale)
    if lead == 'SMOKE':
        g = boot_smoke(os.path.basename(os.environ.get('QA_ROM', 'rom')))
    else:
        g, _ = start(lead, const, plant=bool(os.environ.get('CT_PLANT')))
    t = Trace(g, const)
    samp, rows = walk_map(None, g, const, 40)
    from collections import Counter
    land = [r for r in rows if r['cls'] == 0]
    grass = sum(1 for r in land if r['tile'] in (0x14, 0x18, 0x1c))
    placed = Counter((bool(r['strict']), r['tile'] in (0x14, 0x18, 0x1c)) for r in land)
    eps = t.episodes()
    out = {'rom': os.path.basename(os.environ.get('QA_ROM', '?')), 'map': const, 'seed': seed, 'scale': scale, 'frames': t.frames,
           'spawns': len(rows), 'land_spawns': len(land), 'land_on_grass': grass, 'land_placed_(strict,grass)': {str(k): v for k, v in placed.items()}, 'visible_mean': samp.summary().get('visible_mean'),
           'spawn_rejects': t.spawn_rejects, 'row_cases': t.row_cases, 'grass_fate': t.grass_fate, 'step_tries': t.step_tries, 'step_blocked': t.step_blocked,
           'demand_histogram': dict(sorted(t.demand_frames.items())), 'over10_frames': len(t.over), 'episodes': eps}
    g.close()
    return out


if __name__ == '__main__':
    a = sys.argv[1:]
    const = a[0] if a else 'ROUTE_36'
    seed = int(a[1]) if len(a) > 1 else 1
    scale = int(a[2]) if len(a) > 2 else 1
    lead = a[3] if len(a) > 3 else 'VENUSAUR'
    print(json.dumps(run(const, seed, scale, lead)))
