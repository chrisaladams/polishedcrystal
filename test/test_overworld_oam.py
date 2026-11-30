#!/usr/bin/env python3
"""Check sprite admission, weather bounds and Fly's hide range in a built ROM."""

from pathlib import Path
import sys

from rom_harness import Harness, find_build, load_symbols

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'meta_sim'))
from oracle_pipeline import rgbasm_values


def check_object_admission(h, start, end):
    k = rgbasm_values([
        'NUM_OBJECT_STRUCTS', 'OBJECT_LENGTH', 'OBJECT_SPRITE', 'OBJECT_FLAGS2',
        'OBJECT_FACING', 'OBJECT_SPRITE_X', 'OBJECT_SPRITE_Y', 'HIGH_PRIORITY',
        'SPRITE_UPDATES_DISABLED_F', 'FACING_FISH_UP',
    ], None)
    base = h.addr('wObjectStructs')
    stride = k['OBJECT_LENGTH']
    h.mem[base:base + k['NUM_OBJECT_STRUCTS'] * stride] = [0] * (k['NUM_OBJECT_STRUCTS'] * stride)
    h.mem[h.addr('wStateFlags')] = 1 << k['SPRITE_UPDATES_DISABLED_F']
    for label in ('wPlayerBGMapOffsetX', 'wPlayerBGMapOffsetY', 'hUsedWeatherSpriteIndex'):
        h.mem[h.addr(label)] = 0
    # Player and nine visible actors fit. An eleventh is fully off-screen and
    # gets visited before the other actors. Put the player in the last pass.
    for i in range(11):
        obj = base + i * stride
        h.mem[obj + k['OBJECT_SPRITE']] = 1
        h.mem[obj + k['OBJECT_SPRITE_X']] = 160 if i == 1 else i * 12
        h.mem[obj + k['OBJECT_SPRITE_Y']] = 20 + 32 * (i % 3)
    h.mem[base + k['OBJECT_FLAGS2']] = k['HIGH_PRIORITY']
    marker = 0x71
    h.mem[end] = marker
    h.call('_UpdateSprites')
    assert h.mem[h.addr('hUsedOAMIndex')] == end - start, 'ten visible facings should fit'
    assert h.mem[h.addr('wPlayerCurrentOAMSlot')] == 0, 'player must have its four reserved entries'
    assert h.mem[end] == marker, 'object allocation wrote past shadow OAM'

    h.mem[base + k['OBJECT_FACING']] = k['FACING_FISH_UP']
    h.call('_UpdateSprites')
    assert h.mem[h.addr('hUsedOAMIndex')] == (8 * 4 + 5) * 4, 'fishing must retain its fifth entry'
    assert h.mem[h.addr('wPlayerCurrentOAMSlot')] == 16, 'player body index must exclude the fishing line'
    assert h.mem[end] == marker, 'fishing allocation wrote past shadow OAM'


def check_weather_scan(h, start, end):
    used = h.addr('hUsedOAMIndex')
    for addr in range(start, end, 4):
        h.mem[addr] = 32
    h.mem[end] = 160  # looks free, but is owned by sprite-animation WRAM
    h.mem[used] = end - start
    h.call('ScanForEmptyOAM')
    assert h.reg.F & 0x10, 'full OAM must reject the adjacent WRAM entry'

    h.mem[used] -= 4
    h.mem[start + 4] = 160  # an object hidden by the scanline limiter
    h.call('ScanForEmptyOAM')
    assert h.reg.F & 0x10, 'weather must not claim the hidden object entry'
    h.mem[start] = 160
    h.call('ScanForEmptyOAM')
    assert not h.reg.F & 0x10 and (h.reg.D << 8 | h.reg.E) == start, 'the last weather slot should still work'


def check_fly_hide(h, start, end):
    slot = h.addr('wPlayerCurrentOAMSlot')
    for addr in range(start, end + 16):
        h.mem[addr] = 42
    h.mem[slot] = end - start
    h.call('HidePlayerSprite')
    assert all(h.mem[a] == 42 for a in range(end, end + 16)), 'absent player must leave adjacent WRAM alone'
    h.mem[slot] = end - start - 16
    h.call('HidePlayerSprite')
    assert all(h.mem[a] == 160 for a in range(end - 16, end, 4)), 'Fly should hide all four player tiles'
    assert h.mem[end] == 42, 'Fly wrote past shadow OAM'


def main():
    rom, sym = ((sys.argv[1], sys.argv[1][:-4] + '.sym') if len(sys.argv) > 1 else find_build())
    symbols = load_symbols(sym)
    h = Harness(rom, symbols, stack=symbols['wStackTop'][1] - 16)
    start, end = (h.addr(name) for name in ('wShadowOAM', 'wShadowOAMEnd'))
    try:
        check_weather_scan(h, start, end)
        check_object_admission(h, start, end)
        check_fly_hide(h, start, end)
    finally:
        h.stop()
    print('Overworld OAM admission, weather bounds and Fly hide checks passed')


if __name__ == '__main__':
    main()
