# Comparison: follower.connection

| | A (`follower_connection-before`) | B (`follower_connection`) |
|---|---|---|
| ROM SHA-1 | `e28d623e0a8a` | `2dbf84cbd59f` |
| commit | `5291713b8` | `5291713b8` |
| frames | 770 | 770 |
| most sprites | 15 | 23 |
| most per scanline | 5 | 5 |
| missed frames | 0 | 0 |

## Beats (frames from the scene window start)

| beat | A | B | change |
|---|---|---|---|
| Route 29, west end | 0 | 0 | same |
| walking west | 0 | 0 | same |
| ChangeDirectionScript | 2 | 2 | same |
| crossed into the next map | 280 | 280 | same |
| back again | 590 | 590 | same |

## Findings

- in both: 4
- only in A (gone in B): 2
- only in B (new in B): 1

  - gone in B: actor-entrance 234
  - gone in B: actor-exit 234
  - new in B: object-relocated SPRITE_BALL_CUT_TREE

Frame strip (A above B, one column per shared beat): `compare-follower-connection-strip.png`
