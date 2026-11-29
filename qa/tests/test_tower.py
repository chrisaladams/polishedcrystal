"""The Rocket Conspiracy, the signal tower (docs/story-arcs-design.md section 7; ledger C10): the ladder on the Station's second floor opens once the
records are decided; Petrel, Proton and Ariana are met in person; Archer is faced and reacts to what became of the records (given, deleted, or left,
when Silver is there too); the lever shuts the signal; Lance then looks at the tanks. Played by input; the map, position and earlier Station flags are
placed directly (INJECTED)."""
from qa.framework import qa_test
from qa.gb import fixtures as F
from qa.gb.consts import C, map_ids
from qa.gb.sweep import set_facing
from qa.tests.test_slice0 import flag, setflag, counter, raise_counter, new_game, mash, objects_of

PROVENANCE = ('New Game by button input; the map, position and earlier Station flags (power, records) placed directly (injected); every conversation, the '
              'lever and the ladder are played by input')


def here(g):
    return (g.rd('wMapGroup'), g.rd('wMapNumber'))


def clean(g):
    return g.rd('wCinematicFlags') == 0 and g.rd('wScriptRunning') == 0 and g.rd('wStateFlags') & 0x80 == 0


def act(g, mapname, stand, d, until=lambda g: True, frames=2400):
    F.teleport(g, *map_ids(mapname), *stand, settle=120)
    set_facing(g, d)
    g.press('a', 4, 30)
    g.tick(40)
    mash(g, frames, until=lambda g: until(g) and g.rd('wScriptRunning') == 0)
    g.tick(60)


def visible(g, sprite_const):
    """Visible objects of a sprite (objects only exist within a few squares of the player: stand near them first)."""
    return [o for o in objects_of(g, sprite_const) if not o['invisible']]


def station(ctx, records):
    g = new_game(ctx)
    raise_counter(g, 0, 1)
    raise_counter(g, C['ADVC_STATION'], 3)
    setflag(g, C['ADVF_STATION_POWER'])
    if records:
        setflag(g, C[records])
    return g


@qa_test(suites=('general', 'regression', 'full'), covers=('story.tower',), backends=('pyboy',), provenance=PROVENANCE, timeout=1800)
def tower_ladder_executives_and_lever(ctx):
    """The ladder is shut until the records are decided; the three executives met in the tower leave once met; Archer is faced; the lever is guarded
    until then; the lever shuts the signal, raises the Station counter, sets the note and leaves nothing pending; Lance then opens what is left."""
    g = new_game(ctx)
    raise_counter(g, 0, 1)
    raise_counter(g, C['ADVC_STATION'], 2)
    setflag(g, C['ADVF_STATION_POWER'])
    act(g, 'ROCKET_STATION_2F', (27, 1), 'up', frames=300)
    ctx.expect(here(g) == map_ids('ROCKET_STATION_2F'), 'the ladder should be shut before the records are decided')
    raise_counter(g, C['ADVC_STATION'], 3)
    setflag(g, C['ADVF_RECORDS_GIVEN'])
    F.teleport(g, *map_ids('ROCKET_STATION_2F'), 27, 1, settle=120)
    set_facing(g, 'up')
    g.press('a', 4, 30)
    g.tick(120)
    ctx.expect(here(g) == map_ids('ROCKET_STATION_TOWER'), 'the ladder should lead to the tower once the records are decided (%r)' % (here(g),))
    # the lever is guarded until Archer has been faced
    act(g, 'ROCKET_STATION_TOWER', (14, 8), 'up', frames=600)
    ctx.expect(not flag(g, C['ADVF_SIGNAL_OFF']), 'the lever should be guarded before Archer has been faced')
    for name, stand, d, fl in (('Petrel', (7, 14), 'left', 'ADVF_TOWER_PETREL'), ('Proton', (21, 14), 'right', 'ADVF_TOWER_PROTON'),
                               ('Ariana', (14, 13), 'up', 'ADVF_TOWER_ARIANA')):
        act(g, 'ROCKET_STATION_TOWER', stand, d, until=lambda g, fl=fl: flag(g, C[fl]))
        ctx.expect(flag(g, C[fl]) and clean(g), '%s should be met and leave a clean state' % name)
    act(g, 'ROCKET_STATION_TOWER', (12, 10), 'up', until=lambda g: flag(g, C['ADVF_TOWER_ARCHER']))
    ctx.expect(flag(g, C['ADVF_TOWER_ARCHER']) and flag(g, C['ADVF_NOTE_TOWER']) and clean(g), 'Archer should be faced, completing the note')
    ctx.expect(not flag(g, C['ADVF_SILVER_STATION']), 'Silver is only here when the records were left')
    F.teleport(g, *map_ids('ROCKET_STATION_2F'), 9, 10, settle=60)
    F.teleport(g, *map_ids('ROCKET_STATION_TOWER'), 14, 12, settle=120)
    ctx.expect(len(visible(g, 'SPRITE_ARCHER')) == 0 and len(visible(g, 'SPRITE_PETREL')) == 0 and len(visible(g, 'SPRITE_ARIANA')) == 0, 'the executives who were met should be gone on return')
    act(g, 'ROCKET_STATION_TOWER', (14, 8), 'up', until=lambda g: flag(g, C['ADVF_SIGNAL_OFF']))
    ctx.expect(flag(g, C['ADVF_SIGNAL_OFF']) and flag(g, C['ADVF_NOTE_SIGNAL']) and counter(g, C['ADVC_STATION']) == 4, 'the lever should shut the signal')
    ctx.expect(clean(g), 'the signal left a scene or movement pending')
    # Lance, on the second floor
    F.teleport(g, *map_ids('ROCKET_STATION_TOWER'), 14, 16, settle=60)
    F.teleport(g, *map_ids('ROCKET_STATION_2F'), 9, 10, settle=120)
    ctx.expect(len(visible(g, 'SPRITE_LANCE')) == 1, 'Lance should be at the tanks once the signal is off')
    act(g, 'ROCKET_STATION_2F', (9, 10), 'down', until=lambda g: flag(g, C['ADVF_LANCE_STATION']))
    ctx.expect(flag(g, C['ADVF_LANCE_STATION']) and flag(g, C['ADVF_TANK_1']) and flag(g, C['ADVF_TANK_2']) and flag(g, C['ADVF_TANK_3']) and clean(g),
               'Lance should open what is left in the tanks')


@qa_test(suites=('general', 'regression', 'full'), covers=('story.tower',), backends=('pyboy',), provenance=PROVENANCE, timeout=1800)
def tower_archer_reacts_to_the_records(ctx):
    """Archer's scene differs by what the player did with the Station's records: Silver is in the tower only when they were left (and goes with Archer),
    and no scene leaves anything pending."""
    results = {}
    for records in ('ADVF_RECORDS_GIVEN', 'ADVF_RECORDS_DELETED', 'ADVF_RECORDS_LEFT'):
        g = station(ctx, records)
        F.teleport(g, *map_ids('ROCKET_STATION_TOWER'), 14, 12, settle=120)
        silver_there = len(visible(g, 'SPRITE_RIVAL')) == 1
        act(g, 'ROCKET_STATION_TOWER', (12, 10), 'up', until=lambda g: flag(g, C['ADVF_TOWER_ARCHER']))
        results[records] = (silver_there, flag(g, C['ADVF_SILVER_STATION']))
        ctx.expect(flag(g, C['ADVF_TOWER_ARCHER']) and clean(g), '%s: Archer should be faced with a clean end state' % records)
    ctx.note('records -> (Silver in the tower, Silver beat done): %r' % (results,))
    ctx.expect(results['ADVF_RECORDS_GIVEN'] == (False, False), 'given to Elm: no Silver')
    ctx.expect(results['ADVF_RECORDS_DELETED'] == (False, False), 'deleted: no Silver')
    ctx.expect(results['ADVF_RECORDS_LEFT'] == (True, True), 'left: Silver is there and has his beat')
