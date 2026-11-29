"""Slice 9 of The Awakening of Johto: local adventures (Goldenrod's lost and found)."""
from pathlib import Path

from qa.framework import qa_test
from qa.gb import fixtures as F, saves
from qa.gb.consts import C, map_ids
from qa.gb.sweep import set_facing
from qa.tests.test_slice0 import PROVENANCE, flag, counter, new_game, mash
from qa.tests.test_slice2 import at

ADVC = 18
STORE, UNDER, STATION, SOLVED, PAID = 54, 55, 56, 57, 58


def silk_scarves(g):
    return sum(g.rd('wItems', 2 * i + 1) for i in range(g.rd('wNumItems'))
               if g.rd('wItems', 2 * i) == C['SILK_SCARF'])


@qa_test(suites=('general', 'regression', 'full'), covers=('story.slice9',), backends=('pyboy',),
         provenance=PROVENANCE + '; full item pocket and save routine injected, Continue by input', timeout=900)
def slice9_goldenrod_lost_and_found(ctx):
    """Three places each show a piece (in any order); only with all three does the station's nest give the finding, once, with the reward."""
    g = new_game(ctx)
    at(g, 'GOLDENROD_MAGNET_TRAIN_STATION', (7, 8), 'right', frames=500, until=lambda g: flag(g, STATION))
    ctx.expect(flag(g, STATION) and counter(g, ADVC) == 1 and not flag(g, SOLVED), 'the nest should be a clue first')
    at(g, 'GOLDENROD_MAGNET_TRAIN_STATION', (7, 8), 'right', frames=300)
    ctx.expect(not flag(g, SOLVED), 'the nest solved the case on two clues short')
    at(g, 'GOLDENROD_DEPT_STORE_1F', (1, 2), 'left', frames=500, until=lambda g: flag(g, STORE))
    ctx.expect(flag(g, STORE) and counter(g, ADVC) == 1, 'the store shelf was not noted')
    at(g, 'GOLDENROD_UNDERGROUND', (10, 7), 'down', frames=600, until=lambda g: flag(g, UNDER))
    ctx.expect(flag(g, UNDER) and counter(g, ADVC) == 3 and flag(g, 256 + 39), 'the third clue did not complete the clues')
    station = 'GOLDENROD_MAGNET_TRAIN_STATION'
    F.fill_item_pocket(g)
    F.teleport(g, *map_ids(station), 7, 8, settle=120)
    g.tick(120)
    set_facing(g, 'right')
    g.press('a', 4, 30)
    mash(g, 1800, until=lambda g: flag(g, SOLVED) and not g.rd('wScriptRunning'), button='a')
    g.tick(60)
    ctx.expect(flag(g, SOLVED) and counter(g, ADVC) == 4 and flag(g, 256 + 40), 'the finding was not made')
    ctx.expect(not flag(g, PAID) and silk_scarves(g) == 0, 'a full pocket consumed the Silk Scarf claim')
    ctx.expect(g.rd('wScriptRunning') == 0, 'the full-pocket response left a script running')
    ctx.expect(g.rd('wCinematicFlags') == 0, 'the finding left a scene on')
    where = F.where(g)
    path = Path(ctx.out) / 'lost-found-pending.sav'
    path.write_bytes(saves.save_game(g))
    g = ctx.game(sav=str(path))
    saves.boot_continue(g, where)
    ctx.expect(flag(g, SOLVED) and not flag(g, PAID), 'Continue lost the pending claim')
    F.fill_item_pocket(g, slots_available=1)
    at(g, station, (7, 8), 'right', frames=900)
    ctx.expect(flag(g, PAID) and silk_scarves(g) == 1, 'the nest did not give one Silk Scarf on retry')
    at(g, station, (7, 8), 'right', frames=300)
    ctx.expect(silk_scarves(g) == 1, 'the nest paid twice')
