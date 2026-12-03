# Claude handoff — cinematic development and visual QA

Work on `claude/sleepy-ramanujan-kc278b`. The verified gameplay baseline is `c4801050b`; this documentation checkpoint is its documentation-only successor. Verify the actual checkout with `git status -sb` and `git rev-parse --short HEAD`.

**First task:** implement the [local cinematic review framework](cinematic-workbench.md). Read [AGENTS.md](../AGENTS.md), the specification and the [tool reuse table](../qa/README.md#development-tool-inventory), then start a thin end-to-end pass using the existing Cherrygrove bottle and Route 29 dawn launch paths. The [documentation index](README.md) is the lookup for other context. A fresh whole-repository investigation is unnecessary.

The v1.0 playtest includes Story Atlas, reward/save fixes, link and OAM repairs, National Park palette optimization and adaptive/habitat population checkpoints. Keep the original `v1.0-hardware-playtest-2026-11-30` tag and validated adaptive ROM available; the latest habitat-first build is experimental. [Release readiness](v1-release-readiness.md) and [population measurements](adaptive-wild-population.md) report emulator evidence and outstanding gates. The owner has supplied natural-play observations, while comprehensive natural-play, physical cartridge and cable sign-off remain open.

**Start with actual ROM footage.** Reuse `utils/review/` for discovery, `qa/gb/` and scene fixtures for launch and input, `qa/av/` for rendered evidence, and the capture scripts for proven recipes. Initial cases are third-bottle Lyra entrance/exit, Ho-Oh dawn and Lyra departure, Rainbow Feather collection, and follower continuity through a connection and a scripted interaction. The [issue ledger](issue-ledger.md#visual-playtest-observations) records the exact observations and confidence. The three simultaneous bottles are intentional.

Validate the framework on matching ROM/symbol builds with one deterministic output bundle per starter case. Include launch provenance, frames, timestamps, actor and script state, OAM/scanline/performance readings and a human-readable review view. Demonstrate replay and a baseline comparison. Report which issues were reproduced, source-supported, still unconfirmed or artistic feedback. Preserve original GBC behavior, save layout and content. Keep broad scene rewrites, advanced ecology, future follower personalities, rewards, save changes and full-game QA outside this first batch. Record owner artistic decisions separately from AI suggestions.

## 8x16 hybrid renderer (December 3, 2026)

Owner-approved hybrid (`make obj16`, default ROM unchanged in behaviour). Current state, measurements and limits: [obj16-feasibility.md](obj16-feasibility.md). Rendering correctness (frame 509 was a tooling artefact; animation-start and direct-OAM protocol; a `de` clobber found and fixed), exact large-actor entry counts, the two shared main-loop optimizations and the targeted validation (all zero: sync, dropped draws, duplicates, per-line violations) are recorded there. **Artwork migration milestone: complete, stopped for owner review (December 3, 2026).** 234 of 251 species migrated, 17 documented exceptions, accepted by the owner ([anima-migration.md](anima-migration.md#final-stable-checkpoint-december-3-2026)). The scanline limiter, actor admission, measurements, ROM checksums and limitations are in [obj16-feasibility.md](obj16-feasibility.md#final-validation-and-the-scanline-limiter-december-3-2026). The earlier statements in this document that said the migration was "next" or "in progress" are superseded.

- **Tools.** `python3 -m qa.obj16_validate` (run with `QA_ROM=<rom>` and `LEAD=<species>`; keep the `.sym` beside the ROM), `python3 -m qa.gb.pin write <rom>` (pins ROM and symbol hashes; `qa/gb/emu.py` refuses a mismatch). Stale symbols once caused false failures: always copy ROM and `.sym` together and pin.
- **Private overlay.** The hybrid overlay ROM is a private physical GBC playtest candidate (never publish; the artwork is licensed). A clean checkout builds both variants without the overlay. No physical validation has been done.
- **Deferred to future milestones (owner):** segmented Pokémon (Onix, Gyarados), specialized movement, the six ambiguous artworks, broader palette refinement (four colour-family discrepancies: miltank, misdreavus, togetic, venonat).
- **Performance pass (December 3, 2026):** done; before/after numbers, habitat and land findings, checksums and limits in [obj16-feasibility.md](obj16-feasibility.md#performance-and-correctness-pass-december-3-2026). Tools: `qa/obj16_limiter_bench.py`, `qa/obj16_limiter_model.py`.
- **Large-actor admission experiment (December 3, 2026):** species-based identification measured and not adopted; results and the owner decision in [obj16-feasibility.md](obj16-feasibility.md#large-wild-actors-at-admission-investigated-not-adopted-december-3-2026). `wild_density_habitats` now separates strict from fallback placement.
- **Route 36 investigation (December 3, 2026):** root causes and limits in [obj16-feasibility.md](obj16-feasibility.md#route-36-crowding-and-grass-distribution-root-cause-investigation-december-3-2026); no engine change, hybrid candidate retained; artwork and renderer milestone closed, cinematic development is next. Tool: `qa/obj16_crowd_trace.py`.
- **Next:** wait for the owner's review. Do not resume cinematic development before it. Open: Teleport/Dig/Sweet Scent not exercised; `wild_density_habitats` (7-sample, build-sensitive; fails on the clean hybrid build too) is the one regression failure on the final candidates.

## Progress on the first task (December 1, 2026)

The first checkpoint of the review framework is in [`qa/cine`](../qa/cine/README.md); its status against the specification is in [the workbench document](cinematic-workbench.md#first-checkpoint-status). The starter cases (third bottle, Route 29 dawn, feather, follower across a connection, a door and the tutorial) ran on the current ROM with replay, a before/after comparison and annotations. Ledger L71 to L79 now carry the results; L85 and L86 are new. Next, in the owner's order: expand recipes beyond the starters (the registry lists 105 unlaunched scene scripts), read the pan and follower source behind L73, L75, L76 and L78 before proposing fixes, and bring in a SameBoy backend. Owner decisions are listed at the end of the workbench status.

## Phase 2 (December 1, 2026)

The review framework grew into a working cinematic workbench; status against the Phase 2 specification is in [the workbench document](cinematic-workbench.md#phase-2-status-december-1-2026). Start with `python3 -m qa.cine serve` and the three [reviews](cine-evidence/reviews/README.md). Ledger L71 to L79 are updated; L87 (a scanline candidate in the Alph statue scene), L88 (end-of-scene light in Shamouti) and L89 (the release record's candidate commit predates the Lake of Rage fix) are new.

**Precise continuation plan, in order:**

1. **Owner decisions first** (list at the end of the workbench Phase 2 status). Nothing in the three reviews is implemented; every proposal there is an AI proposal.
2. When the owner picks a proposal, follow the before/after workflow in the reviews (`launch`, edit, `make`, `launch --out`, `compare`, `replay`, record the decision with `qa.cine note --author owner --kind decision`). Palette-only proposals (dawn D2, Shamouti S1 and S3) are the cheapest and carry no OAM or VRAM cost.
3. Extend the staging analyzer for the 46 scenes that do not validate (`python3 -m qa.cine coverage --only SUBSTR`; the failure column says where each script ended): called scripts that return a value (`scall` then `iffalse`), `ifequal` on menu answers, party and badge conditions (`checkflag ENGINE_*`), and scenes that need a battle won.
4. Investigate L85 (wild Pokémon sprites over an open text box) at the engine: why wild objects (map-object index at or above 254) bypass `CheckCurSpriteCoveredByTextbox`.
5. Check L87 (12 sprites on a scanline in `HaleStatueScript`) on SameBoy and then a console; check whether L88's step is intended.
6. Run `qa.cine validate --old-rom` again after any detector change, and `qa.cine selftest` (no ROM needed).
7. Hardware validation (L8, L9) remains the owner's: nothing in this work replaces it.

Evidence is emulator evidence throughout. The release is still not declared ready; L8 and L9 are open, and L89 needs a decision about which commit the release files come from.

## Cinematic Phase 1 (December 2, 2026)

First pass over every registered scene is done: see [cinematic-phase1-review.md](cinematic-phase1-review.md) (totals, corrections with commits, blockers, hardware numbers, the stable build and Phase 2 candidates). **Not done**: the 46 scenes whose staging does not reach their scene commands, and scripted visuals outside the registry (list in the review). Phase 2 has not been started. Open owner questions: NPC grass overlay colour (L90), whether doors should get the same follower treatment as connections (L73), and the release files (L89).



## Ho-Oh in-world refinement (Phase 2, awaiting the owner's artistic review)

Status: complete for review, not signed off. Ho-Oh uses the follower's own frames (owner's choice); the persistent Route 29 rainbow, the projected shadow, the staggered creature hide/return and the emote fix are in.
Full report, validation and limits: [cinematic-phase2-ho-oh.md](cinematic-phase2-ho-oh.md) sections 7-10. Review material: `docs/cine-evidence/reviews/ho-oh-inworld/`.
ROM `polishedcrystal-3.2.3.gbc`, SHA-256 `081c9e08687059d3b2a3179fd14c79abf81ffb69fb641f82dae273915a080ef2`, built from the commit that precedes the documentation commit that records it. World clock now 8x (3-hour day, 1.5 h day / 1.5 h night); the persistent arch is now a thin dithered see-through veil that fades with the time of day (final tuning: stronger and crisper; removed from the map at nightfall).
Not done: hardware, the Faithful build, the broad regression suites. Do not start the next legendary cinematic before the owner's review.


## Shamouti climax (Phase 2 Batch 2, awaiting the owner's artistic review)

Status: complete for review, not signed off. In-world climax with the three guardians crossing the plaza, Melody's song, a temporary pond and the existing big Lugia object: [cinematic-phase2-power-of-one.md](cinematic-phase2-power-of-one.md).
Review media: `docs/cine-evidence/reviews/shamouti-power-of-one-phase2/`. ROM `polishedcrystal-3.2.3.gbc` SHA-256 `7680bfad07ba7d5e0677c7e917bef2cba1fd1cae7ebebfa16c8185412404cc0c`; Faithful (clean build) `786d3e423708a5d767e964f85fb472babdffab3ba74a65b1e06265db5167cc11`.
Not done: hardware, alternate campaign branches. Do not begin the next legendary cinematic before the owner's review.
