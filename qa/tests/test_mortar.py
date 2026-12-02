"""Mt. Mortar's waterfall training (decisions D28, D29; docs/mortar-design.md): Kiyo invites the player behind the falls; the Rock Run is a Strength puzzle
(a Sokoban corridor: STATIC search proves it solvable, non-trivial, with dead ends); the three stones are raised by the right stance (a wrong stance
changes nothing); Machop's three strikes are read and answered (a wrong answer repeats the round); then Kiyo's existing battle, and Tyrogue as ever.
Played by input; the map, position and earlier flags are placed directly (INJECTED); the Strength pushes are not played (engine machinery), the corridor's
solvability is searched."""
import re
from collections import deque

from qa.framework import qa_test
from qa.gb import collision, fixtures as F, saves
from qa.gb.consts import C, map_ids
from qa.gb.nav import Navigator
from qa.gb.sweep import set_facing
from qa.tests.test_slice0 import flag, setflag, raise_counter, new_game, mash, map_block

PROVENANCE = ('New Game by button input; the map, position and earlier flags placed directly (injected); the invitation, the stones, the sparring and the '
              'bout are played by input; the Rock Run is checked by exhaustive search of the map and objects as built')
FALLS, B1F = 'TRAINING_FALLS', 'MOUNT_MORTAR_B1F'
ROCKS = frozenset(((14, 20), (15, 20), (16, 15), (16, 19), (17, 20),
                   (18, 19), (19, 16), (20, 15)))


def here(g):
    return (g.rd('wMapGroup'), g.rd('wMapNumber'))


@qa_test(suites=('general', 'regression', 'full'), covers=('story.mortar', 'hw.oam_lines', 'sprites.player'),
         backends=('pyboy', 'sameboy'),
         provenance='party and placement a tile south of the crowded Rock Run bend injected; approach by controller input')
def mortar_rock_run_preserves_player_sprite(ctx):
    g = new_game(ctx)
    F.teleport(g, *map_ids(FALLS), 19, 18, settle=90)
    nav = Navigator(g)
    ctx.expect(nav.step('up') == 'moved', 'the east bend should be walkable')
    ctx.expect(F.where(g) == (*map_ids(FALLS), 19, 17), 'the walk should reach the crowded bend')
    g.tick(90)
    size = g.sym['wShadowOAMEnd'][1] - g.sym['wShadowOAM'][1]
    used = g.rd('hUsedOAMIndex')
    player = g.rd('wPlayerCurrentOAMSlot')
    # the OBJ16 build draws a standard actor as two 8x16 entries in frames it chose 8x16 for (hOBJ16 bit 1)
    tall = 'hOBJ16' in g.sym and bool(g.rd('hOBJ16') & 2)
    n = 2 if tall else 4
    ctx.expect(used <= size, f'overworld OAM allocation used {used} bytes of {size}')
    ctx.expect(player <= size - 4 * n, f'player metasprite outside the shadow OAM at offset {player}')
    if player <= size - 4 * n:
        tile = g.rd('wPlayerStruct', C['OBJECT_SPRITE_TILE']) & 0x7f
        base = 0xfe00 + player
        entries = [(g.read(base + i), g.read(base + i + 2)) for i in range(0, 4 * n, 4)]
        ctx.expect(all(0 < y < 160 and tile <= t < tile + 12 for y, t in entries),
                   f'expected the {n} player tiles in hardware OAM, got {entries}')


@qa_test(suites=('regression', 'full'), covers=('story.mortar', 'hw.oam_lines'),
         backends=('pyboy', 'sameboy'), models=('CGB-0', 'CGB-E'),
         provenance='party and starting position injected; bend approach, collision and rock inspection exercised by input')
def mortar_rock_run_obstacles_remain_visible(ctx):
    g = new_game(ctx)
    F.teleport(g, *map_ids(FALLS), 19, 18, settle=90)
    ctx.expect(Navigator(g).step('up') == 'moved' and F.where(g)[2:] == (19, 17),
               'did not reach the east bend')
    g.tick(90)
    picture = g.frame_rgb()
    # At this camera position (16,19) is drawn in the old build and (18,19)
    # is omitted. The two rock images have the same flat Cave floor behind them.
    reference = picture[92:108, 16:32]
    obstacle = picture[92:108, 48:64]
    ctx.screenshot(g, 'rock_run_bend')
    ctx.expect(len({tuple(pixel) for row in reference for pixel in row}) >= 3,
               'the reference rock must have its visible shades')
    ctx.expect((reference == obstacle).all(), 'rock at (18,19) is missing or incomplete')
    for x, y in sorted(ROCKS):
        ctx.expect(collision.tile_collision(g, x, y) == C['COLL_WALL'],
                   f'rock at ({x},{y}) should block its original tile')
    F.teleport(g, *map_ids(FALLS), 19, 19, settle=90)
    ctx.expect(Navigator(g).step('left') == 'blocked' and F.where(g)[2:] == (19, 19),
               'the player walked through the rock')
    set_facing(g, 'left')
    g.press('a', 4, 60)
    ctx.expect(g.rd('wScriptRunning') != 0, 'the blocked rock should still open its inspection text')
    g.press('b', 4, 60)


@qa_test(suites=('regression', 'full'), covers=('story.mortar', 'save.migration'),
         backends=('pyboy',), provenance='legacy object slots staged, native save and Continue')
def mortar_rock_run_continues_older_save(ctx):
    from pathlib import Path

    from qa.av.vram import objects

    g = new_game(ctx)
    F.teleport(g, *map_ids(FALLS), 19, 17, settle=90)
    before = F.where(g)
    stride = C['MAPOBJECT_LENGTH']
    for slot, x, y in ((6, 18, 19), (13, 20, 15)):
        for field, value in (('OBJECT_STRUCT_ID', 0xff), ('SPRITE', C['SPRITE_BOULDER_ROCK']),
                             ('X_COORD', x + 4), ('Y_COORD', y + 4), ('TIMEOFDAY', 0xff),
                             ('MOVEMENT', C['SPRITEMOVEDATA_STILL'])):
            g.wr('wMapObjects', value, slot * stride + C['MAPOBJECT_' + field])
    def has_legacy_sprite(game):
        return any(o['sprite'] == C['SPRITE_BOULDER_ROCK'] and 6 <= game.rd(
            'wObjectStructs', o['index'] * C['OBJECT_LENGTH'] + C['OBJECT_MAP_OBJECT_INDEX']) <= 13
                   for o in objects(game))

    g.call('_CopyObjectStruct', a=6)
    ctx.expect(has_legacy_sprite(g),
               'the fixture must save a legacy rock sprite')
    # The movable boulder in slot 3 has already been pushed south.
    obj = g.rd('wMapObjects', 3 * stride + C['MAPOBJECT_OBJECT_STRUCT_ID'])
    ctx.expect(obj < C['NUM_OBJECT_STRUCTS'], 'the movable boulder must be loaded')
    for field in ('OBJECT_MAP_Y', 'OBJECT_LAST_MAP_Y'):
        g.wr('wObjectStructs', 16 + 4, obj * C['OBJECT_LENGTH'] + C[field])
    g.wr('wMapObjects', 16 + 4, 3 * stride + C['MAPOBJECT_Y_COORD'])
    path = Path(ctx.out) / 'legacy_rock_run.sav'
    path.write_bytes(saves.save_game(g))
    loaded = ctx.game(sav=str(path))
    saves.boot_continue(loaded, before)
    ctx.expect(all(loaded.rd('wMapObjects', n * stride + C['MAPOBJECT_SPRITE']) == 0 for n in (6, 13)),
               'Continue should retire both active and dormant legacy rocks')
    ctx.expect(not has_legacy_sprite(loaded),
               'Continue should retire the obsolete rock metasprites')
    ctx.expect(loaded.rd('wMapObjects', 3 * stride + C['MAPOBJECT_Y_COORD']) == 16 + 4,
               'Continue should keep the movable boulder at its saved position')


def clean(g):
    return g.rd('wCinematicFlags') == 0 and g.rd('wScriptRunning') == 0 and g.rd('wStateFlags') & 0x80 == 0


def event(g, name):
    i = C[name]
    base = g.sym['wEventFlags']
    return bool(g.read(base[1] + i // 8, base[0]) >> (i % 8) & 1)


def menu_session(g, answers, stand, d, mapname=FALLS, frames=4000, until=lambda g: True):
    """Talk (A) at `stand` facing d; every menu (yes/no included) takes the next answer (1-based; 0 = B); other prompts are pressed through."""
    if not hasattr(g, '_menu'):
        g._menu = {'m': False}
        g.hook('VerticalMenu', lambda *a: g._menu.__setitem__('m', True))
    queue = list(answers)
    F.teleport(g, *map_ids(mapname), *stand, settle=60)
    set_facing(g, d)
    g._menu['m'] = False
    g.press('a', 4, 30)
    g.tick(40)
    for i in range(frames // 4):
        g.tick(4)
        running = g.rd('wScriptRunning') != 0
        if g._menu['m']:
            g._menu['m'] = False
            g.tick(20)
            a = queue.pop(0) if queue else 0
            if a == 0:
                g.press('b', 4, 30)
            else:
                for _ in range(a - 1):
                    g.press('down', 4, 10)
                g.press('a', 4, 30)
        elif running and i % 3 == 0:
            g.press('a', 3, 3)
        elif not running and i > 20 and not queue and until(g):
            break
    g.tick(60)
    return queue


def rock_run_model():
    """The Rock Run as built: collision from the tileset, boulders from the map script."""
    src = open('maps/TrainingFalls.asm').read()
    rocks = {(int(x), int(y)) for x, y in re.findall(r'bg_event\s+(\d+),\s+(\d+), BGEVENT_JUMPTEXT, TrainingFallsRockText', src)}
    boulders = frozenset((int(x), int(y)) for x, y in re.findall(r'strengthboulder_event\s+(\d+),\s+(\d+)', src))
    blocks = open('maps/TrainingFalls.ablk', 'rb').read()
    cells = re.findall(r'^\s*tilecoll (\w+), (\w+), (\w+), (\w+)', open('data/tilesets/cave_collision.asm').read(), re.M)
    floor = set()
    for by in range(12):
        for bx in range(12):
            for i, coll in enumerate(cells[blocks[by * 12 + bx]]):
                if coll == 'FLOOR':
                    floor.add((bx * 2 + i % 2, by * 2 + i // 2))
    return floor, rocks, boulders


def search(floor, rocks, boulders, start, goal):
    seen = {(start, boulders)}
    q = deque([(start, boulders, 0)])
    dead_ok = False
    while q:
        p, bs, d = q.popleft()
        if p == goal:
            return d
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (p[0] + dx, p[1] + dy)
            if n not in floor or n in rocks:
                continue
            if n in bs:
                m = (n[0] + dx, n[1] + dy)
                if m not in floor or m in rocks or m in bs:
                    continue
                nb = frozenset((bs - {n}) | {m})
            else:
                nb = bs
            if (n, nb) not in seen:
                seen.add((n, nb))
                q.append((n, nb, d + 1))
    return None


@qa_test(suites=('general', 'regression', 'full'), covers=('story.mortar',), backends=('pyboy',), provenance=PROVENANCE, timeout=600)
def mortar_rock_run_is_solvable_and_not_trivial(ctx):
    """STATIC: from the entrance to the shaft below the falls the corridor can be solved by pushing; it cannot be walked without pushing; the boulders can
    be pushed into dead positions (so leaving and returning, which resets them, is the way back)."""
    floor, rocks, boulders = rock_run_model()
    ctx.expect(len(boulders) == 3 and rocks == ROCKS and not rocks & floor,
               f'the Rock Run should keep three boulders and the same eight blocked rocks ({boulders}, {rocks})')
    d = search(floor, rocks, boulders, (12, 21), (21, 13))
    ctx.expect(d is not None, 'the Rock Run must be solvable')
    ctx.note('shortest solution: %s moves and pushes' % d)
    ctx.expect(d is not None and d >= 16, 'the Rock Run should not be trivial (%s)' % d)
    ctx.expect(search(floor, rocks | boulders, frozenset(), (12, 21), (21, 13)) is None, 'the Rock Run must need pushing')
    # some reachable states can no longer be solved (so the reset on leaving matters), and the start can
    dead, total = dead_states(floor, rocks, boulders, (12, 21), (21, 13))
    ctx.note('reachable states: %d, of which dead ends: %d' % (total, dead))
    ctx.expect(dead > 0, 'some pushes should be dead ends (the puzzle resets on return)')


def dead_states(floor, rocks, boulders, start, goal, cap=600000):
    """(the number of reachable states from which the goal can no longer be reached, the number of reachable states)"""
    from collections import defaultdict
    start_state = (start, boulders)
    seen = {start_state}
    q = deque([start_state])
    rev = defaultdict(list)
    goals = []
    while q and len(seen) < cap:
        st = q.popleft()
        p, bs = st
        if p == goal:
            goals.append(st)
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (p[0] + dx, p[1] + dy)
            if n not in floor or n in rocks:
                continue
            if n in bs:
                m = (n[0] + dx, n[1] + dy)
                if m not in floor or m in rocks or m in bs:
                    continue
                nb = frozenset((bs - {n}) | {m})
            else:
                nb = bs
            nxt = (n, nb)
            rev[nxt].append(st)
            if nxt not in seen:
                seen.add(nxt)
                q.append(nxt)
    good = set(goals)
    q = deque(goals)
    while q:
        st = q.popleft()
        for prev in rev[st]:
            if prev not in good:
                good.add(prev)
                q.append(prev)
    return len(seen) - len(good), len(seen)


@qa_test(suites=('general', 'regression', 'full'), covers=('story.mortar',), backends=('pyboy',), provenance=PROVENANCE, timeout=2400)
def mortar_invitation_and_the_stones(ctx):
    """Kiyo invites the player behind the falls (yes goes there); the stones need the right stance (a wrong stance changes nothing); each raised stone stays."""
    g = new_game(ctx)
    raise_counter(g, 0, 1)
    menu_session(g, [1], (16, 5), 'up', mapname=B1F, until=lambda g: here(g) == map_ids(FALLS))
    ctx.expect(here(g) == map_ids(FALLS) and flag(g, C['ADVF_MORTAR_ASKED']), 'Kiyo should take the player behind the falls (%r)' % (here(g),))
    ctx.expect(map_block(g, 6, 10) == 0x0f, 'test setup: the first stone is under water')
    # a wrong stance (Narrow) does nothing; the right one (Wide) raises the stone
    menu_session(g, [2], (5, 10), 'right')
    ctx.expect(not flag(g, C['ADVF_MORTAR_S1']) and clean(g), 'a wrong stance should change nothing')
    menu_session(g, [1], (5, 10), 'right', until=lambda g: flag(g, C['ADVF_MORTAR_S1']))
    ctx.expect(flag(g, C['ADVF_MORTAR_S1']) and map_block(g, 6, 10) == 0x09 and clean(g), 'the right stance should raise the first stone')
    menu_session(g, [2], (7, 10), 'right', until=lambda g: flag(g, C['ADVF_MORTAR_S2']))
    menu_session(g, [3], (9, 10), 'right', until=lambda g: flag(g, C['ADVF_MORTAR_S3']))
    ctx.expect(flag(g, C['ADVF_MORTAR_S2']) and flag(g, C['ADVF_MORTAR_S3']) and map_block(g, 10, 10) == 0x09 and clean(g), 'the second and third stones should rise')
    F.teleport(g, *map_ids(B1F), 16, 5, settle=60)
    F.teleport(g, *map_ids(FALLS), 12, 21, settle=150)
    ctx.expect(map_block(g, 6, 10) == 0x09 and map_block(g, 8, 10) == 0x09 and map_block(g, 10, 10) == 0x09, 'the raised stones should stay raised on return')


@qa_test(suites=('general', 'regression', 'full'), covers=('story.mortar',), backends=('pyboy',), provenance=PROVENANCE, timeout=2400)
def mortar_sparring_and_the_bout(ctx):
    """Machop's three strikes are read (a wrong answer repeats the round); then Kiyo's existing battle starts; afterwards (the battle won, injected) Tyrogue
    is given as ever and the training is done."""
    g = new_game(ctx)
    raise_counter(g, 0, 1)
    state = {'battle': False}
    g.hook('StartBattle', lambda *a: state.__setitem__('battle', True))
    # the yes/no, then round 1 wrong (Hop) and right (Duck), round 2 Brace, round 3 Hop; then the bout begins
    menu_session(g, [1, 2, 1, 3, 2], (11, 5), 'up', until=lambda g: state['battle'] or flag(g, C['ADVF_MORTAR_SPAR']), frames=8000)
    ctx.expect(flag(g, C['ADVF_MORTAR_SPAR']), 'reading the three strikes should be remembered')
    ctx.expect(state['battle'], 'Kiyo\'s battle should begin after the sparring')
    # the bout won (injected), Tyrogue as ever
    g2 = new_game(ctx)
    raise_counter(g2, 0, 1)
    setflag(g2, C['ADVF_MORTAR_SPAR'])
    saves.set_event(g2, 'EVENT_BEAT_KIYO')
    menu_session(g2, [], (11, 5), 'up', until=lambda g: flag(g, C['ADVF_MORTAR_DONE']), frames=6000)
    ctx.expect(flag(g2, C['ADVF_MORTAR_DONE']) and flag(g2, C['ADVF_NOTE_MORTAR_DONE']) and event(g2, 'EVENT_GOT_TYROGUE_FROM_KIYO'), 'after the bout Tyrogue should be given as ever and the training done')
    ctx.expect(clean(g2), 'the training left a scene or movement pending')


@qa_test(suites=('general', 'regression', 'full'), covers=('story.mortar',), backends=('pyboy',),
         provenance=PROVENANCE + '; earlier graduation, party and Silver Leaves injected', timeout=1800)
def mortar_mach_punch_free_then_paid_on_success(ctx):
    g = new_game(ctx)
    setflag(g, C['ADVF_MORTAR_DONE'])
    saves.set_event(g, 'EVENT_GOT_TYROGUE_FROM_KIYO')
    F.give_mon(g, C['MACHOP'], 5)
    F.give_mon(g, C['TYROGUE'], 5)
    learned = C['ADVF_MORTAR_LESSON_CLAIMED']
    move = C['MACH_PUNCH']
    leaf = C['SILVER_LEAF']

    def start_lesson():
        F.teleport(g, *map_ids(FALLS), 11, 5, settle=90)
        set_facing(g, 'up')
        g.wr('wPutativeTMHMMove', 0)
        g.wr('wPartyMenuCursor', 1)
        g.press('a', 4, 30)
        return mash(g, 1200, until=lambda g: g.rd('wPutativeTMHMMove') == move)

    def leaves():
        return sum(g.rd('wItems', 2 * i + 1) for i in range(g.rd('wNumItems'))
                   if g.rd('wItems', 2 * i) == leaf)

    ctx.expect(start_lesson(), 'a prior graduate should get a free lesson offer')
    g.tick(100)
    g.press('down', 4, 12)
    mash(g, 1500, until=lambda g: flag(g, learned) and clean(g))
    ctx.expect(flag(g, learned) and move in g.rd_bytes('wPartyMon2Moves', 4), 'Machop should learn Mach Punch for free')

    g.wr('wCurItem', leaf)
    g.wr('wItemQuantityChangeBuffer', 1)
    g.call('ReceiveItem', hl=g.sym['wNumItems'][1])
    ctx.expect(start_lesson(), 'a Silver Leaf should open the repeat lesson')
    g.tick(100)
    mash(g, 600, until=clean, button='b')
    ctx.expect(leaves() == 1, 'cancelling a paid lesson consumed its Silver Leaf')
    ctx.expect(start_lesson(), 'cancelled training should be offered again')
    g.tick(100)
    g.press('down', 4, 12)
    g.press('down', 4, 12)
    mash(g, 1500, until=lambda g: leaves() == 0 and clean(g))
    ctx.expect(leaves() == 0 and move in g.rd_bytes('wPartyMon3Moves', 4), 'teaching Tyrogue should cost one Silver Leaf')
