# Adaptive wild population playtest

Baseline `aace8e711` on `claude/sleepy-ramanujan-kc278b`. The original `v1.0-hardware-playtest-2026-11-30` tag and National Park ROM remain fallbacks.

## Checkpoint

The three-actor covered-entry ceiling and eight-object admission gate limited population even with spare graphical slots. Terrain also matters. In the baseline walks, 940 of 3,246 examined positions failed reachability and 410 failed terrain. Spacing was a less frequent rejection.

- **A implemented.** At completed steps, activation reads the last composed object OAM usage and checks for a free object structure before scanning dormant records. It reserves four entries for the proposed facing, eight for other actors and effects, and four extra while weather is active or clearing. Live destination and in-flight row checks, palette reserves and exact palette reuse still apply. A single cache pass retains the first eligible fallback and prefers a resident that would enter the view on the next step. A resident already in view remains dormant.
- **B remains open.** The existing reach grid, bounded perimeter search, encounter tables and Fuchsia Surf-access rule govern candidates. The gate counts favor further work on eligible terrain sampling.
- **C partially implemented.** Up to five residents can appear on covered entry, within the same eight attempts and the existing terrain, palette, row and spacing checks. Covered entry estimates four OAM entries per visible object. Exploration can use all six graphical slots. The sixteen dormant records remain available.
- **D focused emulator validation.** Runtime room estimates use the prior composition and live positional guards. Independent VRAM accounting, CPU-aware admission, a stationary scheduler and a full eligible-habitat index remain open.

## Matched PyBoy samples

Seeds 7 and 29, up to 42 moving samples per time of day, with frame-by-frame DMA OAM checks. Walking covered Route 29, Route 32, National Park, Ilex Forest, Union Cave 1F, Lake of Rage and Route 40. Cycling covered the Park and Route 29. Surfing covered Route 32, Lake of Rage and Route 40. Movement used actual inputs. Setup staged the map, time and movement mode. Route restarts, trainers and encounters can change the paths and sample counts.

| Mode | Samples | Mean visible / peak | Mean active / peak | Six active | Empty | Missed VBlanks / longest streak | Peak DMA OAM / scanline | Exact restores |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Walk | 1,764 → 1,636 | 1.19 / 4 → 1.63 / 5 | 1.85 / 6 → 2.39 / 6 | 2 → 37 | 31.0% → 30.6% | 4.16% / 6 → 4.63% / 7 | 36 / 10 → 36 / 10 | 36/36 → 34/34 |
| Bike | 470 → 504 | 1.84 / 5 → 2.45 / 5 | 3.54 / 6 → 4.44 / 6 | 15 → 83 | 6.6% → 7.1% | 24.70% / 11 → 24.02% / 7 | 38 / 10 → 36 / 10 | 54/54 → 94/94 |
| Surf | 659 → 658 | 1.50 / 4 → 1.62 / 4 | 2.37 / 6 → 2.49 / 6 | 2 → 19 | 11.9% → 9.3% | 1.89% / 6 → 1.98% / 5 | 38 / 8 → 36 / 8 | 56/56 → 63/63 |

Walking visible means across seeds were 1.74 → 2.90 on Route 29, 1.46 → 2.81 on Route 32 and 1.60 → 3.04 in National Park. Ilex declined from 1.39 to 1.17 and Union Cave from 1.65 to 1.56. The Lake of Rage walking sample saw no wild residents in either build. Park cycling misses changed from 34.93% and 33.47% to 31.75% and 32.70%. Route 29 cycling changed from 15.62% and 13.34% to 13.72% and 19.07%.

Both builds logged zero visible creations, activations and ordinary removals. The candidate had zero over-limit scanlines across 92,906 sampled DMA frames. Peak spawn costs in walk, bike and Surf were 5/5/4 → 5/4/4 VBlanks. Peak activation costs were 1/2/2 → 1/1/1. The longest walking map setup was 42 emulator frames, up from 38. Candidate walking reach and terrain rejections were 846 and 479 out of 3,404 examined positions. The new graphical gate rejected 126 walking, 21 cycling and 44 surfing checks. Counts include repeat visits.

Replay with `WILD_PROBES=1 python3 utils/wild/measure.py ROM OUT.json 42 MAPS --seed 7 --frame-oam`. Repeat with seed 29 and use `--mode bike` or `--mode surf` for the respective map groups. Natural encounter rates and physical GBC timing are unverified.

The short battle-entry probe that rewinds the fixture logged 12 starts in 291 steps on baseline and 106 in 336 on the candidate. Route 32 accounted for 82 candidate starts, with one resident repeated 41 times. In a separate continuous Route 32 smoke from (8,40) at midday, the controller walked 70 successful moves on each build and resolved battles through the battle menu without rewinding. It encountered one wild battle on baseline and three on the candidate. This sample is too short to establish the natural encounter rate. Both builds retained all three outgoing live residents in the Route 29 to Cherrygrove crossing.

## Release build

Passed 23 direct wild tests, including graphical reservations, projected activation order, Surf reachability, six-slot use, identity persistence and Sweet Honey. Direct OAM/weather/Fly, three palette tests and nine link setup verdict cases passed. The Fuchsia and Route 32 reachability audit found zero problems. The software-clock smoke passed legacy and backup save recovery, the contest timer and Continue.

The release adds 79 bytes of banked ROM with no RAM allocation changes. Build with RGBDS 1.0.4 using `make tidy && make -j8 crystal 'COPYRIGHT=@2026 RANGI42 v3.2.3'`. The playtest file is `polishedcrystal-3.2.3-hardware-playtest-adaptive-wild.gbc`, SHA-256 `c709dfc930a586e0ec500d4bdb44cf83426c48d1415c38e84c29b3eb78b1af83`.

## Checkpoint B search experiment

Two candidates used precomputed perimeter offsets to test the existing reach grid before the full placement check. Both kept 14 full checks as a ceiling. One allowed up to 18 probes. The other allowed the final four probes only if fewer than four of the first 14 were reachable. The trials used the same two seeds, map groups and requested sample lengths as above, with `755d15e95` as the baseline.

| Mode | Baseline visible / missed VBlanks | 18-probe ceiling | Conditional four extra probes |
|---|---:|---:|---:|
| Walk | 1.63 / 4.63% | 1.52 / 4.99% | 1.51 / 4.67% |
| Bike | 2.45 / 24.02% | 2.81 / 24.04% | 2.51 / 28.89% |
| Surf | 1.62 / 1.98% | 1.46 / 2.37% | 1.38 / 1.88% |

The first trial increased cycling placements from 54 to 77 and reduced searches that found no candidate from 15 to 2. Both trials had zero visible lifecycle events or over-limit DMA scanlines, with 194/194 and 189/189 exact restores respectively. The direct reach tests passed on both trial builds, including the added perimeter and viewport checks. The first trial also passed the OAM/weather/Fly checks and the targeted Fuchsia, Route 32 and Lake of Rage reachability audit. Routes diverged after encounter and timing differences, so these are scenario measurements.

The combined trade-off did not justify replacing the playtest ROM. Checkpoint B remains open and the release uses the `755d15e95` engine. The next candidate can use collision habitat information for the existing perimeter budget, where a reachable tile can still be unsuitable.
