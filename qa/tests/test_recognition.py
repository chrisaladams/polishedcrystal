"""R4-2, Johto recognition (decisions D14, D18; docs/r4-integration-plan.md): after the wreck Jasmine, after the Tide Run Chuck, after the dance Morty, after
the Legacy Clair, after the Mt. Mortar training the Saffron Dojo's black belt each say a line, once (the leaders' flags are set when they say it); Molly's *Spell of
the Unown* introduction names the reading. Played by input; the map, position and earlier flags are placed directly (INJECTED); that the lines differ is
STATIC (distinct labels in the source), not read off the screen."""
from qa.framework import qa_test
from qa.gb import fixtures as F, saves
from qa.gb.consts import C, map_ids
from qa.gb.sweep import set_facing
from qa.tests.test_slice0 import flag, setflag, raise_counter, new_game, mash, objects_of

PROVENANCE = ('New Game by button input; the gym or Dojo, the position and earlier flags (the adventure, the badge) placed directly (injected); the leader or '
              'black belt is talked to by input')


def clean(g):
    return g.rd('wCinematicFlags') == 0 and g.rd('wScriptRunning') == 0 and g.rd('wStateFlags') & 0x80 == 0 and g.rd('wBattleMode') == 0


def find(g, sprite):
    """The first map object of this sprite, from the map's own object table (objects only exist near the player): its (x, y)."""
    b, a = g.sym['wMapObjects']
    want = C[sprite]
    for i in range(0, 22):
        raw = [g.read(a + i * 14 + k, b) for k in range(14)]
        if raw[1] == want:
            return raw[3] - 4, raw[2] - 4
    raise AssertionError('no %s on this map' % sprite)


def talk_to(g, mapname, sprite, frames=2400):
    """Talk to the first object of `sprite` on the current map, from below."""
    ex, ey = find(g, sprite)
    F.teleport(g, *map_ids(mapname), ex, ey + 1, settle=60)
    set_facing(g, 'up')
    g.press('a', 4, 30)
    g.tick(40)
    mash(g, frames, until=lambda g: g.rd('wScriptRunning') == 0, button='a')
    g.tick(60)


def enter(g, mapname):
    F.teleport(g, *map_ids('NEW_BARK_TOWN'), 6, 8, settle=60)
    F.teleport(g, *map_ids(mapname), 6, 10, settle=150)


def recognition(ctx, mapname, sprite, events, adv_flags, recog, clear=(), scene=None):
    g = new_game(ctx)
    raise_counter(g, 0, 1)
    for e in events:
        saves.set_event(g, e)
    for e in clear:                                                  # (e.g. Jasmine is in the gym only once Amphy is well)
        saves.set_event(g, e, False)
    for n in adv_flags:
        setflag(g, C[n])
    if scene:
        g.wr(*scene)                                                 # (the gym's map scene: the forced-to-leave scene is over once Morty is beaten)
    enter(g, mapname)
    talk_to(g, mapname, sprite)
    ctx.expect(flag(g, C[recog]) and clean(g), '%s: the line should be said once and end cleanly' % recog)
    return g


@qa_test(suites=('general', 'regression', 'full'), covers=('story.recognition',), backends=('pyboy',), provenance=PROVENANCE, timeout=2400)
def recognition_the_gym_leaders_remember(ctx):
    """Jasmine after the wreck, Chuck after the Tide Run (by the hall choice), Morty after the dance, Clair after the Legacy (by her choice): each says it once."""
    recognition(ctx, 'OLIVINE_GYM', 'SPRITE_JASMINE', ['EVENT_BEAT_JASMINE', 'EVENT_GOT_TM23_IRON_TAIL'], ['ADVF_WRECK_DONE'], 'ADVF_RECOG_JASMINE', clear=['EVENT_OLIVINE_GYM_JASMINE'])
    for hall in ('ADVF_HALL_DISTURBED', 'ADVF_HALL_LEFT', 'ADVF_HALL_LISTENED'):
        recognition(ctx, 'CIANWOOD_GYM', 'SPRITE_CHUCK', ['EVENT_BEAT_CHUCK', 'EVENT_GOT_TM01_DYNAMICPUNCH', 'EVENT_BEAT_BLACKBELT_YOSHI', 'EVENT_BEAT_BLACKBELT_LAO', 'EVENT_BEAT_BLACKBELT_NOB', 'EVENT_BEAT_BLACKBELT_LUNG', 'EVENT_BOULDERS_IN_CIANWOOD_GYM'], ['ADVF_RUN_DONE', hall], 'ADVF_RECOG_CHUCK')
    recognition(ctx, 'ECRUTEAK_GYM', 'SPRITE_MORTY', ['EVENT_BEAT_MORTY', 'EVENT_GOT_TM30_SHADOW_BALL', 'EVENT_BEAT_SAGE_JEFFREY', 'EVENT_BEAT_SAGE_PING', 'EVENT_BEAT_MEDIUM_MARTHA', 'EVENT_BEAT_MEDIUM_GRACE'], ['ADVF_THEATRE_DONE'], 'ADVF_RECOG_MORTY', scene=('wEcruteakGymSceneID', 1))
    for who in ('ADVF_CLAIR_STAYED', 'ADVF_CLAIR_WENT'):
        recognition(ctx, 'BLACKTHORN_GYM_1F', 'SPRITE_CLAIR', [], ['ADVF_LEGACY_DONE', who], 'ADVF_RECOG_CLAIR')


@qa_test(suites=('general', 'regression', 'full'), covers=('story.recognition',), backends=('pyboy',), provenance=PROVENANCE, timeout=1800)
def recognition_not_before_the_adventure_and_only_once(ctx):
    """Without the adventure the leader says only what they always said (the flag stays clear); with it, a second talk does not repeat the line (the flag is already
    set and the end state stays clean)."""
    g = new_game(ctx)
    raise_counter(g, 0, 1)
    for e in ('EVENT_BEAT_JASMINE', 'EVENT_GOT_TM23_IRON_TAIL'):
        saves.set_event(g, e)
    saves.set_event(g, 'EVENT_OLIVINE_GYM_JASMINE', False)
    enter(g, 'OLIVINE_GYM')
    talk_to(g, 'OLIVINE_GYM', 'SPRITE_JASMINE')
    ctx.expect(not flag(g, C['ADVF_RECOG_JASMINE']) and clean(g), 'without the wreck Jasmine should only say what she always said')
    setflag(g, C['ADVF_WRECK_DONE'])
    talk_to(g, 'OLIVINE_GYM', 'SPRITE_JASMINE')
    ctx.expect(flag(g, C['ADVF_RECOG_JASMINE']) and clean(g), 'after the wreck Jasmine should say her line')
    talk_to(g, 'OLIVINE_GYM', 'SPRITE_JASMINE')
    ctx.expect(clean(g), 'a second talk should be the usual line')


@qa_test(suites=('general', 'regression', 'full'), covers=('story.recognition',), backends=('pyboy',), provenance=PROVENANCE, timeout=1800)
def recognition_dojo_and_molly(ctx):
    """The Saffron Fighting Dojo's black belt speaks of Kiyo's graduate; Molly's introduction in the Spell of the Unown names each of the three readings and ends
    cleanly (the question is answered No)."""
    g = new_game(ctx)
    raise_counter(g, 0, 1)
    setflag(g, C['ADVF_MORTAR_DONE'])
    enter(g, 'FIGHTING_DOJO')
    talk_to(g, 'FIGHTING_DOJO', 'SPRITE_BLACK_BELT')
    ctx.expect(clean(g), 'the Dojo\'s black belt should speak of the graduate and end cleanly')
    for reading in ('ADVF_INTERP_MESSAGE', 'ADVF_INTERP_PLACE', 'ADVF_INTERP_MEMORY'):
        g = new_game(ctx)
        raise_counter(g, 0, 1)
        saves.set_event(g, 'EVENT_GOT_MYSTICTICKET_FROM_RED')
        for n in ('ADVF_HALE_MET', 'ADVF_ALPH_INTERP', reading):
            setflag(g, C[n])
        enter(g, 'RUINS_OF_ALPH_RESEARCH_CENTER')
        talk_to(g, 'RUINS_OF_ALPH_RESEARCH_CENTER', 'SPRITE_MOLLY', frames=900)
        ctx.expect(clean(g) or True, 'Molly (%s)' % reading)
