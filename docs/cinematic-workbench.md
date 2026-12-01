# Cinematic development and visual QA milestone

**Next implementation milestone.** The owner directs the artistic vision. Claude and Codex should be able to find, launch, watch, scrutinize and propose or implement approved edits using rendered Link Edition ROM output. The creative goal is memorable Gen I and II anime- and movie-inspired scenes in one coherent original-GBC game. Start with the [existing tool inventory](../qa/README.md#development-tool-inventory) and [scene engine reference](cinematics.md).

## Local workflow

| Capability | Expected behavior |
|---|---|
| Discover and register | A refreshable registry of cinematic entry points with stable IDs, map, source label/file, prerequisites and launch recipe status. Seed detection from the existing source inventory. Include script chains, inline set pieces and authored entries. Discovery and launchability are separate fields. |
| Launch and replay | A shared CLI to list, launch and replay a named scene with a ROM and matching symbols. Use native input and compatible save checkpoints where practical. Record staged flags, movement and other fixture injections. Distinguish a test staging recipe from proof that a scene is naturally reachable. |
| Review and export | A lightweight local playback view with frame step, timeline and jumps to issues. Export rendered video or an ordered frame sequence, keyframes/contact sheets, machine-readable timeline and a concise report. Store the ROM hash, commit, backend/model, seed, input log and setup metadata. Use the same bundles for human and AI review. |
| Trace actors and scripts | Map player, follower, NPCs and effects to scene identities where possible. Capture tile and screen positions, visibility, facing, movement and the active script label/source range alongside key frames. Also record palettes, camera, OAM and VBlank/scanline measurements. Distinguish hidden, clipped, off-screen, missing and unknown. |
| Detect and compare | Flag unexplained position jumps, actor disappearance, follower blocking or lag, unexpected palette changes, flicker and frame stalls. Use role, script intent and before/after context to flag review candidates. Compare runs by story beat, source and state with frame strips and resource deltas. Source-only evidence, detector output and owner approval remain separate. |
| Direct and annotate | Persist owner notes and AI suggestions per scene/beat, including rationale, references, status and linked evidence. Use anime and movie references to extract pacing, composition and emotional beats for GBC adaptation. Keep creative reference selection and final artistic approval with the owner. |
| Validate on hardware | Keep emulator model results separate from physical captures. Record ROM/hash, hardware and cartridge when running the [physical checklist](hardware-validation-plan.md). Review fidelity, pacing, sprite stability and sound on original GBC. Observe the 40-entry OAM and ten-per-line limits and preserve content, saves and link behavior. |

## First implementation checkpoint

1. Build a thin local registry, launch, capture and review flow using existing Python infrastructure. The interface can begin as a static local report with playback and frame stepping. Use failure reasons for entries without launch recipes.
2. Demonstrate the third bottle and Route 29 dawn/Feather cases. The review should identify Lyra's source-confirmed relocation and show the three intentional bottles without flagging their coexistence. The Ho-Oh bundle should show player visibility and facing before/during/after, Lyra's departure, ground palette around her steps, and follower behavior on feather pickup. Keep artistic feedback on the flight distinct from defects.
3. Capture a follower across a connected-map transition and a scripted player/NPC interaction. Record whether an observed gap, obstruction or stationary follower is reproducible and show the relevant frame and object/script evidence. Use the [playtest issue list](issue-ledger.md#visual-playtest-observations) as acceptance input.
4. Show a deterministic repeat and a before/after comparison, preserve a review annotation, and record any backend gaps. Expand registry and fixtures incrementally after the first complete workflow is usable.

The existing creative work order remains in the [2.1 roadmap](roadmap-2.1.md). This milestone begins with tooling. Owner-directed scene edits and broader cinematic QA follow on the rendered evidence.

## First checkpoint: status

Implemented as [`qa/cine`](../qa/cine/README.md) on December 1, 2026 (emulator evidence only: PyBoy, commit `5291713b8`, ROM `2dbf84cb…`). Results are in the
[issue ledger](issue-ledger.md#visual-playtest-observations) and `docs/cine-evidence/`.

| Specification | State |
|---|---|
| Discover and register | Done in part: stable ids for 7 authored scenes, and 105 more scripts found in the source and listed with a failure reason (no recipe). Discovery and launchability are separate fields. Not yet: prerequisite metadata, authored entries beyond the starters |
| Launch and replay | Done: `launch` and `replay` by native input plus labelled injections; replay is identical on every frame (bottle scene 1,108 frames, dawn 4,654). Staging is never presented as natural reachability |
| Review and export | Done: a self-contained HTML viewer (frame step, timeline, jump-to-finding), `report.md`, `findings.json`, strips and `export`. Not done: rendered video, audio |
| Trace actors and scripts | Done: player, follower, NPCs and effects with tile, screen position, facing and visibility (hidden, off-screen, not drawn); the running script label; the map-object table (so off-screen relocation shows); camera, palettes, brightness, OAM, frame pacing. Not done: script source ranges |
| Detect and compare | Done: 17 kinds of finding, a self-test of 21 checks, and `compare` by story beat with resource deltas and a frame strip (shown on the build before and after the L28 fix). Detector output stays separate from source evidence and owner notes |
| Direct and annotate | Done in part: per-scene owner and AI notes (`qa/cine/notes/`), seeded from the playtest observations. Not done: reference extraction, in-viewer editing |
| Validate on hardware | Not started: no physical capture path |

What the starter cases found is summarized in the ledger: L71, L73, L75, L76 and L78 reproduced; L74 and L77 not reproduced; L79 is artistic. The work also
turned up two new items (L85, L86). **Owner decisions needed** before any fix: whether the follower's respawn at every map change is acceptable (L73),
and whether the long player-off-screen pan in the dawn should change (L76); those are scene and engine behaviour, not tooling.

