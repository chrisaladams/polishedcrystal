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

This section originally tracked a four-slot build with a cave-boundary regression. The follow-up checkpoints and their test results are recorded below.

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

## 11. Population utilization and frame pacing

The [adaptive population playtest](adaptive-wild-population.md) measures the later renderer-based admission gate, projected dormant activation order and five-resident covered entry against the National Park optimization baseline. This section records the earlier six-slot refinement.

The refinement keeps six graphical slots, 16 dormant records and the existing save format. The compatible PyBoy runs compare `4131b759` (four slots), `f11a977` (initial six slots), and the refined build.

### Admission and workload

- Placement now visits up to 14 distinct off-screen tiles from a randomized start. The perimeter is sampled without weighting the direction the player faces. The three-tile resident separation, valid collision, active scene buffers and door checks still apply. Graphics wait for a later step unless continuing in the present direction would reveal the new resident on the next step.
- Land uses the existing flood-fill population allowance. A shore with sufficient sampled water and a water encounter table has a separate allowance of two nearby aquatic residents. The census counts live actors and nearby prepared records so a blocked activation cannot build up a backlog. Surfing uses the reachable water allowance. Grass, clearings, shorelines and cave rock continue to affect land placement through the habitat preferences. Land species share one allowance across those terrains. Regional encounter tables, slot probabilities, encounter-rate multipliers, forms and time-of-day inputs are unchanged.
- The reach query caches its collision-to-reach translation for the current terrain mode. Every real path query still rebuilds the local flood from current map blocks and object positions. Shore surveys are advisory for two tiles of travel, and aquatic placement from shore avoids a land flood. The dormant scan uses direct record offsets. Placement, graphical activation and a special resident's attempt share the completed-step workload.
- The palette check can admit a dormant resident that reuses an already-in-use palette. It checks the exact palette key, type and neutral glow state, excludes the weather slot, and leaves form and shininess in the original palette lookup.
- Activation and vertical movement both consider destination and in-flight tile rows. At most two wild actors reserve overlapping rows in that forecast, leaving six scanline entries for other actors and effects. VBlank can now copy the overworld sprite table only after object composition, weather and the existing scanline limiter finish. Previously, VBlank could take the table partway through that work. That race was reproduced in National Park with 12 candidate sprites on a scanline in the table copied to emulated hardware OAM.
- The live and dormant allocations remain unchanged. The added working state uses 11 bytes of banked WRAM, six in bank 1 and five in bank 2. The linker reports four free bytes in fixed WRAM, four in bank 1 and 1,324 in bank 2. The build keeps 13 object structs and a 4 MiB ROM image.

### Reproduce the profiles

Use the ROM with matching symbols. The sampler injects position, time and bike/surf state. Movement, turns, retraces, menus and the Route 29 connection use actual input. `--encounters` runs the battle entry routine before restoring the fixture to continue the sample. The report separates contact dispatches from battle starts and uses completed tile steps as the encounter denominator. Trainers, warps and blocked routes can shorten samples. The same scenarios are used on each ROM, and encounter or collision differences can make the resulting paths differ.

```sh
python3 utils/wild/measure.py polishedcrystal-3.2.3.gbc /tmp/wild-7.json 95 \
  ROUTE_29 ROUTE_32 ROUTE_40 ILEX_FOREST UNION_CAVE_1F LAKE_OF_RAGE NATIONAL_PARK \
  --seed 7 --frame-oam --encounters --connection
python3 utils/wild/measure.py polishedcrystal-3.2.3.gbc /tmp/wild-surf.json 75 \
  LAKE_OF_RAGE ROUTE_40 ROUTE_41 --seed 7 --mode surf --frame-oam
```

Use seed 29 for the second walk and `--mode run` or `--mode bike` for the faster modes. The JSON includes candidate rejection labels, active-slot histograms, local habitat populations, total dormant-cache occupancy across maps, frame gaps, setup time, palette use, exact reactivation matches, and separate frame samples for shadow and DMA OAM. The DMA scanline count includes objects hidden horizontally because line selection uses their Y coordinate. An older ROM reports only the gates exposed by its symbols. Graphics timings and spawn-attempt timings can overlap. Map setup uses elapsed emulator frames as well as VBlank deltas because setup can run with the LCD disabled.

### Regression checkpoints

The R4 checkpoint's 125 regression runs comprised 117 PyBoy runs and eight SameBoy model runs. The eight were two Violet Outskirts warp configurations, three Lake of Rage configurations and three Rising Star HUD configurations. `f11a977` added three wild-density tests and one seamless presence test. Its reported 121 was the PyBoy subset, and its default regression plan contained 129 runs. No R4 tests were removed, replaced or consolidated. The refinement adds three direct ROM tests for the habitat census, exact palette reuse and vertical scanline reservations.

### Two-seed walking results

Seeds 7 and 29 each requested 95 moving samples per time of day on seven maps. The walking lag figures below divide missed frames by measured frames. Population means are weighted by moving samples. The measured spawn maximum differs from the earlier nine-map comparison because this run used different maps, seeds and battle handling.

| Measure | Four slots | Initial six slots | Refined six slots |
|---|---:|---:|---:|
| Moving samples | 3,982 | 3,824 | 3,890 |
| Mean visible / peak visible | 0.99 / 4 | 1.18 / 5 | 1.14 / 4 |
| Mean active / peak active | 1.27 / 4 | 2.02 / 5 | 2.06 / 6 |
| Samples with at least four active | 4.5% | 10.5% | 10.7% |
| Mean dormant / peak dormant on the current map | — | 1.38 / 15 | 1.22 / 8 |
| Empty-screen frequency | 44.0% | 35.0% | 35.1% |
| Visible creations / ordinary removals | 135 / 0 | 0 / 0 | 0 / 0 |
| Off-screen graphical activations | — | 236 | 251 |
| Exact archive restores | — | 112 / 112 | 137 / 137 |
| Missed walking frames | 5.18% | 6.23% | 4.95% |
| Longest consecutive miss | 10 | 10 | 6 |
| Average / maximum spawn cost in VBlanks | 0.34 / 7 | 0.47 / 8 | 0.24 / 4 |
| Average / maximum graphics cost in VBlanks | — | 0.74 / 2 | 0.63 / 2 |
| Average / maximum covered map setup in emulator frames | 28.05 / 35 | 29.48 / 35 | 29.19 / 34 |
| Peak DMA OAM visible entries / on a scanline | 38 / 12 | 38 / 12 | 34 / 10 |
| Frames with over 10 in DMA OAM | 3 / 91,681 | 3 / 88,281 | 0 / 90,242 |

Route 32 averaged 0.16 visible aquatic residents across seeds, up from 0.06. Lake of Rage rose from 0.07 to 0.21 while Route 40 fell from 0.36 to 0.17 on foot. Union Cave averaged 1.98 visible, up from 1.42. National Park held at 2.01 vs. 2.02 visible, with walking lag falling from about 13.2% to 8.6%. Ilex Forest averaged 0.95 vs. 1.04 visible. The average across maps did not increase in this sample. Six slots were occupied on five walking samples, so the comparison gives little reason to expand the slot count.

Four further walking seeds (3, 11, 19 and 43, with up to 110 samples per time of day) confirmed the trade-off. Across 8,827 initial and 8,985 refined moving samples, mean visible density was 1.17 in both builds, visible aquatic density rose from 0.13 to 0.18, empty screens fell from 33.2% to 32.0%, and missed frames fell from 6.38% to 5.37%. All six slots were occupied on 22 initial samples and 14 refined samples. Route 29 and Route 32 were quieter overall, while Union Cave increased from 1.30 to 1.98 visible. The additional refined runs had zero visible lifecycle events and 314 exact reactivations in 314 attempts.

The initial six-slot profiles hit 435 shared crowding checks, the busy-object gate 213 times and the palette gate 186 times. The refined walk considered 3,692 candidate positions. Unreachable terrain blocked 791, wrong terrain blocked 771, preferred-habitat checks blocked 481, and active/dormant spacing blocked 80 and 11 respectively. There were 79 habitat-cap denials and 1,243 cooldown skips. The row check blocked 225 admissions and motion prediction deferred 173 vertical moves. The palette reserve was reached 44 times and 19 of those calls found an exact reusable palette. Busy-object admission was denied 123 times, and 288 dormant-record visits deferred a resident already inside the viewport. There were four activation visits with all six slots full and no observed live object allocator failures. These are gate counts. A record or the same position may be tried on successive steps. Flood calls fell from 339 to 294. The refined calls averaged 1.42 elapsed emulator frames and never crossed more than two VBlanks. The old ROM exposed no exit symbol for measuring an individual flood.

The two Route 29 crossings into Cherrygrove each retained all three outgoing graphical residents through the boundary, with zero visible creations or removals. The 42 walking menu checks preserved the resident identities and generated no lifecycle events. `--encounters` observed 217 battle starts in 4,674 completed steps, compared with 186 in 4,532 on the initial six-slot build. In Union Cave, the refined build started 79 battles across both seeds, up from 38. Each refined seed encountered five distinct resident keys, with one resident triggering as many as 22 starts as the fixture rewound. These values measure real battle entry under the test route. Continuous play that finishes or flees battles needs a separate measurement before interpreting the rate as encounter balance.

| Refined movement mode | Moving samples | Mean visible / peak visible | Peak active | Exact archive restores | Frames over 10 in DMA OAM |
|---|---:|---:|---:|---:|---:|
| Running | 1,220 | 1.75 / 4 | 6 | 66 / 66 | 0 / 19,762 |
| Cycling | 1,113 | 1.81 / 4 | 5 | 113 / 113 | 0 / 17,175 |
| Surfing | 1,237 | 1.60 / 5 | 6 | 193 / 193 | 0 / 58,821 |

The faster modes also used seeds 7 and 29 at morning, day and night. All had zero visible creations, activations and ordinary removals. National Park cycling still missed 34.5–38.8% of measured frames. The same seed-29 case missed 38.9% on the initial six-slot build.

The remaining opportunities are to evaluate prioritizing already established off-screen residents by time to reach the camera, check which nearby water can be reached by Surf, and profile National Park's fast-movement work by subsystem. The candidate counts favor improving terrain selection and failed-work scheduling before revisiting resident spacing or adding graphical slots.

### Validation and limits

The final PyBoy runs passed 121 regression and 117 general checks, with one Gearboy cross-check skipped. All 20 direct ROM tests and `make test` passed. Two full wild-behavior sweeps found zero problems across 517 and 513 Pokémon with different save fixtures. They also exercise the save, Repel, Sweet Honey, roaming, shiny palette and Bug-Catching Contest paths. The full follower sprite and palette check passed for 394 Pokémon and forms.

The ordinary map reachability audit passed. Its exhaustive wild-spawn extension flagged 14 covered-entry positions on the refinement and seven on `f11a977` with the same save. The 14 positions all had the open-water collision. The audit checks reachability from map entrances, while shoreline placement checks nearby water and its encounter table. The refined build produced more audit flags, including in Olivine and Vermilion ports. Whether these water positions have a legal Surf approach during normal play remains open. Resolve that before raising shoreline population further.

The save-based postgame suite passed 24 of 27 checks with a six-member party. One of the three failed checks was the link-rules script, which passed when rerun with a Pokécenter save that had obtained a starter. The other two were the exhaustive wild-spawn audit and the Championship prize-persistence script. The prize script reported the same five failures on the initial and refined six-slot ROMs with the same fixture. The random-team script also reported Mr. Mime and Mr. Rime as a duplicate on both ROMs because it compares the first underscore-separated part of their names. The three water-zone discrepancies in the PyBoy fallback for the SameBoy encounter-table sweep reproduced exactly on the earlier ROM. Isolated 150-draw runs in Scary Cave 1F, Scary Cave Shipwreck and Slowpoke Well B1F returned the expected water species on both ROMs.

SameBoy and Gearboy were unavailable. The cable test needs the Cython serial extension, which could not be installed in this environment. The frame counts and resource use are emulator evidence. An original Game Boy Color and physical link cable still need verification.

The later [v1.0 rewards checkpoint](v1-rewards-implementation.md#championship-evidence) rechecked Championship prize persistence with verified in-game saves and virtual Cable Club sessions. The aquatic reachability and National Park cycling findings remain open.
