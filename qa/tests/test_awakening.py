"""R4-1, the Awakening's conclusion (decision D16; docs/r4-integration-plan.md): the vigil remembers the newer adventures in three chords and ends cleanly; the
Album's concluded pages are counted; Elm presents the Album once after the vigil and his reaction to it, and nothing is required or ends play. Played by input;
the map, position, hour and earlier flags are placed directly (INJECTED)."""
from qa.framework import qa_test
from qa.gb import fixtures as F
from qa.gb.consts import C, map_ids
from qa.gb.sweep import set_facing
from qa.tests.test_slice0 import flag, setflag, raise_counter, new_game, mash, set_hour, objects_of

PROVENANCE = ('New Game by button input; the map, position, hour and earlier flags placed directly (injected); the vigil and Elm\'s presentation are played by input')


def clean(g):
    return g.rd('wCinematicFlags') == 0 and g.rd('wScriptRunning') == 0 and g.rd('wStateFlags') & 0x80 == 0 and g.rd('wBattleMode') == 0


@qa_test(suites=('general', 'regression', 'full'), covers=('story.awakening',), backends=('pyboy',), provenance=PROVENANCE, timeout=600)
def awakening_counts_the_concluded_pages(ctx):
    """The count is the number of Album pages whose conclusion has been reached; a page with no conclusion does not count; the presentation's own page counts too."""
    g = new_game(ctx)
    g.call('AwakeningCount')
    ctx.expect(g.rd('hScriptVar') == 0, 'a new game has concluded no page (%d)' % g.rd('hScriptVar'))
    for n in ('ADVF_NOTE_KURT_FIXED', 'ADVF_NOTE_LUGIA_PASSES', 'ADVF_NOTE_LEGACY_DONE'):
        setflag(g, C[n])
    g.call('AwakeningCount')
    ctx.expect(g.rd('hScriptVar') == 3, 'three concluded pages should count three (%d)' % g.rd('hScriptVar'))
    for n in ('ADVF_PARK_DONE', 'ADVF_WRECK_DONE', 'ADVF_NOTE_AWAKENING'):
        setflag(g, C[n])
    g.call('AwakeningCount')
    ctx.expect(g.rd('hScriptVar') == 6, 'six concluded pages should count six (%d)' % g.rd('hScriptVar'))
    setflag(g, C['ADVF_NOTE_STATION_FOUND'])                       # a note with no page conclusion: not counted
    g.call('AwakeningCount')
    ctx.expect(g.rd('hScriptVar') == 6, 'a note that concludes no page should not count (%d)' % g.rd('hScriptVar'))


@qa_test(suites=('general', 'regression', 'full'), covers=('story.awakening',), backends=('pyboy',), provenance=PROVENANCE, timeout=1800)
def awakening_vigil_remembers_the_newer_adventures(ctx):
    """With the newer adventures done (the Tide Run by its hall choice, the Legacy by Clair's choice, five quiet places) the vigil plays all three chords and ends
    cleanly, once."""
    g = new_game(ctx)
    raise_counter(g, 0, 1)
    for n in ('ADVF_FEATHER_RAIN', 'ADVF_RUN_DONE', 'ADVF_HALL_LEFT', 'ADVF_LEGACY_DONE', 'ADVF_CLAIR_STAYED', 'ADVF_ARCHIVE_DONE', 'ADVF_SIGNAL_OFF',
              'ADVF_THEATRE_DONE', 'ADVF_PARK_DONE', 'ADVF_RING_SEEN'):
        setflag(g, C[n])
    F.teleport(g, *map_ids('TIN_TOWER_ROOF'), 6, 9, settle=120)
    set_hour(g, 6)
    g.tick(100)
    g.press('up', 16, 4)
    ok = mash(g, 6000, until=lambda g: flag(g, C['ADVF_VIGIL_DONE']) and g.rd('wScriptRunning') == 0, button='a')
    g.tick(60)
    ctx.expect(ok and flag(g, C['ADVF_VIGIL_DONE']) and clean(g), 'the full vigil should end cleanly')


@qa_test(suites=('general', 'regression', 'full'), covers=('story.awakening',), backends=('pyboy',), provenance=PROVENANCE, timeout=1800)
def awakening_elm_presents_the_album_once(ctx):
    """Before the vigil Elm does not present the Album; after it (and his reaction to the vigil) he does, once, and it sets the note; afterwards he talks as usual."""
    g = new_game(ctx)
    raise_counter(g, 0, 1)
    for n in ('ADVF_ELM_JOURNAL', 'ADVF_NOTE_JOURNAL'):
        setflag(g, C[n])
    g.wr('wElmsLabSceneID', 2)

    def talk_to_elm():
        F.teleport(g, *map_ids('ELMS_LAB'), 5, 4, settle=120)
        e = objects_of(g, 'SPRITE_ELM')[0]
        px, py = g.rd('wXCoord'), g.rd('wYCoord')
        ex, ey = px + (e['x'] - 64) // 16, py + (e['y'] - 64) // 16
        F.teleport(g, *map_ids('ELMS_LAB'), ex, ey + 1, settle=60)
        set_facing(g, 'up')
        g.press('a', 4, 30)
        g.tick(40)
        mash(g, 3000, until=lambda g: g.rd('wScriptRunning') == 0, button='a')
        g.tick(60)

    talk_to_elm()
    ctx.expect(not flag(g, C['ADVF_AWAKENING']), 'Elm should not present the Album before the vigil')
    for n in ('ADVF_VIGIL_DONE', 'ADVF_NOTE_VIGIL', 'ADVF_ELM_R_VIGIL'):
        setflag(g, C[n])
    talk_to_elm()
    ctx.expect(flag(g, C['ADVF_AWAKENING']) and flag(g, C['ADVF_NOTE_AWAKENING']) and clean(g), 'after the vigil Elm should present the Album, and the scene end cleanly')
    talk_to_elm()
    ctx.expect(clean(g), 'afterwards Elm should talk as usual')
