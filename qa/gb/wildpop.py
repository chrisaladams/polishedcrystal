"""Measure wild residents, rendered bounds, and lifecycle events in the ROM."""
import random
from collections import Counter, deque

from . import collision
from .budget import oam_budget

WILDMON_LENGTH = 8
MAPOBJECT_LENGTH = 14
OBJECT_LENGTH = 34
DORMANT_LENGTH = 14
SCREEN_WIDTH, SCREEN_HEIGHT, TILE_SIZE = 160, 144, 16
STEP_FRAMES = 16


def n_slots(g):
    end = 'wWildMonsEnd' if 'wWildMonsEnd' in g.sym else 'wWildMonBattling'
    return (g.sym[end][1] - g.sym['wWildMons'][1]) // WILDMON_LENGTH


def tile_class(c):
    if c is None:
        return 'outside'
    if c in (0x14, 0x18, 0x1c):
        return 'grass'
    if c == 0x00:
        return 'floor'
    if c == 0x02:
        return 'sand'
    if c in (0x29, 0x24, 0x28, 0x2b):
        return 'water'
    return 'wall'


def active_slots(g):
    return [i for i in range(n_slots(g)) if g.rd('wWildMons', i * WILDMON_LENGTH)]


def object_for(g, slot):
    index = g.rd('wWildMapObjects', slot * MAPOBJECT_LENGTH)
    if index < 13:
        return g.sym['wObjectStructs'][1] + index * OBJECT_LENGTH
    return None


def identity(g, slot):
    return tuple(g.rd('wWildMons', slot * WILDMON_LENGTH + i) for i in range(WILDMON_LENGTH - 1))


def dormant_records(g):
    if 'wWildDormant' not in g.sym:
        return []
    size = g.sym['wWildDormantEnd'][1] - g.sym['wWildDormant'][1]
    return [tuple(g.rd('wWildDormant', i + j) for j in range(DORMANT_LENGTH))
            for i in range(0, size, DORMANT_LENGTH) if g.rd('wWildDormant', i)]


def dormant_mons(g, records=None):
    key = (g.rd('wMapGroup'), g.rd('wMapNumber'))
    if records is None:
        records = dormant_records(g)
    return [(row[:7], row[8] - 4, row[9] - 4, row[10] - 4, row[11] - 4)
            for row in records if row[12:] == key]


def active_residents(g):
    """Stable identity keyed by original map and territory anchor."""
    current = (g.rd('wMapGroup'), g.rd('wMapNumber'))
    out = {}
    for i in active_slots(g):
        obj = object_for(g, i)
        if obj is None:
            continue
        if 'wWildActiveOrigins' in g.sym:
            group, number, dx, dy = (g.rd('wWildActiveOrigins', 4 * i + j) for j in range(4))
            if (group, number) != current:
                continue
        else:
            dx = dy = 0
        home = ((g.read(obj + 0x14, 1) - dx) & 0xff, (g.read(obj + 0x15, 1) - dy) & 0xff)
        pos = ((g.read(obj + 0x10, 1) - dx) & 0xff, (g.read(obj + 0x11, 1) - dy) & 0xff)
        out[identity(g, i), home[0] - 4, home[1] - 4] = (pos[0] - 4, pos[1] - 4)
    return out


def resident_positions(g):
    out = active_residents(g)
    for ident, x, y, home_x, home_y in dormant_mons(g):
        out[ident, home_x, home_y] = (x, y)
    return out


def sprite_intersects(x, y):
    return -TILE_SIZE < x < SCREEN_WIDTH and -TILE_SIZE < y < SCREEN_HEIGHT


def tile_intersects(g, x, y):
    return sprite_intersects(TILE_SIZE * (x - g.rd('wXCoord') + 4),
                             TILE_SIZE * (y - g.rd('wYCoord') + 4) - 4)


def object_intersects(g, obj):
    if obj is None:
        return False
    sprite_x = g.read(obj + 0x17, 1) + g.read(obj + 0x19, 1) + g.rd('wPlayerBGMapOffsetX')
    sprite_y = g.read(obj + 0x18, 1) + g.read(obj + 0x1a, 1) + g.rd('wPlayerBGMapOffsetY')
    aligned = bool(g.read(obj + 6) & 0x10)
    raised = bool(g.read(obj + 5) & 0x10)
    y_offset = (4 if raised else 0) if aligned else (-8 if raised else -4)
    return sprite_intersects(((sprite_x + 16) & 0xff) - 16, ((sprite_y + y_offset + 16) & 0xff) - 16)


def wild_mons(g):
    """[(species, x, y, habitat, tile class)] of the live wild Pokémon."""
    out = []
    for i in active_slots(g):
        obj = object_for(g, i)
        if obj is None:
            continue
        sp, _, _, _, _, hab, _ = identity(g, i)
        x, y = g.read(obj + 0x10, 1) - 4, g.read(obj + 0x11, 1) - 4
        out.append((sp, x, y, hab, tile_class(collision.tile_collision(g, x, y))))
    return out


class PresenceProbe:
    """Hook lifecycle boundaries and time their work in elapsed VBlanks."""
    def __init__(self, g):
        self.g = g
        self.enabled = False
        self.reset()
        g.hook('TrySpawnWildMon.attempt', self._begin_spawn)
        end = 'TrySpawnWildMon.done' if 'TrySpawnWildMon.done' in g.sym else 'TrySpawnWildMon.finish'
        g.hook(end, self._end_spawn)
        g.hook('TrySpawnWildMon.place', self._spawn)
        g.hook('RemoveWildMon', self._despawn)
        g.hook('SpawnWildMons', self._map_entry)
        if 'ActivateWildMon' in g.sym:
            g.hook('ActivateWildMon.load_graphics', self._begin_activation)
            g.hook('TryActivateDormantWildMon.restore_actor', self._waking)
            g.hook('ActivateWildMon.graphics_ready', self._end_activation)
            g.hook('ArchiveWildMon', self._archive)
        else:
            g.hook('RemoveFarWildMons', self._baseline_removal)

    def reset(self):
        self.counts = Counter()
        self.timings = {'spawn_attempt': [], 'graphics_activation': [], 'prefill_graphics': []}
        self.started = {}
        self.archiving = False
        self.baseline_cleanup = False
        self.covered_entry = False
        self.wake_pending = False
        self.activation_timing = 'graphics_activation'
        self.archived_positions = {}
        self.wake_record = None

    def _start(self, name):
        if self.enabled:
            self.started[name] = self.g.rd('hVBlankCounter')

    def _finish(self, name):
        then = self.started.pop(name, None)
        if self.enabled and then is not None:
            self.timings[name].append((self.g.rd('hVBlankCounter') - then) & 0xff)

    def _begin_spawn(self, _):
        self.baseline_cleanup = False
        self._start('spawn_attempt')

    def _end_spawn(self, _):
        self._finish('spawn_attempt')
        self.baseline_cleanup = False

    def _spawn(self, _):
        if not self.enabled:
            return
        g = self.g
        if g.rd('wWildMonSpawnMode') & 2:
            self.counts['prefill_spawn_events' if self.covered_entry else 'connection_prefill_events'] += 1
        else:
            self.counts['exploration_spawn_events'] += 1
            if tile_intersects(g, g.reg.D - 4, g.reg.E - 4):
                self.counts['visible_spawn_events'] += 1

    def _map_entry(self, _):
        self.covered_entry = self.g.rd('hMapEntryMethod') != 0xf7

    def _waking(self, _):
        self.wake_pending = self.enabled
        if self.enabled:
            g = self.g
            i = g.reg.C * DORMANT_LENGTH
            row = tuple(g.rd('wWildDormant', i + j) for j in range(DORMANT_LENGTH))
            key = (row[:7], *row[10:14])
            self.wake_record = (key, row[8:10])

    def _begin_activation(self, _):
        if not self.enabled:
            return
        g = self.g
        slot = g.rd('wWildMonSpawnSlot')
        offset = slot * MAPOBJECT_LENGTH
        x, y = g.rd('wWildMapObjects', offset + 3) - 4, g.rd('wWildMapObjects', offset + 2) - 4
        self.activation_visible = tile_intersects(g, x, y)
        self.activation_prefill = self.covered_entry and not self.wake_pending
        if not self.wake_pending:
            self.wake_record = None
        self.wake_pending = False
        self.activation_timing = 'prefill_graphics' if self.activation_prefill else 'graphics_activation'
        self._start(self.activation_timing)

    def _end_activation(self, _):
        if not self.enabled or self.activation_timing not in self.started:
            return
        self._finish(self.activation_timing)
        if self.activation_prefill:
            return
        key = 'visible_activation_events' if self.activation_visible else 'offscreen_activation_events'
        self.counts[key] += 1
        if self.wake_record:
            key, position = self.wake_record
            expected = self.archived_positions.pop(key, None)
            if expected is not None:
                self.counts['archived_residents_reactivated'] += 1
                slot = self.g.rd('wWildMonSpawnSlot')
                obj = object_for(self.g, slot)
                actual = (self.g.read(obj + 0x10, 1), self.g.read(obj + 0x11, 1))
                if expected == position == actual and identity(self.g, slot) == key[0]:
                    self.counts['archived_residents_restored_exactly'] += 1
        self.wake_record = None

    def _archive(self, _):
        if not self.enabled:
            return
        self.archiving = True
        g = self.g
        obj = (g.reg.B << 8) | g.reg.C
        slot = next((i for i in active_slots(g) if object_for(g, i) == obj), None)
        if slot is None:
            return
        group, number, dx, dy = (g.rd('wWildActiveOrigins', 4 * slot + j) for j in range(4))
        home = ((g.read(obj + 0x14, 1) - dx) & 0xff, (g.read(obj + 0x15, 1) - dy) & 0xff)
        position = ((g.read(obj + 0x12, 1) - dx) & 0xff, (g.read(obj + 0x13, 1) - dy) & 0xff)
        self.archived_positions[identity(g, slot), *home, group, number] = position

    def _baseline_removal(self, _):
        self.baseline_cleanup = self.enabled

    def _despawn(self, _):
        if not self.enabled:
            return
        slot = self.g.reg.A
        if not 0 <= slot < n_slots(self.g):
            return
        obj = object_for(self.g, slot)
        if self.archiving or self.baseline_cleanup or 'spawn_attempt' in self.started:
            self.counts['exploration_despawn_events'] += 1
            if object_intersects(self.g, obj):
                self.counts['visible_despawn_events'] += 1
        self.archiving = False

    def summary(self):
        keys = ('visible_spawn_events', 'visible_despawn_events', 'visible_activation_events',
                'offscreen_activation_events', 'exploration_spawn_events', 'exploration_despawn_events',
                'archived_residents_reactivated', 'archived_residents_restored_exactly', 'connection_prefill_events')
        out = {k: self.counts[k] for k in keys}
        out['frame_costs_vblanks'] = {
            k: {'calls': len(v), 'mean': round(sum(v) / len(v), 2), 'max': max(v)}
            for k, v in self.timings.items() if v
        }
        return out


def map_census(g):
    """Tile counts of the loaded map: {class: n}."""
    w, h = 2 * g.rd('wMapWidth'), 2 * g.rd('wMapHeight')
    c = Counter()
    for y in range(h):
        for x in range(w):
            c[tile_class(collision.tile_collision(g, x, y))] += 1
    return dict(c)


def reachable(g, start, passable=collision.walkable):
    """Tiles the player can walk to from start (the map's collision, not its objects)."""
    seen = {start}
    q = deque([start])
    while q:
        x, y = q.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (x + dx, y + dy)
            if n not in seen and passable(g, *n):
                seen.add(n)
                q.append(n)
    return seen


def path(g, a, b, allowed):
    prev = {a: None}
    q = deque([a])
    while q:
        cur = q.popleft()
        if cur == b:
            break
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (cur[0] + dx, cur[1] + dy)
            if n in allowed and n not in prev:
                prev[n] = cur
                q.append(n)
    if b not in prev:
        return []
    p = []
    while b != a:
        p.append(b)
        b = prev[b]
    return p[::-1]


class Sampler:
    """Walks the player around a map and samples the population once a step."""
    def __init__(self, g, seed=1, *, mode='walk', allow_encounters=False):
        self.g = g
        self.mode = mode
        self.allow_encounters = allow_encounters
        self.rng = random.Random(seed)
        self.samples = []          # per step: dict
        self.bumps = 0
        self.encounters = 0
        self.travel = Counter()
        self.longest_miss = 0
        self.interruptions = 0
        self.lag = None            # a LagMeter, if the lag during the steps is wanted
        self.step_frames = self.step_lag = 0
        self.profile = False
        self.presence = None
        self.by_probe = {}
        self.restart = None        # (group, number, x, y): where to go back to after a battle or a script
        g.frame_hooks.append(self._zero_bump)

    def _zero_bump(self, g):
        if g.rd('wWildMonBumped'):
            self.bumps += 1
            if not self.allow_encounters:
                g.wr('wWildMonBumped', 0)

    def sample(self):
        g = self.g
        px, py = g.rd('wXCoord'), g.rd('wYCoord')
        ms = wild_mons(g)
        objects = [object_for(g, i) for i in active_slots(g) if object_for(g, i) is not None]
        vis = [m for m, obj in zip(ms, objects) if object_intersects(g, obj)]
        sprites, line = oam_budget(g)
        near = min([abs(m[1] - px) + abs(m[2] - py) for m in ms] or [99])
        records = dormant_records(g)
        dormant = dormant_mons(g, records)
        self.samples.append({'active': len(ms), 'visible': len(vis), 'sprites': sprites, 'line': line, 'near': near,
                             'dormant': len(dormant), 'dormant_cached': len(records),
                             'active_tiles': Counter(m[4] for m in ms),
                             'dormant_tiles': Counter(tile_class(collision.tile_collision(g, row[1], row[2]))
                                                      for row in dormant),
                             'palettes': g.rd('wUsedObjectPals').bit_count(),
                             'tiles': Counter(m[4] for m in vis), 'species': Counter(m[0] for m in vis),
                             'habitats': Counter(m[3] for m in vis)})

    def passable(self, g, x, y):
        if self.mode == 'surf':
            return collision.tile_collision(g, x, y) == 0x29
        return collision.walkable(g, x, y)

    def hold(self, direction, frames):
        if self.mode == 'run':
            self.g.pb.button_press('b')
        try:
            self.g.hold(direction, frames)
        finally:
            if self.mode == 'run':
                self.g.pb.button_release('b')

    def walk(self, steps):
        """Random legs between reachable tiles near the player, sampling after every step."""
        g = self.g
        done = attempts = 0
        key = (g.rd('wMapGroup'), g.rd('wMapNumber'))
        while done < steps and attempts < steps * 6:
            here = (g.rd('wXCoord'), g.rd('wYCoord'))
            tiles = reachable(g, here, self.passable)
            near = [t for t in tiles if 3 <= abs(t[0] - here[0]) + abs(t[1] - here[1]) <= 12]
            if not near:
                break
            goal = self.rng.choice(near)
            for t in path(g, here, goal, tiles):
                before = (g.rd('wXCoord'), g.rd('wYCoord'))
                dx, dy = t[0] - before[0], t[1] - before[1]
                b = {(1, 0): 'right', (-1, 0): 'left', (0, 1): 'down', (0, -1): 'up'}.get((dx, dy))
                if b is None:
                    break
                f0, l0 = (self.lag.frames, self.lag.lag) if self.lag else (0, 0)
                gap_start = len(self.lag.gaps) if self.lag else 0
                if self.presence:
                    self.presence.enabled = True
                n0, w0 = len(active_slots(g)), (g.rd('wWildSpawnWait') if 'wWildSpawnWait' in g.sym else 0)
                attempts += 1
                self.hold(b, 10 if self.mode in ('run', 'bike') else STEP_FRAMES)
                g.tick(self.rng.randrange(0, 4))
                if self.presence:
                    self.presence.enabled = False
                if self.presence:
                    self.presence.baseline_cleanup = False
                if (g.rd('wMapGroup'), g.rd('wMapNumber')) != key or g.rd('wBattleMode') or g.rd('wScriptRunning'):
                    if self.allow_encounters and g.rd('wScriptRunning') and not g.rd('wBattleMode'):
                        # Contact first dispatches a script. Include the real
                        # transition in profiling before resetting the route.
                        if self.presence:
                            self.presence.enabled = True
                        try:
                            for _ in range(96):
                                if g.rd('wBattleMode') or not g.rd('wScriptRunning'):
                                    break
                                g.tick(1)
                        finally:
                            if self.presence:
                                self.presence.enabled = False
                    if g.rd('wBattleMode') == 1:
                        self.encounters += 1
                    self.last_interrupt = (g.rd("wMapGroup"), g.rd("wMapNumber"), g.rd("wBattleMode"), g.rd("wScriptRunning"), key)
                    self.interruptions += 1
                    if self.interruptions > 40 or self.restart is None:
                        return done
                    g.restore_point()
                    if self.lag:
                        self.lag.prev = g.rd('hVBlankCounter')
                    g.tick(30)
                    break
                if self.lag:
                    self.longest_miss = max(self.longest_miss, max(self.lag.gaps[gap_start:], default=0))
                    self.step_frames += self.lag.frames - f0
                    self.step_lag += self.lag.lag - l0
                    if self.profile:
                        # (without hooks, which change the timing): a try that worked out the room leaves the wait set
                        n1, w1 = len(active_slots(g)), (g.rd('wWildSpawnWait') if 'wWildSpawnWait' in g.sym else 0)
                        tried = w1 > w0 or (w1 > 0 and w0 == 0)
                        what = ('tried' if tried else 'idle') + ('+placed' if n1 > n0 else '')
                        v = self.by_probe.setdefault(what, [0, 0, 0])
                        v[0] += 1
                        v[1] += self.lag.frames - f0
                        v[2] += self.lag.lag - l0
                if (g.rd('wXCoord'), g.rd('wYCoord')) == before:
                    break
                self.travel[g.rd('wPlayerState')] += 1
                self.sample()
                done += 1
                if done >= steps:
                    break
        return done

    def retrace(self, origin):
        """Walk one suitable leg out and back, and compare the original residents."""
        g = self.g
        original = active_residents(g)
        tiles = reachable(g, origin, self.passable)
        if not original:
            return {'completed': False, 'reason': 'no active residents at the start'}
        goals = sorted((t for t in tiles if 7 <= abs(t[0] - origin[0]) + abs(t[1] - origin[1]) <= 12),
                       key=lambda t: (abs(t[0] - origin[0]) + abs(t[1] - origin[1]), t), reverse=True)
        origin_state = g.snap()
        directions_tried = set()
        for goal in goals:
            leg = path(g, origin, goal, tiles)
            if not 7 <= len(leg) <= 16 or leg[0] in directions_tried:
                continue
            directions_tried.add(leg[0])
            g.unsnap(origin_state)
            result = self._retrace_leg(origin, leg, original)
            if result['completed']:
                return result
        return {'completed': False, 'reason': 'walk blocked or interrupted'}

    def _retrace_leg(self, origin, leg, original):
        g = self.g
        goal = leg[-1]
        directions = {(1, 0): 'right', (-1, 0): 'left', (0, 1): 'down', (0, -1): 'up'}
        previous = origin
        boundary = set()
        cached_positions = {}
        map_key = (g.rd('wMapGroup'), g.rd('wMapNumber'))
        for destination in leg + leg[-2::-1] + [origin]:
            dx, dy = destination[0] - previous[0], destination[1] - previous[1]
            for _ in range(4):
                g.press(directions[dx, dy], hold=4, wait=24)
                here = (g.rd('wXCoord'), g.rd('wYCoord'))
                if here != previous:
                    break
            if here != destination or map_key != (g.rd('wMapGroup'), g.rd('wMapNumber')) or g.rd('wBattleMode') or g.rd('wScriptRunning'):
                return {'completed': False, 'reason': 'walk blocked or interrupted'}
            previous = destination
            for ident, x, y, home_x, home_y in dormant_mons(g):
                cached_positions[ident, home_x, home_y] = (x, y)
            if destination == goal:
                boundary = set(active_residents(g))
        final, active = resident_positions(g), active_residents(g)
        left_live = set(original) - boundary
        return {'completed': True, 'steps': len(leg) * 2, 'initial': len(original), 'left_live_range': len(left_live),
                'retained': len(set(original) & final.keys()), 'reactivated': len(left_live & active.keys()),
                'cached': len(set(original) & cached_positions.keys()),
                'same_tile_as_last_cached': sum(final.get(k) == cached_positions[k] for k in set(original) & cached_positions.keys())}

    def summary(self):
        s = self.samples
        if not s:
            return {}
        n = len(s)
        tiles = Counter()
        for x in s:
            tiles.update(x['tiles'])
        total = sum(tiles.values()) or 1
        population = {}
        for name, field in (('visible', 'tiles'), ('active', 'active_tiles'), ('dormant', 'dormant_tiles')):
            counts = Counter()
            for sample in s:
                counts.update(sample[field])
            population[name] = {habitat: round(value / n, 3) for habitat, value in counts.items()}
        return {'samples': n,
                'visible_mean': round(sum(x['visible'] for x in s) / n, 2),
                'visible_max': max(x['visible'] for x in s),
                'active_mean': round(sum(x['active'] for x in s) / n, 2),
                'active_max': max(x['active'] for x in s),
                'dormant_mean': round(sum(x['dormant'] for x in s) / n, 2),
                'dormant_max': max(x['dormant'] for x in s),
                'dormant_cache_mean': round(sum(x['dormant_cached'] for x in s) / n, 2),
                'dormant_cache_max': max(x['dormant_cached'] for x in s),
                'mean_population_by_tile': population,
                'palette_peak': max(x['palettes'] for x in s),
                'active_histogram': Counter(x['active'] for x in s),
                'movement_states': dict(self.travel),
                'wild_battles_started': self.encounters,
                'wild_battles_per_100_samples': round(100 * self.encounters / n, 2),
                'missed_frames': self.step_lag,
                'frames_measured': self.step_frames,
                'consecutive_missed_frames_max': self.longest_miss,
                'sprites_max': max(x['sprites'] for x in s),
                'line_max': max(x['line'] for x in s),
                'over10_lines': sum(1 for x in s if x['line'] > 10),
                'adjacent_pct': round(100.0 * sum(1 for x in s if x['near'] <= 1) / n, 1),
                'within2_pct': round(100.0 * sum(1 for x in s if x['near'] <= 2) / n, 1),
                'empty_pct': round(100.0 * sum(1 for x in s if x['visible'] == 0) / n, 1),
                'tile_share': {k: round(100 * v / total) for k, v in tiles.items()},
                'bumps': self.bumps, 'interruptions': self.interruptions,
                'lag_percent': round(100.0 * self.step_lag / self.step_frames, 2) if self.step_frames else 0.0}
