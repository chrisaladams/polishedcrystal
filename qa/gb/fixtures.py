"""Ways of reaching a game state, each labelled with how honest it is.

Provenance levels (reported with every test):
  GAMEPLAY  - reached only by button presses from power-on
  INJECTED  - memory writes / direct routine calls were used to skip ahead
"""
import os
import shutil

from .consts import C, map_ids
from .emu import Game

GAMEPLAY = 'gameplay'
INJECTED = 'injected'


def new_game_to_bedroom(g, max_presses=400):
    """Power on, choose New Game and accept every default by pressing A.
    Returns the number of presses. Pure button input."""
    g.tick(900)
    g.press('start', 4, 20)
    g.press('start', 4, 20)
    for i in range(max_presses):
        g.press('a', 4, 14)
        if (g.rd('wMapGroup'), g.rd('wMapNumber')) == map_ids('PLAYERS_HOUSE_2F'):
            g.tick(120)
            return i + 1
    raise TimeoutError('never reached the bedroom')


def give_mon(g, species, level, form=0):
    """Add a Pokemon to the party by calling the ROM's own GivePoke (INJECTED)."""
    g.wr('wCurPartySpecies', species & 0xff)
    g.wr('wCurPartyLevel', level)
    g.wr('wCurForm', form)
    g.wr('wCurItem', 0)
    g.wr('wCurPlayerMove', 0)
    g.call('GivePoke', bc=0, de=0, hl=0, mash='b')
    g.tick(60)


def fill_item_pocket(g, slots_available=0):
    """Fill the regular item pocket with placeholder stacks (INJECTED)."""
    count = C['MAX_ITEMS'] - slots_available
    g.wr('wNumItems', count)
    for i in range(count):
        g.wr('wItems', C['BIG_NUGGET'], 2 * i)
        g.wr('wItems', C['MAX_ITEM_STACK'], 2 * i + 1)
    g.wr('wItems', 0xff, 2 * count)


def wait_idle(g, frames=12):
    """Tick until the game's main thread is waiting for VBlank (DelayFrame zeroes hVBlankOccurred before it halts; after a frame that ran over, the
    handler has set it and the main thread is still in the middle of its work)."""
    for _ in range(frames):
        if g.rd('hVBlankOccurred') == 0:
            return True
        g.tick(1)
    return False


def teleport(g, group, number, x, y, settle=600):
    """Warp by writing the map and coordinates and replaying map setup (INJECTED).

    The write is made while the game's main thread waits for VBlank (wait_idle): in a frame that ran over (a heavy step, as with the visible wild
    Pokémon's spawns) the write can be lost. Wait for map setup to finish and the
    player object to reach the requested tile before accepting the injection."""
    target = (group, number, x + 4, y + 4)
    waited = 0
    for _ in range(4):
        wait_idle(g)
        for n, v in (('wMapGroup', group), ('wMapNumber', number), ('wXCoord', x), ('wYCoord', y),
                     ('wDefaultSpawnpoint', 255), ('wMapStatus', 1)):
            g.wr(n, v)
        g.wr('hMapEntryMethod', 0xf1)  # MAPSETUP_WARP
        budget = min(max(settle, 60), 120)
        for _ in range(budget):
            g.tick(1)
            waited += 1
            if g.rd('hMapEntryMethod') == 0 and g.rd('wMapStatus') == 2:
                current = (g.rd('wMapGroup'), g.rd('wMapNumber'), g.rd('wPlayerMapX'), g.rd('wPlayerMapY'))
                if current == target:
                    g.tick(max(0, settle - waited))
                    return
    g.tick(max(0, settle - waited))


def where(g):
    return g.rd('wMapGroup'), g.rd('wMapNumber'), g.rd('wXCoord'), g.rd('wYCoord')
