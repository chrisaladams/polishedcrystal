# Native Pokémon sizes: findings and proposed design

Status: **analysis and design checkpoint. No engine change and no prototype ROM yet.** The ROMs are unchanged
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

## Not done, and what each needs

| Item | State |
|---|---|
| Native-size Charizard in the ROM (follower, wild, cycling, NPCs, doors, weather, grass, battles) | not implemented; needs the architecture above |
| Size-aware admission and its measurements (OAM and scanline peaks, VRAM, palettes, frame pacing, density, restoration, cinematics) | design only; PyBoy/SameBoy runs need the prototype |
| Rendered comparison of Charizard beside ordinary Pokémon | art-level comparison rendered in the local scratchpad (private); in-game comparison needs the prototype |
| Phase A naming of the remaining sprites | `atlasview.py` plus `verify_atlas.py`; about 230 blocks left |

Baseline for later comparison: the adaptive-population numbers in `docs/adaptive-wild-population.md` (peak 36 OAM entries,
10 per scanline, zero over-limit scanlines in 97,432 sampled frames).
