# Overworld wild Pokémon: the density rework

Sections 1–9 describe the original four-slot rework. Section 10 describes the current seamless spawning and persistence changes.

Status: **first pass, tested** (suite results in section 9). A targeted rework of the existing visible-wild-Pokémon system (`engine/overworld/wild_mons.asm`), requested before R5; it is *not* the living ecosystem planned for later. Evidence kinds: STATIC (the source), MEASURED (the emulator, PyBoy: a random walk by input on each map, 150 steps at each of morning, day and night; the map and start tile are placed directly), JUDGEMENT. Nothing was played by a person. Baseline: the R4 final commit (`8b981bf`; tag `r4-checkpoint`, local only).

## 1. The existing system and what held it back (STATIC, then MEASURED)

| Restriction | Where | Effect |
|---|---|---|
| **Four slots** (`NUM_WILD_MONS`), three while the screen is busy | `constants/map_object_constants.asm`, `TrySpawnWildMon` | at most 3–4 out at once, so 2–3 in sight |
| Two are put out on arrival; then **one try per step at the map's encounter chance** (2–10%) | `SpawnWildMons`, `TryWildSpawn` | a new one every 10–50 steps; the ones that leave the screen are gone for good, so the screen was usually empty |
| **Tall and long grass only** outdoors (the floor in caves) | `IsWildMonTile` | a route's open ground, shores and clearings stayed empty |
| **Water Pokémon only while you were surfing**: the table and the habitat came from the tile *you* stood on | `ChooseWildEncounter`, `CheckOnWater` | a lake seen from the shore was empty |
| Every species placed the same way (grass), whatever it is | `TrySpawnWildMon` | Pidgey and Marill stood in the same grass patch as Rattata |
| Hardware: 40 sprites, 10 a scanline (4 and 2 per Pokémon), 8 object palettes, 13 object structs | `CountVisibleObjects`, the palette rule | a spawn is refused when the screen is busy: **kept** |
| **WRAM0: 9 bytes free**; a wild slot costs 22 (14 for its map object, 8 for its record) | `ram/wram0.asm` | **the slot count cannot grow safely** (section 5) |

Measured before the rework (17 representative maps): on average **0.61 Pokémon in sight, and none in sight 60% of the time**; every one on tall grass; none on water unless surfing.

## 2. What changed

| Change | How | Constant |
|---|---|---|
| **A cap that follows the room**: 1, plus 1 for every 24 tiles you can walk to in the 15×13 window (a corridor holds 2, an open field the most, 4) | `UpdateWildMonCap`, from the length of `ComputeWildMonReach`'s queue (no extra pass) | `WILD_CAP_STEP` |
| **They come back sooner**: the map's chance doubled (the relative chances between maps are kept: 2% stays the rarest), and a spawn that found room tries a **second one** for the same reach | `TryWildSpawn`'s `.BaseRate`, `TrySpawnWildMon` | `WILD_SPAWN_SHIFT` |
| **Grass and open ground**, not only grass; plain ground needs 5 of its 8 neighbours open (not a path squeezed between trees) | habitat `HABITAT_FLOOR` outdoors, `CountOpenNeighbors` | `WILD_OPEN_NEIGHBORS` |
| **Water in sight from the shore**: a third of the spawns, when the map has water Pokémon and enough water is near, are water Pokémon chosen from the map's *water table* and put on the water (you can't reach them on foot; you can face one from the shore) | `DecideWildMonKind`, the `CheckOnWater` override, `wWildSpawnKind` | `WILD_WATER_MIN` |
| **Habitat kinds**, from the species' types: Flying types by a wall (a tree, rock, building) or in a clearing; Water types met on land by the water; Rock and Ground types in caves by the rock; water Pokémon in open water; the rest on grass first, then open ground | `GetWildMonClass`, `CheckWildMonClassSpot` | `WILDCLASS_*`, `WILD_STRICT_TRIES` |
| **Spacing and the budget**: at least 3 tiles from another wild Pokémon, not beside anyone, not on a row of the screen that already has 3 objects (10 sprites a line is the limit), not on or beside a door, stairs or cave mouth, not on the edge of the map (the ways in and out stay clear) | `CheckWildMonRoom`, `CheckWildMonDoors` | `WILD_APART`, `WILD_ROW_LIMIT` |
| **Cost control**: the cheap questions first; a spawn that worked out the room waits a step, one that found nowhere waits four | `CheckWildMonSpot`, `wWildSpawnWait` | `WILD_WAIT_*` |

**Kept exactly:** the species come from the map's own tables by the same odds (`ChooseWildEncounter` is unchanged apart from which table it reads for water seen from the shore), so **regional availability, rarity and time of day are untouched**; levels; shininess (rolled once per spawn, as before); roaming legendaries, today's rare Pokémon, Repel, Sweet Honey, the Bug-Catching Contest. **Not changed:** how often a *battle* starts: it starts only when you walk into one or face it and press A, as before. The behaviour profiles (timid ones run, aggressive ones lunge) still apply to every spawn.

## 3. Measured (MEASURED; `utils/wild/measure.py`, `qa/gb/wildpop.py`)

*Visible*: Pokémon in sight, averaged per step. *None in sight*: share of steps with none. *Lag*: frames the main loop missed, in the walking steps only. *Sprites / line*: the most seen at once, and on one scanline. Before, then after.

| Map | Visible before | after | None in sight before | after | Lag % before | after | Sprites / line before | after | Where they stand after |
|---|---:|---:|---:|---:|---:|---:|---|---|---|
| DARK_CAVE_VIOLET_ENTRANCE | 0.25 | 1.23 | 81% | 26% | 1.1 | 5.8 | 20 / 8 | 24 / 6 | floor 100% |
| ILEX_FOREST | 0.59 | 0.82 | 60% | 54% | 0.9 | 1.6 | 20 / 6 | 16 / 6 | floor 100% |
| LAKE_OF_RAGE | 0.00 | 0.25 | 100% | 79% | 0.1 | 3.5 | 28 / 6 | 32 / 6 | water 100% |
| MOUNT_MORTAR_1F_OUTSIDE | 0.78 | 0.47 | 47% | 54% | 1.2 | 2.7 | 20 / 10 | 16 / 6 | floor 92%, water 8% |
| NATIONAL_PARK | 1.07 | 1.79 | 31% | 17% | 7.0 | 11.1 | 30 / 10 | 34 / 10 | grass 84%, floor 16% |
| ROUTE_1 | 0.59 | 1.18 | 62% | 25% | 4.1 | 7.2 | 32 / 10 | 32 / 10 | floor 68%, grass 32% |
| ROUTE_26 | 0.00 | 1.52 | 100% | 5% | 11.5 | 2.3 | 16 / 6 | 24 / 6 | floor 100% |
| ROUTE_29 | 0.54 | 1.14 | 65% | 24% | 5.1 | 6.4 | 28 / 10 | 28 / 8 | floor 64%, grass 36% |
| ROUTE_30 | 1.27 | 1.54 | 28% | 18% | 5.4 | 9.6 | 34 / 10 | 34 / 10 | floor 58%, grass 42% |
| ROUTE_32 | 0.95 | 1.47 | 38% | 20% | 4.8 | 6.4 | 32 / 10 | 30 / 10 | floor 66%, water 22%, grass 12% |
| ROUTE_35 | 0.18 | 0.40 | 84% | 69% | 3.6 | 6.9 | 24 / 6 | 28 / 6 | grass 74%, floor 26% |
| ROUTE_36 | 0.52 | 0.77 | 65% | 38% | 5.7 | 2.6 | 32 / 8 | 28 / 10 | floor 94%, grass 6% |
| ROUTE_38 | 1.28 | 1.15 | 10% | 8% | 1.4 | 1.6 | 28 / 6 | 28 / 8 | floor 64%, grass 36% |
| ROUTE_41 | 0.00 | 0.21 | 100% | 83% | 0.0 | 2.8 | 8 / 4 | 16 / 6 | water 100% |
| ROUTE_42 | 0.00 | 1.27 | 100% | 26% | 11.6 | 4.2 | 16 / 6 | 24 / 6 | floor 89%, water 11% |
| UNION_CAVE_1F | 0.97 | 1.01 | 40% | 19% | 2.6 | 3.5 | 28 / 6 | 24 / 6 | floor 77%, water 23% |
| VIRIDIAN_FOREST | 1.46 | 1.55 | 17% | 14% | 4.6 | 6.2 | 28 / 10 | 24 / 10 | grass 90%, floor 10% |

**Averages over the 17 maps:** visible **0.61 → 1.05**, none in sight **60% → 34%**, lag **4.2% → 5.0%**; **no scanline ever over 10 sprites** (before or after) and **never more than 34 of 40**. Where the baseline shows 0 (Routes 26, 41 and 42, Lake of Rage) it was standing on land with no tall grass, or on a shore where water Pokémon were not allowed. The tile shares are the habitat change: grass was 100%; on routes it is now about a third grass and two thirds open ground, with water where there is some (Route 32: 22% on water).

**Reading these honestly.** The improvement is real but moderate (about 1.7×), and uneven: open routes and caves gain the most (Route 26 0 → 1.5, Route 42 0 → 1.3, the Dark Cave 0.25 → 1.2, Route 1 0.6 → 1.2), narrow wooded ones the least (Route 35 0.18 → 0.40; the Mt. Mortar slope and Route 38 did not rise, within the noise: each figure is one 450-step walk). **The ceiling is the four slots**, which are now full far more often (section 5). Frame lag rose by 0.8 points on average and by 3–4 on busy routes (Route 30 5.4 → 9.6, the National Park 7.0 → 11.1): a spawn still costs about 3 frames in one step (its reach window 1.5, the spot search 1.1, the Pokémon's object and graphics), and there are now more spawns.

## 4. Safety checks (what each requirement became)

* **Sprites and scanlines:** the old busy-screen and palette rules stand; a new spawn also refuses a row that already has 3 objects. `test_wild_density.py` fails if any sample has more than 40 sprites or 10 on a line.
* **NPCs, followers:** nobody on or beside an object (the follower included); no walking through people (the reach window already treated them as walls); a wild Pokémon still cannot step onto the follower.
* **Collision, pathways:** only reachable tiles (the old reach window); never on or beside a warp, door or stairs; never on the map edge; plain ground needs room around it. Wild Pokémon can still *wander* onto paths: a limit (section 5).
* **Encounter frequency:** the mechanism is unchanged (a battle needs your move). The share of steps with a wild Pokémon *adjacent* to the player is under 8% on every map and 3% on Route 29 (`adjacent_pct` and `within2_pct` in the harness).
* **Performance:** measured above; the cost is bounded by the waits and the cheap-first order. It is higher than before, and said so.

## 5. Engine limitations found, and not forced

1. **Four slots.** A fifth costs 22 bytes of WRAM0 and only 3 are free now (it was 9; the six new variables took six), plus a sprite id (the 4-OAM and 8-palette budget then binds). The candidates, none done: (a) move the World Championship and cup variables (about 28 bytes) to WRAMX bank 1, which has 13 free; (b) pack the 8-byte wild record to 5; (c) overlay the link-failsafe section. **(c) is rejected**: map loads clear the wild block (`ClearWildMons`), which would wipe link-battle settings carried from the desk to the battle room. (a) and (b) together might give one or two slots and touch the link and cup code; not done without a reason to risk multiplayer. **This is why the gain is about 1.7× and not more.**
2. **Frame cost.** `ComputeWildMonReach` builds a 15×13 window in about 1.5 frames, and its queue holds one-byte indices, so a larger window (spawning rarely and reusing it) would need a rewrite.
3. **No tile classes below collision.** Paths, fields and flower beds share collision values, so "important pathways" are approximated (open neighbours, doors, edges), not read from the map art; a wild Pokémon may wander onto a path.
4. **Narrow places stay quiet** (Route 35: 0.4): the cap is 2 there and the open-neighbour rule keeps spawns off paths. That is the intended trade, not a bug.
5. **A Flying type does not fly:** it uses its walking sprite on the ground near trees (there is no air layer).

## 6. Tests

* `qa/tests/test_wild_density.py` (3 tests, in the general and regression suites): every spawn is read as it is placed (a hook on `TrySpawnWildMon.place`): water Pokémon on open water, land ones on grass or ground, none beside a door or on the map edge, 3 apart, species from the map's tables (or today's sighting), shares for the preferences (grass first, Flying by a wall or in the open, Water types by the water, rock by rock); density above the old level on Routes 29 and 36, Ilex Forest and Union Cave; nothing over the sprite budget.
* `utils/wild_mons/test_wild_mons.py` (the existing behaviour test): adapted for grass-or-ground outdoors, water seen from the shore, and the roaming legendary arriving when the cap is reached; **0 problems on every map (430 wild Pokémon checked)**.
* `test_wild.py` (every encounter table, every time of day): unchanged and passing: the odds are the game's own.

## 7. Tunables

`WILD_CAP_STEP` (24), `WILD_SPAWN_SHIFT` (1: the chance ×2), `WILD_WAIT_AFTER_REACH` (1), `WILD_WAIT_NO_PLACE` (4), `WILD_ROW_LIMIT` (3), `WILD_APART` (3), `WILD_OPEN_NEIGHBORS` (5), `WILD_STRICT_TRIES` (11 of 16), `WILD_WATER_MIN` (6). A shift of 2 gave about 20% more in sight and about 2 points more lag on Routes 29 and 30 (short walks: noisy).

## 8. Resources

ROM0 146 bytes free (unchanged); WRAM0 3 bytes free (was 9); the new code is in the wild-Pokémon bank (about 1.4 KB).

## 9. Suites

**Not yet recorded.** The regression suite on this build shows failures in `test_boundaries.map_edges` (the player walks off the edge of some cave maps); the R4 checkpoint passed them, so the rework is the suspect and is being investigated. Until that is resolved and the full regression and general suites pass, this rework is **not finished**.

## 10. Seamless presence follow-up

Six graphical slots are available where terrain, object and palette budgets allow. A separate cache holds up to 16 dormant Pokémon. Each dormant record stores its species, form, shininess, encounter data, behavior, settled position, territory anchor and map. It uses no map object, live object, palette, VRAM tiles or OAM entries. The cache is temporary and bounded. Walkable map connections preserve resident records and rebase the live objects without moving their sprites on screen. Covered map entries start a fresh population. Menus keep the current population.

Covered entries populate up to three Pokémon before the LCD is enabled. The prefill samples reachable terrain and still applies the habitat and spacing checks. For species that can use several land habitats, 14 of the 20 placement attempts hold out for their preferred terrain. During exploration, the placement search is confined to the outside of the viewport. It favors the direction of travel on some attempts and samples other edges as well. New records and returning residents share the same activation budget of at most one graphical object per completed player step. The tile check includes the four-pixel lift of a 16×16 sprite, which makes part of the bottom row visible. The renderer and off-screen cleanup also account for sprite motion and camera scroll offsets. The cleanup waits for a wider band before releasing an object, so changing direction near the edge rarely requires reloading it.

Dormant Pokémon stay on their last settled tile and resume their existing movement after activation. Active script triggers have a one-tile buffer so a wild Pokémon cannot block a scene entrance. Battle and Repel contact still remove the Pokémon through the encounter path. Cached roaming legendaries are checked against their current roaming locations before activation. Connected maps start filling gradually on completed steps, instead of placing a new group directly into the camera's view at the boundary.

The ROM keeps the engine's 13 live object structs, 40 OAM entries and eight OBJ palettes. Admission leaves room for other actors and checks the proposed row. The RAM layout uses 297 bytes of banked RAM for active identity, map origin and the dormant cache. Fixed WRAM has four free bytes, compared with three at the four-slot baseline. The save format is unchanged.

Run the measurement tool with the ROM and its matching symbols beside it.

```sh
python3 utils/wild/measure.py polishedcrystal-3.2.3.gbc /tmp/wild-presence.json 90
python3 test/test_wild_reachability.py
python3 qa/run.py regression --only seamless_wild_presence --backend pyboy
```

The JSON records covered prefill, visible creation and removal, off-screen activation, density on completed steps, OAM use and retracing outcomes. It also compares a resident's identity and settled tile when it is archived and when its graphical object is restored. Timing reports count VBlanks crossed by the instrumented work and estimate missed frames across walking steps. Spawn and graphics timings can overlap when a spawn activates immediately. The reported sprite and scanline peaks are samples from emulation.

### Emulator comparison

Nine maps were sampled at morning, day and night. Map entry and time were injected. Walking and retracing used button input. Interrupted walks explain the difference in sample counts.

| Measure | Four-slot baseline | Six-slot build |
|---|---:|---:|
| Moving samples | 2,425 | 2,344 |
| Visible creation events | 86 | 0 |
| Visible exploration removals | 0 | 0 |
| Off-screen graphical activations | — | 148 |
| Exact identity and tile restores | — | 63 of 63 observed reactivations |
| Average visible per sample | 1.30 | 1.44 |
| Empty samples | 27.0% | 22.1% |
| Peak active in walks | 4 | 5 |
| Peak sprites and sprites per scanline | 32 / 10 | 34 / 10 |
| Average walking lag across moving samples | 5.0% | 5.8% |
| Longest measured spawn attempt | 7 VBlanks | 7 VBlanks |
| Longest measured graphical activation | — | 2 VBlanks |

A controlled emulator test allocated all six graphical slots. Completed out-and-back walks in Ilex Forest, Union Cave, Lake of Rage and Routes 26 and 30 reactivated original residents at their cached tiles. The National Park retrace retained a resident in the cache through the end of the walk. National Park had the largest walking-lag increase in this sample, from 6.9% to 10.7%. A separate frame-by-frame check sampled 6,464 overworld frames in National Park and on Routes 29 and 30, with a maximum of 32 sprites and 10 on a scanline. Original hardware testing is still outstanding.

The final build passed 121 PyBoy regression checks, 117 PyBoy general checks and 17 direct ROM checks. The standalone behavior smoke test reported zero problems. The general suite skipped its Gearboy cross-check. SameBoy was unavailable in this environment.
