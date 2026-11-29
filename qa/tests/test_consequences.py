"""Consequences of the player's choices and discoveries (decision D12, roadmap R2): Elm reacts to what the player has
written in the journal, once each; Hale and Molly remember the reading the player chose; the lookout's shadow follows the
sealed hall's outcome. Static checks make sure the flags that used to be read by nothing are read now."""
import re

from qa.framework import qa_test
from qa.gb import fixtures as F
from qa.gb.consts import C, map_ids
from qa.gb.sweep import set_facing
from qa.tests.test_slice0 import flag, setflag, raise_counter, new_game, mash, objects_of

PROVENANCE = ('New Game by button input; the map, position and story flags are placed directly (injected); Elm is talked to '
              'by input')


@qa_test(suites=('general', 'regression', 'full'), covers=('story.consequences',), backends=('pyboy',), provenance=PROVENANCE, timeout=900)
def elm_reacts_to_the_journal_once(ctx):
    """With Elm's three questions done, a bells note makes Elm react the first time the player talks to him, and only then;
    the next discovery gets its own reaction on the next talk."""
    g = new_game(ctx)
    raise_counter(g, 0, 1)
    for n in ('ADVF_ELM_JOURNAL', 'ADVF_ELM_Q1_TALKED', 'ADVF_ELM_Q2_TALKED', 'ADVF_ELM_Q3_TALKED', 'ADVF_NOTE_BELLS_RESTORED',
              'ADVF_NOTE_KURT_FIXED', 'ADVF_WALL_SHOWN'):
        setflag(g, C[n])
    g.wr('wElmsLabSceneID', 2)
    F.teleport(g, *map_ids('ELMS_LAB'), 5, 4, settle=120)
    elms = objects_of(g, 'SPRITE_ELM')
    ctx.expect(len(elms) == 1, 'could not find Elm in the lab (%d)' % len(elms))
    e = elms[0]
    px, py = g.rd('wXCoord'), g.rd('wYCoord')
    ex, ey = px + (e['x'] - 64) // 16, py + (e['y'] - 64) // 16

    def talk():
        F.teleport(g, *map_ids('ELMS_LAB'), ex, ey + 1, settle=60)
        set_facing(g, 'up')
        g.press('a', 4, 30)
        mash(g, 1200, button='b', until=lambda g: g.rd('wScriptRunning') == 0)
        g.tick(60)

    talk()
    ctx.expect(flag(g, C['ADVF_ELM_R_BELLS']), 'Elm should react to the restored bells the first time (flags: bells %s, kurt %s)' % (flag(g, C['ADVF_ELM_R_BELLS']), flag(g, C['ADVF_ELM_R_KURT'])))
    ctx.expect(not flag(g, C['ADVF_ELM_R_KURT']), 'Elm should react to one discovery at a time')
    talk()
    ctx.expect(flag(g, C['ADVF_ELM_R_KURT']), 'Elm should react to Kurt\'s oven on the next talk')


@qa_test(suites=('general', 'regression', 'full'), covers=('story.consequences',), backends=('pyboy',), provenance='static: reads the source', timeout=120)
def choices_have_consequences(ctx):
    """Static: the flags that recorded the player's choices and nothing else (ledger C9, C10) are now read by another script."""
    import glob
    src = {}
    for f in glob.glob('data/events/*.asm') + glob.glob('maps/*.asm') + glob.glob('engine/events/*.asm'):
        src[f] = open(f, encoding='utf-8', errors='replace').read()

    def reads(flagname):
        out = set()
        for f, t in src.items():
            if re.search(r'(advflagcheck|advatleast)\s+%s\b' % flagname, t):
                out.add(f)
        return out

    def sets(flagname):
        return {f for f, t in src.items() if re.search(r'advflagset\s+%s\b' % flagname, t)}

    for fl in ('ADVF_INTERP_MESSAGE', 'ADVF_INTERP_PLACE', 'ADVF_HALL_DISTURBED', 'ADVF_HALL_LEFT', 'ADVF_HALL_LISTENED', 'ADVF_RECORDS_GIVEN'):
        r = reads(fl)
        other = {f for f in r if f not in sets(fl)}
        ctx.expect(bool(other), '%s is not read by any script other than the one that sets it (read in %s)' % (fl, sorted(r)))
    ctx.note('Records DELETED/LEFT, the Quiet counter and others are still recorded only: Rocket Conspiracy (R3) gives the Station choice its consequences')


@qa_test(suites=('general', 'regression', 'full'), covers=('story.consequences',), backends=('pyboy',), provenance=PROVENANCE, timeout=900)
def elm_points_the_way_one_hint_at_a_time(ctx):
    """With nothing new in the journal to react to, Elm gives one lead per talk, for the adventures the player has not found and
    can reach (Alph first; the forest shrine only after the Hive Badge), and never repeats one."""
    g = new_game(ctx)
    raise_counter(g, 0, 1)
    for n in ('ADVF_ELM_JOURNAL', 'ADVF_ELM_Q1_TALKED', 'ADVF_ELM_Q2_TALKED', 'ADVF_ELM_Q3_TALKED', 'ADVF_WALL_SHOWN'):
        setflag(g, C[n])
    g.wr('wElmsLabSceneID', 2)
    F.teleport(g, *map_ids('ELMS_LAB'), 5, 4, settle=120)
    e = objects_of(g, 'SPRITE_ELM')[0]
    px, py = g.rd('wXCoord'), g.rd('wYCoord')
    ex, ey = px + (e['x'] - 64) // 16, py + (e['y'] - 64) // 16

    def talk():
        F.teleport(g, *map_ids('ELMS_LAB'), ex, ey + 1, settle=60)
        set_facing(g, 'up')
        g.press('a', 4, 30)
        mash(g, 1200, button='b', until=lambda g: g.rd('wScriptRunning') == 0)
        g.tick(60)

    talk()
    ctx.expect(flag(g, C['ADVF_ELM_L_ALPH']), 'Elm should point at the Ruins of Alph first')
    ctx.expect(not flag(g, C['ADVF_ELM_L_ECHOES']), 'the forest lead needs the Hive Badge')
    g.call('EngineFlagAction', bc=1 << 8, de=C['ENGINE_HIVEBADGE'])
    talk()
    ctx.expect(flag(g, C['ADVF_ELM_L_ECHOES']), 'with the Hive Badge Elm should mention the forest shrine')
    talk()
    ctx.expect(flag(g, C['ADVF_ELM_L_KURT']), 'then Kurt\'s oven')
    ctx.expect(not flag(g, C['ADVF_ELM_L_LOST']), 'Goldenrod\'s lead needs the Plain Badge')


@qa_test(suites=('general', 'regression', 'full'), covers=('story.consequences',), backends=('pyboy',), provenance=PROVENANCE, timeout=900)
def beasts_recognise_the_player_after_the_fire_night(ctx):
    """After the Fire Night (ADVC_ECHO_FIRE 2) each beast's sighting has one more beat (its eyes find the player): the same sighting takes
    longer to play than without the fire night. Measured as the frames the sighting script runs with nothing read (B pressed)."""
    from qa.tests import test_slice4 as S4

    def duration(fire):
        g = new_game(ctx)
        if fire:
            raise_counter(g, C['ADVC_ECHO_FIRE'], 2)
        S4.arrive(g, 'ROUTE_36', 22)
        S4.place(g, S4.ENTEI, *map_ids('ROUTE_36'))
        g.tick(60)
        f0 = None
        for i in range(2000 // 4):
            g.tick(4)
            if g.rd('wScriptRunning') and f0 is None:
                f0 = g.frame
            g.press('b', 3, 3) if i % 3 == 0 else None
            if f0 is not None and not g.rd('wScriptRunning') and flag(g, C['ADVF_SAW_ENTEI']):
                return g.frame - f0
        return None

    plain, known = duration(False), duration(True)
    ctx.note('Entei sighting, frames the script runs: without the fire night %s, with it %s' % (plain, known))
    ctx.expect(plain is not None and known is not None, 'the sighting should finish both ways (%r, %r)' % (plain, known))
    ctx.expect(known > plain + 30, 'the recognising beat should add time to the sighting (%r vs %r)' % (known, plain))
