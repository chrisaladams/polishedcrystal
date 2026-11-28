"""Slice 10 of The Awakening of Johto: Beneath the Whirl Islands, part 1 (tides, the beacon mirrors, the lookout)."""
from qa.framework import qa_test
from qa.gb import fixtures as F
from qa.gb.consts import map_ids
from qa.gb.sweep import set_facing
from qa.tests.test_slice0 import PROVENANCE, flag, counter, set_hour, setflag, new_game, mash
from qa.tests.test_slice2 import at

ADVC_SEA = 9
LIT, ANSWER, SHADOW, TIDES = 59, 60, 61, 62
MIRRORS = [('OLIVINE_LIGHTHOUSE_3F', 2), ('OLIVINE_LIGHTHOUSE_4F', 1), ('OLIVINE_LIGHTHOUSE_5F', 3)]


def angles(g):
    bank, addr = g.sym['wMirrorAngles']
    return [g.mem[5, addr + i] for i in range(3)]


def turn(g, mp, times, frames=500):
    """Turn that floor's mirror `times` steps (a press that did not register, as the map was still settling, is repeated)."""
    idx = [m for m, _ in MIRRORS].index(mp)
    for _ in range(times):
        before = angles(g)[idx]
        for _try in range(3):
            at(g, mp, (4, 2), 'up', frames=frames)
            if angles(g)[idx] != before:
                break


@qa_test(suites=('general', 'regression', 'full'), covers=('story.slice10',), backends=('pyboy',), provenance=PROVENANCE, timeout=1500)
def slice10_tides_follow_the_clock(ctx):
    """The tide is a twelve-hour cycle from the software clock."""
    g = new_game(ctx)
    expect = {5: 0, 6: 0, 7: 0, 8: 1, 10: 1, 11: 2, 13: 2, 14: 3, 16: 3, 17: 0, 0: 2, 2: 3, 4: 3}
    for hour, want in expect.items():
        g.wr('wRTCHours', hour)
        g.call('GetTide')
        ctx.expect(g.rd('hScriptVar') == want, 'tide at %02d:00 should be %d (%d)' % (hour, want, g.rd('hScriptVar')))


@qa_test(suites=('general', 'regression', 'full'), covers=('story.slice10',), backends=('pyboy',), provenance=PROVENANCE, timeout=1800)
def slice10_beacon_answer_and_shadow(ctx):
    """Mirrors turn through four angles; one catches the light only if the ones below it do; all three light the beacon (once). By day
    nothing answers; at night the sea does; after that the lookout at night sees a shadow; the lookout notes the tide before."""
    g = new_game(ctx)
    # lookout before anything: the tide only
    at(g, 'CIANWOOD_CITY', (23, 35), 'right', hour=6, frames=400, until=lambda g: flag(g, TIDES))
    ctx.expect(flag(g, TIDES), 'the lookout did not note the tide')
    ctx.expect(not flag(g, SHADOW), 'a shadow was seen before the beacon was answered')
    # a wrong mirror does not light the beacon
    turn(g, 'OLIVINE_LIGHTHOUSE_3F', 1)
    turn(g, 'OLIVINE_LIGHTHOUSE_5F', 2)
    ctx.expect(not flag(g, LIT), 'the beacon lit with only the lower mirror turned a step')
    # 3F needs one more turn (to angle 2), 4F one, 5F one more (to angle 3); the 5F mirror was turned out of order above and does not count
    turn(g, 'OLIVINE_LIGHTHOUSE_3F', 1)
    turn(g, 'OLIVINE_LIGHTHOUSE_4F', 1)
    ctx.expect(not flag(g, LIT), 'the beacon lit before the third mirror was right')
    at(g, 'OLIVINE_LIGHTHOUSE_5F', (4, 2), 'up', frames=2400, until=lambda g: flag(g, LIT))
    g.tick(60)
    ctx.expect(flag(g, LIT) and counter(g, ADVC_SEA) == 1 and flag(g, 256 + 42), 'the three mirrors did not light the beacon')
    ctx.expect(g.rd('wCinematicFlags') == 0, 'the beacon scene left a scene on')
    # the window: by day nothing answers, at night the sea does
    at(g, 'OLIVINE_LIGHTHOUSE_6F', (10, 2), 'up', hour=13, frames=400)
    ctx.expect(not flag(g, ANSWER), 'the sea answered by day')
    at(g, 'OLIVINE_LIGHTHOUSE_6F', (10, 2), 'up', hour=22, frames=1500, until=lambda g: flag(g, ANSWER) and g.rd('wScriptRunning') == 0)
    ctx.expect(flag(g, ANSWER) and counter(g, ADVC_SEA) == 2 and flag(g, 256 + 43), 'the answer was not seen at night')
    # the lookout by day: still no shadow; at night: the shadow
    at(g, 'CIANWOOD_CITY', (23, 35), 'right', hour=13, frames=300)
    ctx.expect(not flag(g, SHADOW), 'the shadow was seen by day')
    at(g, 'CIANWOOD_CITY', (23, 35), 'right', hour=22, frames=1500, until=lambda g: flag(g, SHADOW) and g.rd('wScriptRunning') == 0)
    ctx.expect(flag(g, SHADOW) and counter(g, ADVC_SEA) == 3 and flag(g, 256 + 44), 'the shadow was not seen at night')
    ctx.expect(g.rd('wCinematicFlags') == 0, 'the shadow scene left a scene on')
