# Link Edition 2.0: release-readiness checklist

The evidence for the 2.0 release candidate, November 2026. Each row says
what kind of evidence it has:

- **Implemented**: the feature or fix is in the code (the commit or file).
- **Automated**: a test in the repository checks it, and passed on the
  release candidate.
- **Emulator**: seen working in the emulator (PyBoy), by a test run or a
  screenshot.
- **Hardware**: checked on a real Game Boy Color, cartridge and cable. None
  yet: that's the owner's [hardware checklist](hardware-checklist.md).

Release candidate: commit `52dff6451`, ROMs `polishedcrystal-3.2.3.gbc`
(Default, SHA-1 `e28d623e0a8ae6eb055c24a2865028202edd6a0f`) and `polishedcrystal-faithful-3.2.3.gbc`
(Faithful, SHA-1 `370615c628f980bec81bd57b33acc15792cef8d7`), built with RGBDS 1.0.4.

> **Update (Cinematic Phase 1, December 2026):** the release candidate named above (`52dff6451`) is the parent of the Lake of Rage fix (`d7350cfd5`) and does not contain it, so ROMs and patches built from it carry the L28 defect (ledger L89). The build recorded in [`../cinematic-phase1-review.md`](../cinematic-phase1-review.md) includes the fix and the follower, text-box and cinematic corrections made since; regenerate the release files from a commit at or after it.

## Verdict

**Not declared release-ready.** On the evidence below, the emulator-verifiable items passed on commit `52dff6451`; the branch has since moved on (v1.0 playtest work), so this record covers that commit only. Real-hardware validation (L8) and a natural playthrough (L9) are still open, and they block release. Use [v1-release-readiness.md](../v1-release-readiness.md) for the current state.

## 1. Builds and reproducibility

| Check | Implemented | Automated | Emulator | Hardware |
|---|---|---|---|---|
| Default and Faithful build cleanly (no errors or warnings) | yes | `make`, `make faithful` | — | — |
| The toolchain reproduces upstream exactly: Polished Crystal v3.2.3 built from its tag matches the official release files byte for byte (Default `6930b48a…`, Faithful `3ff091a8…`) | — | yes | — | — |
| Header: MBC5+RAM+BATTERY, 2 MiB ROM, 32 KiB save RAM, Game Boy Color | yes | read from the built ROM | — | rows 1.1–1.4 |
| Free space: 2,099,847 bytes in ROMX (of a 4 MiB address space; the ROM file is 2 MiB, 128 banks); ROM0 200 B; SRAM 923 B; WRAMX 3,561 B; WRAM0 9 B; HRAM 5 B | — | `utils/memory_report.py` | — | — |
| Release files: ROMs, BPS patches from upstream v3.2.3, checksums | `utils/release/build_release.py` | each patch applied by a separate decoder and compared; a clean worktree build reproduced the tested ROMs exactly | — | flash and compare, row 1.1; apply a patch with Floating IPS or ROM Patcher JS |

## 2. Automated regression

`utils/anime_events/run_checks.py` (27 checks: wild-Pokémon reachability, the
story, Quest Map, engine cleanup, software clock, Orange League, cameos,
Whirl Cup, movie events, campaigns, shadow encounters, cups, cup spotlight,
achievements, Friend Battles and records, link rules, bracket, cinematics,
team generation, link options, cup eligibility, link checks, Championship
prize and plan, every wild-Pokémon map, and the reachability audit).

| Build | Result | Notes |
|---|---|---|
| Default | 27/27 passed | on Ben's save |
| Faithful | 27/27 passed | with `LE_FAITHFUL=1` (constants and tables as Faithful assembles them) |

Before this pass the Faithful run couldn't be trusted: the suites read
constants and tables as the Default build (L84). Run properly, it found two
real Faithful defects (L81, L82), now fixed.

## 3. Saves, migration and the clock

| Check | Implemented | Automated | Emulator | Hardware |
|---|---|---|---|---|
| Manual saves, legacy party and box forms, shiny and items kept | yes | `test_engine_cleanup.py` on all three family saves | yes | row 2.1 |
| Software clock: 90-minute days, week wrap, legacy and backup saves, link pause, Continue | yes | `test_software_clock.py` on all three saves | yes | rows 2.3, 2.4 |
| Older saves corrected to the fixed link settings, stats recalculated | yes | `test_link_options.py` on all three saves | yes | — |
| Friend team records: interrupted write, checksums, both slots | yes | `test_friend_records.py` on all three saves | yes | row 2.7 |
| Championship prize across saves, backup fallback, New Game | yes | `test_world_prize.py` on all three saves | yes | — |
| The story from each family save | yes | `test_story.py` on all three saves | yes | row 2.6 |
| Save version 10 builds upgrade | `utils/save_upgrade/` | profiles for both known v10 builds | — | — |
| Power lost while saving | yes (backup copy) | staged in `test_world_prize.py`, `test_friend_records.py` | yes | row 2.5 |

## 4. Multiplayer (virtual cable)

The virtual cable (`utils/linktest/pyboy_cable/`) follows the hardware's
clocking: only the internal-clock side drives a transfer. Release candidate,
Ben's and Sam's saves (Dereck's for Unrestricted and the third Championship
player):

| Check | Result |
|---|---|
| Standard | in sync, 33 exchanges |
| Random teams | in sync, 34 exchanges |
| Rising Star (three each) | in sync, 11 exchanges |
| Unrestricted | in sync, 30 exchanges |
| Different formats refused at both desks | both refused (different rules) |
| Noisy cable (about 1 bit in 300 flipped) | in sync, 28 exchanges, 5 bits flipped |
| Cable unplugged mid-battle for 2 s | in sync, 18 exchanges |
| Trade | both reached the Trade Center |
| Trade straight after a Championship session | both reached the Trade Center |
| Different days on the two clocks | in sync, 23 exchanges |
| 300 Random Battle teams follow the rules | 300/300 follow the rules |
| Trainer Card records | passed |
| Linked World Championship (register, rounds, sync, final, leaving, three players) | 0 problems |
| Championship cuts at commit boundaries, then a clean session | 0 problems (quick set, 7 cuts) |
| Side B saving 1 to 27 s after side A (Standard and Random, 8 runs) | 8/8 battles started |
| Random teams, repeated (earlier build, same link code) | 7/8 (L80) |

Party restored after every battle; each kept the other's team for Friend
Battles (not after Random teams).

## 5. Memory and performance

| Check | Result |
|---|---|
| OAM in the busiest overworld scenes | at most 25 of 40 sprites, 8 of 10 on a line; never over ([`phase2-audits.md`](../phase2-audits.md)) |
| Overworld lag | 0–0.4% of frames without visible wild Pokémon; 3–5% in grass with them, of which a spawn's reachability window is about two frames once every six steps (L27, accepted for 2.0) |
| Generated cup teams | at most 12 frames (Default), 12 (Faithful), after L82 |
| ROM / SRAM / WRAM / HRAM | section 1; WRAM0 9 B and HRAM 5 B free (L11: no new fixed state added in this pass) |

## 6. Presentation

| Check | Evidence |
|---|---|
| Every movie campaign's scenes (title cards, camera, weather, lighting, music) | [`docs/phase5-screens/`](../phase5-screens/); `test_movie_events.py`, `test_campaigns.py` |
| Corrupted Ilex Forest and its healing | [`ilex-corruption.png`](../phase5-screens/ilex-corruption.png) |
| Character sprites (Molly, Iron Mask, Pikachu, Melody, Drake, the Crew, Sammy) | [`phase5-screens/`](../phase5-screens/) |
| The Orange Crew's trainer portraits, in battle | [`crew-portraits.png`](crew-portraits.png) |
| All four Crew title cards (once a visit) | [`crew-title-cards-danny-cissy.png`](crew-title-cards-danny-cissy.png); [`orange-league-cards.png`](../phase5-screens/orange-league-cards.png) |
| No placeholder text players can reach | no "TODO" text line remains (L83); [`placeholder-dialogue-replaced.png`](placeholder-dialogue-replaced.png) |
| No text line wider than the box | `check_text_width.py`: 0 |
| Spelling | words used once in the game's text checked by hand; two upstream typos fixed |

## 7. Open items

| Item | Status | Blocks release? |
|---|---|---|
| L80: intermittent desk hang, seen once in 16 Random/staggered runs, not reproduced since | open; diagnostics added | Not a code blocker on current evidence; hardware row 4.7 must pass |
| L8: nothing verified on real hardware | owner | **Yes** |
| L9: no natural playthrough logged | owner | **Yes** |
| L27: two-frame spawn hitch in grass | accepted for 2.0 | No |
| Trainer portraits for Ash, Ritchie, Harrison, Tracey, Casey, Drake, Molly | they use fitting existing portraits; dedicated art is a decision for the owner | No |

## 8. Owner decisions recorded in this pass

None changed. Earlier decisions kept: the fixed link settings (L20), no
Friend-team journal (L3), the accepted prize-backup limit (L1), the NPC
odds (Phase 3).
