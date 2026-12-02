# QA framework

Automated tests that run the **built ROM** in emulators, plus static checks of the
repository. Used for Link Edition development through 2.1. The current results, findings
and open risks are in [release readiness](../docs/v1-release-readiness.md) and the [issue ledger](../docs/issue-ledger.md).

Nothing here is evidence about a physical console. Every result is from emulation or static
analysis, and each test says how its starting state was reached (see *Provenance*).

## Quick start

```sh
sh qa/setup.sh               # once: RGBDS 1.0.4, PyBoy, SameBoy, Gearboy (+ SDL3)
make qa                      # regression + general suites (builds the ROM first)
make qa-full                 # everything
```

| Command | What runs |
|---|---|
| `make qa-general` | static checks, header/mapper, save round trip, fuzz, unit tests |
| `make qa-map` | all-map smoke (PyBoy), every map connection crossed on foot |
| `make qa-battle` | battle HUD / switching tests |
| `make qa-hardware` | header, mapper, power-on RAM, power-cut saves, SameBoy execution guard on every map (CGB-E and AGB), Gearboy cross-check |
| `make qa-regression` | one test per fixed defect, on every backend |
| `make qa-av` | audiovisual checks (pictures, sound, music loops, sound effects) on PyBoy and SameBoy CGB-0/CGB-E/AGB, then the review report |
| `make qa-full` | all of the above |
| `make qa-list` | list tests, their suites and backends |

Options go in `QA_ARGS`: `make qa-map QA_ARGS="--seed 7 --jobs 2"`. Without make:
`python3 qa/run.py <suite> [--seed N] [--jobs N] [--backend pyboy|sameboy|all] [--models CGB-0,CGB-E,AGB] [--rom PATH] [--only SUBSTR] [--out DIR]`.
`make test` (the older build checks) is unchanged.

Exit status is non-zero if any test fails or errors. A skipped test is reported as skipped, never
as passed.

### Environment variables

`QA_ROM` (ROM to test), `QA_CACHE` (fixture cache), `QA_CONNECTION_LIMIT`, `QA_MAP_LIMIT`,
`QA_FUZZ_FRAMES`, `QA_FUZZ_STARTS` (shrink the long tests while developing), `GBDEV`,
`SAMEBOY_DIR`, `GEARBOY_BIN`, `SDL3_LIB` (tool locations).

## Audiovisual validation

Pictures and sound are checked on their own, never inferred from gameplay succeeding. See
[`docs/qa-av.md`](../docs/qa-av.md): frame monitors, VRAM/OAM integrity, PPU access timing, PCM analysis,
music-loop and sound-effect tests, cross-emulator comparison, and **references that only a person can
approve** (`python3 -m qa.av.refs`).

## Layout

```
qa/run.py         runner: discovers tests, runs each in its own process, writes the report
qa/framework.py   @qa_test decorator and the per-test context (ctx.boot, ctx.expect, ctx.uncover)
qa/coverage.py    the coverage areas and the TESTED / PARTIAL / UNTESTED rules
qa/meta.py        run metadata: ROM hash and header, git commit, tool versions, seed
qa/report.py      results.json + summary.md
qa/tests/         the tests (test_*.py)
qa/gb/            the library
    emu.py          PyBoy backend: symbols, memory, input, hooks, routine calls, snapshots
    sameboy.py      SameBoy backend (ctypes): CGB-0..E / AGB, real boot ROM, seeded power-on RAM,
                    write watchpoints, native execution guard
    gearboy_mcp.py  Gearboy headless MCP client (debugger, symbols, trace, profiler)
    saves.py        save fixtures built by the game's own save routine, cached by ROM hash
    fixtures.py     New Game by button input, GivePoke, warps; labelled GAMEPLAY / INJECTED
    guards.py       player-struct / follower-queue / crash-handler guards
    collision.py    reads the loaded map's collision from RAM (as GetCoordTileCollision does)
    mapdata.py      maps, connections, object counts parsed from the repository
    scriptlint.py   static control-flow lint of map callbacks
    hw.py           OAM / sprites-per-scanline rules
qa/av/            audiovisual library: frames, refs, vram, monitor, audio, music, review
qa/native/        execguard.c: C execution callback (NOP slides, illegal opcodes, code in VRAM/IO)
```

Symbol addresses always come from the `.sym` the build produces; constants are evaluated with
`rgbasm` against `includes.asm`, so tests survive code moving between banks.

## Writing a test

```python
from qa.framework import qa_test

@qa_test(suites=('regression', 'map'), covers=('map.connections', 'follower'),
         backends=('pyboy', 'sameboy'), provenance='walk: input; party: injected')
def my_test(ctx):
    g = ctx.boot('fixture_name', build_fn)      # Continue from a cached save (built once)
    ...
    ctx.expect(cond, 'what went wrong')         # collects failures; the test fails at the end
    ctx.uncover('map.connections', 'only 131 of 213')   # withdraw coverage you did not earn
```

* `covers` lists coverage tags (`qa/coverage.py`). A tag counts only if a test that declares it
  *passes*. If a run exercised only part of an aspect, call `ctx.uncover(tag, why)`.
* Failures write a screenshot, `state.json` (registers, ROM/WRAM/VRAM banks, LCD registers),
  `oam.bin`, `vram0.bin`, `vram1.bin` and any regions the test asks for under the test's report
  directory.
* Long tests are sharded (`..._0of4`) so `--jobs` spreads them across cores.

## Provenance

| Label | Meaning |
|---|---|
| gameplay | reached only by button presses from power-on |
| injected | memory writes, a direct routine call (`g.call`), or a warp were used to skip ahead |

Injection is how scenarios are reached quickly (a party, a position, an event flag, a KO), but it
can create states real play cannot. Each test states which parts are injected. Findings reached
only through injection are labelled as such in the report.

## Determinism

Everything is deterministic for a given ROM, backend, model and `--seed`: the emulators are
deterministic, SameBoy's power-on RAM comes from the seed, fuzz inputs come from `ctx.rng`.
Each run records the ROM SHA-1 and header, git commit (and whether the tree was dirty), tool
versions, host, seed and suite in `results.json` / `summary.md`. A failing fuzz run also writes its
input log so it can be replayed.

## Checking that a test can fail

A test that cannot fail proves nothing. For each regression test the report records the result
on the pre-fix ROM:

```sh
git worktree add /tmp/base <commit before the fix> && (cd /tmp/base && make)
python3 qa/run.py regression --rom /tmp/base/polishedcrystal-*.gbc
```

Source-pattern lints (`follower_slot_budget`, `party_menu_users_restore_enemy_pic`,
`map_callbacks_end_with_endcallback`) read the checkout, not the ROM, so `--rom` does not
affect them.

## Known limits

* PyBoy is not cycle-exact and its hooks are single-instruction patches. SameBoy is the
  accuracy reference; Gearboy is a third opinion. None replaces a real console.
* BGB and Emulicious are not available in the cloud environment (blocked hosts; BGB is
  Windows-only). SameBoy's write watchpoint and native execution guard stand in for BGB's
  exception/access-violation breakpoints; they do not cover every BGB check.
* The link cable tests in `utils/linktest/` need a Cython build of PyBoy's serial layer and
  family save files; they are not wired into this runner yet.

## Development tool inventory

Run from the repository root. Use disposable fixture saves and place new captures in a working output directory. ROM-based comparisons need the `.sym` generated for the exact ROM. See [the cinematic milestone](../docs/cinematic-workbench.md) for how these pieces fit together.

| Tool and entry point | What it provides | Limits and reuse |
|---|---|---|
| `make -j8 crystal`, `make debug`, `make test` ([Makefile](../Makefile)) | Release ROM, debug ROM and legacy build checks. RGBDS 1.0.4 is the release baseline. | For a dated release hash use the pinned copyright argument in [release readiness](../docs/v1-release-readiness.md). Keep captured baselines with their symbols, map and hashes. |
| `python3 qa/run.py regression --rom ROM --only SUBSTR --out DIR`, `make qa-list` | Discovery and focused suites with per-test evidence, coverage, provenance and failure dumps. | Use existing cases as scene launch recipes. Keep missing backends and skipped checks explicit. |
| `qa/gb/emu.py`, `sameboy.py`, `gearboy_mcp.py` via the QA runner and shared adapters | PyBoy hooks/input/state, SameBoy CGB/AGB models and native watchpoints, Gearboy debugger and third-opinion tests. | PyBoy is convenient for capture. SameBoy tests timing and model differences. Gearboy requires a working MCP backend. All are emulator evidence. |
| `python3 -m qa.av.review RUN_DIR`, `python3 -m qa.av.refs list`, `make qa-av` | Frames, VRAM/OAM/PPU/palettes, audio and music checks, issue deduplication and human-approved image references. | Reuse [AV monitors](../docs/qa-av.md) for evidence. Pixel differences and detector alerts require review. Full AV runs are optional during narrow development. |
| `python3 utils/review/build_review.py cinematics`; `python3 utils/review/measure_scenes.py /tmp/scene-metrics` | Source inventory and staged scene duration, OAM and frame pacing. | Reports can regenerate tracked files under `docs/review/`. The static inventory is a useful starting point, with runtime launch coverage to add. |
| `python3 utils/bottles/capture_bottles.py /tmp/bottles`; `python3 utils/slice0/capture.py`; `python3 utils/awakening/capture_awakening.py /tmp/awakening` | Proven launch and capture recipes for bottles, dawn and Awakening scenes. See neighboring `utils/*/capture*.py` for other adventures. | Several legacy scripts write images into tracked `docs/*-screens/`. Reuse their setup logic for new playtest bundles in an output directory. |
| `qa/gb/fixtures.py`, `qa/gb/saves.py`, `qa/tests/test_slice*.py`; `python3 qa/run.py regression --only slice0_dawn_scene_feather_and_notes` | Button-driven New Game and reusable progression fixtures with documented call/warp/flag injection. | A fixture can launch a late scene quickly. Natural reachability needs input-driven evidence and separately recorded provenance. |
| `python3 -m qa.gb.campaign --out DIR --seconds 60 --seed 7 --rom ROM --av` | Autonomous input-driven navigation, AV review, checkpoint states and input logs. Add `--audio` for PCM or `--resume STATE` for checkpoint continuation. | Useful for transitions and smoke exploration. It neither evaluates enjoyment nor replaces an owner playthrough. |
| `python3 -m qa.gb.world_scenarios --seed SEED --start INDEX --count 1 --jobs 1 --rom ROM --out DIR` | Replays a generated world scenario. Use `--indices FILE` for selected batches. | Staged starting position followed by real controller input. Keep original seed, index, build and matching artifact metadata. |
| `python3 utils/wild/measure.py ROM OUT.json 42 NATIONAL_PARK --seed 7 --mode bike --frame-oam` | Camera and wild lifecycle, shadow and DMA OAM, scanline peaks, missed VBlanks and resident restoration. | Reuse probes when a scene shares actors with the overworld. Encounter fixture rewind can overcount repeat encounters. |
| `make qa-general`, `qa/gb/scriptlint.py`, `python3 -m qa.inventory report` | Static map/script checks and coverage inventory, plus general emulator tests via the suite. | Source lints follow the checkout even when a different ROM is selected. Generated inventory is a snapshot of the reports available locally. |
| `python3 utils/memory_report.py ROM.map --compare OLD.map`; `python3 utils/sram_layout/check_sram_layout.py ROM.sym` | Linked resource budgets and persistent symbol layout checks. | Use alongside actual runtime OAM and PPU monitors. Layout comparison alone does not prove save recovery. |
| `python3 utils/save_upgrade/upgrade_save.py --help`; [save upgrade guide](../utils/save_upgrade/README.md) | Save inspection, source profile and conversion, with explicit source layout. | Use copies with known provenance. The shipped game has its own Continue and migration paths. |
| [Virtual cable commands](../utils/linktest/README.md) and [physical validation plan](../docs/hardware-validation-plan.md) | Multiplayer reproduction, interruption and reconnection, plus real GBC cartridge and cable procedure. | Virtual serial needs the supported backend and fixtures. Only the physical checklist validates actual timing and cart retention. |
| `python3 -m qa.cine list/launch/serve/coverage/validate/replay/compare/strip/export/note/rebuild/selftest` ([`qa/cine`](cine/README.md)) | Scene registry and generated launch plans for every scripted scene, entry tiers and checks on each run, input log, per-frame actor/script/palette/OAM traces, audio, a local interface with playback and comments, review candidates, artistic measurements, deterministic replay, comparison of two builds or backends, and validation against injected faults. | PyBoy and SameBoy (emulators only). Staged runs say what is injected and are not proof of natural reachability. Findings are candidates for a person to review. |

