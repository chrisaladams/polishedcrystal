#!/usr/bin/env python3
"""Drive the Story Atlas with button input on an existing save.

Map access, story flags and Fly prerequisites are fixture inputs. Pass
--screens to capture the actual emulator output after the assertions.
"""
import argparse
from pathlib import Path

from test_orange_league import Game, rgbasm_values

ICONS = ('flag feather star leaf rune rocket dragon alert unown voice psychic beacon crown trophy finals').split()
INKS = (3, 3, 3, 4, 4, 5, 5, 6, 6, 6, 6, 6, 7, 7, 7)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('save', type=Path)
    parser.add_argument('--screens', type=Path)
    args = parser.parse_args()
    constants = rgbasm_values('''
        POKEGEAR_MAP_CARD_F POKEGEAR_OBTAINED_F EVENT_FAST_SHIP_FIRST_TIME
        EVENT_GOT_MYSTICTICKET_FROM_RED EVENT_GOT_ORANGE_TICKET
        EVENT_GOT_A_POKEMON_FROM_IVY EVENT_HEARD_SHAMOUTI_BEACONS
        EVENT_TUNED_FIRE_BEACON EVENT_TUNED_ICE_BEACON EVENT_TUNED_LIGHTNING_BEACON
        EVENT_RESTORED_SHAMOUTI_BEACONS EVENT_BEAT_MOLLY
        EVENT_RESCUED_PROF_HALE EVENT_MOLLY_PATCH_PENDING EVENT_BEAT_IRON_MASK_MARAUDER
        EVENT_MARAUDER_REWARD_PENDING
        EVENT_READ_CINNABAR_CLONE_REPORT EVENT_BEAT_MEWTWO_CLONES ENGINE_PLAYER_CAUGHT_MEWTWO
        EVENT_USED_THE_CARD_KEY_IN_THE_RADIO_TOWER EVENT_CLEARED_RADIO_TOWER
        ADVF_NOTE_PARK ADVF_PARK_1 ADVF_PARK_DONE ADVF_PARK_HERACROSS_CAUGHT
        ADVF_HALE_MET ADVF_ARCHIVE_DONE ADVF_ARCHIVE_FOSSIL_CLAIMED
        ADVF_NOTE_BOTTLES ADVF_BOTTLE_LYRA ADVF_RUN_DONE ADVF_TIDE_CACHE_CLAIMED
        ADVF_STATION_FOUND ADVF_STATION_POWER ADVF_LEGACY_TALKED ADVF_ECHO2_ENTERED
        ADVF_WRECK_ASKED ADVF_WRECK_P1 ADVF_WRECK_P2 ADVF_WRECK_DONE
        ADVF_EMBER_SEEN ADVF_NOTE_AWAKENING ADVF_VIGIL_DONE
        SPAWN_SHAMOUTI SPAWN_CINNABAR SPAWN_GOLDENROD SPAWN_VIOLET SPAWN_NEW_BARK
        GROUP_VIOLET_POKECENTER_1F MAP_VIOLET_POKECENTER_1F GROUP_VIOLET_CITY MAP_VIOLET_CITY
        GROUP_NEW_BARK_TOWN MAP_NEW_BARK_TOWN
        GROUP_SHAMOUTI_ISLAND MAP_SHAMOUTI_ISLAND
        ENGINE_STORMBADGE ENGINE_BADGES FLY EVENT_GOT_HM02_FLY
        NATIONAL_PARK RUINS_OF_ALPH PALLET_TOWN CERULEAN_CAVE CINNABAR_ISLAND GOLDENROD_CITY
        FIRE_ISLAND ICE_ISLAND LIGHTNING_ISLAND SHRINE_RUINS VALENCIA_ISLAND
        SHAMOUTI_ISLAND ILEX_FOREST
        TIN_TOWER BURNED_TOWER WHIRL_ISLANDS LAKE_OF_RAGE DRAGONS_DEN
        NEW_BARK_TOWN VIOLET_CITY OLIVINE_CITY
    '''.split(), None)
    g = Game(args.save.read_bytes())

    def set_bit(table, name, on=True):
        byte, bit = divmod(constants[name], 8)
        old = g.rd(table, byte)
        g.wr(table, (old | 1 << bit) if on else (old & ~(1 << bit)), byte)

    def event(name, on=True):
        set_bit('wEventFlags', 'EVENT_' + name, on)

    def adv(name, on=True):
        set_bit('wAdventureFlags', 'ADVF_' + name, on)

    def visit(name, on=True):
        set_bit('wVisitedSpawns', 'SPAWN_' + name, on)

    def warp(name, x, y):
        g.warp(constants['GROUP_' + name], constants['MAP_' + name], x, y)

    def open_map():
        g.press('b', 85)  # returning from Pokégear can leave Start open
        g.highlight_start_option('PokegearString')
        g.press('a', 160)
        g.press('right', 90)
        assert g.rd('wPokegearCard') == 1
        assert g.rd('wJumptableIndex') in (4, 6, 8)

    def open_atlas():
        g.press('start', 40)
        assert g.rd('wBGPals2') == atlas_paper[0]
        assert all(g.m[0xfe00 + 4 * i] == 0 for i in range(40)), 'Atlas should use no sprites'

    def cell(name):
        bank, addr = g.sym['Landmarks']
        addr += constants[name] * 4
        x = (g.m[bank, addr] - 8) // 8
        y = (g.m[bank, addr + 1] - 16) // 8
        return y * 20 + x, y * 32 + x

    def selected_pin():
        return g.rd('wStoryAtlasPin') | g.rd('wStoryAtlasPin', 1) << 8

    def select_pin(name):
        target = g.addr('wTilemap', cell(name)[0])
        for _ in range(47):
            if selected_pin() == target:
                return
            g.press('down', 35)
        raise AssertionError(f'could not select {name}')

    def screen_text(expected, y, x=0):
        def tile(char):
            if char == ' ':
                return 0x7f
            return ord(char) + 0x3f

        assert bytes(g.rd('wTilemap', y * 20 + x + i) for i in range(len(expected))) == bytes(
            tile(char) for char in expected
        ), expected

    def choose_filter(index, screenshot=None):
        g.press('select', 50)
        screen_text('Story Atlas Menu', 0)
        current = g.rd('wStoryAtlasMenuCursor')
        assert g.rd('wTilemap', 20 * (current + 3)) == 0xf0
        assert g.rd('wTilemap', 20 * (current + 3) + 1) == 0xec
        steps = (index - current) % 10
        direction = 'down' if steps <= 5 else 'up'
        for _ in range(min(steps, 10 - steps)):
            g.press(direction, 18)
        assert g.rd('wStoryAtlasMenuCursor') == index
        if screenshot:
            shot(screenshot)
        g.press('a', 55)

    def read_story(title, chapters):
        g.press('select', 55)
        screen_text(title, 0)
        screen_text('Story log', 1)
        assert g.rd('wStoryAtlasJournalCount') == chapters
        assert g.rd('wAttrmap') == 0, 'journal must preserve the first attribute'

    def pin(name, icon=None, state='available', stacked=False):
        offset, vram_offset = cell(name)
        attr = g.rd('wAttrmap', offset)
        if icon is None:
            assert not attr & 8, f'{name} revealed a marker early'
            return
        icon_index = ICONS.index(icon)
        if state == 'done':
            tile, expected = 0, 8
        else:
            tile = 2 + (('available', 'active', 'reward').index(state) * len(ICONS) + icon_index) * 2
            expected = INKS[icon_index] | 8
        tile += int(stacked)
        if selected_pin() == g.addr('wTilemap', offset):
            original = bytes(g.m[1, 0x9000 + tile * 16 + i] for i in range(16))
            framed = bytes(g.m[1, 0x8800 + tile * 16 + i] for i in range(16))
            assert framed == bytes(value | 0x81 if i in (0, 1, 14, 15) else value
                                   for i, value in enumerate(original))
            tile |= 0x80
        assert (g.rd('wTilemap', offset), attr) == (tile, expected), (name, icon, state, g.rd('wTilemap', offset), attr)
        address = g.rd('hBGMapAddress') | g.rd('hBGMapAddress', 1) << 8
        assert g.m[0, address + vram_offset] == tile and g.m[1, address + vram_offset] == expected, name

    def shot(name):
        if args.screens:
            args.screens.mkdir(parents=True, exist_ok=True)
            g.pb.tick(1, True)
            g.pb.screen.image.convert('RGB').save(args.screens / f'{name}.png')

    atlas_bank, atlas_addr = g.sym['StoryAtlasPalettes']
    atlas_paper = bytes(g.m[atlas_bank, atlas_addr + i] for i in range(8))
    try:
        g.boot()
        assert g.rd('wPartyCount') > 0, 'Continue should load the existing save'
        for flag in ('POKEGEAR_MAP_CARD_F', 'POKEGEAR_OBTAINED_F'):
            set_bit('wPokegearFlags', flag)
        for flag in ('FAST_SHIP_FIRST_TIME', 'GOT_MYSTICTICKET_FROM_RED', 'GOT_ORANGE_TICKET',
                     'USED_THE_CARD_KEY_IN_THE_RADIO_TOWER', 'CLEARED_RADIO_TOWER'):
            event(flag, False)
        visit('GOLDENROD', False)
        open_map()
        original = bytes(g.rd('wTilemap', i) for i in range(360))
        original_colors = bytes(g.rd('wBGPals2', i) for i in range(64))
        cursor = g.rd('wPokegearMapCursorLandmark')
        before_sram = g.sram()
        open_atlas()
        pin('NATIONAL_PARK')
        pin('RUINS_OF_ALPH')
        pin('GOLDENROD_CITY')
        g.press('right', 35)
        assert not g.rd('wQuestMapRegion'), 'undiscovered regions should be skipped'
        choose_filter(7)  # Movie campaigns
        screen_text('Movie campaigns', 0)
        screen_text('No pins here', 17)
        assert not selected_pin() and not g.rd('wStoryAtlasPinCount')
        g.press('a', 35)
        screen_text('Movie campaigns', 0)
        g.press('b', 85)
        assert original == bytes(g.rd('wTilemap', i) for i in range(360)), 'ordinary map was not restored'
        assert original_colors == bytes(g.rd('wBGPals2', i) for i in range(64))
        assert cursor == g.rd('wPokegearMapCursorLandmark')
        assert before_sram == g.sram(), 'opening and closing the Atlas must not write to the cartridge'
        g.press('b', 85)

        for flag, status in [('NOTE_PARK', 'available'), ('PARK_1', 'active'), ('PARK_DONE', 'reward'),
                             ('PARK_HERACROSS_CAUGHT', 'done')]:
            adv(flag)
            open_map()
            open_atlas()
            pin('NATIONAL_PARK', 'alert', status)
            g.press('b', 80)
            g.press('b', 80)
        for flag in ('WRECK_P1', 'WRECK_P2', 'WRECK_DONE'):
            adv(flag, False)
        for flag, status, hint in [('WRECK_ASKED', 'available', 'Meet Jasmine at the'),
                                   ('WRECK_P1', 'active', 'Check the second'),
                                   ('WRECK_P2', 'active', 'Release the trapped'),
                                   ('WRECK_DONE', 'reward', 'Return to Jasmine in')]:
            adv(flag)
            open_map()
            open_atlas()
            select_pin('OLIVINE_CITY')
            pin('OLIVINE_CITY', 'alert', status)
            g.press('a', 55)
            read_story('Olivine Wreck', 1)
            screen_text(hint, 13)
            g.press('start', 95)
            assert g.rd('wInPokegear')
            g.press('b', 80)
        for flag in ('HALE_MET', 'ARCHIVE_DONE', 'NOTE_BOTTLES', 'BOTTLE_LYRA', 'RUN_DONE',
                     'STATION_FOUND', 'STATION_POWER', 'LEGACY_TALKED', 'ECHO2_ENTERED', 'EMBER_SEEN',
                     'NOTE_AWAKENING', 'VIGIL_DONE'):
            adv(flag)
        visit('GOLDENROD')
        visit('SHAMOUTI')
        visit('CINNABAR')
        event('USED_THE_CARD_KEY_IN_THE_RADIO_TOWER')
        event('CLEARED_RADIO_TOWER', False)
        for flag in ('FAST_SHIP_FIRST_TIME', 'GOT_MYSTICTICKET_FROM_RED', 'GOT_ORANGE_TICKET',
                     'BEAT_IRON_MASK_MARAUDER'):
            event(flag)
        for flag in ('READ_CINNABAR_CLONE_REPORT', 'RESCUED_PROF_HALE', 'BEAT_MEWTWO_CLONES'):
            event(flag, False)
        open_map()
        open_atlas()
        pin('GOLDENROD_CITY', 'rocket', 'active', stacked=True)
        g.press('right', 60)
        pin('CINNABAR_ISLAND')
        pin('CERULEAN_CAVE')
        g.press('b', 80)
        g.press('b', 80)

        event('RESCUED_PROF_HALE')
        event('CLEARED_RADIO_TOWER')
        open_map()
        open_atlas()
        g.press('right', 60)
        pin('CINNABAR_ISLAND', 'psychic')
        pin('CERULEAN_CAVE')
        select_pin('CINNABAR_ISLAND')
        g.press('a', 55)
        read_story('Mewtwo Strikes Back', 1)
        screen_text('The flight log', 3, 3)
        screen_text('Read the clone', 13)
        assert g.rd('wTilemap', 4 * 20 + 3) == 0x7f
        g.press('b', 55)
        g.press('b', 55)
        g.press('b', 80)
        g.press('b', 80)

        event('READ_CINNABAR_CLONE_REPORT')
        event('MARAUDER_REWARD_PENDING')
        open_map()
        open_atlas()
        pin('RUINS_OF_ALPH', 'rune', 'reward', stacked=True)
        pin('WHIRL_ISLANDS', 'star', 'reward')
        pin('BURNED_TOWER', 'leaf', stacked=True)
        pin('NATIONAL_PARK', 'trophy', stacked=True)
        shot('johto')
        choose_filter(9)  # Icon and state key
        screen_text('Story Atlas Key', 0, 3)
        shot('key')
        g.press('b', 60)
        screen_text('Story Atlas Menu', 0)
        g.press('b', 60)
        pin('RUINS_OF_ALPH', 'rune', 'reward', stacked=True)
        select_pin('RUINS_OF_ALPH')
        pin('RUINS_OF_ALPH', 'rune', 'reward', stacked=True)
        selected = selected_pin()
        g.press('down', 35)
        assert selected_pin() != selected
        g.press('up', 35)
        assert selected_pin() == selected
        g.press('a', 55)
        screen_text('Stories at this pin', 0)
        screen_text('Ruins of Alph', 1)
        assert g.rd('wAttrmap') == 0  # footer text must stay inside the tilemap
        assert g.rd('wStoryAtlasPinCount') == 2
        screen_text('Reward waiting', 4, 4)
        screen_text('Secrets of Alph', 5)
        screen_text('Completed', 6, 4)
        screen_text('Spell of the Unown', 7)
        shot('pin-stories')
        read_story('Secrets of Alph', 1)
        screen_text('Reward waiting', 10)
        screen_text('Open the drawer in', 13)
        screen_text('Center exhibit', 15)
        shot('alph-journal')
        g.press('b', 55)
        screen_text('Stories at this pin', 0)
        assert g.rd('wStoryAtlasMenuCursor') == 0
        g.press('down', 35)
        g.press('a', 55)
        screen_text('Spell of the Unown', 0)
        pin('RUINS_OF_ALPH', 'unown', 'done')
        pin('NATIONAL_PARK')
        g.press('right', 55)
        assert not selected_pin()
        pin('CERULEAN_CAVE')
        g.press('b', 55)  # clear the story focus in this region
        pin('CERULEAN_CAVE', 'psychic', 'active')
        g.press('left', 55)
        choose_filter(5, 'filter-menu')  # Team Rocket
        screen_text('Team Rocket', 0)
        pin('GOLDENROD_CITY', 'rocket', 'done')
        pin('NATIONAL_PARK')
        pin('RUINS_OF_ALPH')
        shot('rocket-filter')
        choose_filter(0)
        pin('RUINS_OF_ALPH', 'rune', 'reward', stacked=True)
        g.press('right', 60)
        assert g.rd('wQuestMapRegion') == 1
        pin('PALLET_TOWN', 'voice', 'active')
        pin('CERULEAN_CAVE', 'psychic', 'active')
        shot('kanto')
        select_pin('CERULEAN_CAVE')
        g.press('a', 55)
        read_story('Mewtwo Strikes Back', 2)
        screen_text('Cerulean Cave', 11)
        screen_text('Follow the report', 13)
        g.press('up', 40)
        screen_text('Completed', 10)
        assert g.rd('wStoryAtlasJournalLandmark') == constants['CINNABAR_ISLAND']
        g.press('a', 55)
        screen_text('Story log', 1)
        g.press('b', 55)
        g.press('b', 55)
        select_pin('PALLET_TOWN')
        g.press('a', 55)
        read_story('Voice of the Forest', 2)
        screen_text('Pallet Town', 11)
        g.press('up', 40)
        screen_text('Ilex Forest', 11)
        g.press('a', 55)
        assert g.rd('wQuestMapRegion') == 0
        assert selected_pin() == g.addr('wTilemap', cell('ILEX_FOREST')[0])
        pin('ILEX_FOREST', 'voice', 'active')
        g.press('b', 55)  # clear the story focus
        g.press('right', 55)
        g.press('right', 55)
        assert g.rd('wQuestMapRegion') == 2
        pin('FIRE_ISLAND')
        pin('VALENCIA_ISLAND')
        select_pin('SHAMOUTI_ISLAND')
        g.press('a', 55)
        read_story('The Power of One', 1)
        screen_text('Meet the keeper', 3, 3)
        assert g.rd('wTilemap', 4 * 20 + 3) == 0x7f
        g.press('b', 55)
        g.press('b', 55)
        g.press('left', 55)
        assert g.rd('wQuestMapRegion') == 1
        g.press('start', 100)
        assert g.rd('wInPokegear') and g.rd('wQuestMapRegion') == 0
        g.press('b', 70)

        event('HEARD_SHAMOUTI_BEACONS')
        event('TUNED_FIRE_BEACON')
        event('GOT_A_POKEMON_FROM_IVY')
        open_map()
        open_atlas()
        g.press('left', 60)
        assert g.rd('wQuestMapRegion') == 2
        pin('FIRE_ISLAND')
        pin('ICE_ISLAND', 'beacon', 'active')
        pin('LIGHTNING_ISLAND', 'beacon', 'active')
        pin('VALENCIA_ISLAND', 'crown')
        shot('orange')
        select_pin('ICE_ISLAND')
        g.press('a', 55)
        screen_text('The Power of One', 5)
        read_story('The Power of One', 4)
        assert g.rd('wStoryAtlasJournalCursor') == 2
        screen_text('Meet the keeper', 3, 3)
        screen_text('Fire beacon', 4, 3)
        screen_text('Ice beacon', 5, 3)
        screen_text('Lightning beacon', 6, 3)
        screen_text('Ice Island', 11)
        screen_text('Climb to the roof', 13)
        shot('beacon-journal')
        g.press('up', 40)
        screen_text('Completed', 10)
        screen_text('Fire Island', 11)
        g.press('a', 55)
        screen_text('Story log', 1)
        g.press('down', 40)
        g.press('down', 40)
        screen_text('Lightning Island', 11)
        g.press('a', 55)
        screen_text('The Power of One', 0)
        pin('ICE_ISLAND', 'beacon', 'active')
        pin('LIGHTNING_ISLAND', 'beacon', 'active')
        assert selected_pin() == g.addr('wTilemap', cell('LIGHTNING_ISLAND')[0])
        pin('VALENCIA_ISLAND')
        shot('power-of-one')
        g.press('b', 60)
        pin('VALENCIA_ISLAND', 'crown')
        g.press('b', 60)
        g.press('b', 80)
        event('TUNED_ICE_BEACON')
        event('TUNED_LIGHTNING_BEACON')
        open_map()
        open_atlas()
        g.press('left', 60)
        pin('SHRINE_RUINS', 'beacon', 'active')
        select_pin('SHRINE_RUINS')
        g.press('a', 55)
        read_story('The Power of One', 5)
        screen_text('Return to keeper', 7, 3)
        screen_text('All three lights are', 13)
        g.press('b', 55)
        g.press('b', 55)
        g.press('b', 80)
        g.press('b', 80)

        # Town Map on the Violet Pokémon Center wall works without a Map Card.
        g.press('b', 85)
        set_bit('wPokegearFlags', 'POKEGEAR_MAP_CARD_F', False)
        warp('VIOLET_POKECENTER_1F', 9, 1)
        g.face('up')
        g.press('a', 100)
        g.press('a', 100)
        open_atlas()
        pin('RUINS_OF_ALPH', 'rune', 'reward', stacked=True)
        g.press('start', 80)
        assert g.rd('hInMenu') and not g.rd('wInPokegear')
        g.press('b', 90)
        assert not g.rd('hInMenu')

        # A visited Fly destination still works through the ordinary map.
        set_bit('wPokegearFlags', 'POKEGEAR_MAP_CARD_F')
        visit('VIOLET')
        visit('NEW_BARK')
        g.wr('wPartyMon1Moves', constants['FLY'])
        g.wr('wJohtoBadges', g.rd('wJohtoBadges') | 1 << (constants['ENGINE_STORMBADGE'] - constants['ENGINE_BADGES']))
        event('GOT_HM02_FLY')
        warp('VIOLET_CITY', 8, 6)
        open_map()
        assert g.rd('wTownMapCanShowFly')
        for _ in range(16):
            if g.rd('wPokegearMapCursorLandmark') == constants['NEW_BARK_TOWN']:
                break
            g.press('down', 18)
        assert g.rd('wPokegearMapCursorLandmark') == constants['NEW_BARK_TOWN']
        open_atlas()
        g.press('a', 55)
        assert g.rd('wBGPals2') == atlas_paper[0], 'Atlas must not queue Fly'
        g.press('b', 90)
        g.press('b', 90)
        assert g.rd('wTownMapCanFlyHere')
        g.press('a', 500)
        assert (g.rd('wMapGroup'), g.rd('wMapNumber')) == (constants['GROUP_NEW_BARK_TOWN'], constants['MAP_NEW_BARK_TOWN'])
    finally:
        g.pb.stop(save=False)
    print('Story Atlas journals, chapter gates, map jumps, filters, Fly and existing save passed')


if __name__ == '__main__':
    main()
