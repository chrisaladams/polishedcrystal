# Comparison: shamouti.power_of_one

| | A (`shamouti_power_of_one`) | B (`shamouti_power_of_one-sameboy-save`) |
|---|---|---|
| ROM SHA-1 | `68ae5a312198` | `68ae5a312198` |
| commit | `c88e0ded5`+ | `c88e0ded5`+ |
| frames | 2396 | 2432 |
| most sprites | 40 | 40 |
| most per scanline | 9 | 10 |
| missed frames | 0 | 0 |

## Beats (frames from the scene window start)

| beat | A | B | change |
|---|---|---|---|
| beside the object | 0 | 0 | same |
| interaction with ShamoutiRestoreBeacons | 0 | 0 | same |
| ShamoutiRestoreBeacons | 5 | 4 | -1 |
| Script_earthquake.script | 19 | 18 | -1 |
| GiveKeyItemScript | 1727 | 1763 | +36 |
| ShamoutiGiveSilverWing | 1932 | 1967 | +35 |
| script ended | 2096 | 2132 | +36 |

## Actors at each shared beat (name, tile, facing, state)

| beat | result |
|---|---|
| beside the object | differs: A [('MELODY', 14, 14, 0, 'off-screen')] / B [('MELODY', 14, 13, 4, 'off-screen')] |
| interaction with ShamoutiRestoreBeacons | differs: A [('MELODY', 14, 14, 0, 'off-screen')] / B [('MELODY', 14, 13, 4, 'off-screen')] |
| ShamoutiRestoreBeacons | differs: A [('MELODY', 14, 14, 0, 'visible')] / B [('MELODY', 14, 13, 4, 'off-screen')] |
| Script_earthquake.script | differs: A [('MELODY', 14, 14, 0, 'visible')] / B [('MELODY', 14, 13, 4, 'off-screen')] |
| GiveKeyItemScript | differs: A [('MELODY', 14, 14, 0, 'visible')] / B [('MELODY', 14, 13, 4, 'off-screen')] |
| ShamoutiGiveSilverWing | differs: A [('MELODY', 14, 14, 0, 'visible')] / B [('MELODY', 14, 13, 4, 'off-screen')] |
| script ended | differs: A [('MELODY', 14, 14, 0, 'visible')] / B [('MELODY', 14, 13, 4, 'off-screen')] |

## Findings

- in both: 9
- only in A (gone in B): 3
- only in B (new in B): 3

  - gone in B: actor-entrance SPRITE_BIG_LUGIA (Script_earthquake.script)
  - gone in B: actor-entrance SPRITE_MELODY
  - gone in B: actor-entrance SPRITE_MON_ICON (ShamoutiRestoreBeacons)
  - new in B: actor-entrance SPRITE_BIG_LUGIA (ShamoutiRestoreBeacons)
  - new in B: actor-entrance SPRITE_MELODY (ShamoutiRestoreBeacons)
  - new in B: actor-exit SPRITE_MELODY (ShamoutiRestoreBeacons)

Frame strip (A above B, one column per shared beat): `compare-pyboy-vs-sameboy-strip.png`
