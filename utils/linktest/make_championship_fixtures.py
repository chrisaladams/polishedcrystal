#!/usr/bin/env python3
"""Create three disposable cartridges with a verified in-game Save and Continue.

New Game, Save and Continue use button input. Post-Red progression and the
six-member teams are injected so the fixtures can start at the Cable Club.
No Championship bracket, result or receipt is prewritten.
"""
import argparse
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'test'))
from rom_harness import Harness  # noqa: E402
from test_world_link import Game, record, rgbasm_values  # noqa: E402

TEAMS = (
    ('ALPHA', ('SQUIRTLE', 'CHARMANDER', 'BULBASAUR', 'PIDGEY', 'SANDSHREW', 'MAREEP')),
    ('BRAVO', ('TOTODILE', 'CYNDAQUIL', 'CHIKORITA', 'GEODUDE', 'HOOTHOOT', 'GASTLY')),
    ('CHARLIE', ('PSYDUCK', 'GROWLITHE', 'ODDISH', 'SPEAROW', 'WOOPER', 'HOPPIP')),
)
EVENTS = ('EVENT_GOT_A_POKEMON_FROM_ELM', 'EVENT_BEAT_ELITE_FOUR', 'EVENT_GOT_HM03_SURF',
          'EVENT_GOT_MYSTICTICKET_FROM_RED')


def team_data(g, values, species):
    call = Harness.__new__(Harness)
    call.symbols, call.stack = g.sym, 0xcffe
    call.pyboy, call.mem, call.reg = g.pb, g.m, g.pb.register_file
    for slot, mon in enumerate(species):
        for name, value in (('wCurPartySpecies', values[mon]), ('wCurSpecies', values[mon]),
                            ('wCurForm', 0), ('wCurPartyLevel', 48 + 2 * slot), ('wMonType', 0),
                            ('wBattleMode', 0), ('wBattleType', 0), ('wCurItem', values['POKE_BALL'])):
            g.wr(name, value)
        call.call('TryAddMonToParty')
        assert g.rd('wPartyCount') == slot + 1, f'Could not add {mon}'
    for start, end in (('wPartyCount', 'wPartyMonNicknamesEnd'), ('wPokedexCaught', 'wEndPokedexFlags')):
        lo, hi = g.addr(start), g.addr(end)
        yield lo, bytes(g.m[1, addr] for addr in range(lo, hi))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('out', type=Path)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    values = rgbasm_values((*EVENTS, 'POKE_BALL', 'STATUSFLAGS_POKEDEX_F',
                            'GROUP_VIOLET_POKECENTER_1F', 'MAP_VIOLET_POKECENTER_1F',
                            *(mon for _, team in TEAMS for mon in team)), None)

    g = Game(bytes(0x8000))
    g.tick(900)
    for button in ['start', 'a'] + ['a', 'a', 'a', 'start'] * 25:
        g.press(button, 100)
        if g.rd('wMapGroup') and g.rd('wMapNumber'):
            break
    g.tick(600)
    assert g.rd('wMapGroup') and g.rd('wMapNumber') and not g.rd('wScriptRunning'), 'New Game did not finish'
    initial = g.state()
    violet = values['GROUP_VIOLET_POKECENTER_1F'], values['MAP_VIOLET_POKECENTER_1F']

    for i, (name, species) in enumerate(TEAMS):
        g.load(initial)
        for slot, letter in enumerate(name):
            g.wr('wPlayerName', 0x80 + ord(letter) - ord('A'), slot)
        g.wr('wPlayerName', 0x53, len(name))
        g.wr('wPlayerID', 0x24)
        g.wr('wPlayerID', i + 1, 1)
        g.wr('wPlayerGender', i % 2)
        g.wr('wJohtoBadges', 255)
        g.wr('wKantoBadges', 255)
        for flag in EVENTS:
            byte, bit = divmod(values[flag], 8)
            g.wr('wEventFlags', g.rd('wEventFlags', byte) | 1 << bit, byte)

        state = g.state()
        blocks = tuple(team_data(g, values, species))
        g.load(state)
        for addr, block in blocks:
            for k, value in enumerate(block):
                g.m[1, addr + k] = value
        g.wr('wStatusFlags', g.rd('wStatusFlags') | 1 << values['STATUSFLAGS_POKEDEX_F'])
        g.wr('wOptions1', 0x8f)  # instant text, A/B scrolling, battle effects off
        g.warp(*violet, 6, 4)
        g.manual_save()
        saved = g.sram()

        check = Game(saved)
        check.boot()
        assert (check.rd('wMapGroup'), check.rd('wMapNumber')) == violet, f'{name} could not Continue'
        assert check.rd('wPlayerID', 1) == i + 1 and check.rd('wPartyCount') == 6, f'{name} has an invalid save'
        assert check.rd('wPartyMon1Species') == values[species[0]] and check.rd('wPartyMon1Level') == 48
        assert check.rd('wPartyMon1HP') or check.rd('wPartyMon1HP', 1), f'{name} has a fainted lead'
        check.pb.stop(save=False)
        path = args.out / f'{chr(ord("A") + i)}.sav'
        path.write_bytes(saved)
        assert record(path) is None, f'{name} should have no bracket'
        print(f'{path} saved and continued as {name}')
    g.pb.stop(save=False)


if __name__ == '__main__':
    main()
