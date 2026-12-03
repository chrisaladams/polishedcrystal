#!/usr/bin/env python3
"""Targeted validation of the hybrid 8x8/8x16 overworld renderer (PyBoy; emulator evidence only).

  QA_ROM=<rom> PYTHONPATH=. python3 qa/obj16_validate.py [scenario ...]    (no names = all)
  scenarios: walk turns bike weather anim connection party crowded multi surf

Every scenario runs from a cached save with a native-size lead (Charizard by default) and the private overlay's
species offered as dormant wild records, and reports per frame, from the hardware OAM and registers:
  mode flips      changes of LCDC bit 2 between frames (the hybrid renderer's switches)
  sync            frames where the 8x16 bit is set but a visible OAM entry has an odd tile (the size and the OAM
                  that goes with it disagreeing), plus frames the bit changed without the OAM it describes
  oam / line      most OBJs on screen and most on one scanline (hardware view; 40 and 10 are the limits)
  pacing          VBlanks missed per DelayFrame call, and the share of frames the main loop never idled
  wild            most wild Pokemon out at once; drops = frames where the count fell (a despawn), and
                  drops_on_flip = those that coincided with a mode flip (must be 0: a mode change never removes one)
Run it once per ROM (default and obj16) and compare the lines. Scenarios that cannot be reached are reported as
skipped with the reason, never as passed.
"""
import json
import os
import random
import sys

from qa import large_prototype as P
from qa.gb import collision, fixtures as F
from qa.gb.budget import LagMeter
from qa.gb.consts import C, map_ids

WILD = P.WILD_SPRITE


def h16(g, name):
    """A hybrid-renderer variable, or 0 on the default (8x8-only) ROM, which has none."""
    return g.rd(name) if name in g.sym else 0


class Meter:
    def __init__(self, g):
        self.g = g
        self.lag = LagMeter(g)
        self.sync_log = []
        self.frames = self.flips = self.sync_bad = self.sat = 0
        self.max_oam = self.max_line = self.over10 = self.max_wild = 0
        self.drops = self.drops_on_flip = 0
        self.tall = self.small_frames = 0
        self.oam_sum = self.line_sum = self.wild_sum = 0
        self.prev_bit = None
        self.prev_wild = None
        self.max_large = 0
        self.vanish = self.vanish_after_flip = 0       # a wild actor that was on screen is gone (not archived off-screen)
        self.prev_vis = {}
        self.pos = {}
        self.causes = {}                 # why a wild actor that was on screen went away (the caller of RemoveWildMon)
        self.prev_flip = False
        self.full = 0                    # frames in which InitSprites ran out of OAM and dropped an object's draw
        self.full_frames = set()
        if 'InitSprites.full' in g.sym:
            g.hook('InitSprites.full', lambda _: self.full_frames.add(self.frames))
        self.lim_calls = set()           # frames in which the scanline limiter ran at all
        if 'WeatherSpriteLimitCheck' in g.sym:
            self.pre_limiter = None
            g.hook('WeatherSpriteLimitCheck', self.on_limiter_call)
        self.init_calls = {}             # frame -> who called InitSprites
        if 'InitSprites' in g.sym:
            def _init(_c):
                ra = g.read(g.sp) | g.read(g.sp + 1) << 8
                self.init_calls[self.frames] = g.where(ra)
            g.hook('InitSprites', _init)
        self.lim_frames = set()          # frames in which the scanline limiter had to hide an OAM entry
        for lab in ('WeatherSpriteLimitCheck8.reject8_1', 'WeatherSpriteLimitCheck16.reject16_1'):
            if lab in g.sym:
                g.hook(lab, self.on_limiter)
        self.map_change_frame = -99
        self.removals = []               # (frame, caller) each time RemoveWildMon runs
        self.vanish_log = []
        for lab in ('RemoveWildMon', 'ApplyDeletionToMapObject', 'DeleteMapObject', 'UnmaskObject', 'MaskObject', 'DeleteObjectStruct', 'ClearObjectStructs', 'ReassociateMapObjectsOrDelete', 'RebaseWildMonConnection'):
            if lab in g.sym:
                def rem(_ctx, lab=lab):
                    game = self.g
                    ra = game.read(game.sp) | game.read(game.sp + 1) << 8
                    self.removals.append((self.frames, lab, game.where(ra)))
                g.hook(lab, rem)
        g.frame_hooks.append(self.on)

    def on_limiter_call(self, _ctx):
        self.lim_calls.add(self.frames)
        if self.pre_limiter:
            self.pre_limiter(_ctx)

    def on_limiter(self, _ctx):
        g = self.g
        self.lim_frames.add(self.frames)
        _b = g.sym['wShadowOAM'][1] + (g.reg.E & 0xfc)
        _attr = g.read(_b + 3)
        _cls = 'weather' if (_attr & 7) == 6 else 'other'     # PAL_OW_WEATHER is 6: particles; the rest are bodies and effects
        self.lim_class = getattr(self, 'lim_class', {})
        self.lim_class[_cls] = self.lim_class.get(_cls, 0) + 1
        log = getattr(self, 'lim_log', [])
        if len(log) >= 4 or (log and log[-1]['frame'] == self.frames):
            self.lim_log = log
            return
        base = g.sym['wShadowOAM'][1]
        try:
            hid = g.reg.E
        except Exception as ex:
            self.lim_log = log + [{'frame': self.frames, 'error': repr(ex)}]
            return
        objs = []
        for i in range(13):
            o = i * P.OBJECT_LENGTH
            sp = g.rd('wObjectStructs', o)
            if sp:
                objs.append({'struct': i, 'sprite': sp, 'mapxy': (g.rd('wObjectStructs', o + C['OBJECT_MAP_X']), g.rd('wObjectStructs', o + C['OBJECT_MAP_Y'])),
                             'pix': (g.rd('wObjectStructs', o + C['OBJECT_SPRITE_X']), g.rd('wObjectStructs', o + C['OBJECT_SPRITE_Y'])),
                             'facing': g.rd('wObjectStructs', o + C['OBJECT_FACING']), 'mapobj': g.rd('wObjectStructs', o + C['OBJECT_MAP_OBJECT_INDEX']),
                             'flags2': g.rd('wObjectStructs', o + C['OBJECT_FLAGS2'])})
        y0 = g.read(base + hid)
        near = [(j, g.read(base + 4 * j), g.read(base + 4 * j + 1)) for j in range(40) if 0 < g.read(base + 4 * j) < 160 and abs(g.read(base + 4 * j) - y0) < 16]
        log.append({'frame': self.frames, 'hidden_idx': hid // 4, 'hidden_y': y0, 'hidden_tile_attr': [g.read(base + hid + 2), g.read(base + hid + 3), g.read(base + hid + 1)], 'hOBJ16': h16(g, 'hOBJ16'), 'near_line': near, 'objs': objs})
        self.lim_log = log

    def wild(self):
        n = 0
        for i in range(1, 12):
            b = i * P.OBJECT_LENGTH
            if self.g.rd('wObjectStructs', b) == WILD and self.g.rd('wObjectStructs', b + 1) != 255:
                n += 1
        return n

    def on(self, g):
        self.frames += 1
        cur_map = (g.rd('wMapGroup'), g.rd('wMapNumber'), g.rd('wObjectStructs', P.OBJECT_LENGTH))
        if cur_map != getattr(self, 'last_map', cur_map):
            self.map_change_frame = self.frames
        self.last_map = cur_map
        if os.environ.get('DBG_STRUCT') and int(os.environ['DBG_STRUCT']) - 40 <= self.frames <= int(os.environ['DBG_STRUCT']) + 2:
            print('DBG', self.frames, [(i, g.rd('wObjectStructs', i * P.OBJECT_LENGTH), g.rd('wObjectStructs', i * P.OBJECT_LENGTH + 1), g.rd('wObjectStructs', i * P.OBJECT_LENGTH + C['OBJECT_SPRITE_X']), g.rd('wObjectStructs', i * P.OBJECT_LENGTH + C['OBJECT_SPRITE_Y'])) for i in range(1, 13) if g.rd('wObjectStructs', i * P.OBJECT_LENGTH)], file=sys.stderr)
        lcdc = g.read(0xff40)
        bit = (lcdc >> 2) & 1
        if os.environ.get('DBG_OAM') and int(os.environ['DBG_OAM']) - 12 <= self.frames <= int(os.environ['DBG_OAM']):
            print('OAM', self.frames, bit, h16(g, 'hOBJ16'), h16(g, 'hOBJ16Cnt'), g.rd('hUsedOAMIndex'), g.rd('wCurSpriteOAMAddr'), [(i, g.read(0xfe00+4*i), g.read(0xfe01+4*i), g.read(0xfe02+4*i)) for i in range(40) if 0 < g.read(0xfe00+4*i) < 160][:14], file=sys.stderr)
        flip = self.prev_bit is not None and bit != self.prev_bit
        self.flips += flip
        self.tall += bit
        lines = {}
        n = 0
        odd = False
        odd_ents = []
        for i in range(40):
            y, x, t = g.read(0xfe00 + 4 * i), g.read(0xfe01 + 4 * i), g.read(0xfe02 + 4 * i)
            if not 0 < y < 160:
                continue
            h = 16 if bit else 8
            if 0 < x < 168:
                n += 1
            if bit and t & 1:
                odd = True
                odd_ents.append((i, y, x, t, g.read(0xfe03 + 4 * i)))
            for ln in range(y - 16, y - 16 + h):
                if 0 <= ln < 144:
                    lines[ln] = lines.get(ln, 0) + 1
        ln = max(lines.values(), default=0)
        _pos = {}
        for i in range(40):
            _y = g.read(0xfe00 + 4 * i)
            if 0 < _y < 160:
                _k = (_y, g.read(0xfe01 + 4 * i)); _pos[_k] = _pos.get(_k, 0) + 1
        self.dup_frames = getattr(self, 'dup_frames', 0) + (max(_pos.values(), default=0) >= 4)
        self.max_oam, self.max_line = max(self.max_oam, n), max(self.max_line, ln)
        self.over10 += ln > 10
        if ln > 10 and len(getattr(self, 'over_log', [])) < 6:
            sb = g.sym['wShadowOAM'][1]
            sh = {}
            for i in range(40):
                _y = g.read(sb + 4 * i)
                for l2 in range(_y - 16, _y - 16 + h):
                    if 0 < _y < 160 and 0 <= l2 < 144: sh[l2] = sh.get(l2, 0) + 1
            self.shadow_line = max(sh.values(), default=0)
            self.over_log = getattr(self, 'over_log', []) + [{'frame': self.frames, 'line': ln, 'shadow_line': self.shadow_line, 'init_callers': [self.init_calls.get(self.frames), self.init_calls.get(self.frames - 1)], 'limiter_ran': any(f in self.lim_calls for f in (self.frames, self.frames - 1)), 'bit': bit, 'n': n, 'hOBJ16': h16(g, 'hOBJ16'), 'cnt': h16(g, 'hOBJ16Cnt') if 'hOBJ16Cnt' in g.sym else None, 'weather': g.rd('wCurWeather') if 'wCurWeather' in g.sym else None, 'anims': sum(1 for k in range(10) if g.rd('wSpriteAnimationStructs', k * 16)), 'ents': [(i, g.read(0xfe00 + 4 * i), g.read(0xfe01 + 4 * i), g.read(0xfe02 + 4 * i), g.read(0xfe03 + 4 * i)) for i in range(40) if 0 < g.read(0xfe00 + 4 * i) < 160], 'structs': [(i, g.rd('wObjectStructs', i * P.OBJECT_LENGTH), g.rd('wObjectStructs', i * P.OBJECT_LENGTH + C['OBJECT_SPRITE_X']), g.rd('wObjectStructs', i * P.OBJECT_LENGTH + C['OBJECT_SPRITE_Y']), g.rd('wObjectStructs', i * P.OBJECT_LENGTH + C['OBJECT_FACING'])) for i in range(13) if g.rd('wObjectStructs', i * P.OBJECT_LENGTH)]}]
        self.oam_sum += n
        self.line_sum += ln
        # a mode change that is not an LCD-off frame: bit 2 may only change in step with the OAM it describes,
        # so an 8x16 frame never shows an odd (8x8-only) tile
        self.sync_bad += bool(bit and odd)
        if bit and odd and len(self.sync_log) < 6:
            self.sync_log.append({'frame': self.frames, 'flip': flip, 'odd': odd_ents[:4], 'hOBJ16': h16(g, 'hOBJ16'),
                                  'cnt': h16(g, 'hOBJ16Cnt'), 'used': g.rd('hUsedOAMIndex'), 'upd': g.rd('hOAMUpdate'), 'vb': g.rd('hVBlank'), 'map': (g.rd('wMapGroup'), g.rd('wMapNumber')), 'mode_anim': g.rd('wSpriteAnimationStructs')})
        d = g.rd('hDelayFrameLY')
        self.sat += d in (0, 255)
        w = self.wild()
        self.max_wild = max(self.max_wild, w)
        self.wild_sum += w
        if self.prev_wild is not None and w < self.prev_wild:
            self.drops += 1
            self.drops_on_flip += flip
        self.max_large = max(self.max_large, len(P.heads(g)))
        vis = {}
        for i in range(1, 12):
            b = i * P.OBJECT_LENGTH
            if g.rd('wObjectStructs', b) == WILD and g.rd('wObjectStructs', b + 1) != 255:
                sx, sy = g.rd('wObjectStructs', b + C['OBJECT_SPRITE_X']), g.rd('wObjectStructs', b + C['OBJECT_SPRITE_Y'])
                vis[i] = 8 <= sx <= 160 and 16 <= sy <= 152
                self.pos[i] = (sx, sy)
        for i, v in self.prev_vis.items():
            if v and i not in vis:
                self.vanish += 1
                near = [r for r in self.removals if self.frames - 30 <= r[0] <= self.frames and r[1] == 'RemoveWildMon']
                wide = [r for r in self.removals if self.frames - 60 <= r[0] <= self.frames]
                other = [r for r in self.removals if self.frames - 3 <= r[0] <= self.frames and r[1] in ('ClearObjectStructs', 'ReassociateMapObjectsOrDelete', 'RebaseWildMonConnection')]
                cause = near[-1][2].split('+')[0] if near else (other[-1][1] if other else ('MapChange' if self.map_change_frame >= self.frames - 3 else 'none: not a removal (investigate)'))
                self.causes[cause] = self.causes.get(cause, 0) + 1
                if len(self.vanish_log) < 12:
                    b = i * P.OBJECT_LENGTH
                    self.vanish_log.append({'frame': self.frames, 'struct': i, 'last_pos': self.pos.get(i), 'now': (g.rd('wObjectStructs', b), g.rd('wObjectStructs', b + 1)), 'flip': bool(self.prev_flip or flip),
                                            'removals_near': [r for r in self.removals if self.frames - 3 <= r[0] <= self.frames], 'removals_wide': wide, 'warp_or_conn': (g.rd('wMapGroup'), g.rd('wMapNumber')),
                                            'hOBJ16': h16(g, 'hOBJ16'), 'cnt': h16(g, 'hOBJ16Cnt') if 'hOBJ16Cnt' in g.sym else None})
                self.vanish_after_flip += self.prev_flip or flip
        self.prev_vis, self.prev_flip = vis, flip
        self.prev_bit, self.prev_wild = bit, w

    def report(self, name, **extra):
        f = max(self.frames, 1)
        out = {'scenario': name, 'rom': os.path.basename(os.environ.get('QA_ROM', 'default')), 'frames': self.frames,
               'flips': self.flips, 'flips_per_1000f': round(1000 * self.flips / f, 1),
               'tall_pct': round(100 * self.tall / f, 1), 'sync_bad': self.sync_bad, 'sync_log': self.sync_log,
               'oam_max': self.max_oam, 'oam_mean': round(self.oam_sum / f, 2),
               'line_max': self.max_line, 'line_mean': round(self.line_sum / f, 2), 'over10': self.over10,
               'lag_pct': round(self.lag.percent, 2), 'saturated_pct': round(100 * self.sat / f, 1),
               'wild_max': self.max_wild, 'wild_mean': round(self.wild_sum / f, 2),
               'large_max': self.max_large, 'wild_drops': self.drops, 'drops_on_flip': self.drops_on_flip,
               'dropped_draw_frames': len(self.full_frames), 'limiter_hide_frames': len(self.lim_frames), 'visible_vanish': self.vanish, 'visible_vanish_with_flip': self.vanish_after_flip, 'vanish_causes': self.causes, 'vanish_log': self.vanish_log}
        out['dup_frames'] = getattr(self, 'dup_frames', 0)
        out['over_log'] = getattr(self, 'over_log', [])
        out['limiter_hidden_by_class'] = getattr(self, 'lim_class', {})
        out['limiter_log'] = getattr(self, 'lim_log', [])
        out.update(extra)
        return out


def species():
    from qa.large_species import species as s
    return [x['name'] for x in s()]


def start(lead, const, x=None, y=None, plant=True, every=40):
    g = P.boot(lead)
    ids = map_ids(const)
    F.teleport(g, *ids, 10 if x is None else x, 8 if y is None else y, settle=180)
    g.wr('wRepelEffect', 255)
    pl = P.Planter(g, random.Random(5 + int(os.environ.get('QA_VAL_SEED', '0'))), species=species(), every=every) if plant else None
    return g, pl


def zig(g, frames, rng, hold=(2, 3, 4, 6, 8)):
    done = 0
    dirs = ['left', 'right', 'up', 'down']
    while done < frames:
        k = rng.choice(hold)
        g.hold(rng.choice(dirs), k)
        done += k


def sc_walk(lead):
    out = []
    for const in ('ROUTE_29', 'ROUTE_36', 'ILEX_FOREST'):
        g, pl = start(lead, const)
        m = Meter(g)
        from qa.tests.test_wild_density import walk_map
        samp, rows = walk_map(None, g, const, 40)
        s = samp.summary()
        out.append(m.report('walk_' + const, visible_mean=s.get('visible_mean'), empty_pct=s.get('empty_pct'),
                            planted=pl.planted))
        g.close()
    return out


def sc_turns(lead):
    g, pl = start(lead, 'NEW_BARK_TOWN', 8, 8)
    m = Meter(g)
    zig(g, 900, random.Random(3))
    r = m.report('turns', planted=pl.planted)
    g.close()
    return [r]


def sc_bike(lead):
    g, pl = start(lead, 'ROUTE_29')
    g.wr('wPlayerState', C['PLAYER_BIKE'])
    m = Meter(g)
    zig(g, 900, random.Random(4), hold=(4, 8, 12, 16))
    r = m.report('bike', planted=pl.planted)
    g.close()
    return [r]


def sc_weather(lead):
    """Real weather: the engine's own start and cooldown, by moving between a snowy map and Route 29."""
    g, pl = start(lead, 'ROUTE_29', every=16)
    m = Meter(g)
    rng = random.Random(6)
    seen = set()
    g.frame_hooks.append(lambda g: seen.add(g.rd('wCurWeather')))
    for _ in range(3):
        F.teleport(g, *map_ids('SNOWTOP_MOUNTAIN_OUTSIDE'), 10, 10, settle=60)
        zig(g, 200, rng)
        F.teleport(g, *map_ids('ROUTE_29'), 10, 8, settle=60)
        zig(g, 150, rng)
    r = m.report('weather', planted=pl.planted, weathers_seen=sorted(seen))
    g.close()
    return [r]


def sc_anim(lead):
    """A live sprite animation (field moves, effects) forces 8x8 frames; a stand-in struct is raised and cleared."""
    g, pl = start(lead, 'ROUTE_29')
    m = Meter(g)
    rng = random.Random(7)
    base = g.sym['wSpriteAnimationStructs'][1]
    for _ in range(6):
        zig(g, 100, rng)
        g.pb.memory[base] = 1           # INJECTED: only the "an animation is live" byte; nothing animates
        zig(g, 40, rng)
        g.pb.memory[base] = 0
    r = m.report('anim_standin', planted=pl.planted, note='stand-in struct byte, not a real field move')
    g.close()
    return [r]


def sc_connection(lead):
    g, pl = start(lead, 'NEW_BARK_TOWN', 3, 8)
    m = Meter(g)
    maps = set()
    g.frame_hooks.append(lambda g: maps.add((g.rd('wMapGroup'), g.rd('wMapNumber'))))
    for _ in range(4):
        g.hold('left', 80)
        g.hold('right', 80)
    r = m.report('connection', planted=pl.planted, maps_seen=len(maps))
    g.close()
    return [r]


def sc_party(lead):
    """Swap the lead between a native-size species and a small one while walking."""
    g, pl = start(lead, 'ROUTE_29')
    from qa.gb import saves
    F.give_mon(g, C['PIDGEY'], 20, 1)
    m = Meter(g)
    rng = random.Random(8)
    n = g.rd('wPartyCount')
    swaps = 0
    if n >= 2:
        for _ in range(6):
            zig(g, 120, rng)
            # INJECTED: exchange party slots 0 and 1 (the species is in the struct)
            s1 = g.sym['wPartyMon1'][1]
            L = 48
            x, y = [g.read(s1 + i) for i in range(L)], [g.read(s1 + L + i) for i in range(L)]
            for i in range(L):
                g.pb.memory[s1 + i], g.pb.memory[s1 + L + i] = y[i], x[i]
            swaps += 1
    r = m.report('party', planted=pl.planted, swaps=swaps, party=n)
    g.close()
    return [r]


def sc_crowded(lead):
    out = []
    for const in ('GOLDENROD_CITY', 'VIOLET_CITY'):
        g, pl = start(lead, const)
        m = Meter(g)
        zig(g, 700, random.Random(9))
        out.append(m.report('crowded_' + const, planted=pl.planted, objects=len(P.structs(g))))
        g.close()
    return out


def sc_multi(lead):
    out = []
    for const in ('ROUTE_29', 'ROUTE_30', 'NEW_BARK_TOWN'):
        g, pl = start(lead, const, every=24)
        m = Meter(g)
        zig(g, 900, random.Random(10))
        out.append(m.report('multi_' + const, planted=pl.planted))
        g.close()
    return out


def sc_limiter(lead):
    """Synthetic over-subscription: while the player stands still, twelve overlapping OAM entries are written
    into the shadow OAM just before the scanline limiter runs (8x16 frame: Y spread over 12 lines, which 8-line
    accounting would not call overlapping; 8x8 frame: all within 3 lines). The hardware OAM seen by the Meter
    must never show more than ten on a line, and the limiter must have hidden the surplus."""
    g, pl = start(lead, 'ROUTE_29', plant=False)
    m = Meter(g)
    n = {'tall': 0, 'flat': 0}

    def inject(_ctx):
        tall = 2 if m.frames >= 120 else 0     # second half: draw the frame as 8x16 (standing still keeps 8x8 otherwise)
        if tall and 'hOBJ16' in g.sym:
            g.wr('hOBJ16', 3)
        base = 0x80 if tall else 0x70
        for i in range(12):
            addr = g.sym['wShadowOAM'][1] + (28 + i) * 4
            y = base + (i if tall else i % 3)
            for k, v in enumerate((y, 16 + 6 * i, 0, 0)):
                g.write(addr + k, v)
        n['tall' if tall else 'flat'] += 1
    m.pre_limiter = inject
    g.tick(240)
    return [m.report('limiter', injected_8x16_frames=n['tall'], injected_8x8_frames=n['flat'])]


def sc_surf(lead):
    g, pl = start(lead, 'ROUTE_32')
    ids = map_ids('ROUTE_32')
    w, h = g.rd('wMapWidth') * 2, g.rd('wMapHeight') * 2
    water = [(x, y) for y in range(h) for x in range(w)
             if collision.tile_collision(g, x, y) == 0x29
             and all(collision.tile_collision(g, x + dx, y + dy) == 0x29 for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))]
    if not water:
        g.close()
        return [{'scenario': 'surf', 'skipped': 'no open water found on ROUTE_32'}]
    x, y = water[len(water) // 2]
    F.teleport(g, *ids, x, y, settle=120)
    g.wr('wPlayerState', C['PLAYER_SURF'])
    m = Meter(g)
    zig(g, 600, random.Random(11))
    r = m.report('surf', planted=pl.planted)
    g.close()
    return [r]


SCENARIOS = {k[3:]: v for k, v in globals().items() if k.startswith('sc_')}

if __name__ == '__main__':
    lead = os.environ.get('LEAD', 'CHARIZARD')
    names = sys.argv[1:] or list(SCENARIOS)
    for n in names:
        try:
            for r in SCENARIOS[n](lead):
                print(json.dumps(r), flush=True)
        except Exception as e:      # reported, not hidden
            print(json.dumps({'scenario': n, 'error': '%s: %s' % (type(e).__name__, e)}), flush=True)
