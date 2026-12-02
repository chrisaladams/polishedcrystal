# Comparison: shamouti.power_of_one

| | A (`shamouti_power_of_one`) | B (`shamouti_experiment_reload`) |
|---|---|---|
| ROM SHA-1 | `68ae5a312198` | `50a466502809` |
| commit | `c88e0ded5`+ | `c88e0ded5`+ |
| frames | 2396 | 2396 |
| most sprites | 40 | 40 |
| most per scanline | 9 | 9 |
| missed frames | 0 | 0 |

## Beats (frames from the scene window start)

| beat | A | B | change |
|---|---|---|---|
| beside the object | 0 | 0 | same |
| interaction with ShamoutiRestoreBeacons | 0 | 0 | same |
| ShamoutiRestoreBeacons | 5 | 5 | same |
| Script_earthquake.script | 19 | 19 | same |
| GiveKeyItemScript | 1727 | 1727 | same |
| ShamoutiGiveSilverWing | 1932 | 1932 | same |
| script ended | 2096 | 2096 | same |

## Actors at each shared beat (name, tile, facing, state)

| beat | result |
|---|---|
| beside the object | same |
| interaction with ShamoutiRestoreBeacons | same |
| ShamoutiRestoreBeacons | same |
| Script_earthquake.script | same |
| GiveKeyItemScript | same |
| ShamoutiGiveSilverWing | same |
| script ended | same |

## Findings

- in both: 12
- only in A (gone in B): 0
- only in B (new in B): 0


Frame strip (A above B, one column per shared beat): `compare-before-after-reload-prototype-strip.png`
