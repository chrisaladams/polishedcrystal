# Refinement baseline (R0)

The technical starting point of the 2.1 creative refinement (decisions: [`creative-decisions-2.1.md`](creative-decisions-2.1.md)). Emulation and static evidence only.

| Item | Value |
|---|---|
| Commit | `24c0f74` (branch `claude/sleepy-ramanujan-kc278b`) |
| ROM | `polishedcrystal-3.2.3.gbc`, sha1 `0b7dc650ca4b98c9ed84b464923449c82ad422aa` |
| `make qa-regression` | **70 of 70** passed (run 2026-11-28; `qa/reports/runs/20261128-231258/summary.md`) |
| Legacy movie-campaign checks | passed at the checkpoint (need a staged save; not re-run for R0) |
| `make qa-general` | **62 of 62** passed (run `qa/reports/runs/20261129-004224/summary.md`) |
| `make qa-map` | **not run to a clean finish since slice 2** (ledger L44); not part of incremental regression; belongs to R7 |
| Natural playthrough | **none** (L9) |
| Hardware | none (L8) |

## Resources (`utils/memory_report.py polishedcrystal-3.2.3.map`)

| Region | Used | Free | Largest gap |
|---|---:|---:|---:|
| ROM0 | 16,238 | **146** | 145 |
| ROMX (255 banks, 126 empty) | 2,100,777 | 2,077,143 | 16,384 |
| SRAM | 32,233 | 535 | 199 |
| WRAM0 | 4,087 | **9** | 9 |
| WRAMX | 25,324 | 3,348 | 1,612 |
| HRAM | 122 | 5 | 5 |
| VRAM | 16,384 | 0 | 0 |

What this means for the refinement: **engine code in ROM0 and static WRAM0 are nearly exhausted** (new engine routines go in switchable banks or reuse buffers); the adventure code bank is full (ledger L46), so new content goes in `Adventure Content 2` or new sections; ROMX has about 2 MB free, which is ample for text, maps and art but is not the only constraint (OAM, VRAM tiles per scene, frame time and save size matter as much). WRAMX banks 2 and 5 have ~1.6 KB free each; bank 5 is the adventure-state bank (use `StackCallInWRAMBankA` and helpers).

## Review tooling

`python3 utils/review/build_review.py all` regenerates the whole-game review inventories; `utils/review/measure_scenes.py` measures staged scene durations, sprite counts and frame pacing. Re-run both at the end of each batch that changes text or scenes, so `docs/review/` stays current.

## After R1 batch 1 (text and continuity only)

| Item | Value |
|---|---|
| ROM free (`make` report) | 2,075,832 B (49.49%); text grew about 1.4 KB |
| `make qa-regression` | **70 of 70** (run `qa/reports/runs/20261129-004805/summary.md`) |
| `utils/check_text_width.py` | 0 lines wider than 18 columns |
| Staged scene durations | unchanged within a few frames (`docs/review/staged-scene-durations.md`) |
| ROM0 / WRAM0 free | 146 / 9 (unchanged: no engine code changed) |
