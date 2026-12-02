# Comparison: route29.dawn

| | A (`route29_dawn`) | B (`route29_dawn-sameboy-save`) |
|---|---|---|
| ROM SHA-1 | `68ae5a312198` | `68ae5a312198` |
| commit | `c88e0ded5`+ | `c88e0ded5`+ |
| frames | 4654 | 4650 |
| most sprites | 30 | 30 |
| most per scanline | 8 | 8 |
| missed frames | 0 | 0 |

## Beats (frames from the scene window start)

| beat | A | B | change |
|---|---|---|---|
| Route 29, tutorial armed | 0 | 0 | same |
| walking into the tutorial trigger | 0 | 0 | same |
| ChangeDirectionScript | 2 | 1 | -1 |
| Route29Tutorial2 | 41 | 40 | -1 |
| walked into the tutorial trigger | 40 | 40 | same |
| ShowEmoteScript | 42 | 41 | -1 |
| Route29TutorialScript | 393 | 392 | -1 |
| Route29FinishTutorial | 2176 | 2175 | -1 |
| GiveItemScript | 2368 | 2367 | -1 |
| GiveItemScript.FinishGiveItem | 2398 | 2397 | -1 |
| Route29DawnScene | 2681 | 2680 | -1 |
| dawn scene over | 4414 | 4410 | -4 |

## Actors at each shared beat (name, tile, facing, state)

| beat | result |
|---|---|
| Route 29, tutorial armed | same |
| walking into the tutorial trigger | same |
| ChangeDirectionScript | same |
| walked into the tutorial trigger | same |
| Route29Tutorial2 | same |
| ShowEmoteScript | same |
| Route29TutorialScript | same |
| Route29FinishTutorial | same |
| GiveItemScript | same |
| GiveItemScript.FinishGiveItem | same |
| Route29DawnScene | same |
| dawn scene over | same |

## Findings

- in both: 12
- only in A (gone in B): 1
- only in B (new in B): 0

  - gone in B: sprite-over-textbox  (Route29TutorialScript)

Frame strip (A above B, one column per shared beat): `compare-pyboy-vs-sameboy-strip.png`
