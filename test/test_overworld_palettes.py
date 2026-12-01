#!/usr/bin/env python3
"""Direct ROM checks for overworld glow lookup and palette slot selection."""
from pathlib import Path
import sys
import unittest

from rom_harness import Harness, find_build, load_symbols

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'meta_sim'))
from oracle_pipeline import rgbasm_values


class OverworldPaletteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rom, sym = find_build(str(ROOT))
        symbols = load_symbols(sym)
        cls.h = Harness(rom, symbols, stack=symbols['wStackTop'][1] - 16)
        cls.K = rgbasm_values([
            'OBJ_GLOW_NONE', 'OBJ_GLOW_DAY', 'OBJ_GLOW_AQUARIUM',
            'OBJ_GLOW_LANTERN', 'OBJ_GLOW_DRAGON_SHRINE', 'OBJ_GLOW_NITE',
            'OBJ_GLOW_LAVA', 'COLL_CAMPFIRE_GLOW', 'COLL_AQUARIUM_GLOW',
            'COLL_LANTERN_GLOW', 'COLL_RIGHT_WALL_GLOW', 'COLL_LEFT_WALL_GLOW',
            'COLL_CAVE_MOUTH_GLOW', 'COLL_LAVA_GLOW', 'COLL_LADDER_GLOW',
            'COLL_SHRINE_LAMP_GLOW', 'OBJECT_SPRITE', 'OBJECT_LENGTH',
            'NUM_OBJECT_STRUCTS', 'OBJECT_TILE_COLLISION',
            'SCAN_OBJECTS_FIRST_F', 'PAL_OW_WEATHER', 'NO_DYN_PAL_APPLY',
        ], None)

    @classmethod
    def tearDownClass(cls):
        cls.h.stop()

    def put(self, name, value, offset=0):
        self.h.mem[self.h.addr(name) + offset] = value

    def get(self, name):
        return self.h.mem[self.h.addr(name)]

    def test_glow_for_every_collision_byte(self):
        self.h.prepare()
        k = self.K
        for i in range(k['NUM_OBJECT_STRUCTS']):
            self.put('wObjectStructs', int(i == 0), i * k['OBJECT_LENGTH'] + k['OBJECT_SPRITE'])
        suffixes = {
            'CAMPFIRE': 'DAY', 'AQUARIUM': 'AQUARIUM', 'LANTERN': 'LANTERN',
            'RIGHT_WALL': 'DRAGON_SHRINE', 'LEFT_WALL': 'DRAGON_SHRINE',
            'CAVE_MOUTH': 'NITE', 'LAVA': 'LAVA', 'LADDER': 'LAVA',
            'SHRINE_LAMP': 'DRAGON_SHRINE',
        }
        expected = {k[f'COLL_{tile}_GLOW']: k[f'OBJ_GLOW_{glow}']
                    for tile, glow in suffixes.items()}
        for collision in range(256):
            self.put('wObjectStructs', collision, k['OBJECT_TILE_COLLISION'])
            self.h.call('RefreshObjectGlowTypes')
            self.assertEqual(self.get('wObjectGlowTypes'),
                             expected.get(collision, k['OBJ_GLOW_NONE']), hex(collision))

    def set_slots(self):
        self.h.prepare()
        for slot in range(8):
            self.put('wLoadedObjPal0', 0xff, slot)
            self.put('wLoadedObjPalGlows', 0, slot)
            self.put('wLoadedObjPalPrevGlows', 0, slot)
        for name in ('wLoadedObjPalType', 'wUsedObjectPals', 'wNeededObjPalGlow',
                     'wPrevNeededObjPalGlow', 'wCurWeather', 'wOverworldWeatherCooldown'):
            self.put(name, 0)
        self.put('wPalFlags', 1 << self.K['SCAN_OBJECTS_FIRST_F'])

    def test_type_glow_and_weather_remain_part_of_slot_selection(self):
        k = self.K
        for slot in range(8):
            with self.subTest(slot=slot):
                self.set_slots()
                self.put('wLoadedObjPal0', 0x34, slot)
                self.put('wLoadedObjPalType', 1 << slot)
                self.put('wNeededPalType', 0)
                self.h.call('MarkUsedPal', a=0x34)
                self.assertEqual(self.get('wUsedObjectPals'), 0)
                self.put('wNeededPalType', 1)
                self.put('wLoadedObjPalPrevGlows', k['OBJ_GLOW_DAY'], slot)
                self.h.call('MarkUsedPal', a=0x34)
                self.assertEqual(self.get('wUsedObjectPals'), 0)
                self.put('wPrevNeededObjPalGlow', k['OBJ_GLOW_DAY'])
                if slot == k['PAL_OW_WEATHER']:
                    self.put('wOverworldWeatherCooldown', 1)
                    self.h.call('MarkUsedPal', a=0x34)
                    self.assertEqual(self.get('wUsedObjectPals'), 0)
                    self.put('wOverworldWeatherCooldown', 0)
                self.assertEqual(self.h.call('MarkUsedPal', a=0x34), slot)
                self.assertEqual(self.get('wUsedObjectPals'), 1 << slot)

    def test_new_palette_marks_the_first_free_slot(self):
        self.set_slots()
        self.put('wPalFlags', self.K['NO_DYN_PAL_APPLY'])
        bank, addr = self.h.symbols['wPalFadeDelayFrames']
        self.h.mem[bank, addr] = 0
        self.put('wNeededPalType', 0)
        self.put('wNeededPalIndex', 0)
        self.put('wNeededMonPalLight', 0xff)
        self.put('wUsedObjectPals', 0x1f)
        self.assertEqual(self.h.call('MarkUsedPal', a=0), 5)
        self.assertEqual(self.get('wUsedObjectPals'), 0x3f)
        self.assertEqual(self.h.mem[self.h.addr('wLoadedObjPal0') + 5], 0)


if __name__ == '__main__':
    unittest.main()
