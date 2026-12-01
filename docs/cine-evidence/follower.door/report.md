# Follower through a door warp (Cherrygrove Pokemon Center)

`follower.door` — bundle for ROM `polishedcrystal-3.2.3.gbc`

## Provenance

| | |
|---|---|
| ROM SHA-1 | `2dbf84cbd59fe91d03fc0000948e5b21c68a7e2c` |
| symbols SHA-1 | `248a17502ee8483c67adca26f943bb93db65f0cc` |
| commit | `5291713b8` (working tree had uncommitted changes) |
| emulator | PyBoy (not cycle-exact; CGB), seed 1 |
| start state | `newgame_totodile` (cached) |
| frames | 470 (scene window from frame 150) |
| inputs | 10 button presses (gameplay); 2 injections (listed below) |
| staging | a test staging recipe: this is **not** proof the scene is naturally reachable |
| attempts | 1 |
| unexpected battle | no |

Injections:

- frame 0: `{"op": "teleport", "map": "CHERRYGROVE_CITY", "x": 29, "y": 8, "settle": 150}`
- frame 150: `{"op": "write", "name": "wRepelEffect", "value": 250, "k": 0}`

## Resources (scene window)

Sprites on screen at most 19 of 40; at most 5 on one scanline (limit 10); 0 of 321 frames missed (0.0%).

## Beats

- frame 150, mark: five steps from the Pokemon Center door
- frame 150, mark: walking to the door
- frame 152, script: ChangeDirectionScript
- frame 248, script: WarpToNewMapScript
- frame 250, mark: inside
- frame 312, script: ChangeDirectionScript
- frame 319, script: WarpToNewMapScript
- frame 340, script: BottlesObjectsFar
- frame 341, script: WarpToNewMapScript
- frame 410, mark: back out

## Ledger observations this scene bears on

| Ledger | This run | Source |
|---|---|---|
| L73 | reproduced as a review candidate: the follower vanishes at a map change and re-emerges from under the player (1 finding; see the frames) | no source reference |

## Source evidence (what the script text requests)

## Detector findings (review candidates; none is a verdict)

| id | level | kind | frames | script | detail |
|---|---|---|---|---|---|
| F04 | candidate | follower-respawn | 259-329 | WarpToNewMapScript | at the map change the follower vanished and stayed hidden under the player for the rest of the stay (70 frames; it comes out only after the player has walked, which they did not before leaving) |
| F01 | context | actor-entrance | 267-267 | WarpToNewMapScript | TEACHER first appears in place at (1,6), 4 tiles from the player |
| F02 | context | actor-entrance | 267-267 | WarpToNewMapScript | LADY first appears in place at (9,4), 4 tiles from the player |
| F03 | context | actor-entrance | 345-345 | WarpToNewMapScript | GRAMPS first appears in place at (32,6), 3 tiles from the player |

## Annotations

- **N1** (owner, observation, open): Followers disappear and respawn between zones (owner playtest, Dec 1 2026). Door case.

Open `review.html` for frame stepping.
