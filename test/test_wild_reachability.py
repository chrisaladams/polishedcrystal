#!/usr/bin/env python3
"""Execute the ROM's spawn path check on controlled collision maps.

A new wild Pokemon may appear only where you can walk to and back: the
flood fill (ComputeWildMonReach) goes around walls, but not through tiles
with special movement (which the permission table calls walkable), across
a wall along a tile's side, or through someone standing in the way.
"""
from pathlib import Path
import sys
import unittest

from rom_harness import Harness, find_build, load_symbols

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'meta_sim'))
from oracle_pipeline import rgbasm_values


class SpawnPathTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rom, sym = find_build(str(ROOT))
        symbols = load_symbols(sym)
        # Collision reads switch WRAM banks: the stack must be unbanked.
        cls.h = Harness(rom, symbols, stack=symbols['wStackTop'][1] - 16)
        cls.K = rgbasm_values([
            'HABITAT_FLOOR', 'HABITAT_WATER', 'NUM_OBJECTS', 'MAPOBJECT_LENGTH',
            'NUM_OBJECT_STRUCTS', 'OBJECT_LENGTH', 'NUM_WILD_MONS',
            'MAPOBJECT_SPRITE', 'MAPOBJECT_X_COORD', 'MAPOBJECT_Y_COORD',
            'MAPOBJECT_OBJECT_STRUCT_ID', 'FIRST_WILD_OBJECT', 'FOLLOWER_OBJECT', 'SPRITE_FOLLOWER_MON',
            'WILDMON_LENGTH', 'WILDMON_TRAITS', 'WILDMON_ALERT',
            'WILDMON_SPECIES', 'WILDMON_HABITAT', 'WILDMON_LEVEL',
            'WILD_STEP_ATTACK_F', 'WILD_STEP_TERRITORY_F',
            'WILD_PASSIVE', 'WILD_TIMID', 'WILD_CURIOUS', 'WILD_AGGRESSIVE',
            'WILD_TERRITORIAL', 'WILD_STATIONARY', 'WILD_ELUSIVE', 'WILD_SCHOOLING',
            'WILD_HONEY', 'WILD_NOCTURNAL', 'EXTSPECIES_MASK',
            'PLAYER_NORMAL', 'PLAYER_RUN', 'PLAYER_BIKE', 'NITE', 'DAY', 'OW_RIGHT',
            'STEP_WALK', 'STEP_BIKE', 'DOWN', 'LEFT', 'RIGHT', 'PAD_RIGHT',
            'SENTRET', 'EEVEE', 'BEEDRILL', 'URSARING', 'SLOWPOKE', 'GEODUDE',
            'CHANSEY', 'MAGIKARP', 'HOOTHOOT', 'HABITAT_GRASS', 'COLL_WALL',
            'COLL_LEFT_WALL', 'COLL_WATER', 'WILD_KIND_WATER', 'WILD_STEP_QUICK_F',
            'GROUP_ROUTE_29', 'MAP_ROUTE_29', 'COLL_TALL_GRASS',
            'GROUP_PLAYERS_HOUSE_1F', 'MAP_PLAYERS_HOUSE_1F', 'PLAYERSTEP_STOP_F',
            'DISABLE_DYN_PAL_F', 'DORMANT_WILD_LENGTH', 'SPRITE_WILD_MON'], None)

    @classmethod
    def tearDownClass(cls):
        cls.h.stop()

    def setUp(self):
        h, K = self.h, self.K
        h.prepare()
        h.mem[h.addr('wMapWidth')] = 8
        h.mem[h.addr('wMapHeight')] = 8
        h.mem[h.addr('wCurMapCoordEventCount')] = 0
        h.mem[h.addr('wWildMonSpawnHabitat')] = K['HABITAT_FLOOR']
        self.write('wWildSpawnKind', 0)
        self.write('wWildReachFresh', 0)
        # A padded 14x14 block grid, each block with its own collision entry.
        for i in range(196):
            h.mem[h.addr('wOverworldMapBlocks') + i] = i
        bank, addr = h.symbols['wDecompressedCollisions']
        for i in range(1024):
            h.mem[bank, addr + i] = 0
        for name, count in (
                ('wMapObjects', K['NUM_OBJECTS'] * K['MAPOBJECT_LENGTH']),
                ('wWildMapObjects', K['NUM_WILD_MONS'] * K['MAPOBJECT_LENGTH']),
                ('wObjectStructs', K['NUM_OBJECT_STRUCTS'] * K['OBJECT_LENGTH'])):
            for i in range(count):
                h.mem[h.addr(name) + i] = 0
        for slot in range(1, K['NUM_OBJECT_STRUCTS']):
            self.write(f'wObject{slot}MapObjectIndex', 255)
        for name in ('hUsedOAMIndex', 'wCurWeather', 'wOverworldWeatherCooldown'):
            self.write(name, 0)
        bank, start = h.symbols['wWildMons']
        for addr in range(start, h.addr('wWildDormantEnd')):
            h.mem[bank, addr] = 0

    def tile(self, x, y, collision):
        block = (y // 2 + 3) * 14 + x // 2 + 3
        bank, addr = self.h.symbols['wDecompressedCollisions']
        self.h.mem[bank, addr + block * 4 + (x & 1) + 2 * (y & 1)] = collision

    def blocked(self, player=(8, 8), spawn=(4, 8)):
        h = self.h
        h.mem[h.addr('wPlayerMapX')] = player[0] + 4
        h.mem[h.addr('wPlayerMapY')] = player[1] + 4
        h.reg.D, h.reg.E = spawn[0] + 4, spawn[1] + 4
        h.call('CheckWildMonPath')
        self.assertEqual((h.reg.D, h.reg.E), (spawn[0] + 4, spawn[1] + 4))
        return bool(h.reg.F & 0x10)

    def wall_with_gap(self, x=6, gap=8, gap_collision=0):
        """A wall down column x, all the way across the map, but for one tile."""
        for y in range(16):
            self.tile(x, y, self.K['COLL_WALL'] if y != gap else gap_collision)

    def test_open_floor(self):
        self.assertFalse(self.blocked())

    def test_only_ordinary_tiles_make_a_way(self):
        # Through a gap in a wall: ordinary floor, yes; anything with special
        # movement (ice, whirlpool, water on land, waterfall, current, hole,
        # stairs, ledge) can't prove a way back.
        self.wall_with_gap()
        self.assertFalse(self.blocked())
        for collision in (0x07, 0x23, 0x24, 0x29, 0x33, 0x38, 0x60, 0x72, 0xa0):
            with self.subTest(collision=hex(collision)):
                self.wall_with_gap(gap_collision=collision)
                self.assertTrue(self.blocked())

    def test_walls_along_one_side(self):
        # Crossing the gap from right to left: a wall along its right side
        # blocks, one along its top doesn't.
        self.wall_with_gap(gap_collision=0xb0)  # COLL_RIGHT_WALL
        self.assertTrue(self.blocked())
        self.wall_with_gap(gap_collision=0xb2)  # COLL_TOP_WALL
        self.assertFalse(self.blocked())

    def test_walks_around_a_wall(self):
        # One wall on the straight line doesn't hide a spot you can walk
        # around to; a wall all the way around it does.
        self.tile(6, 8, 0x07)
        self.assertFalse(self.blocked())
        for x in range(3, 6):
            for y in range(7, 10):
                if (x, y) != (4, 8):
                    self.tile(x, y, 0x07)
        self.assertTrue(self.blocked())

    def test_water_stays_connected_by_water(self):
        self.h.mem[self.h.addr('wWildMonSpawnHabitat')] = self.K['HABITAT_WATER']
        self.write('wPlayerTileCollision', 0x29)
        for x in range(4, 9):
            self.tile(x, 8, 0x29)
        self.assertFalse(self.blocked())
        self.tile(6, 8, 0)
        self.assertTrue(self.blocked())

    def test_habitat_pool_separates_land_and_reachable_water(self):
        h, k = self.h, self.K
        self.player(x=12, y=12)
        self.write('wPlayerTileCollision', 0)
        self.write('wWildSpawnKind', k['WILD_KIND_WATER'])
        for pos in ((2, 2), (14, 13)):
            self.tile(*pos, k['COLL_WATER'])
        # Seal one perimeter pool within this map.
        for y in range(12, 15):
            for x in range(13, 16):
                if (x, y) != (14, 13):
                    self.tile(x, y, k['COLL_WALL'])
        h.call('ComputeWildMonReach')
        bank, addr = h.symbols['wWildHabitatCandidates']

        def pool(habitat):
            self.write('wWildMonSpawnHabitat', k[habitat])
            count = h.call('BuildWildHabitatPool')
            return {h.mem[bank, addr + i] for i in range(count)}, count

        # Grid origin is (1,2) in unpadded map coordinates.
        self.assertEqual(pool('HABITAT_WATER'), ({1}, 1))
        land, count = pool('HABITAT_FLOOR')
        self.assertGreater(count, 0)
        self.assertEqual(len(land), count)
        self.assertNotIn(1, land)
        self.assertNotIn(11 * 15 + 13, land)

    def test_shore_candidate_needs_a_surf_entry(self):
        h, k = self.h, self.K
        self.player()
        self.write('wPlayerTileCollision', 0)
        self.write('wWildMonSpawnHabitat', k['HABITAT_WATER'])
        self.write('wWildSpawnKind', k['WILD_KIND_WATER'])
        self.write('wWildMonSpawnMode', 2)  # covered map entry
        self.write('wWildSpawnStrict', 0)
        self.tile(4, 8, k['COLL_WATER'])
        self.wall_with_gap(gap_collision=k['COLL_WALL'])
        for gap, accepted in ((k['COLL_WALL'], False),
                              (0xb0, False), (0x33, False),
                              (0, True), (k['COLL_WATER'], True)):
            with self.subTest(gap=hex(gap)):
                self.tile(6, 8, gap)
                h.call('ComputeWildMonReach')
                h.reg.D, h.reg.E = 8, 12
                h.call('CheckWildMonSpot')
                self.assertEqual(not bool(h.reg.F & 0x10), accepted)

    def test_ledges_cannot_prove_a_way_back(self):
        for y in range(16):
            self.tile(6, y, 0xa0)  # COLL_LEDGE_RIGHT
        self.assertTrue(self.blocked())

    def test_character_blocks_narrow_path(self):
        h, K = self.h, self.K
        self.wall_with_gap()
        addr = h.addr('wMapObjects') + K['MAPOBJECT_LENGTH']
        h.mem[addr + K['MAPOBJECT_SPRITE']] = 1
        h.mem[addr + K['MAPOBJECT_X_COORD']] = 6 + 4
        h.mem[addr + K['MAPOBJECT_Y_COORD']] = 8 + 4
        self.assertTrue(self.blocked())
        h.mem[addr + K['MAPOBJECT_SPRITE']] = 0
        self.assertFalse(self.blocked())

    def wild(self, species, profile, pos, *, slot=0, home=None, habitat='HABITAT_FLOOR'):
        slot_addr = self.h.addr('wWildMons') + slot * self.K['WILDMON_LENGTH']
        for member, value in (('SPECIES', self.K[species]), ('LEVEL', 5),
                              ('TRAITS', profile), ('HABITAT', self.K[habitat])):
            self.h.mem[self.h.bank('wWildMons'), slot_addr + self.K['WILDMON_' + member]] = value
        assoc = self.h.addr('wWildMapObjects') + slot * self.K['MAPOBJECT_LENGTH']
        self.h.mem[assoc + self.K['MAPOBJECT_OBJECT_STRUCT_ID']] = slot + 1
        for member, value in (('MapObjectIndex', self.K['FIRST_WILD_OBJECT'] + slot),
                              ('MapX', pos[0]), ('MapY', pos[1]),
                              ('LastMapX', pos[0]), ('LastMapY', pos[1]),
                              ('InitX', (home or pos)[0]), ('InitY', (home or pos)[1]),
                              ('Walking', 0xff)):
            self.write(f'wObject{slot + 1}{member}', value)
        return slot_addr + self.K['WILDMON_ALERT']

    def write(self, name, value):
        self.h.mem[self.h.addr(name)] = value

    def read(self, name):
        return self.h.mem[self.h.addr(name)]

    def player(self, state='PLAYER_NORMAL', *, x=12, y=12, moving=False):
        for name, value in (('wPlayerMapX', x), ('wPlayerMapY', y),
                            ('wPlayerState', self.K[state]), ('wPlayerWalking', 0xff),
                            ('hJoyDown', self.K['PAD_RIGHT'] if moving else 0),
                            ('wScriptRunning', 0), ('wRepelEffect', 0),
                            ('wWildHoneySteps', 0), ('wWildMonBumped', 0)):
            self.write(name, value)

    def move_wild(self, routine='GetWildMonStep', slot=0):
        obj = self.h.addr(f'wObject{slot + 1}Struct')
        self.h.reg.B, self.h.reg.C = obj >> 8, obj & 0xff
        direction = self.h.call(routine)
        return None if self.h.reg.F & 0x10 else direction

    def test_species_select_their_profile(self):
        profiles = dict(SENTRET='TIMID', EEVEE='CURIOUS', BEEDRILL='AGGRESSIVE',
                        URSARING='TERRITORIAL', SLOWPOKE='PASSIVE', GEODUDE='STATIONARY',
                        CHANSEY='ELUSIVE', MAGIKARP='SCHOOLING')
        self.write('wCurForm', 0)
        for species, profile in profiles.items():
            self.write('wTempWildMonSpecies', self.K[species])
            self.assertEqual(self.h.call('GetWildMonTraits') & 7, self.K['WILD_' + profile])
        self.write('wCurForm', self.K['EXTSPECIES_MASK'])
        self.assertEqual(self.h.call('GetWildMonTraits'), self.K['WILD_PASSIVE'])

    def test_walk_run_bike_and_elusive_speed(self):
        k = self.K
        for state, distance in (('PLAYER_NORMAL', 1), ('PLAYER_RUN', 3), ('PLAYER_BIKE', 4)):
            with self.subTest(state=state):
                self.player(state, moving=True)
                self.wild('SENTRET', k['WILD_TIMID'], (12 + distance, 12))
                self.assertEqual(self.move_wild(), 4 * k['STEP_WALK'] + k['RIGHT'])
        self.wild('CHANSEY', k['WILD_ELUSIVE'], (14, 12))
        self.player('PLAYER_BIKE')
        self.assertIsNone(self.move_wild())
        self.player(moving=True)
        self.assertEqual(self.move_wild(), 4 * k['STEP_BIKE'] + k['RIGHT'])
        self.write('wScriptRunning', 1)
        self.assertIsNone(self.move_wild())

    def test_curious_night_and_honey(self):
        k = self.K
        self.player()
        self.wild('EEVEE', k['WILD_CURIOUS'] | k['WILD_HONEY'], (15, 12))
        self.assertEqual(self.move_wild(), k['LEFT'])
        self.player(moving=True)
        self.assertIsNone(self.move_wild())
        self.write('wWildHoneySteps', 12)
        self.write('wWildHoneyX', 15)
        self.write('wWildHoneyY', 14)
        self.assertEqual(self.move_wild(), k['DOWN'])
        self.player()
        self.wild('HOOTHOOT', k['WILD_CURIOUS'] | k['WILD_NOCTURNAL'], (15, 12))
        self.write('wTimeOfDay', k['NITE'])
        self.assertEqual(self.move_wild(), k['LEFT'])
        self.write('wTimeOfDay', k['DAY'])
        # Daytime has stationary odds and never triggers a directed approach.
        for _ in range(16):
            self.move_wild()
            self.assertEqual(self.read('wObject1Range'), 0)

    def test_schooling_follows_and_leaves_space(self):
        k = self.K
        self.player()
        for slot, x in enumerate((12, 15)):
            self.wild('MAGIKARP', k['WILD_SCHOOLING'], (x, 14), slot=slot,
                      habitat='HABITAT_WATER')
        self.assertEqual(self.move_wild(slot=1), k['LEFT'])
        self.write('wObject2MapX', 14)
        self.assertIsNone(self.move_wild(slot=1))
        self.write('wObject1Walking', 4 * k['STEP_WALK'] + k['RIGHT'])
        self.assertEqual(self.move_wild(slot=1), k['RIGHT'])

    def test_lunge_keeps_tiles_clear_and_cannot_cross_barriers(self):
        k = self.K
        self.player()
        alert = self.wild('BEEDRILL', k['WILD_AGGRESSIVE'], (13, 12))
        self.assertIsNone(self.move_wild())
        self.assertEqual(self.h.mem[self.h.bank('wWildMons'), alert], 1)
        self.assertEqual(self.read('wObject1Direction'), 4 * k['LEFT'])
        for collision, origin, bump in ((k['COLL_WALL'], 0, 0), (0, k['COLL_LEFT_WALL'], 0),
                                        (0, 0, k['FIRST_WILD_OBJECT'])):
            with self.subTest(collision=collision, origin=origin):
                self.tile(8, 8, collision)
                self.write('wObject1LastTile', origin)
                self.move_wild('StepFunction_FromMovement.WildMon')
                self.assertEqual(self.read('wWildMonBumped'), bump)
                self.assertEqual(self.read('wObject1MapX'), 13)
        self.write('wWildMonBumped', 0)
        self.wild('BEEDRILL', k['WILD_AGGRESSIVE'], (13, 12), habitat='HABITAT_GRASS')
        self.move_wild('StepFunction_FromMovement.WildMon')
        self.assertEqual(self.read('wWildMonBumped'), 0)
        self.tile(8, 8, k['COLL_TALL_GRASS'])
        # The follower can temporarily share the player's tile, for example
        # after turning. A battle request doesn't move the wild Pokémon there.
        follower = self.h.addr('wMapObjects') + k['FOLLOWER_OBJECT'] * k['MAPOBJECT_LENGTH']
        self.h.mem[follower + k['MAPOBJECT_SPRITE']] = k['SPRITE_FOLLOWER_MON']
        self.h.mem[follower + k['MAPOBJECT_OBJECT_STRUCT_ID']] = 2
        self.write('wObject2MapX', 12)
        self.write('wObject2MapY', 12)
        self.move_wild('StepFunction_FromMovement.WildMon')
        self.assertEqual(self.read('wWildMonBumped'), k['FIRST_WILD_OBJECT'])
        self.assertEqual(self.read('wObject1MapX'), 13)

    def test_territorial_return_and_limit(self):
        k = self.K
        self.player(x=14, y=12)
        alert = self.wild('URSARING', k['WILD_TERRITORIAL'], (13, 12), home=(12, 12))
        self.h.mem[self.h.bank('wWildMons'), alert] = 1
        self.assertEqual(self.move_wild(), 4 * k['STEP_WALK'] + k['RIGHT'])
        flags = sum(1 << k['WILD_STEP_' + flag + '_F'] for flag in ('TERRITORY', 'ATTACK', 'QUICK'))
        self.assertEqual(self.read('wObject1Range'), flags)
        self.write('wPlayerMapX', 15)
        self.assertEqual(self.move_wild(), 4 * k['STEP_WALK'] + k['LEFT'])
        self.assertEqual(self.h.mem[self.h.bank('wWildMons'), alert], 0)
        self.write('wObject1MapY', 14)
        self.move_wild('CheckWildMonStepTile')
        self.assertTrue(self.h.reg.F & 0x10)
        self.write('wObject1LastMapY', 15)
        self.move_wild('CheckWildMonStepTile')
        self.assertFalse(self.h.reg.F & 0x10)

    def test_wild_visibility_uses_full_sprite_and_scroll_offsets(self):
        h = self.h
        self.write('wXCoord', 20)
        self.write('wYCoord', 20)
        for x, y, visible in ((-1, 4, False), (0, 4, True), (9, 4, True), (10, 4, False),
                              (4, -1, False), (4, 8, True), (4, 9, True), (4, 10, False)):
            h.reg.D, h.reg.E = 20 + x, 20 + y
            h.call('WildMonTileMayBeVisible')
            self.assertEqual(bool(h.reg.F & 0x10), visible, (x, y))

        actor = h.addr('wObject1Struct')
        self.write('wObject1SpriteX', 160)
        self.write('wObject1SpriteY', 144)
        self.write('wObject1SpriteXOffset', 0)
        self.write('wObject1SpriteYOffset', 0)
        self.write('wPlayerBGMapOffsetY', 0)
        for scroll, visible in ((255, True), (0, False), (1, False)):
            self.write('wPlayerBGMapOffsetX', scroll)
            h.reg.B, h.reg.C = actor >> 8, actor & 255
            h.call('WildMonPixelsVisible')
            self.assertEqual(bool(h.reg.F & 0x10), visible, scroll)

    def test_connection_and_archive_preserve_identity_and_settled_position(self):
        h, k = self.h, self.K
        self.wild('GEODUDE', k['WILD_TERRITORIAL'], (30, 15), home=(29, 16))
        self.write('wObject1LastMapX', 31)
        self.write('wObject1Sprite', k['SPRITE_WILD_MON'])
        self.write('wObject1SpriteX', 48)
        self.write('wObject1SpriteY', 67)
        self.write('wPalFlags', 1 << k['DISABLE_DYN_PAL_F'])
        self.write('wObjectFollow_Leader', 255)
        self.write('wObjectFollow_Follower', 255)
        b, origins = h.symbols['wWildActiveOrigins']
        h.mem[b, h.addr('wWildDormantCursor')] = 0
        old_map = (k['GROUP_ROUTE_29'], k['MAP_ROUTE_29'])
        for i, value in enumerate((*old_map, 0, 0)):
            h.mem[b, origins + i] = value
        for axis, old, new in (('X', 30, 0), ('Y', 14, 12)):
            self.write('wLastMap' + axis + 'Coord', old)
            self.write('w' + axis + 'Coord', new)
        actor = h.addr('wObject1Struct')
        h.reg.B, h.reg.C = actor >> 8, actor & 255
        h.call('RebaseWildMonConnection')
        self.assertEqual((self.read('wObject1MapX'), self.read('wObject1MapY')), (0, 13))
        self.assertEqual((self.read('wObject1SpriteX'), self.read('wObject1SpriteY')), (48, 67))

        self.write('wXCoord', 15)
        self.write('wObject1SpriteX', 208)
        self.write('wObject1SpriteXOffset', 0)
        self.write('wPlayerBGMapOffsetX', 0)
        self.write('hMapObjectIndexBuffer', 1)
        h.reg.B, h.reg.C = actor >> 8, actor & 255
        h.call('ArchiveWildMonIfFar')
        self.assertEqual(self.read('hMapObjectIndexBuffer'), 1)
        self.assertEqual(self.read('wObject1Sprite'), 0)
        self.assertEqual(h.mem[b, h.addr('wWildMons')], 0)
        dormant = h.addr('wWildDormant')
        row = [h.mem[b, dormant + i] for i in range(k['DORMANT_WILD_LENGTH'])]
        self.assertEqual(row[0], k['GEODUDE'])
        self.assertEqual(row[6], k['WILD_TERRITORIAL'])
        self.assertEqual(row[8:], [31, 15, 29, 16, *old_map])

        # The record stays dormant while its tile is visible, then restores
        # the same actor when the approach band can cover the graphics load.
        self.write('wMapGroup', old_map[0])
        self.write('wMapNumber', old_map[1])
        self.write('wUsedObjectPals', 0)
        self.write('wYCoord', 12)
        self.write('wXCoord', 30)
        h.mem[0xff40] = 0  # graphics requests complete immediately with LCD off
        h.call('TryActivateDormantWildMon')
        self.assertEqual(h.mem[b, dormant], k['GEODUDE'])
        self.write('wXCoord', 32)
        h.call('TryActivateDormantWildMon')
        self.assertEqual(h.mem[b, dormant], 0)
        self.assertEqual(h.mem[b, h.addr('wWildMons')], k['GEODUDE'])
        self.assertEqual((self.read('wObject1MapX'), self.read('wObject1MapY')), (31, 15))
        self.assertEqual((self.read('wObject1InitX'), self.read('wObject1InitY')), (29, 16))

    def test_six_offscreen_actors_can_activate_when_budgets_allow(self):
        h, k = self.h, self.K
        self.write('wXCoord', 20)
        self.write('wYCoord', 20)
        self.write('wMapGroup', k['GROUP_ROUTE_29'])
        self.write('wMapNumber', k['MAP_ROUTE_29'])
        self.write('wUsedObjectPals', 0)
        self.write('wPalFlags', 1 << k['DISABLE_DYN_PAL_F'])
        for i in range(1, k['NUM_OBJECT_STRUCTS']):
            self.write(f'wObject{i}MapObjectIndex', 255)
        bank, base = h.symbols['wWildDormant']
        h.mem[0xff40] = 0
        for i, (x, y) in enumerate((x, y) for x in (18, 31) for y in (20, 24, 28)):
            row = (k['GEODUDE'], 1, 0, 5, 0, k['HABITAT_FLOOR'], 0, 0,
                   x, y, x, y, k['GROUP_ROUTE_29'], k['MAP_ROUTE_29'])
            for j, value in enumerate(row):
                h.mem[bank, base + i * k['DORMANT_WILD_LENGTH'] + j] = value
        for _ in range(6):
            h.call('TryActivateDormantWildMon')
            self.assertTrue(h.reg.F & 0x10)
        self.assertEqual(h.call('CountWildMons'), 6)

    def test_graphical_budget_reserves_weather_and_an_object_struct(self):
        h = self.h
        for used, weather, allowed in ((112, 0, True), (116, 0, False),
                                       (112, 1, False), (96, 1, True)):
            with self.subTest(used=used, weather=weather):
                self.write('wOverworldWeatherCooldown', weather)
                h.call('CheckWildGraphicalRoom', a=used)
                self.assertEqual(bool(h.reg.F & 0x10), allowed)
        for slot in range(1, self.K['NUM_OBJECT_STRUCTS']):
            self.write(f'wObject{slot}MapObjectIndex', slot)
        h.call('CheckWildGraphicalRoom', a=0)
        self.assertFalse(h.reg.F & 0x10)

    def test_approaching_resident_wakes_before_earlier_record(self):
        h, k = self.h, self.K
        self.write('wXCoord', 20)
        self.write('wYCoord', 20)
        self.write('wPlayerDirection', k['OW_RIGHT'])
        self.write('wMapGroup', k['GROUP_ROUTE_29'])
        self.write('wMapNumber', k['MAP_ROUTE_29'])
        self.write('wUsedObjectPals', 0)
        self.write('wPalFlags', 1 << k['DISABLE_DYN_PAL_F'])
        bank, base = h.symbols['wWildDormant']
        h.mem[0xff40] = 0
        for i, x in enumerate((18, 30)):
            row = (k['GEODUDE'], 1, 0, 5, 0, k['HABITAT_FLOOR'], 0, 0,
                   x, 24, x, 24, k['GROUP_ROUTE_29'], k['MAP_ROUTE_29'])
            for j, value in enumerate(row):
                h.mem[bank, base + i * k['DORMANT_WILD_LENGTH'] + j] = value
        h.call('TryActivateDormantWildMon')
        self.assertTrue(h.reg.F & 0x10)
        self.assertEqual(self.read('wObject1MapX'), 30)
        self.assertEqual(h.mem[bank, base], k['GEODUDE'])
        self.assertEqual(h.mem[bank, base + k['DORMANT_WILD_LENGTH']], 0)

    def test_local_habitat_census_separates_water_land_and_other_maps(self):
        h, k = self.h, self.K
        group, number = k['GROUP_ROUTE_29'], k['MAP_ROUTE_29']
        self.write('wMapGroup', group)
        self.write('wMapNumber', number)
        self.write('wXCoord', 20)
        self.write('wYCoord', 20)
        self.wild('GEODUDE', k['WILD_PASSIVE'], (24, 24))
        bank, base = h.symbols['wWildDormant']
        for i, (x, origin) in enumerate(((18, number), (32, number), (18, number + 1))):
            row = (k['GEODUDE'], 1, 0, 5, 0, k['HABITAT_WATER'], 0, 0, x, 24, x, 24, group, origin)
            for j, value in enumerate(row):
                h.mem[bank, base + i * k['DORMANT_WILD_LENGTH'] + j] = value
        h.call('CountLocalWildMons')
        self.assertEqual((self.read('wWildLandResidents'), self.read('wWildWaterResidents')), (1, 1))

    def test_neutral_palette_sharing_requires_exact_loaded_key(self):
        h = self.h
        self.write('wUsedObjectPals', 1 << 2)
        self.write('wLoadedObjPalType', 1 << 2)
        self.write('wLoadedObjPal2', 0x34)
        h.mem[h.addr('wLoadedObjPalGlows') + 2] = 0
        h.mem[h.addr('wLoadedObjPalPrevGlows') + 2] = 0
        h.call('HasUsedNeutralObjPalette', a=0x34)
        self.assertTrue(h.reg.F & 0x10)
        h.call('HasUsedNeutralObjPalette', a=0x43)
        self.assertFalse(h.reg.F & 0x10)
        h.mem[h.addr('wLoadedObjPalPrevGlows') + 2] = 1
        h.call('HasUsedNeutralObjPalette', a=0x34)
        self.assertFalse(h.reg.F & 0x10)
        self.write('wUsedObjectPals', 1 << 6)
        self.write('wLoadedObjPalType', 1 << 6)
        self.write('wLoadedObjPal6', 0x34)
        h.mem[h.addr('wLoadedObjPalGlows') + 6] = 0
        h.mem[h.addr('wLoadedObjPalPrevGlows') + 6] = 0
        h.call('HasUsedNeutralObjPalette', a=0x34)
        self.assertFalse(h.reg.F & 0x10)

    def test_vertical_wild_movement_reserves_rows_for_other_actors(self):
        h, k = self.h, self.K
        for slot, pos in enumerate(((30, 24), (26, 25), (34, 26))):
            self.wild('GEODUDE', k['WILD_PASSIVE'], pos, slot=slot)
            self.write(f'wObject{slot + 1}Sprite', k['SPRITE_WILD_MON'])
        moving = h.addr('wObject1Struct')
        h.reg.B, h.reg.C = moving >> 8, moving & 255
        h.reg.D, h.reg.E = 30, 25
        h.call('CheckWildMonMotionRow')
        self.assertTrue(h.reg.F & 0x10)
        self.write('wObject3Sprite', 0)
        h.reg.B, h.reg.C = moving >> 8, moving & 255
        h.reg.D, h.reg.E = 30, 25
        h.call('CheckWildMonMotionRow')
        self.assertFalse(h.reg.F & 0x10)

    def test_sweet_honey_lure_lasts_twelve_steps_and_uses_player_tile(self):
        k = self.K
        self.player()
        self.write('wStatusFlags', 0)
        self.write('wStatusFlags2', 0)
        self.write('wMapGroup', k['GROUP_ROUTE_29'])
        self.write('wMapNumber', k['MAP_ROUTE_29'])
        self.write('wPlayerTileCollision', k['COLL_TALL_GRASS'])
        self.write('wGrassEncounterRate', 20)
        self.h.call('_SweetHoney')
        self.assertEqual(self.read('wFieldMoveSucceeded'), 1)
        bank, address = self.h.symbols['SweetHoneyLureScript']
        self.assertEqual(self.read('wQueuedScriptBank'), bank)
        script = self.h.addr('wQueuedScriptAddr')
        self.assertEqual(self.h.mem[script] | self.h.mem[script + 1] << 8, address)
        self.assertEqual((self.read('wWildHoneySteps'), self.read('wWildHoneyX'),
                          self.read('wWildHoneyY')), (12, 12, 12))
        self.write('wPlayerStepFlags', 1 << k['PLAYERSTEP_STOP_F'])
        self.write('wGrassEncounterRate', 0)
        for remaining in (*range(11, -1, -1), 0):
            self.h.call('WildMonStep')
            self.assertEqual(self.read('wWildHoneySteps'), remaining)
        self.write('wMapGroup', k['GROUP_PLAYERS_HOUSE_1F'])
        self.write('wMapNumber', k['MAP_PLAYERS_HOUSE_1F'])
        self.h.call('SetWildHoneyLure')
        self.assertFalse(self.h.reg.F & 0x10)


if __name__ == '__main__':
    unittest.main()
