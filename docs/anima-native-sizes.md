# Native Pokémon sizes: findings and proposed design

Status (historical): this was the analysis checkpoint, written before the hybrid renderer and the migration existed. Current state and checksums: [anima-migration.md](anima-migration.md#final-stable-checkpoint-december-3-2026) and [obj16-feasibility.md](obj16-feasibility.md). Original status line: **analysis and design checkpoint. No engine change and no prototype ROM yet.** The ROMs are unchanged
(default `7680bfad…cc0c`, Faithful `786d3e42…c11`). Purchased art stays private; nothing here contains any of it.
Companion note: `docs/anima-migration.md` (licence, overlay build, sheet layout).

## Phase A: atlas

`utils/followers/anima/` holds the tools; `atlas.json` (names and cell coordinates only) is the reusable local atlas and
`inventory.json` lists every block the parser found, so the remaining work is measurable.

- Identified by eye and checked side by side against the existing sprite (`verify_atlas.py`): 20 Gen 1 entries (the three
  starter lines up to Wartortle, Caterpie line, Weedle line, Zubat, Diglett, Dugtrio, Meowth, Golduck, Mankey, Primeape)
  and Charizard (large). Celebi from the update sheet is entered as `likely` (its colours are not canon, so only the shape
  is trusted and the game's palette applies).
- **Not identified: about 130 of 151 Gen 1 and all 100 Gen 2 Pokémon.** I did not guess them. The sheet is in Pokédex order
  within each lane but lanes mix block sizes (T1, T2, wide quadrupeds with 32 px side views, tall 16x32 and 32x32 large
  blocks, flying/curled layouts), so blocks must be named one at a time; `atlasview.py` renders labelled windows for that.
- The inventory finds 178 regular blocks in Gen 1 (17 named) and 127 in Gen 2 (0 named), plus 27 and 22 irregular
  8-column slots (large, wide, flying) that need explicit frame rectangles like Charizard's.
- Layout types found: T2 (4 frames per direction), T1 (2 frames, down/up/side), large (Charizard: down and up 16x32 x2 frames,
  side 32x32 x2 frames, no right view because the game mirrors left), wide quadrupeds, flying lanes. The separate Flying and
  Surfing sheets remain untouched for the living-world update.
- The Charizard block is an **airborne pose** (wings spread, tail out), in the walking sheet. Whether it is meant as a
  walking pose needs your decision before it replaces an ordinary walking sprite.
- Celebi update: rows 1-2 highlight, rows 3-4 no highlight; in each band columns 0-3 are normal (down 2, left 2) and
  columns 4-7 shiny, row r = down|left, r+1 = up|right. Colour correction (`EEG RAI PIN`, 256x96): Exeggutor, Raichu and
  Pinsir in the four sheet variants; it is not mapped yet (it replaces the corresponding blocks once those are named).
- Palettes: the game has 14 named overworld colours and a follower uses one light/dark pair of them (`PAL_MON_A_B`), so
  the Anima colours are reduced to the nearest pair and the three-tone order (outline, dark, light). 152 of 182 Gen 1
  blocks and 115 of 127 Gen 2 blocks are exactly three colours; Charizard is three (normal and shiny).

## Phase B: how the engine draws and budgets objects (read from source)

- Every object is an `object_struct` (13 in total, `NUM_OBJECT_STRUCTS`); the player is struct 0, the follower and up to six
  wild Pokémon are map objects that take one each (`CopyObjectStruct` takes the first free).
- **VRAM:** struct n owns 12 standing tiles at slot n·12 (structs 0-7 in bank 0, 8-12 in bank 1) and 12 walking tiles
  at +$800 (bank 0) or +64 tiles (bank 1). `GetSpriteVTile` has one precedent for more than 12 tiles: Big Gyarados
  (15 tiles) is forced into the last struct so the overflow hits nothing; Exeggutor and the sailboat do the same for bank 1.
- **Draw:** `InitSprite` (`engine/overworld/map_objects.asm`) reads a facing from the `Facings` table; each facing is a
  list of `(y, x, attributes, tile)` OAM entries with a count byte, so facings of any entry count already work (Big Snorlax
  doll: 16 entries, Big Gyarados: 16). It reserves the whole facing before writing, keeps room for the player, and culls a
  walking facing outside the camera assuming a 16x16 extent. Larger facings need a bigger cull rectangle.
- **Followers and wild Pokémon** share one loader (`LoadWalkingSpriteGFX`, `engine/overworld/follower.asm`): unpack six 16x16
  frames, copy standing and walking halves to the object's two 12-tile areas. Both are 16x16, 4 OAM entries.
- **Graphical admission** (`CheckWildGraphicalRoom`, `CanActivateWildMon`, `engine/overworld/wild_presence.asm`): fixed
  four-entry estimate per body (`WILD_FACING_OAM`), an eight-entry reserve (`WILD_OAM_RESERVE`), four more while weather
  is active, a free object struct, and at most seven used object palettes (six when the usual maximum is reached).
  VRAM is governed only implicitly, by object structs.
- **Dormant records:** 16 records keep identity and position independently of graphics (`wild_presence.asm`), so size can be
  derived at activation from species and form with no change to saved or dormant data.

## Charizard measured at native size

| Frame set | Pixels | Occupied tiles (= OAM entries) |
|---|---|---|
| down, 2 frames | 16x32 | 8 and 8 |
| up, 2 frames | 16x32 | 8 and 8 |
| left, 2 frames (right mirrors) | 32x32 | 16 and 12 |

60 occupied tiles (58 unique) across the six frames versus 24 for a normal Pokémon; 8-16 OAM entries per frame versus 4.
A tile-by-tile facing that omits transparent tiles saves 4 entries on the second side frame. Three colours, so 2bpp fits.

## Why a naive "just add a bigger sprite" does not fit

Charizard's 60 tiles do not fit the 12 + 12 tile slots, and a forced last-struct slot (the Gyarados trick) overlaps the next
walking region in bank 1 (standing 48-79 against walking 64-123) and runs past tile 127 for walking frames. One large
Pokémon in the last struct would work only by design luck and would block every other use of that struct.

## Proposed architecture (needs your approval before engine work)

1. **Size classes from the atlas.** A generated table maps species and form to a class with its per-direction frame size,
   occupied-tile facings and graphical cost. Class 1 is today's 16x16 (4 entries, one struct); larger classes carry
   `(structs, OAM entries per direction, tiles per direction)`. Logical position stays one 16x16 cell; the art hangs from
   the bottom-centre of that cell.
2. **Span reservation.** A large Pokémon claims `ceil(tiles / 12)` adjacent object-struct tile slots in one VRAM bank
   (standing area and walking area), and those structs are marked reserved. Charizard needs two slots per area when only the
   current direction is resident.
3. **Per-direction tile streaming.** Keep only the facing direction's standing and walking tiles in VRAM (down or up: 16, side:
   up to 32 across both areas) and queue a `Request2bpp` copy on a direction change, as the existing loaders do for a new sprite.
   Compressed per-direction strips live in ROM. No frame is stretched or synthesised; a missing direction (for example the
   missing right view) uses the mirror, and a block with no up view stays on its existing small sprite until real art exists.
4. **Facing sets per class** generated with the strips, with transparent tiles dropped, and a size-aware cull rectangle in
   `InitSprite`.
5. **Size-aware admission.** Replace the fixed four-entry estimate with the actual cost of each resident plus the candidate:
   OAM entries from the class, projected scanline overlap from the objects' x-intervals (the 10-per-line limit, with a
   32-wide body counting four entries on a line), free struct span, palette count, weather, the player and follower,
   cinematic reservations, and the next step's viewport entry. A large resident displaces nothing: if its cost does not fit,
   it stays dormant, exactly as a full house does today. The six active slots, sixteen dormant records, encounter rolls,
   habitat choice and shiny logic are untouched.
6. **Menus and icons** keep the existing 16x16 mini/icon for large Pokémon (cropping or scaling would degrade the art).

## Charizard prototype: implemented (checkpoint, emulator evidence only)

Owner approvals applied: adjacent VRAM slot reservation, Charizard's airborne pose as its normal overworld movement
(Pokémon need not walk; flyers may fly or hover when the art supports it). No purchased art is committed: the strip and the
facing data are generated into git-ignored paths by `utils/followers/anima/make_large.py` and enabled by the Makefile only when
`gfx/followers_large_private/*.png` exists (`-DLARGE_FOLLOWERS`). A checkout without them builds the ordinary game: empty
stand-ins satisfy the dependency scan and `IsLargeSpecies` is false. **A ROM built with the overlay must not be published.**

### Architecture as built

- **Deviation from the proposal, reported:** the prototype does not stream per direction. All four directions (stand 36
  tiles, walk 36 tiles) stay resident in object structs 10-12 (VRAM1 tiles 24-59 and 88-123, the 36 tiles fit the 12-per-struct
  layout exactly). A direction change therefore rewrites no VRAM and cannot show a half-updated sprite: atomic by construction.
  The load itself (`LoadLargeActorGFX`) uses the blocking `Request2bpp`, so the object is first drawn only after all 72 tiles are
  in place. Streaming stays an optimisation for blocks that do not fit (its cost is quantified below).
- `engine/overworld/large_actor.asm`: `LargeObjectPlan` (called from `CopyObjectStruct`), `LeadIsLarge`, `LargeLoadWanted`,
  `LoadLargeActorGFX`, `LargeWildMayActivate`. `OBJECT_FLAGS2` bit 7 (`LARGE_ACTOR`, previously unused) marks struct 10 and is cleared
  with the struct, so no free-point hooks are needed. Two WRAM0 bytes (`wLargePlan`, `wLargeSearchLimit`); no save change.
- `InitSprite` translates the follower/wild step facings 0-15 of a flagged struct to `FACING_LARGE_0..15` (generated tables in the
  same bank; right = mirrored left via `OAM_XFLIP`, bottom row `RELATIVE_ATTRIBUTES` for grass priority) and culls by the real
  extent (up to 32x32 around the 16x16 cell) instead of 16x16. Art is anchored bottom-centre on the logical cell; logical collision
  stays one cell.
- Reservation: while the lead is a large species and a follower is due (`CanHaveFollower`), ordinary objects use structs 1-9 only,
  so the follower always gets its block (priority over optional wild activation). A large wild takes the block only when no large
  follower exists or is due; otherwise it stays dormant (`LARGE_PLAN_REFUSE`, existing failure semantics keep the record). If the
  block is taken when a follower spawns, the follower falls back to its 16x16 sprite.
- Admission (`wild_presence.asm`): `AdjustForLarge` counts a large actor at its widest facing (16 entries), not the current pose,
  and counts resident wilds as full bodies (map-entry bursts are admitted before anything is drawn); `LargeWildOAMRoom` and
  `CheckDormantLargeRoom` use a 16-entry body for a large candidate and keep a refused large record from being retried first every
  step. Nothing changes when no large actor is out or due (small-Pokémon path unchanged). Six active slots and sixteen dormant
  records are untouched.
- Menu icons, palettes and `GetFollowerWalkingSprite` data are unchanged.

### Measured (PyBoy 2.9.0, CGB; `python3 -m qa.large_prototype walk|turns|battles|sameboy|clips`)

Seventy-step random walks x three times of day, same seed and fixture, per scenario. Baseline = small follower (Pidgey) with the
same ROM. `full` = draws dropped because shadow OAM was full (`InitSprites.full`).

| Map / scenario | visible wilds (mean) | peak OAM | peak per scanline | full events |
|---|---|---|---|---|
| Route 29 small follower | 2.58 | 28 | 9 | 0 |
| Route 29 Charizard follower | 1.79 | 40 | 10 | 0 |
| Route 29 Charizard + wild Charizards offered | 1.40 | 40 | 8 | 0 |
| Route 29 small follower + wild Charizards | 2.36 | 34 | 10 | 0 |
| Route 36 small follower | 1.73 | 28 | 10 | 0 |
| Route 36 Charizard follower | 1.38 | 40 | 10 | 0 |
| Route 36 Charizard + wild Charizards offered | 1.24 | 38 | 10 | 0 |
| Route 36 small follower + wild Charizards | 1.93 | 26 | 10 | 0 |
| Ilex Forest (follower rare: the map fills the object slots) | 0.9-1.6 | 16-28 | 6 | 0 |

- Zero scanlines over 10 and zero dropped draws in every scenario above. An earlier build that admitted wilds against the
  current pose dropped 7-16 draws (80 with wild Charizards) on Routes 29/36; the widest-facing reservation removed them.
- **Cost, stated plainly:** while a large follower is out, visible wild density falls about 30% on Route 29 and 20% on Route 36
  (Charizard holds 16 of the 40 entries when it faces sideways). Density without a large actor is unchanged: the no-overlay and
  small-follower runs match the baseline ROM (grass share 0.34-0.42 vs 0.39, visible mean 2.10 vs 2.07 over five timing variants).
- Wild Charizard with a small follower: activates into struct 10, three fresh activations/battles/flees ran clean; with a Charizard
  follower, offered wild Charizards stay dormant (never visible, no despawn of existing wilds; a refusal removes nothing).
- Direction-change cost (48 alternating steps): VRAM requests 22 and tiles requested 264 for **both** a small and the Charizard
  follower (the large follower adds none); frame lag 29 vs 31 of 1151 frames. If the block were streamed instead, each change would
  queue 16 tiles (down/up: 8 standing + 8 walking) or up to 32 (sides), 256-512 bytes: small per change, but a back-and-forth
  cycle of turns would repeat it every step and would need the "visually atomic" guard (draw the old pose until the copy
  completes). The resident design avoids all of it at the price of three structs.
- Battles before/after: Charizard follower with a wild Pidgey (battle, run, follower back, struct flag intact); small follower with
  a wild Charizard (battle, run, block cleaned); Charizard + Charizard (second refused). Invariant "flag only on an owning
  follower/wild" held on every frame.
- SameBoy (CGB-E): same scripted zig-zag: peak OAM 26-28, peak 6-8 per scanline, zero full events, lag 2.5-6%; the large follower
  was resident on all 192 samples. In the SameBoy wild-Charizard run the offered record happened not to activate (the planter
  offers one at a time); the wild case is covered by the PyBoy runs above and the footage.
- Existing suite on the overlay ROM (`qa/run.py regression`, PyBoy): see "Regression" below.

### Regression

Final full `qa/run.py regression` (PyBoy) on the overlay ROM at the checkpoint: **147 pass, 1 fail**. The failure is the statistical
share in `test_wild_density.wild_density_land` (grass share on Route 36, needs >= 0.35 of a handful of samples). An earlier run
of the same suite also failed `wild_density_habitats` (Water types by water, >= 0.5 of five). On the no-overlay ROM the same two
tests fail the same way (the other wild tests pass). The shares measured on the **baseline ROM** across five timing variants were
0.39 (grass) and 0.16 (shore), so these two thresholds are not stable even without this change (the baseline passes only by a
lucky deterministic draw). They are reported, not "fixed" here; overall population means match the baseline.

### Known limitations and recommendations

- The side (airborne) view is 32 wide over a 16-wide logical cell: it visibly overlaps the player and adjacent NPCs/scenery
  (one-cell collision kept as instructed). Recommend deciding whether the follower should draw behind the player (priority) and
  whether side facings should shift a few pixels away from the player; footage `follower_turns` shows it.
- Only one large actor at a time (the block is fixed at structs 10-12); NPC capacity drops from twelve to nine objects while one
  is out; the Charizard follower is absent on maps whose own objects fill the follower slot (Ilex Forest) exactly as a small one is.
- Palette is the existing shared Charizard pair (3 colours); the anime art has a richer body shading that the 2-bit sheet already
  reduces. A per-species overworld palette is a separate decision.
- A large follower swapped in via the menu while a wild large holds the block falls back to 16x16 until the next respawn.
- Not measured: weather and map-connection crossings under large load beyond the existing suite, hardware (no physical console).
- For the full migration: generalise `IsLargeSpecies` to the species table, allow wide-but-short (2-struct) and long (Gyarados-like)
  classes in the same planner, make the block size per species (so small walkers keep structs free), and add real streaming only
  for species that cannot be resident. Remaining sprite-block identification is still deferred.

Reproduction: ROM hashes and fixtures are in the commit message trail; overlay ROM sha256 `bd84070d...` (private, not published).
No-overlay builds at this checkpoint: default `58043058...`, Faithful `5ebbc420...` (baselines before the prototype: default
`7680bfad...`, Faithful `786d3e42...`; free space 1,950,291 -> 1,949,752 bytes, +539 B). Footage and SameBoy screenshots are kept outside the
repository (`/home/user/private_footage`).

## Not done, and what each still needs (before the prototype)

| Item | State |
|---|---|
| Native-size Charizard in the ROM (follower, wild, cycling, NPCs, doors, weather, grass, battles) | not implemented; needs the architecture above |
| Size-aware admission and its measurements (OAM and scanline peaks, VRAM, palettes, frame pacing, density, restoration, cinematics) | design only; PyBoy/SameBoy runs need the prototype |
| Rendered comparison of Charizard beside ordinary Pokémon | art-level comparison rendered in the local scratchpad (private); in-game comparison needs the prototype |
| Phase A naming of the remaining sprites | `atlasview.py` plus `verify_atlas.py`; about 230 blocks left |

Baseline for later comparison: the adaptive-population numbers in `docs/adaptive-wild-population.md` (peak 36 OAM entries,
10 per scanline, zero over-limit scanlines in 97,432 sampled frames).
