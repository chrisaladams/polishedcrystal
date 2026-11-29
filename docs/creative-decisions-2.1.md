# Version 2.1 creative decisions (owner-approved)

Status: **approved by the owner** on 2026-11-29 after the whole-game creative review ([`review/master-creative-review.md`](review/master-creative-review.md)). This is the authoritative register. Where a decision here differs from a reviewer recommendation in the master review, **this document governs**. Everything the owner approved is authorization to *develop*; it is not a claim that anything is done. Status words used throughout the project docs:

| Word | Meaning |
|---|---|
| **planned** | approved, not started |
| **first pass** | implemented once; not yet reviewed or polished |
| **implemented** | works, has tests |
| **tested** | covered by regression and (where relevant) staged evidence |
| **reviewed** | read/played by a person and revised |
| **finalized** | the owner has approved it at the R6 checkpoint |

Nothing below is at "reviewed" or "finalized" yet. The Awakening of Johto v2's slices 0-16 are *implemented and tested (staged)* as **first-pass content**; the owner's decisions require much of it to be revised.

## Overall objective

The definitive Link Edition on original Game Boy Color hardware: a professionally developed Pokémon adventure that is charming, immersive, exciting, emotionally memorable, rewarding and mechanically engaging, retaining Crystal's accessibility and simplicity. Success is the quality of the complete experience, **not the quantity of content**.

## The twenty decisions

| # | Decision | Approved direction | Differs from the reviewer's recommendation? | Phase |
|---|---|---|---|---|
| D1 | Dialogue and writing | Rewrite new dialogue to be natural, expressive, authentically Pokémon. Expand meaningful conversations; shorten repetitive text without sacrificing characterization or emotion. No excessive philosophy, artificial ambiguity, repeated sentence structures, or describing what should be shown. A distinct voice per major character. | Broader: the reviewer said "keep length"; the owner permits expansion of meaningful conversation | R1 |
| D2 | Discoverability | Contextual hints via NPCs, the Field Book, environmental changes, rumors and natural discovery. Preserve mystery without obscurity; no external walkthrough or excessive trial and error. | Stronger than "hint after the prerequisite": hints also come *before*, through the world | R1-R2 |
| D3 | Adventure Album and Field Notes | Organize Field Notes into an intuitive **Adventure Album** with an individual page per adventure. Preserve meaningful discoveries; improve organization, readability, navigation; not a completionist checklist; consider illustrations, Pokémon imagery and visual representations within hardware limits. | Stronger: pages with imagery, not only a grouped list | R2, R5 |
| D4 | Rewards | Varied, meaningful rewards: items, Pokémon encounters, chances to catch or befriend, hidden-location access, cosmetics, environmental changes, new interactions. Balance against progression, economy and availability. Not every adventure needs a material reward; every one must be satisfying. | Broader than "modest items" | R2-R3 |
| D5 | The three beasts' destinations | Raikou, Entei and Suicune get **distinct locations, adventures and conclusions** reflecting their identity, abilities, mythology and behaviour. Not the same room re-tinted. Investigate the best hardware-supported implementation. | **Differs**: the reviewer recommended distinct scenes before distinct maps; the owner requires genuinely distinct places | R3 |
| D6 | Character arcs | Meaningful arcs for **Silver, Eusine, Lance and Clair**; improve other characters where the review found weakness. Development through actions, encounters, relationships, battles and memorable moments, not exposition. Preserve canon characterization. | **Differs**: the reviewer recommended Eusine first and the others as single scenes; the owner wants all four developed | R3, R1 (text fixes) |
| D7 | Celebi historical episodes | **Preserve and complete all four** episodes. Differentiate gameplay, environments, characters, purposes and discoveries. No repeated three-clue structure. Time travel must feel like an adventure into Johto's history, not reading accounts in reused rooms. | **Differs**: the reviewer suggested a verb pass on one slip and a decision on Echoes 4 later | R3, R5 |
| D8 | Dynamic legendary presence | Visible, dynamic environmental effects for **all three beasts**, developed and validated independently (scorched terrain, electrical disturbances, water clarity, weather, Pokémon reactions...). Tied to the beast's actual presence and movement where feasible. Preserve roaming and capture. | **Differs**: the reviewer recommended one pilot beast | R3, R5 |
| D9 | Remaining approved adventures | Evaluate each unfinished approved adventure individually for gameplay, characterization, exploration, tone, world-building. No padding; no removal or abandonment without consulting the owner. Recommend improvements, combinations, alternatives. No arbitrary numeric limit on adventures. | **Differs**: the reviewer suggested building three or four | R3 |
| D10 | Conclusions | Every major adventure gets a satisfying conclusion; discoveries feed the Album and the wider journey. A conclusion must not be merely another Field Note. | Stronger | R2-R4 |
| D11 | Tone | Balanced Pokémon tone: humor, warmth, friendship, competition, excitement, mystery, danger, wonder, ordinary life, emotional moments. Keep quiet scenes; they must not dominate. | Aligned (stronger than "mix") | all |
| D12 | Choices and consequences | Meaningful choices produce natural consequences (dialogue, relationships, environment, encounters, discoveries, later events). Review the unread flags and counters. No unnecessarily complicated branching. | **Differs**: the reviewer said "acknowledgement only"; the owner allows real consequences when natural | R2 |
| D13 | Cinematics | Highest-quality presentation achievable on GBC: movement and choreography, Pokémon sprites and animated appearances, background-based Pokémon imagery, silhouettes, camera, environmental animation, weather, lighting and palette effects, sound and music, custom visual assets, staged transitions. Show, don't describe. Make legendaries visible; depict rescues, environmental changes and actions. **Extend the cinematic library when justified.** Measure with the analyzer (OAM, scanline, VRAM, CPU, banking, frame pacing). Reliability before spectacle. | **Differs**: the reviewer favoured silhouettes/pictures only; the owner authorizes sprites, animation and new library features | R5 (and as needed earlier) |
| D14 | Regional continuity | Natural, generally light and optional connections from the Awakening to Kanto and the Orange Islands. Earlier discoveries stay relevant. No forced references or repeated exposition. | Aligned | R4 |
| D15 | Orange Crew | Improve personalities, interactions, dialogue, introductions and conclusions; preserve mechanics; stronger identity and adventure for the Islands; cinematic introductions beyond static title cards where feasible. | Stronger | R4, R5 |
| D16 | Awakening conclusion | A memorable overarching conclusion reflecting the player's actual discoveries; **must not require completing every adventure**; emotional closure while play continues; develop the Tin Tower dawn vigil into a part of it where appropriate. | Aligned (the vigil is explicitly part of it) | R4 |
| D17 | Distribution and pacing | Rebalance availability through Johto from New Bark to the League. Avoid early overload and concentration in towns; strengthen late Johto; alternate exploration, battles, story, discovery and downtime. | **Differs**: the reviewer said "finish the plan first, then move only if needed"; the owner approves rebalancing now | R4 |
| D18 | Whole-game continuity | A full continuity pass across original content, the Awakening, Kanto, the Orange Islands, the four movie campaigns, legendary and mythical adventures, character arcs and endgame. Characters remember relevant encounters; resolve contradictions and inconsistent characterization; keep intentional mysteries. | **Differs**: the reviewer proposed one-line acknowledgements | R1 (start), R4 |
| D19 | Natural playtesting | Natural gameplay validation required before finalization, for a casual player, an explorer and a completionist, supported by the analyzer. Distinguish natural, staged, injected and simulated evidence. Automated testing does not establish enjoyment or narrative quality. | Aligned | R6 |
| D20 | Hardware validation | Release validation includes original GBC compatibility, physical or flash-cart testing and 4 MiB link-cable multiplayer. Preserve saves, multiplayer and compatibility. **Document tests that need the owner's hardware** so the owner can run them. | Aligned (scheduled for R7) | R7 ([`hardware-validation-plan.md`](hardware-validation-plan.md)) |

## Approved roadmap

| Phase | Scope | State |
|---|---|---|
| **R0** | Record decisions; update roadmaps, register, priorities; establish a fresh technical baseline | **done** (this document; [`refinement-baseline.md`](refinement-baseline.md)) |
| **R1** | Writing and characterization: rewrite weak dialogue; character voices; restore warmth, humor and Pokémon-style expression; Field Notes authorship; continuity; adventure hints; remove repetitive narration; an editorial standard from representative samples ([`editorial-standard.md`](editorial-standard.md)) | **in progress**: see [`r1-status.md`](r1-status.md) |
| **R2** | Adventure experience: meaningful interactions; differentiate repeated structures; consequences for existing choices; rewards; discoverability; less backtracking and waiting; the **Adventure Album**; environmental storytelling. *Make existing adventures enjoyable before expanding scope.* | planned |
| **R3** | Legendary and character adventures: the three beasts' adventures, distinct destinations and dynamic effects; the four Celebi episodes; character arcs; finish Secrets of Alph, the Dragon Legacy, the Rocket Conspiracy, Beneath the Whirl Islands; evaluate the remaining local adventures individually | planned |
| **R4** | Whole-game integration: rebalance Johto; strengthen late Johto; continuity into Kanto and the Orange Islands; the Orange Crew; refine the movie campaigns where necessary; connect existing adventures and appearances; individual and overarching conclusions. Preserve the original League progression and the Red encounter's atmosphere | planned |
| **R5** | Cinematic excellence: a dedicated audiovisual pass over the whole game (cinematics, environmental art, historical layouts, legendary appearances, movement, animation, sound, visual storytelling), including the movie campaigns and Orange League; analyzer-driven; evaluate feasibility rather than assume it is impossible | planned |
| **R5b** | **Whole-game Rewards, Progression and Pacing Review** (added 2026-11-29): rewards, gifts, additional Pokémon, capture conditions, legendary uniqueness, progression and pacing across the whole game; hooks are ready ([`rewards-hooks.md`](rewards-hooks.md)) | planned (after R5) |
| **R6** | Content finalization: re-review the whole game; natural gameplay evaluations; resolve remaining weaknesses. **The owner approves the finalization checkpoint before comprehensive QA** | planned |
| **R7** | Comprehensive QA: full gameplay, cinematic, graphics, audio, map, battle, save, progression and multiplayer suites; fix defects; document physical hardware tests | planned (after the owner's R6 approval) |

**Dependency note.** The roadmap's phase order is by *theme*. Several items are coupled across phases: new Pokémon-visual and animation techniques (R5) are needed by the beasts' adventures and Celebi episodes (R3). The approach: **extend the cinematic library as a shared tool whenever a batch needs it** (D13 authorizes this), then do the R5 whole-game audiovisual pass afterwards. Hardware/performance evidence is gathered per batch with the existing analyzer.

## Later version 2.1 work (preserved; separate phases, not to distract from the above)

1. The clock and recurring world activities, using three real-world hours for a complete 24-hour in-game cycle.
2. The living Pokémon ecosystem: investigation and implementation.
3. Per-zone spawning analysis and optimization.
4. Natural Pokémon behavior from habitat, species and environment.
5. Coordinated sprite allocation and movement within the 40-sprite and 10-per-scanline limits.
6. Nature-driven follower personalities and interactions with the Pokémon world.
7. Final optimization, comprehensive regression testing and original hardware validation.

Hoenn remains out of scope for 2.1.

## Authority and restrictions (unchanged by this approval)

No removal of existing content or abandonment of approved features without consultation; no significant departure from the approved narrative direction; no arbitrary restrictions to simplify implementation; no compromise of hardware compatibility, saves or multiplayer; no sacrificing quality for speed; ROM capacity is not the only measure of feasibility; **no comprehensive QA before content finalization**. Significant product decisions, creative departures or architectural trade-offs go to the owner. Routine implementation, optimization, editorial work and defect fixes inside the approved scope do not need repeated approval.

## Development discipline per batch

Objective → review of the existing implementation → implementation → incremental regression → gameplay and cinematic evidence → resource review → documented limitations and open decisions → roadmap/status update → commit and push. Placeholders and first-pass work are never described as polished.

## Terminology note

The Link Edition already has an **Adventure Album** in the bedroom (a trophy and record display, see `roadmap-2.1.md`). D3's *Adventure Album* is the Field Book's journal of the Awakening's adventures. They are different features; when ambiguity matters this project calls the second one the **Field Book Album** until the owner prefers another name.

## Engineering constraints that shape the approved work (from the technical docs)

Taken from `issue-ledger.md` L39, L42, L46 and the baseline; to be re-measured in [`refinement-baseline.md`](refinement-baseline.md):

- ROM0 had **146 bytes free**; WRAM0 had **9 bytes free**: new engine code and static RAM must live in switchable banks or reuse existing buffers.
- 16 event-flag slots were spare; the adventure record (64 counters, 1,024 flags) carries new state.
- The adventure code bank is full; content goes in `Adventure Content 2` or new sections. ROMX has ~2.1 MB free in 4 MiB.
- 40 OAM sprites, 10 per scanline; the Raikou sighting already reached 36 of 40 in a staged run.
- Visible-wild-Pokémon and follower machinery already costs frames (L27); cinematic ambition has to be measured, not assumed.

## What the owner will be asked to do (hardware)

Listed in [`hardware-validation-plan.md`](hardware-validation-plan.md) and kept current as batches land.

## Second round of decisions (owner, 2026-11-29, after the first batches of R2/R3)

| # | Decision | Approved direction | Where it lives |
|---|---|---|---|
| D21 | **One Celebi** | One Celebi carries the player through all four historical adventures; its relationship with the player develops and stays continuous with the Link Edition's Celebi movie campaign. Each episode leaves a meaningful historical consequence or object in the present. **Replacing the original slip maps is approved**, provided meaningful content, save compatibility and adventure-state continuity are preserved | [`celebi-design.md`](celebi-design.md); ledger L52 |
| D22 | **Rewards and legendary captures: deferred review** | Preference: one unique individual per legendary or mythical Pokémon, accounting for supported forms and variants; several encounter opportunities are acceptable if they never create duplicates through different storylines; trading and multiplayer preserved. **No gifts, extra Pokémon, capture conditions or balance are final.** Hooks are prepared and recommendations documented; a dedicated whole-game **Rewards, Progression and Pacing Review** follows the story, adventure and audiovisual passes (roadmap R5b) | [`rewards-hooks.md`](rewards-hooks.md); ledger L53 |
| D23 | **Technical limits are not design limits** | The Fire Night's 38 of 40 sprites is a limit of its first implementation, not of the presentation. R5 investigates: background-based fire and environmental animation, dynamic sprite allocation and reuse, scene-specific object visibility, sequential cinematic staging, reusing sprite slots after characters leave, background-based legendary silhouettes and appearances, VRAM tile allocation and reuse, camera positioning and choreography. **No meaningful content is removed because a first pass nears a hardware limit**; the goal is the best feasible implementation within the hardware's real limits and without trading reliability for spectacle | ledger L51 |
| D24 | **The off-screen movement stall** | Documented in the ledger and investigated to its root cause (an engine limitation with a missing guard, not a regression). A cinematic-specific mechanism (`scene_move`) is in; a global guard is **not** applied without consultation. It may affect other cinematics, scripted adventures and the future living Pokémon ecosystem | [`offscreen-movement.md`](offscreen-movement.md); ledger L50 |
| D25 | **Historical adventure presentation (R5)** | Improve the four historical adventures' distinct environments, custom props, character and Pokémon animation, visual puzzles, environmental transformations, music and sound, choreography. *Fire Night:* more interactive and urgent without a stressful timer. *Well:* the stones visibly move and the water's return is visually satisfying. *Charcoal Seasons:* a convincing settlement and a working kiln. *First Scale:* a stronger Dragon Clan atmosphere and its link to Clair. The implemented mechanics and narrative foundations are preserved and improved | [`celebi-design.md`](celebi-design.md) |
| D26 | **Remaining story work and its order** | Silver, Eusine, Lance and Clair arcs; Secrets of Alph part 3; the Dragon Legacy and Elders' Hall; the Rocket Conspiracy; Beneath the Whirl Islands; consequences and recognition after the historical and legendary adventures; whole-game narrative integration (R4). Each with meaningful gameplay, a satisfying conclusion and distinctive character interactions, and no exposition added merely to connect storylines. **Sequence:** (1) finish story and adventure refinement; (2) whole-game narrative integration; (3) the R5 audiovisual and cinematic pass; (4) the Rewards, Progression and Pacing Review; (5) natural playtesting and content finalization; (6) comprehensive QA after your approval; (7) the clock, recurring activities, the living Pokémon ecosystem and nature-driven followers | this document |
| D27 | **Rocket Conspiracy: foundation approved, gameplay open; the Whirl Islands brief; per-adventure evaluation before R4** | (owner, 2026-11-29, after batch 19) The Rocket Conspiracy's **narrative foundation is approved**; its **gameplay refinement stays open** and will be revisited before content finalization: **executive battles, infiltration, interactive Pokémon rescues and the visible environmental aftermath**. *Beneath the Whirl Islands:* emphasize **exploration, currents, environmental puzzles, Chuck's involvement and a memorable physical appearance of Lugia**; the player's earlier choices (the hall: disturb, leave, listen) must be meaningful; **legendary uniqueness is preserved and final rewards and capture conditions are deferred to R5b**. **After the Whirl Islands, the remaining approved local adventures are evaluated individually before R4 begins.** Incremental regression, resource measurement and documentation continue | [`story-arcs-design.md`](story-arcs-design.md); [`refinement-log.md`](refinement-log.md); [`local-adventures-evaluation.md`](local-adventures-evaluation.md) |
