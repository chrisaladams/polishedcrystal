# Whole-game creative review: materials and tools

> The owner's decisions on the review are in [`../creative-decisions-2.1.md`](../creative-decisions-2.1.md); they take precedence over the review's recommendations. The review itself is a snapshot of the state at commit `24c0f74`; regenerate the generated files after each batch.

Start with [`master-creative-review.md`](master-creative-review.md) (12 parts, ends with the decision register for the owner). The chronological story is [`narrative-overview.md`](narrative-overview.md).

## Evidence kinds

STATIC (read from source), MODEL (estimated from a stated assumption), STAGED (measured in an emulator from an injected state), NATURAL (human play), JUDGEMENT (the reviewer's opinion). The review predates the [owner's playtest observations](../issue-ledger.md#visual-playtest-observations). A complete natural playthrough remains open under L9.

## Written by hand (curated)

| File | What |
|---|---|
| `master-creative-review.md` | the master review (Parts 1–12) |
| `narrative-overview.md` | the game from a fresh save to the postgame, by stage, layers tagged [PC]/[LE]/[AW] |
| `johto-v2-dialogue.md` | the Awakening's reading copy (earlier phase) |

## Generated (do not edit by hand; regenerate)

`python3 utils/review/build_review.py all` (or one of `dialogue stats characters voice interruptions cinematics dependencies playstyles adventures progression interaction`). `utils/review/measure_scenes.py` (needs rgbds on PATH and the built ROM) produces `staged-scene-durations.md`.

| File | What |
|---|---|
| `region-stats.md` | maps, text, reading time, trainers, triggers per stage and region |
| `adventure-inventory.md` | every adventure: prerequisites, mechanic, reward, conclusion, role, status |
| `character-inventory.md` | named characters: blocks, words, maps, regions, first/last stage |
| `progression-and-density.md` | badge-by-badge goals and adventure density, with charts |
| `adventure-dependencies.md` | gates, discoverability ratings, and the flags nothing reads |
| `interruptions-and-restrictions.md` | scripted triggers, time/weather gates, badge gates, backtracking |
| `cinematic-inventory.md` | every scene by origin, technique and category |
| `interaction-profile.md` | text vs choices vs battles vs movement per adventure |
| `voice-analysis.md` | voice metrics by layer, over-used words, repeated phrases |
| `playstyles-and-evidence.md` | the evidence ledger, test provenance, casual/explorer/completionist exposure |
| `staged-scene-durations.md` | staged scene durations, sprite counts, frame pacing |
| `dialogue/` | all text by stage, strand, adventure, character, origin (base / Link / Awakening), phone |
| `data/*.csv` | text-blocks, maps and scene-durations as data |

## Tools

`utils/review/` is read-only: it reads the source tree and git history and writes under `docs/review/`; it never edits game files. Origin tagging compares text against git revisions (upstream base `2085c5f`; pre-Awakening `ffb01cb`). Adjusting a rating or catalogue entry is one edit in `utils/review/adventures.py`, `review_dependencies.py` (hints) or `review_playstyles.py` (entry ratings), followed by a regeneration.
