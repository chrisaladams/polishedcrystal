# Follower across a connected-map transition (Route 29 and Cherrygrove)

`follower.connection` — bundle for ROM `polishedcrystal-3.2.3.gbc`

## Provenance

| | |
|---|---|
| ROM SHA-1 | `2dbf84cbd59fe91d03fc0000948e5b21c68a7e2c` |
| symbols SHA-1 | `248a17502ee8483c67adca26f943bb93db65f0cc` |
| commit | `5291713b8` (working tree had uncommitted changes) |
| emulator | PyBoy (not cycle-exact; CGB), seed 1 |
| start state | `newgame_totodile` (cached) |
| frames | 770 (scene window from frame 150) |
| inputs | 28 button presses (gameplay); 2 injections (listed below) |
| staging | a test staging recipe: this is **not** proof the scene is naturally reachable |
| attempts | 1 |
| unexpected battle | no |

Injections:

- frame 0: `{"op": "teleport", "map": "ROUTE_29", "x": 8, "y": 7, "settle": 150}`
- frame 150: `{"op": "write", "name": "wRepelEffect", "value": 250, "k": 0}`

## Resources (scene window)

Sprites on screen at most 23 of 40; at most 5 on one scanline (limit 10); 0 of 621 frames missed (0.0%).

## Beats

- frame 150, mark: Route 29, west end
- frame 150, mark: walking west
- frame 152, script: ChangeDirectionScript
- frame 430, mark: crossed into the next map
- frame 462, script: ChangeDirectionScript
- frame 740, mark: back again

## Ledger observations this scene bears on

| Ledger | This run | Source |
|---|---|---|
| L73 | reproduced as a review candidate: the follower vanishes at a map change and re-emerges from under the player (2 findings; see the frames) | no source reference |

## Source evidence (what the script text requests)

## Detector findings (review candidates; none is a verdict)

| id | level | kind | frames | script | detail |
|---|---|---|---|---|---|
| F04 | candidate | follower-respawn | 328-353 |  | at the map change the follower had no object for 5 frames, rested hidden under the player, and was visible again after 25 frames (struct 3 before, 4 after) |
| F05 | candidate | follower-respawn | 578-603 |  | at the map change the follower had no object for 3 frames, rested hidden under the player, and was visible again after 25 frames (struct 4 before, 1 after) |
| F01 | context | actor-exit | 173-174 |  | COOL_DUDE was last seen at (13,4) and vanishes in place |
| F02 | context | actor-entrance | 387-387 |  | GRAMPS first appears in place at (32,6), 4 tiles from the player |
| F03 | context | actor-exit | 501-502 |  | GRAMPS was last seen at (32,6) and vanishes in place |

## Annotations

- **N1** (owner, observation, open): Followers disappear and respawn between zones (owner playtest, Dec 1 2026). Connected-map case; the door case is follower.door.

Open `review.html` for frame stepping.
