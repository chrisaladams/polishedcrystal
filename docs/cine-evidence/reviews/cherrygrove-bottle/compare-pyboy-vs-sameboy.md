# Comparison: cherrygrove.bottle3

| | A (`cherrygrove_bottle3`) | B (`cherrygrove_bottle3-sameboy-save`) |
|---|---|---|
| ROM SHA-1 | `68ae5a312198` | `68ae5a312198` |
| commit | `c88e0ded5`+ | `c88e0ded5`+ |
| frames | 1111 | 1115 |
| most sprites | 19 | 14 |
| most per scanline | 5 | 4 |
| missed frames | 0 | 0 |

## Beats (frames from the scene window start)

| beat | A | B | change |
|---|---|---|---|
| Cherrygrove, two bottles read | 0 | 0 | same |
| the third bottle is read | 0 | 0 | same |
| BottleThreeFar | 5 | 4 | -1 |
| BottleCheck | 208 | 207 | -1 |
| scene over | 808 | 808 | same |

## Actors at each shared beat (name, tile, facing, state)

| beat | result |
|---|---|
| Cherrygrove, two bottles read | same |
| the third bottle is read | same |
| BottleThreeFar | same |
| BottleCheck | differs: A [] / B [('LYRA', 16, 10, 12, 'not drawn')] |
| scene over | same |

## Findings

- in both: 4
- only in A (gone in B): 0
- only in B (new in B): 1

  - new in B: object-relocated SPRITE_LYRA (BottleThreeFar)

Frame strip (A above B, one column per shared beat): `compare-pyboy-vs-sameboy-strip.png`
