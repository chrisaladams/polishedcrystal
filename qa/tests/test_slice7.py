"""Slice 7 of The Awakening of Johto: Secrets of Alph part 2, glyph records elsewhere in Johto, and Hale's comparison."""
from qa.framework import qa_test
from qa.gb import fixtures as F
from qa.gb.consts import map_ids
from qa.gb.sweep import set_facing
from qa.tests.test_slice0 import PROVENANCE, flag, counter, raise_counter, set_hour, setflag, new_game, mash
from qa.tests.test_slice2 import at

ADVC_RECORDS = 7
GLYPH_SEEN = 15
# (flag, note flag, map, stand, facing, hour that works, hour that does not (or None), extra flag needed)
RECORDS = [
    (43, 256 + 32, 'SPROUT_TOWER_3F', (4, 1), 'up', 22, 13, None),
    (44, 256 + 33, 'BURNED_TOWER_B1F', (5, 8), 'left', 13, None, None),
    (45, 256 + 34, 'SLOWPOKE_WELL_B2F', (10, 11), 'right', 13, None, 27),
    (46, 256 + 35, 'UNION_CAVE_B2F', (3, 4), 'left', 13, None, None),
    (47, 256 + 36, 'ILEX_FOREST', (11, 25), 'up', 6, 13, None),
]


@qa_test(suites=('general', 'regression', 'full'), covers=('story.slice7',), backends=('pyboy',), provenance=PROVENANCE, timeout=1500)
def slice7_glyph_records(ctx):
    """Five records (Sprout Tower at night, Burned Tower, the Well after its echo, Union Cave, Ilex at dawn): stone before the first
    glyph; faint when their hour or place is wrong; then each is read once, written down, counted, and leaves no scene on."""
    g = new_game(ctx)
    n = 0
    for flg, note, mp, stand, d, good, bad, extra in RECORDS:
        at(g, mp, stand, d, hour=good, frames=400)
        ctx.expect(not flag(g, flg), '%s: the record was read before the first glyph' % mp)
    setflag(g, GLYPH_SEEN)
    for flg, note, mp, stand, d, good, bad, extra in RECORDS:
        if bad is not None:
            at(g, mp, stand, d, hour=bad, frames=400)
            ctx.expect(not flag(g, flg), '%s: the record was read at the wrong hour' % mp)
        if extra is not None:
            at(g, mp, stand, d, hour=good, frames=400)
            ctx.expect(not flag(g, flg), '%s: the record was read before its condition' % mp)
            setflag(g, extra)
        at(g, mp, stand, d, hour=good, frames=900, until=lambda g, flg=flg: flag(g, flg) and g.rd('wScriptRunning') == 0)
        ctx.expect(flag(g, flg) and flag(g, note), '%s: the record was not read and noted' % mp)
        n += 1
        ctx.expect(counter(g, ADVC_RECORDS) == n, '%s: the record count should be %d (%d)' % (mp, n, counter(g, ADVC_RECORDS)))
        ctx.expect(g.rd('wCinematicFlags') == 0, '%s: the record left a scene on' % mp)


@qa_test(suites=('general', 'regression', 'full'), covers=('story.slice7',), backends=('pyboy',), provenance=PROVENANCE, timeout=900)
def slice7_hale_compares_the_records(ctx):
    """Hale offers the comparison only after three records; the player's reading (one of three) is kept once; Alph reaches stage 4."""
    g = new_game(ctx)
    setflag(g, 13)                      # met Hale
    setflag(g, GLYPH_SEEN)
    raise_counter(g, 0, 1)
    raise_counter(g, 2, 3)
    raise_counter(g, ADVC_RECORDS, 2)
    at(g, 'RUINS_OF_ALPH_RESEARCH_CENTER', (3, 4), 'up', frames=500)
    ctx.expect(not flag(g, 48), 'Hale compared the records after only two')
    raise_counter(g, ADVC_RECORDS, 3)
    F.teleport(g, *map_ids('RUINS_OF_ALPH_RESEARCH_CENTER'), 3, 4, settle=120)
    g.tick(120)
    set_facing(g, 'up')
    g.press('a', 4, 30)
    mash(g, 1500, until=lambda g: flag(g, 48) and g.rd('wScriptRunning') == 0, button='a')
    g.tick(60)
    ctx.expect(flag(g, 48) and counter(g, 2) == 4 and flag(g, 256 + 37), 'the comparison was not recorded')
    ctx.expect(sum(flag(g, f) for f in (49, 50, 51)) == 1, 'exactly one reading should be kept (%s)' % [flag(g, f) for f in (49, 50, 51)])
    ctx.expect(g.rd('wScriptRunning') == 0, 'the conversation never closed')
