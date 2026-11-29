"""Slice 2 of The Awakening of Johto: Echoes of the Forest, episode 1 (The Charcoal Seasons)."""
from qa.framework import qa_test
from qa.gb import fixtures as F
from qa.gb.budget import BudgetWatch, LagMeter
from qa.gb.consts import C, map_ids
from qa.gb.sweep import set_facing
from qa.tests.test_slice0 import (PROVENANCE, flag, counter, raise_counter, set_hour, new_game, mash, objects_of, palettes)

ECHOES = 3
F_ENTERED, F_KEEPER, F_CHILD, F_BURNER, F_BELL, F_KILN, F_ASH, F_PRESENT = range(16, 24)


def slip_maps(g):
    """The (group, number) pairs in the ROM's SlipMaps table."""
    bank, addr = g.sym['SlipMaps']
    out = []
    while True:
        a = g.read_rom(bank, addr)
        if a == 0xff:
            return out
        out.append((a, g.read_rom(bank, addr + 1)))
        addr += 2


def in_slip(g):
    return (g.rd('wMapGroup'), g.rd('wMapNumber')) in slip_maps(g)


def at(g, mapname, stand, direction, hour=None, frames=900, until=None):
    F.teleport(g, *map_ids(mapname), *stand, settle=120)
    if hour is not None:
        set_hour(g, hour)
    g.tick(150)
    set_facing(g, direction)
    g.press('a', 4, 30)
    mash(g, frames, until=until, button='b')
    g.tick(60)


@qa_test(suites=('general', 'regression', 'full'), covers=('story.slice2',), backends=('pyboy',), provenance=PROVENANCE, timeout=1200)
def slice2_echoes_enter_gather_and_return(ctx):
    """Ilex shrine: plain without the feather or in the day; at first light with the feather it offers the slip (answering
    no does nothing, yes carries the player to the charcoal days). There: saving is refused, three accounts and three
    clues are collected into Field Notes, Celebi returns the player to the shrine, and the present's bell answers."""
    g = new_game(ctx)
    shrine = ('ILEX_FOREST', (10, 25), 'up')
    # without the feather: the shrine is the old shrine
    at(g, shrine[0], shrine[1], shrine[2], hour=6, frames=300)
    ctx.expect(g.rd('wMapNumber') == map_ids('ILEX_FOREST')[1] and not flag(g, F_ENTERED), 'the shrine slipped without the feather')
    raise_counter(g, 0, 1)
    # in the day: still the old shrine
    at(g, *shrine, hour=13, frames=300)
    ctx.expect(not flag(g, F_ENTERED), 'the shrine slipped in the day')
    # at first light, answer no
    F.teleport(g, *map_ids('ILEX_FOREST'), 10, 25, settle=120)
    set_hour(g, 6)
    g.tick(150)
    set_facing(g, 'up')
    g.press('a', 4, 30)
    g.tick(120)
    g.press('b', 4, 30)       # the offer's "No" (B backs out of the yes/no)
    g.tick(120)
    mash(g, 200, button='b')
    ctx.expect(not flag(g, F_ENTERED) and counter(g, ECHOES) == 0, 'declining the offer must change nothing')
    # at first light, accept
    watch = BudgetWatch(g)
    lag = LagMeter(g)
    set_facing(g, 'up')
    g.press('a', 4, 30)
    mash(g, 240, watch, until=lambda g: flag(g, F_ENTERED), button='a')
    mash(g, 400, watch, until=lambda g: g.rd('wMapNumber') == map_ids('ILEX_FOREST_PAST')[1], button='b')
    g.tick(120)
    ctx.expect((g.rd('wMapGroup'), g.rd('wMapNumber')) == map_ids('ILEX_CLEARING_PAST'), 'accepting did not carry the player to the charcoal days')
    ctx.expect(flag(g, F_ENTERED) and counter(g, ECHOES) == 1, 'entering did not set the episode state')
    ctx.expect(g.rd('wCinematicFlags') == 0, 'the entry scene left a scene on')
    ctx.expect(in_slip(g), 'the past map is not registered as a slip (saving would be allowed)')
    ctx.expect(len(objects_of(g, 'SPRITE_ELDER')) == 1 and len(objects_of(g, 'SPRITE_CELEBI')) == 1, 'the past has its people and Celebi')
    # a day in the camp (redesigned): the tasks in order. Each is played through the engine's own interaction.
    F_WOOD, F_CLOTH = 122, 123

    def work(pos, d, until, frames=900):
        F.teleport(g, *map_ids('ILEX_CLEARING_PAST'), *pos, settle=60)
        g.tick(60)
        set_facing(g, d)
        g.press('a', 4, 30)
        mash(g, frames, until=lambda g: until(g) and g.rd('wScriptRunning') == 0, button='a')
        g.tick(60)

    work((4, 8), 'up', lambda g: g.rd('wScriptRunning') == 0)
    ctx.expect(not flag(g, F_WOOD), 'the woodpile should not give wood before the Keeper has been heard')
    work((11, 13), 'right', lambda g: flag(g, F_KEEPER))
    ctx.expect(flag(g, F_KEEPER), 'the Keeper should give the work')
    work((15, 8), 'up', lambda g: g.rd('wScriptRunning') == 0)
    ctx.expect(not flag(g, F_KILN), 'the kiln should not burn without wood')
    work((4, 12), 'up', lambda g: g.rd('wScriptRunning') == 0)
    ctx.expect(not flag(g, F_WOOD) and not flag(g, F_CLOTH), 'the cloth comes after the kiln')
    work((4, 8), 'up', lambda g: flag(g, F_WOOD))
    ctx.expect(flag(g, F_WOOD), 'the woodpile should give wood once the work is given')
    work((15, 8), 'up', lambda g: flag(g, F_KILN))
    ctx.expect(flag(g, F_KILN) and not flag(g, F_WOOD), 'the wood should light the kiln and be used up')
    work((10, 4), 'up', lambda g: g.rd('wScriptRunning') == 0)
    ctx.expect(not flag(g, F_BELL), 'the bell should not be wrapped without cloth')
    work((4, 13), 'up', lambda g: flag(g, F_CLOTH))
    ctx.expect(flag(g, F_CLOTH), 'the line should give cloth once the kiln burns')
    work((10, 4), 'up', lambda g: flag(g, F_BELL), frames=1500)
    ctx.expect(flag(g, F_BELL) and not flag(g, F_CLOTH), 'the cloth should wrap the bell')
    ctx.expect(counter(g, ECHOES) == 2, 'wrapping the bell should finish the day (%d)' % counter(g, ECHOES))
    ctx.expect(in_slip(g), 'still a slip')
    # Celebi takes the player home
    F.teleport(g, *map_ids('ILEX_CLEARING_PAST'), 9, 16, settle=60)
    g.tick(60)
    set_facing(g, 'down')
    g.press('a', 4, 30)
    mash(g, 400, watch, until=lambda g: g.rd('wMapNumber') == map_ids('ILEX_FOREST')[1], button='a')
    g.tick(150)
    ctx.note('slip entry and return: sprites on screen at most %d of 40, on one scanline at most %d of 10 (%d samples); %d of %d frames missed (%.1f%%)' % (
        watch.max_sprites, watch.max_line, watch.samples, lag.lag, lag.frames, lag.percent))
    ctx.expect(watch.max_sprites <= 40 and watch.max_line <= 10, 'sprite limits exceeded in the slip scenes (%d, %d)' % (watch.max_sprites, watch.max_line))
    ctx.expect(lag.percent < 10, 'the slip scenes dropped %.1f%% of their frames' % lag.percent)
    now = palettes(g)
    F.teleport(g, *map_ids('ILEX_FOREST'), g.rd('wXCoord'), g.rd('wYCoord'), settle=120)    # INJECTED: the map's own palettes, freshly loaded
    ctx.expect(now[:64] == palettes(g)[:64], 'the background palettes after the return are not the forest\'s own')
    ctx.expect(g.rd('wMusicID') != 0, 'the music did not come back')
    ctx.expect((g.rd('wMapGroup'), g.rd('wMapNumber')) == map_ids('ILEX_FOREST'), 'Celebi did not return the player to the present')
    ctx.expect(not in_slip(g), 'the present is not a slip')
    ctx.expect(g.rd('wCinematicFlags') == 0, 'the return left a scene on')
    # the present's bell
    at(g, 'ILEX_FOREST', (9, 25), 'up', frames=500, until=lambda g: flag(g, F_PRESENT))
    ctx.expect(flag(g, F_PRESENT) and counter(g, ECHOES) == 3, 'the present\'s bell did not answer')


@qa_test(suites=('general', 'regression', 'full'), covers=('story.slice2',), backends=('pyboy',), provenance=PROVENANCE, timeout=900)
def slice2_present_bell_waits_for_the_past(ctx):
    """The present's bell is a plain trunk until the episode has been learned."""
    g = new_game(ctx)
    raise_counter(g, 0, 1)
    at(g, 'ILEX_FOREST', (9, 25), 'up', frames=400)
    ctx.expect(not flag(g, F_PRESENT) and counter(g, ECHOES) == 0, 'the bell answered before the episode')


@qa_test(suites=('general', 'regression', 'full'), covers=('story.slice2',), backends=('pyboy',), provenance=PROVENANCE, timeout=600)
def slice2_slip_registry_and_save_lock(ctx):
    """The slip registry names only the past maps; the save menu writes nothing there and saves everywhere else."""
    from qa.gb import saves
    g = new_game(ctx)
    PAST_MAPS = ['ILEX_FOREST_PAST', 'SLOWPOKE_WELL_PAST', 'BURNED_TOWER_PAST', 'DRAGONS_DEN_PAST', 'ILEX_CLEARING_PAST', 'WELL_HILL_PAST', 'FIRE_TOWER_PAST']      # every episode adds its map here
    ctx.expect(slip_maps(g) == [map_ids(m) for m in PAST_MAPS], 'the slip registry should hold exactly the past maps (%s)' % slip_maps(g))
    before = saves.dump_sram(g)
    F.teleport(g, *map_ids('ILEX_FOREST_PAST'), 10, 26, settle=60)
    g.call('SaveMenu', mash='a', max_frames=900)
    g.tick(60)
    ctx.expect(saves.dump_sram(g) == before, 'the save menu wrote to the cartridge inside the slip')
    for m, p in (('SLOWPOKE_WELL_PAST', (5, 5)), ('BURNED_TOWER_PAST', (9, 14))):
        F.teleport(g, *map_ids(m), *p, settle=60)
        g.call('SaveMenu', mash='a', max_frames=900)
        g.tick(60)
        ctx.expect(saves.dump_sram(g) == before, 'the save menu wrote to the cartridge inside the slip %s' % m)
    F.teleport(g, *map_ids('NEW_BARK_TOWN'), 6, 8, settle=60)
    g.call('SaveMenu', mash='a', max_frames=1800)
    g.tick(60)
    ctx.expect(saves.dump_sram(g) != before, 'the save menu did not save outside the slip')


@qa_test(suites=('general', 'regression', 'full'), covers=('story.slice5',), backends=('pyboy',), provenance=PROVENANCE, timeout=1200)
def slice5_well_before_the_well(ctx):
    """Echoes episode 3: the water's edge is plain water until the echo is heard, the feather held and it is night; the slip
    holds three accounts and a pebble down the shaft; saving is refused there; Celebi returns the player; the present's lip answers."""
    from qa.tests.test_slice2 import in_slip as _in
    g = new_game(ctx)
    ADVC, E_ENT, E_KEEP, E_DIG, E_CHILD, E_SHAFT, E_PRES = 5, 32, 33, 34, 35, 36, 37
    WELL_ECHO = 27
    from qa.tests.test_slice0 import setflag
    edge = (7, 11)
    # plain: no echo yet, then echo but no feather, then day
    at(g, 'SLOWPOKE_WELL_B2F', edge, 'left', hour=22, frames=300)
    ctx.expect(not flag(g, E_ENT), 'the water slipped before the echo was heard')
    setflag(g, WELL_ECHO)
    at(g, 'SLOWPOKE_WELL_B2F', edge, 'left', hour=22, frames=300)
    ctx.expect(not flag(g, E_ENT), 'the water slipped without the feather')
    raise_counter(g, 0, 1)
    at(g, 'SLOWPOKE_WELL_B2F', edge, 'left', hour=13, frames=300)
    ctx.expect(not flag(g, E_ENT), 'the water slipped in the day')
    # accept at night
    F.teleport(g, *map_ids('SLOWPOKE_WELL_B2F'), *edge, settle=120)
    set_hour(g, 22)
    g.tick(150)
    set_facing(g, 'left')
    g.press('a', 4, 30)
    mash(g, 300, until=lambda g: flag(g, E_ENT), button='a')
    mash(g, 400, until=lambda g: g.rd('wMapNumber') == map_ids('WELL_HILL_PAST')[1], button='b')
    g.tick(120)
    ctx.expect((g.rd('wMapGroup'), g.rd('wMapNumber')) == map_ids('WELL_HILL_PAST'), 'accepting did not slip to the digging days')
    ctx.expect(counter(g, ADVC) == 1 and in_slip(g) and g.rd('wCinematicFlags') == 0, 'the entry state is wrong')
    # the redesigned episode: a puzzle of four stones (a stone and its neighbours change places), then water, a Slowpoke and the pebble
    G = [124, 125, 126, 127]
    WATER = 128

    def act(pos, d, until, frames=900):
        F.teleport(g, *map_ids('WELL_HILL_PAST'), *pos, settle=60)
        g.tick(60)
        set_facing(g, d)
        g.press('a', 4, 30)
        mash(g, frames, until=lambda g: until(g) and g.rd('wScriptRunning') == 0, button='a')
        g.tick(60)

    act((4, 4), 'right', lambda g: flag(g, E_KEEP))                      # the Keeper
    act((11, 9), 'left', lambda g: flag(g, E_DIG))                       # the digger: the hint
    act((4, 12), 'right', lambda g: flag(g, E_CHILD))                    # the child
    act((7, 17), 'up', lambda g: g.rd('wScriptRunning') == 0)            # the shaft before the water: dry
    ctx.expect(not flag(g, E_SHAFT) and counter(g, ADVC) == 1, 'the dry shaft should answer nothing')
    # one stone: it and its neighbour move; pushing the same stone again puts them back
    act((5, 7), 'right', lambda g: flag(g, G[0]) and flag(g, G[1]) and flag(g, G[2]))      # the second stone moves 1, 2 and 3
    ctx.expect([flag(g, n) for n in G] == [True, True, True, False], 'pushing the second stone should move stones 1 to 3 (%r)' % ([flag(g, n) for n in G],))
    act((5, 7), 'right', lambda g: not flag(g, G[1]))
    ctx.expect(not any(flag(g, n) for n in G), 'pushing it again should put them back')
    act((5, 4), 'right', lambda g: flag(g, G[0]))                        # stone 1: moves 1 and 2
    ctx.expect(flag(g, G[0]) and flag(g, G[1]) and not flag(g, WATER), 'stone 1 should move stones 1 and 2 only')
    act((5, 13), 'right', lambda g: flag(g, G[3]), frames=2400)          # stone 4: moves 3 and 4, and that frees all four
    ctx.expect(all(flag(g, n) for n in G) and flag(g, WATER), 'freeing the ends should free all four stones and let the water run')
    ctx.expect(g.rd('wCinematicFlags') == 0, 'the flooding scene left a scene on')
    act((7, 17), 'up', lambda g: flag(g, E_SHAFT), frames=1200)           # the pebble down the shaft
    ctx.expect(flag(g, E_SHAFT) and counter(g, ADVC) == 2, 'the pebble did not complete the episode (%d)' % counter(g, ADVC))
    # Celebi brings the player home
    F.teleport(g, *map_ids('WELL_HILL_PAST'), 6, 16, settle=60)
    g.tick(60)
    set_facing(g, 'down')
    g.press('a', 4, 30)
    mash(g, 400, until=lambda g: g.rd('wMapNumber') == map_ids('SLOWPOKE_WELL_B2F')[1], button='a')
    g.tick(150)
    ctx.expect((g.rd('wMapGroup'), g.rd('wMapNumber')) == map_ids('SLOWPOKE_WELL_B2F') and not in_slip(g), 'Celebi did not return the player to the present')
    at(g, 'SLOWPOKE_WELL_B2F', edge, 'left', hour=22, frames=500, until=lambda g: flag(g, E_PRES))
    ctx.expect(flag(g, E_PRES) and flag(g, 256 + 27) and counter(g, ADVC) == 3, 'the present\'s stone lip did not answer')


@qa_test(suites=('general', 'regression', 'full'), covers=('story.slice6',), backends=('pyboy',), provenance=PROVENANCE, timeout=1200)
def slice6_the_fire_night(ctx):
    """Echoes episode 2: the basement wall is plain until the feather is held, a beast seen (or the beasts released) and it is night;
    the slip gives three viewpoints that are all kept; saving is refused; Celebi returns the player; the present's wall answers."""
    g = new_game(ctx)
    ADVC, E_ENT, E_SAGE, E_BOY, E_TRN, E_PRES = 6, 38, 39, 40, 41, 42
    wall = (11, 14)
    at(g, 'BURNED_TOWER_B1F', wall, 'right', hour=22, frames=300)
    ctx.expect(not flag(g, E_ENT), 'the wall slipped without the feather')
    raise_counter(g, 0, 1)
    at(g, 'BURNED_TOWER_B1F', wall, 'right', hour=22, frames=300)
    ctx.expect(not flag(g, E_ENT), 'the wall slipped before any beast had been seen')
    raise_counter(g, 4, 1)                       # a beast has been seen (the presence layer's counter)
    at(g, 'BURNED_TOWER_B1F', wall, 'right', hour=13, frames=300)
    ctx.expect(not flag(g, E_ENT), 'the wall slipped in the day')
    F.teleport(g, *map_ids('BURNED_TOWER_B1F'), *wall, settle=120)
    set_hour(g, 22)
    g.tick(150)
    set_facing(g, 'right')
    g.press('a', 4, 30)
    mash(g, 300, until=lambda g: flag(g, E_ENT), button='a')
    mash(g, 400, until=lambda g: g.rd('wMapNumber') == map_ids('FIRE_TOWER_PAST')[1], button='b')
    g.tick(120)
    ctx.expect((g.rd('wMapGroup'), g.rd('wMapNumber')) == map_ids('FIRE_TOWER_PAST') and in_slip(g), 'accepting did not slip to the fire night')
    ctx.expect(counter(g, ADVC) == 1 and g.rd('wCinematicFlags') == 0, 'the entry state is wrong')
    # the redesigned night: three people to the stair; the fire closes in after each (they reuse the old SAGE / BOY / TRAINER flags as "got out")
    ctx.expect(in_slip(g), 'the fire night is a slip')
    for fl, pos, d in ((E_BOY, (4, 13), 'up'), (E_SAGE, (12, 13), 'up'), (E_TRN, (8, 10), 'up')):
        F.teleport(g, *map_ids('FIRE_TOWER_PAST'), *pos, settle=60)
        g.tick(60)
        set_facing(g, d)
        g.press('a', 4, 30)
        mash(g, 2400, until=lambda g, fl=fl: flag(g, fl) and g.rd('wScriptRunning') == 0, button='a')
        g.tick(60)
        ctx.expect(flag(g, fl), 'rescuing the person at %s did not get them out' % (pos,))
        ctx.expect(g.rd('wCinematicFlags') == 0, 'the rescue at %s left a scene on' % (pos,))
        if fl != E_TRN:
            ctx.expect(counter(g, ADVC) == 1, 'the episode finished before all three were out')
    ctx.expect(counter(g, ADVC) == 2 and flag(g, 129), 'all three out should end the night and let the three shapes rise (%d)' % counter(g, ADVC))
    ctx.expect(flag(g, 256 + C['ADVF_NOTE_ECHO2_RESCUE'] - 256 if False else C['ADVF_NOTE_ECHO2_RESCUE']), 'the rescue was not kept as a Field Note')
    F.teleport(g, *map_ids('FIRE_TOWER_PAST'), 5, 14, settle=60)
    g.tick(60)
    set_facing(g, 'left')
    g.press('a', 4, 30)
    mash(g, 400, until=lambda g: g.rd('wMapNumber') == map_ids('BURNED_TOWER_B1F')[1], button='a')
    g.tick(150)
    ctx.expect((g.rd('wMapGroup'), g.rd('wMapNumber')) == map_ids('BURNED_TOWER_B1F') and not in_slip(g), 'Celebi did not return the player')
    at(g, 'BURNED_TOWER_B1F', wall, 'right', hour=22, frames=500, until=lambda g: flag(g, E_PRES))
    ctx.expect(flag(g, E_PRES) and flag(g, 256 + 31) and counter(g, ADVC) == 3, 'the present\'s wall did not answer')
