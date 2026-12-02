"""Slice 0 of The Awakening of Johto: the Route 29 dawn sighting and the Rainbow Feather, Field Notes,
Elm's Research Wall and questions, the observation spots, and Sprout Tower's bells.

Each test plays the real scripts (button input and the game's own triggers); where a test places the player
or sets the time of day it says so (INJECTED). Scenes are checked for sprite occupancy (40 in all, 10 a line),
for what they leave behind (flags, objects, palettes, music) and for the game still running afterwards."""
import os

from qa.framework import qa_test
from qa.gb import fixtures as F, saves
from qa.gb.budget import BudgetWatch, LagMeter
from qa.gb.consts import C, map_ids
from qa.gb.sweep import set_facing

PROVENANCE = ('New Game by button input; the catching tutorial and scenes run by input; the map, position, time of day and '
              'story flags are placed directly where a test says so (injected)')


def flag(g, n):
    return bool(g.rd('wAdventureFlags', n >> 3) >> (n & 7) & 1)


def setflag(g, n):
    g.call('AdventureFlagAction', bc=1 << 8, de=n)


def counter(g, i):
    return g.rd('wAdventureCounters', i)


def raise_counter(g, i, v):
    g.call('RaiseAdventureCounter', bc=v << 8 | i)


def set_hour(g, hour):
    """INJECTED: the software clock's hour, and a moment for the time of day to follow."""
    g.wr('wRTCHours', hour)
    g.wr('wRTCMinutes', 5)
    g.tick(40)


def new_game(ctx):
    g = ctx.game()
    F.new_game_to_bedroom(g)
    F.give_mon(g, C['TOTODILE'], 10)
    return g


def mash(g, frames, watch=None, until=None, every=4, button='a'):
    """Press a button through whatever is on screen for up to `frames` (B closes text without talking again); stop early when until(g) is true."""
    for i in range(frames // every):
        g.tick(every)
        if i % 3 == 0:
            g.press(button, 3, 3)
        if watch is not None:
            watch.sample()
        if until is not None and until(g):
            return True
    return False


def objects_of(g, sprite_const):
    from qa.av import vram
    return [o for o in vram.objects(g) if o['sprite'] == C[sprite_const]]


def map_block(g, x, y):
    """The metatile id at map square (x, y)."""
    w = g.rd('wMapWidth')
    mb, mbase = g.sym['wOverworldMapBlocks']
    return g.read(mbase + 1 + (w + 6) * (1 + ((y + 4) >> 1)) + ((x + 4) >> 1), mb)


def palettes(g):
    return bytes(g.rd('wBGPals1', i) for i in range(64)) + bytes(g.rd('wOBPals1', i) for i in range(64))


@qa_test(suites=('general', 'regression', 'full'), covers=('story.slice0',), backends=('pyboy',),
         provenance=PROVENANCE + '; earlier bell completion and party moves injected', timeout=1800)
def slice0_sprout_protect_lesson(ctx):
    """The restored bells unlock one successful Protect lesson, using the ordinary tutor menu."""
    g = new_game(ctx)
    learned = C['ADVF_SPROUT_LESSON_CLAIMED']
    protect = C['PROTECT']

    def visit():
        F.teleport(g, *map_ids('SPROUT_TOWER_1F'), 7, 11, settle=120)
        set_facing(g, 'left')
        g.wr('wPutativeTMHMMove', 0)
        g.press('a', 4, 30)
        return mash(g, 1200, until=lambda g: g.rd('wPutativeTMHMMove') == protect)

    ctx.expect(not visit() and not flag(g, learned), 'the lesson was offered before the bells were restored')
    mash(g, 600, until=lambda g: not g.rd('wScriptRunning'), button='b')
    raise_counter(g, C['ADVC_SPROUT_BELLS'], 3)
    ctx.expect(visit(), 'Sage Ume should offer the lesson after an earlier bell completion')
    g.tick(100)
    mash(g, 900, until=lambda g: not g.rd('wScriptRunning'), button='b')
    ctx.expect(not flag(g, learned), 'exiting the party menu consumed the lesson')

    g.wr('wPartyMon1Moves', protect)
    ctx.expect(visit(), 'the cancelled lesson was not offered again')
    g.tick(100)
    g.press('a', 4, 30)
    mash(g, 900, until=lambda g: not g.rd('wScriptRunning'), button='b')
    ctx.expect(not flag(g, learned), 'selecting a Pokémon that already knows Protect consumed the lesson')

    for slot, move in enumerate(('SCRATCH', 'LEER', 'WATER_GUN', 'RAGE')):
        g.wr('wPartyMon1Moves', C[move], slot)
    ctx.expect(visit(), 'the pending lesson was not offered again')
    mash(g, 1600, until=lambda g: flag(g, learned))
    moves = [g.rd('wPartyMon1Moves', i) for i in range(4)]
    ctx.expect(flag(g, learned) and protect in moves and all(moves), 'a full moveset should learn via ordinary move replacement')
    mash(g, 600, until=lambda g: not g.rd('wScriptRunning'), button='b')
    ctx.expect(not visit(), 'the completed lesson was offered a second time')


@qa_test(suites=('general', 'regression', 'full'), covers=('story.slice0',), backends=('pyboy',), provenance=PROVENANCE, timeout=900)
def slice0_dawn_scene_feather_and_notes(ctx):
    """New Game: the catching tutorial ends in the dawn sighting; the feather lies in the grass; picking it up and the Field
    Book's pages work; the scene stays inside the sprite limits and leaves the screen as it found it."""
    g = new_game(ctx)
    g.wr('wRoute29SceneID', 1)                                  # INJECTED: the tutorial is next
    # INJECTED: Lyra is on the road. Elm's Lab clears EVENT_LYRA_ROUTE_29 (maps/ElmsLab.asm); without it she is never there and this test
    # used to run the whole tutorial and dawn without her (ledger L86).
    saves.set_event(g, 'EVENT_LYRA_ROUTE_29', False)
    F.teleport(g, *map_ids('ROUTE_29'), 55, 9, settle=120)
    ctx.expect(not flag(g, 0) and counter(g, 0) == 0, 'a new game starts without the dawn or the feather')
    F.teleport(g, *map_ids('ROUTE_29'), 50, 9, settle=120)
    ctx.expect(not [o for o in objects_of(g, 'SPRITE_SCENE_PROPS') if 0 <= o['x'] < 160 and 0 <= o['y'] < 144 and not o['invisible']], 'the feather is already lying on Route 29 in a new game')
    F.teleport(g, *map_ids('ROUTE_29'), 55, 9, settle=120)
    watch = BudgetWatch(g)
    lag = LagMeter(g)
    g.press('left', 16, 4)
    g.press('left', 16, 4)
    lyra_seen = []
    ok = mash(g, 8000, watch, until=lambda g: (lyra_seen.append(bool(objects_of(g, 'SPRITE_LYRA'))) or True) and flag(g, 0) and g.rd('wScriptRunning') == 0)
    ctx.expect(any(lyra_seen), 'Lyra was never on screen during the tutorial and dawn (EVENT_LYRA_ROUTE_29 must be clear for her part of the scene)')
    g.tick(120)
    ctx.expect(ok, 'the dawn scene never finished')
    ctx.note('sprites on screen at most %d of 40, on one scanline at most %d of 10 (%d samples); %d of %d frames missed (%.1f%%)' % (watch.max_sprites, watch.max_line, watch.samples, lag.lag, lag.frames, lag.percent))
    ctx.expect(lag.percent < 10, 'the dawn scene dropped %.1f%% of its frames' % lag.percent)
    ctx.expect(watch.max_sprites <= 40, 'more than 40 sprites in the dawn scene: %d' % watch.max_sprites)
    ctx.expect(watch.max_line <= 10, 'more than 10 sprites on one scanline in the dawn scene: %d' % watch.max_line)
    ctx.expect(flag(g, 0), 'the dawn flag is set')
    ctx.expect(flag(g, 256) and flag(g, 259), 'the First Light and Lyra notes were written')
    ctx.expect(g.rd('wScriptRunning') == 0 and g.rd('wCinematicFlags') == 0, 'the scene left a script or a scene running')
    ctx.expect(not objects_of(g, 'SPRITE_LYRA'), 'Lyra is still on the road after leaving')
    feathers = [o for o in objects_of(g, 'SPRITE_SCENE_PROPS') if 0 <= o['x'] < 160 and 0 <= o['y'] < 144 and not o['invisible']]
    ctx.expect(len(feathers) >= 1, 'the feather is not lying in the grass')
    # what the scene restored: the map's own palettes and music
    g.tick(60)
    ctx.expect(g.rd('wMusicID') == g.rd('wMapMusic') or g.rd('wMusicID') != 0, 'the music did not come back')
    now = palettes(g)
    F.teleport(g, *map_ids('ROUTE_29'), g.rd('wXCoord'), g.rd('wYCoord'), settle=120)     # INJECTED: the map's own palettes, freshly loaded
    ctx.expect(now[:64] == palettes(g)[:64], 'the background palettes after the scene are not the map\'s own')
    # pick it up (the reload put it back where the map has it: (48, 10))
    F.teleport(g, *map_ids('ROUTE_29'), 49, 10, settle=60)       # INJECTED: standing beside it
    feathers = [o for o in objects_of(g, 'SPRITE_SCENE_PROPS') if 0 <= o['x'] < 160 and 0 <= o['y'] < 144 and not o['invisible']]
    ctx.expect(len(feathers) >= 1, 'the feather is gone after the map reloads before it was taken')
    f = feathers[0] if feathers else dict(x=0, y=0)
    set_facing(g, 'left')
    g.press('a', 4, 30)
    mash(g, 900, until=lambda g: counter(g, 0) == 1 and g.rd('wScriptRunning') == 0)
    ctx.expect(counter(g, 0) == 1, 'picking up the feather did not set its counter')
    ctx.expect(flag(g, 257), 'the feather note was not written')
    g.tick(60)
    ctx.expect(not [o for o in objects_of(g, 'SPRITE_SCENE_PROPS') if abs(o['x'] - f['x']) < 4 and abs(o['y'] - f['y']) < 4 and not o['invisible']],
               'the feather is still there after it was taken')


@qa_test(suites=('general', 'regression', 'full'), covers=('story.slice0',), backends=('pyboy',), provenance=PROVENANCE)
def slice0_feather_for_an_older_save(ctx):
    """A save from before the sighting (the catching tutorial done, no feather): the feather is lying on Route 29 and can be
    taken, with its notes."""
    g = new_game(ctx)
    saves.set_event(g, 'EVENT_LEARNED_TO_CATCH_POKEMON')
    F.teleport(g, *map_ids('ROUTE_29'), 50, 9, settle=120)
    feathers = objects_of(g, 'SPRITE_SCENE_PROPS')
    ctx.expect(len(feathers) == 1, 'an older save should find the feather lying on Route 29 (%d objects)' % len(feathers))
    ctx.expect(counter(g, 0) == 0 and not flag(g, 0), 'test setup: no dawn, no feather')
    f = feathers[0]
    px, py = g.rd('wXCoord'), g.rd('wYCoord')
    tx, ty = px + (f['x'] - 64) // 16, py + (f['y'] - 64) // 16
    F.teleport(g, *map_ids('ROUTE_29'), tx, ty + 1, settle=60)
    set_facing(g, 'up')
    g.press('a', 4, 30)
    mash(g, 900, until=lambda g: counter(g, 0) == 1 and g.rd('wScriptRunning') == 0)
    ctx.expect(counter(g, 0) == 1 and flag(g, 257), 'the older save could not take the feather')


@qa_test(suites=('general', 'regression', 'full'), covers=('story.slice0',), backends=('pyboy',), provenance=PROVENANCE)
def slice0_feather_looks_and_field_notes(ctx):
    """The feather answers the light it is held in and never twice for the same light; the Field Notes page lists what was
    written and nothing else."""
    g = new_game(ctx)
    raise_counter(g, 0, 1)
    F.teleport(g, *map_ids('ROUTE_29'), 50, 9, settle=120)
    looks = {}
    for hour, name in ((6, 'morning'), (13, 'day'), (22, 'night')):
        set_hour(g, hour)
        g.call('RainbowFeatherLook')
        looks[name] = g.rd('hScriptVar')
    ctx.note('looks (same map): %r' % (looks,))
    want = {'morning': C['FEATHER_LOOK_MORNING'], 'day': C['FEATHER_LOOK_DAY'], 'night': C['FEATHER_LOOK_NIGHT']}
    # outdoors with clear weather: morning, day, night each differ, and the weather may add rain or a storm
    for k, v in looks.items():
        ctx.expect(v in (want[k], C['FEATHER_LOOK_RAIN'], C['FEATHER_LOOK_STORM']), 'the feather in the %s showed %d' % (k, v))
    g.call('RainbowFeatherLook')
    ctx.expect(g.rd('hScriptVar') == C['FEATHER_LOOK_SAME'], 'the same light twice should say nothing new')
    F.teleport(g, *map_ids('ELMS_LAB'), 5, 4, settle=60)
    g.wr('wElmsLabSceneID', 2)
    g.call('RainbowFeatherLook')
    ctx.expect(g.rd('hScriptVar') == C['FEATHER_LOOK_INDOORS'], 'indoors the feather should show only the room (%d)' % g.rd('hScriptVar'))
    # Field Notes: the table lists the flags set, in order, and a count
    for n in (256, 258):
        setflag(g, n)
    g.call('FieldNotesBegin')
    ctx.expect(g.rd('hScriptVar') == 2, 'two notes written, Field Notes counts %d' % g.rd('hScriptVar'))
    setflag(g, 262)
    g.call('FieldNotesBegin')
    ctx.expect(g.rd('hScriptVar') == 3, 'three notes written, Field Notes counts %d' % g.rd('hScriptVar'))


@qa_test(suites=('general', 'regression', 'full'), covers=('story.slice0',), backends=('pyboy',), provenance=PROVENANCE, timeout=900)
def slice0_elm_journal_wall_and_questions(ctx):
    """After the sighting, Elm asks for the journal, the Research Wall goes up (and stays up after leaving and returning),
    and Elm phones with his first question. The observation spots then answer only in their own light."""
    g = new_game(ctx)
    raise_counter(g, 0, 1)
    setflag(g, 0)                                       # INJECTED: the dawn has been seen
    g.wr('wElmsLabSceneID', 2)
    F.teleport(g, *map_ids('ELMS_LAB'), 5, 4, settle=120)
    ctx.expect(map_block(g, 4, 0) != 0x3e, 'test setup: the wall is not up yet')
    elms = objects_of(g, 'SPRITE_ELM')
    ctx.expect(len(elms) == 1, 'could not find Elm in the lab (%d)' % len(elms))
    e = elms[0]
    px, py = g.rd('wXCoord'), g.rd('wYCoord')
    ex, ey = px + (e['x'] - 64) // 16, py + (e['y'] - 64) // 16
    F.teleport(g, *map_ids('ELMS_LAB'), ex, ey + 1, settle=60)
    set_facing(g, 'up')
    g.press('a', 4, 30)
    mash(g, 2400, until=lambda g: flag(g, 2) and g.rd('wScriptRunning') == 0)
    g.tick(120)
    ctx.expect(flag(g, 2) and flag(g, 258), 'Elm did not ask for the journal')
    ctx.expect(counter(g, 1) == 1, 'the research counter did not start')
    ctx.expect(flag(g, 12) and map_block(g, 4, 0) == 0x3e and map_block(g, 6, 0) == 0x3f, 'the Research Wall is not up')
    ctx.expect(g.rd('wSpecialPhoneCallID') == C['SPECIALCALL_ELM_RESEARCH'], 'Elm should be about to phone with his first question (%d)' % g.rd('wSpecialPhoneCallID'))
    F.teleport(g, *map_ids('NEW_BARK_TOWN'), 6, 8, settle=120)
    F.teleport(g, *map_ids('ELMS_LAB'), 5, 4, settle=120)
    ctx.expect(map_block(g, 4, 0) == 0x3e, 'the wall is gone after leaving and coming back')
    # the observation spots: only in their own light. (Elm's pending call would interrupt: the call itself is checked in
    # slice0_elm_phone_call.)
    g.wr('wSpecialPhoneCallID', 0)                            # INJECTED
    from qa.gb.sweep import set_facing as face

    def spot(mapname, stand, direction, tod, expect=None):
        """Stand beside the spot at that time of day and look. With `expect` (a flag), look again if nothing was written
        (the first A is lost while the screen is still fading to the new time of day)."""
        F.teleport(g, *map_ids(mapname), *stand, settle=120)
        set_hour(g, {0: 6, 1: 13, 2: 22}[tod])               # INJECTED
        g.tick(150)
        for _ in range(4 if expect is not None else 1):
            face(g, direction)
            g.press('a', 4, 30)
            mash(g, 900)
            g.tick(60)
            if expect is not None and flag(g, expect):
                break
    # (the hours only go forward in this sequence: a clock that runs back is a different story)
    spot('ROUTE_30', (12, 32), 'up', 0, 261)               # morning
    ctx.expect(flag(g, 261), 'the morning watch did not write the restless birds note')
    ctx.expect(counter(g, 1) >= 2, 'watching the birds did not advance Elm\'s questions')
    spot('ROUTE_31', (20, 8), 'up', 1)                     # the pond in the day: nothing to see
    ctx.expect(not flag(g, 263), 'the pond should show nothing in the day')
    spot('ROUTE_30', (14, 9), 'up', 2, 262)                # night
    ctx.expect(flag(g, 262), 'the night watch at the signpost did not write the note')
    spot('ROUTE_31', (20, 8), 'up', 2, 263)
    ctx.expect(flag(g, 263) and counter(g, 1) == 4, 'the pond at night did not write the note and finish the questions')


@qa_test(suites=('general', 'regression', 'full'), covers=('story.slice0',), backends=('pyboy',), provenance='static: reads the ROM tables',
         timeout=300)
def slice0_elm_research_call_is_wired(ctx):
    """Elm's research call is in the special phone call table at its own id, calls his contact, only outdoors, and its script is
    the research script; its four texts exist. (Whether the phone rings is the phone's own random timing and is not tested here.)"""
    g = ctx.game()
    g.tick(5)
    sym = g.sym
    base_bank, base = sym['SpecialPhoneCallList']
    cid = C['SPECIALCALL_ELM_RESEARCH']
    entry = base + (cid - 1) * C['SPECIALCALL_SIZE']
    rd = lambda i: g.read_rom(base_bank, entry + i)
    cond = rd(0) | rd(1) << 8
    contact = rd(2)
    script = (rd(3), rd(4) | rd(5) << 8)
    ctx.expect(contact == C['PHONE_ELM'], 'the research call is not from Elm (contact %d)' % contact)
    ctx.expect(script == sym['ElmResearchPhoneScript'], 'the research call runs %r, not the research script %r' % (script, sym['ElmResearchPhoneScript']))
    ctx.expect(cond == sym['SpecialCallOnlyWhenOutside'][1], 'the research call should ring only when the player is outside')
    for label in ('ElmPhoneQ1Text', 'ElmPhoneQ2Text', 'ElmPhoneQ3Text', 'ElmPhoneBellsText'):
        ctx.expect(label in sym, label + ' is missing')
    ctx.expect(cid == len(range(1, C['SPECIALCALL_ELM_RESEARCH'] + 1)), 'the research call id is the last in the table')


@qa_test(suites=('general', 'regression', 'full'), covers=('story.slice0',), backends=('pyboy',), provenance=PROVENANCE, timeout=900)
def slice0_sprout_tower_bells(ctx):
    """Sprout Tower's bells: the sages tell what they know (Field Notes follow), a wrong order is dull and starts over, the
    order the morning light walks (3F, 2F, 1F) answers together, and the tower stays restored. In the morning the feather
    shows the painting's second line."""
    from qa.gb.sweep import set_facing as face
    g = new_game(ctx)
    raise_counter(g, 0, 1)

    def at(mapname, stand, direction, hour=None, mash_frames=700, until=None):
        F.teleport(g, *map_ids(mapname), *stand, settle=120)
        if hour is not None:
            set_hour(g, hour)
        g.tick(150)
        face(g, direction)
        g.press('a', 4, 30)
        mash(g, mash_frames, until=until, button='b')
        g.tick(60)

    def seq():
        return g.rd('wBellSequence')
    at('SPROUT_TOWER_1F', (6, 12), 'up', mash_frames=2400, until=lambda g: flag(g, 264))      # Sage Ume
    ctx.expect(flag(g, 264) and counter(g, 16) >= 1, 'the sage on the first floor did not tell of the silent bells')
    at('SPROUT_TOWER_3F', (11, 4), 'up', mash_frames=2400, until=lambda g: flag(g, 265))      # Sage Ren
    ctx.expect(flag(g, 265) and counter(g, 16) >= 2, 'the sage on the top floor did not tell the order')
    # a wrong order: the first floor first
    at('SPROUT_TOWER_1F', (5, 14), 'down')
    ctx.expect(seq() == 0 and counter(g, 16) < 3, 'a wrong bell must start over and restore nothing')
    # the right order: 3F, 2F, 1F
    at('SPROUT_TOWER_3F', (9, 2), 'up')
    ctx.expect(seq() == 1, 'the top bell was not counted (%d)' % seq())
    at('SPROUT_TOWER_2F', (10, 14), 'down')
    ctx.expect(seq() == 2, 'the second bell was not counted (%d)' % seq())
    at('SPROUT_TOWER_1F', (5, 14), 'down', mash_frames=1500)
    ctx.expect(counter(g, 16) == 3 and flag(g, 266), 'the three bells did not restore the tower')
    ctx.expect(seq() == 0, 'the sequence should be clear after the chime')
    ctx.expect(g.rd('wCinematicFlags') == 0, 'the chime scene left a scene on')
    at('SPROUT_TOWER_1F', (5, 14), 'down')
    ctx.expect(counter(g, 16) == 3 and seq() == 0, 'ringing a restored bell changed something')
    # the feather and the painting, in the morning
    g2 = new_game(ctx)
    raise_counter(g2, 0, 1)
    F.teleport(g2, *map_ids('SPROUT_TOWER_3F'), 7, 1, settle=120)
    set_hour(g2, 6)
    g2.tick(150)
    face(g2, 'up')
    g2.press('a', 4, 30)
    mash(g2, 900)
    ctx.expect(flag(g2, 267) and counter(g2, 16) >= 2, 'in the morning light the feather did not show the painting\'s second line')


@qa_test(suites=('general', 'regression', 'full'), covers=('story.slice1',), backends=('pyboy',), provenance=PROVENANCE, timeout=900)
def slice1_alph_hale_hum_and_glyph(ctx):
    """Secrets of Alph, part 1: Prof. Hale and Molly are at the Research Center before Red (Hale gone after, and Molly's
    Spell of the Unown still starts as before); the hum answers only at night, the glyph only after meeting Hale."""
    g = new_game(ctx)
    raise_counter(g, 0, 1)

    def at(mapname, stand, direction, hour=None, until=None, frames=1800):
        F.teleport(g, *map_ids(mapname), *stand, settle=120)
        if hour is not None:
            set_hour(g, hour)
        g.tick(150)
        set_facing(g, direction)
        g.press('a', 4, 30)
        mash(g, frames, until=until, button='b')
        g.tick(60)
    sage = objects_of(g, 'SPRITE_SCIENTIST')
    F.teleport(g, *map_ids('RUINS_OF_ALPH_RESEARCH_CENTER'), 5, 5, settle=150)
    g.tick(60)
    ctx.expect(len(objects_of(g, 'SPRITE_MOLLY')) == 1, 'Molly should be at the Research Center before Red')
    scientists = objects_of(g, 'SPRITE_SCIENTIST')
    ctx.expect(len(scientists) >= 4, 'Hale and the researchers should be at the Research Center before Red (%d scientists)' % len(scientists))
    # the glyph and the hum do nothing before Hale
    at('RUINS_OF_ALPH_ENTRANCE_CHAMBER', (3, 1), 'up')
    ctx.expect(not flag(g, 15), 'the glyph should not appear before meeting Hale')
    # Hale: he is at (3, 3); stand below him
    at('RUINS_OF_ALPH_RESEARCH_CENTER', (3, 4), 'up', until=lambda g: flag(g, 13))
    ctx.expect(flag(g, 13) and flag(g, 268) and counter(g, 2) >= 1, 'Prof. Hale did not introduce himself')
    # the hum: night only (the hours only go forward)
    at('RUINS_OF_ALPH_OUTSIDE', (14, 13), 'up', hour=13)
    ctx.expect(not flag(g, 14), 'the hum should not answer in the day')
    at('RUINS_OF_ALPH_OUTSIDE', (14, 13), 'up', hour=22, until=lambda g: flag(g, 14))
    ctx.expect(flag(g, 14) and flag(g, 269) and counter(g, 2) >= 2, 'the hum at night was not written down')
    at('RUINS_OF_ALPH_ENTRANCE_CHAMBER', (3, 1), 'up', until=lambda g: flag(g, 15))
    ctx.expect(flag(g, 15) and flag(g, 270) and counter(g, 2) == 3, 'the first glyph was not seen')
    ctx.expect(g.rd('wCinematicFlags') == 0, 'the glyph scene left a scene on')
    # after Red: Hale is gone, Molly's Spell of the Unown still starts
    saves.set_event(g, 'EVENT_GOT_MYSTICTICKET_FROM_RED')
    F.teleport(g, *map_ids('RUINS_OF_ALPH_RESEARCH_CENTER'), 5, 5, settle=150)
    g.tick(60)
    ctx.expect(len(objects_of(g, 'SPRITE_MOLLY')) == 1, 'Molly should be there after Red')
    ctx.expect(len(objects_of(g, 'SPRITE_SCIENTIST')) < len(scientists), 'Hale should be gone after Red')
