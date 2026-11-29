"""Population of the overworld wild Pokemon (docs/wild-density.md): how many are out, where they stand, and what they cost the sprite budget.
Read from the running game: wWildMons / wWildMapObjects (bank 0), the map's collision, and the shadow OAM. Works on any ROM that has the Link Edition's
visible wild Pokemon (the baseline and the reworked one), since it only reads symbols both have."""
import random
from collections import Counter, deque

from . import collision
from .budget import oam_budget

WILDMON_LENGTH = 8
MAPOBJECT_LENGTH = 14
COLL_NAMES = {0x00: 'floor', 0x02: 'sand', 0x14: 'long', 0x18: 'tall', 0x1c: 'tall', 0x29: 'water', 0x24: 'water'}
STEP_FRAMES = 16


def n_slots(g):
    return (g.sym['wWildMonBattling'][1] - g.sym['wWildMons'][1]) // WILDMON_LENGTH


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


def wild_mons(g):
    """[(species, x, y, habitat, tile class under it)] of the wild Pokemon out now."""
    out = []
    mons_b, mons = g.sym['wWildMons']
    objs_b, objs = g.sym['wWildMapObjects']
    for i in range(n_slots(g)):
        sp = g.read(mons + i * WILDMON_LENGTH)
        if not sp:
            continue
        hab = g.read(mons + i * WILDMON_LENGTH + 5)
        y, x = g.read(objs + i * MAPOBJECT_LENGTH + 2) - 4, g.read(objs + i * MAPOBJECT_LENGTH + 3) - 4
        out.append((sp, x, y, hab, tile_class(collision.tile_collision(g, x, y))))
    return out


def on_screen(g, px, py, m):
    return px - 4 <= m[1] <= px + 5 and py - 4 <= m[2] <= py + 4


def map_census(g):
    """Tile counts of the loaded map: {class: n}."""
    w, h = 2 * g.rd('wMapWidth'), 2 * g.rd('wMapHeight')
    c = Counter()
    for y in range(h):
        for x in range(w):
            c[tile_class(collision.tile_collision(g, x, y))] += 1
    return dict(c)


def reachable(g, start):
    """Tiles the player can walk to from start (the map's collision, not its objects)."""
    seen = {start}
    q = deque([start])
    while q:
        x, y = q.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (x + dx, y + dy)
            if n not in seen and collision.walkable(g, *n):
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
    def __init__(self, g, seed=1):
        self.g = g
        self.rng = random.Random(seed)
        self.samples = []          # per step: dict
        self.bumps = 0
        self.spawn_events = 0
        self.prev = set()
        self.interruptions = 0
        self.lag = None            # a LagMeter, if the lag during the steps is wanted
        self.step_frames = self.step_lag = 0
        self.profile = False
        self.probes = {}           # name -> counter callable: lag is sorted by which of these ran during a step
        self.by_probe = {}
        self.restart = None        # (group, number, x, y): where to go back to after a battle or a script
        g.frame_hooks.append(self._zero_bump)

    def _zero_bump(self, g):
        if g.rd('wWildMonBumped'):
            self.bumps += 1
            g.wr('wWildMonBumped', 0)

    def sample(self):
        g = self.g
        px, py = g.rd('wXCoord'), g.rd('wYCoord')
        ms = wild_mons(g)
        vis = [m for m in ms if on_screen(g, px, py, m)]
        cur = {(m[0], m[1], m[2]) for m in ms}
        sprites, line = oam_budget(g)
        near = min([abs(m[1] - px) + abs(m[2] - py) for m in ms] or [99])
        self.samples.append({'active': len(ms), 'visible': len(vis), 'sprites': sprites, 'line': line, 'near': near,
                             'tiles': Counter(m[4] for m in vis), 'species': Counter(m[0] for m in vis),
                             'habitats': Counter(m[3] for m in vis)})
        self.prev = cur

    def walk(self, steps):
        """Random legs between reachable tiles near the player, sampling after every step."""
        g = self.g
        done = 0
        key = (g.rd('wMapGroup'), g.rd('wMapNumber'))
        while done < steps:
            here = (g.rd('wXCoord'), g.rd('wYCoord'))
            tiles = reachable(g, here)
            near = [t for t in tiles if 3 <= abs(t[0] - here[0]) + abs(t[1] - here[1]) <= 12]
            if not near:
                break
            goal = self.rng.choice(near)
            for t in path(g, here, goal, tiles):
                dx, dy = t[0] - g.rd('wXCoord'), t[1] - g.rd('wYCoord')
                b = {(1, 0): 'right', (-1, 0): 'left', (0, 1): 'down', (0, -1): 'up'}.get((dx, dy))
                if b is None:
                    break
                f0, l0 = (self.lag.frames, self.lag.lag) if self.lag else (0, 0)
                p0 = {k: c() for k, c in self.probes.items()}
                n0, w0 = len(wild_mons(g)), (g.rd('wWildSpawnWait') if 'wWildSpawnWait' in g.sym else 0)
                g.hold(b, STEP_FRAMES)
                g.tick(self.rng.randrange(0, 4))
                if (g.rd('wMapGroup'), g.rd('wMapNumber')) != key or g.rd('wBattleMode') or g.rd('wScriptRunning'):
                    self.last_interrupt = (g.rd("wMapGroup"), g.rd("wMapNumber"), g.rd("wBattleMode"), g.rd("wScriptRunning"), key)
                    self.interruptions += 1
                    if self.interruptions > 40 or self.restart is None:
                        return done
                    g.restore_point()
                    g.tick(30)
                    break
                if self.lag:
                    self.step_frames += self.lag.frames - f0
                    self.step_lag += self.lag.lag - l0
                    if self.profile:
                        # (without hooks, which change the timing): a try that worked out the room leaves the wait set
                        n1, w1 = len(wild_mons(g)), (g.rd('wWildSpawnWait') if 'wWildSpawnWait' in g.sym else 0)
                        tried = w1 > w0 or (w1 > 0 and w0 == 0)
                        what = ('tried' if tried else 'idle') + ('+placed' if n1 > n0 else '')
                        v = self.by_probe.setdefault(what, [0, 0, 0])
                        v[0] += 1
                        v[1] += self.lag.frames - f0
                        v[2] += self.lag.lag - l0
                self.sample()
                done += 1
                if done >= steps:
                    break
        return done

    def summary(self):
        s = self.samples
        if not s:
            return {}
        n = len(s)
        tiles = Counter()
        for x in s:
            tiles.update(x['tiles'])
        total = sum(tiles.values()) or 1
        return {'samples': n,
                'visible_mean': round(sum(x['visible'] for x in s) / n, 2),
                'visible_max': max(x['visible'] for x in s),
                'active_mean': round(sum(x['active'] for x in s) / n, 2),
                'sprites_max': max(x['sprites'] for x in s),
                'line_max': max(x['line'] for x in s),
                'over10_lines': sum(1 for x in s if x['line'] > 10),
                'adjacent_pct': round(100.0 * sum(1 for x in s if x['near'] <= 1) / n, 1),
                'within2_pct': round(100.0 * sum(1 for x in s if x['near'] <= 2) / n, 1),
                'empty_pct': round(100.0 * sum(1 for x in s if x['visible'] == 0) / n, 1),
                'tile_share': {k: round(100 * v / total) for k, v in tiles.items()},
                'bumps': self.bumps, 'interruptions': self.interruptions,
                'lag_percent': round(100.0 * self.step_lag / self.step_frames, 2) if self.step_frames else 0.0}
