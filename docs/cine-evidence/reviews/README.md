# Cinematic reviews

Each review follows the same order: the faithful baseline (ROM, commit, backend, staging, replay), the rendered sequence beat by beat, the source, the
confirmed technical findings, the artistic observations (kept apart), AI proposals with expected impact and hardware limits, and the before/after check.
**Emulator evidence only.** Proposals are AI proposals, not decisions: nothing in them is implemented, and each cinematic design change waits for the owner.

| Scene | Review | Evidence |
|---|---|---|
| Cherrygrove, the third bottle | [review](cherrygrove-bottle/review.md) | [overview](cherrygrove-bottle/overview.png), [Lyra's entrance](cherrygrove-bottle/lyra-entrance.png), [exit](cherrygrove-bottle/lyra-exit.png), [PyBoy vs SameBoy](cherrygrove-bottle/compare-pyboy-vs-sameboy.md) |
| Route 29, the dawn | [review](route29-dawn/review.md) | [overview](route29-dawn/overview.png), [rainbow](route29-dawn/rainbow.png), [pan](route29-dawn/pan.png), [06:00 clock](route29-dawn/overview-morning-clock.png), [PyBoy vs SameBoy](route29-dawn/compare-pyboy-vs-sameboy.md) |
| Shamouti, THE POWER OF ONE | [review](shamouti-power-of-one/review.md) | [overview](shamouti-power-of-one/overview.png), [storm and guardians](shamouti-power-of-one/storm-and-guardians.png), [Lugia](shamouti-power-of-one/lugia.png), [PyBoy vs SameBoy](shamouti-power-of-one/compare-pyboy-vs-sameboy.md), [prototype comparison](shamouti-power-of-one/compare-before-after-reload-prototype.md) |

## The repeatable workflow

1. **Select** a scene (`python3 -m qa.cine list --all`, or the interface: `python3 -m qa.cine serve`).
2. **Launch and capture**: `python3 -m qa.cine launch ID --audio --shot-every 3`. A scene without a recipe is staged from its source plan.
3. **Validate the prerequisites**: the bundle's *Staging and checks* block (entered, target label, scene commands, completed, expected actors, no unexpected battle, prerequisites). A failed check is a staging problem, not a finding about the game.
4. **Review the visuals and audio**: `review.html` (frame step, playback, loudness), `report.md`, strips.
5. **List defects** (detector candidates, checked against the frames and the source) and, separately, **artistic opportunities** (the measured blocks: pacing, composition, choreography, atmosphere).
6. **Owner direction**: record it with `qa.cine note --author owner --kind artistic|decision`.
7. **Modify the source, rebuild, replay, compare**: `make`, `launch --out ...`, `compare BEFORE AFTER out.md`, `replay`.
8. **Regression tests and preserved evidence**: `qa.cine selftest`, `qa.cine validate`, the repository's own suites; `qa.cine export` the pair into `docs/cine-evidence/`.
