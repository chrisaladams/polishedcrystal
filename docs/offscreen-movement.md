# The off-screen scripted-movement stall (ledger L50)

Status: **investigated; mitigated with a cinematic-specific mechanism (validated); the global guard is deferred by the owner until a broader movement-engine investigation.** Evidence kinds: STATIC (code reading), STAGED (measured on the running engine by `qa/tests/test_offscreen.py`; the engine routines are called directly, so these are injected measurements, not gameplay), OBSERVED (the original hang, seen in a batch-11 test run).

## What happened

In the redesigned *Well Before the Well* a Slowpoke was `appear`ed 11 squares above the player and given `applymovement`. The script never finished: it sat with a blank text box. Placing the Slowpoke near the player (`scene_place`) fixed it.

## Root cause

1. **Objects are updated only inside a window around the player.** Each frame `HandleNPCStep` walks the object structs; `UpdateCurObjectData` calls `IsObjectOnScreen` (`engine/overworld/map_objects.asm`) and, if the object lies outside, only sets it standing and returns without running its movement. The window is `MAPOBJECT_SCREEN_WIDTH x MAPOBJECT_SCREEN_HEIGHT` = 12 x 11 squares (`constants/map_object_constants.asm`).
2. **Measured:** with the object fixed and the player moved along its column, the object has a struct and is updated when the player is at most 5 squares above it and (at least) 4 below it (offsets −5 to +4 were inside; −6 and beyond were outside and had no struct). See the offset table the test prints.
3. **`appear` does not test the window.** `Script_appear` calls `_CopyObjectStruct`, which creates a struct for any object that has a free slot (`CopyObjectStruct`, `engine/overworld/player_object.asm`).
4. **`applymovement` waits for a flag.** `ApplyMovement` → `GetMovementData` → `LoadMovementDataPointer` (`home/map_objects.asm`) starts the movement only if `CheckObjectVisibility` finds a struct, sets `SCRIPTED_MOVEMENT_STATE`, and the script waits (`SCRIPT_WAIT_MOVEMENT`) until the flag clears. The flag clears only when the moving object finishes its steps.
5. **Combined:** an object that has a struct but lies outside the window is never stepped, so its movement never finishes and the flag never clears: an infinite wait. An object with **no** struct at all makes `LoadMovementDataPointer` return carry and `ApplyMovement` return at once: the movement is **silently skipped** and the script goes on (measured: "started False, finished True").

The step that was not reproduced in isolation is the exact interleaving of (3) with the engine's later removal of the struct, because a test can inject only one routine per frame; the hang itself was observed in a real script, and the code path above explains it. Treat the interleaving as *very likely*, not *proved*.

## Is it a defect?

It is an **engine limitation with a missing guard**: updating objects only near the player is intended (it bounds the per-frame work and the OAM load), but `ApplyMovement` has no escape when the target cannot be updated. Vanilla Crystal never meets it because its scripted movements involve objects near the player. It is not a regression of this project.

## Decision (owner, 2026-11-29)

The **global movement guard stays deferred** until a broader movement-engine investigation (the update window, the struct life-cycle, followers, the wild-Pokémon objects). Meanwhile `scene_move` is the way scenes move cast members, and its contract is validated (below).

## What is done (cinematic-specific, no engine rewrite)

- `scene_move OBJ, MOVEMENT, DX, DY` (macro in `macros/scripts/cinematic.asm`, routine `CinematicMoveCheck` in `engine/events/cinematic.asm`, ROMX only; DX, DY = the movement's net displacement in squares): the movement is applied **only if** the object has a struct and **both the square it stands on and the square it ends on** lie inside the update window; otherwise it is **skipped** and the script continues. A path that detours outside the window between two squares inside it is the author's to avoid (the window is convex, so a monotone path is safe). A scene whose cast must move should place the cast with `scene_place` near the player and use `scene_move`.
- **Contract:** a skipped object stays where it is. A scene must never depend on where a skipped object ends: follow it with `disappear` (it leaves either way) or place it afterwards. The Fire Night's rescues, the three shapes, Raikou's run and the Slowpoke all follow it.
- **`CinematicObjectOnScreen`** (the first, start-only test) remains as a utility.
- `scene_place OBJ, dx, dy` already puts a hidden object relative to the player.
- A test (`test_offscreen.py`) pins the measured window and the three behaviours.

Existing scenes use plain `applymovement` with the cast near the player and were not changed.

## What is proposed, not done (consult first)

A **global guard** in `LoadMovementDataPointer`: after `CheckObjectVisibility`, also test `IsObjectOnScreen` (a `farcall`, about 12 bytes of ROM0, which has 146 free) and return carry if the object is outside the window, so every `applymovement` on an unupdatable object is skipped instead of hanging. Risks: it changes engine behaviour for every script (a script that *works by accident* because the object returns to the window mid-wait would now skip); the window's exact edges need the offset table across both axes; it adds ROM0 bytes that the engine budget has little of. Alternatives: raise the window for scripted movement (no: it costs frame time), or move the object into the window when a movement starts (changes the story's staging).

## Relevance to other work

- **Cinematics and scripted adventures:** any `appear` + `applymovement` pair on a distant object; the Echoes, the beasts' destinations and the Awakening's later scenes should use `scene_place`/`scene_move`.
- **The living Pokémon ecosystem (later 2.1 phase):** wild Pokémon objects are updated only inside the same window, which is also why visible wild Pokémon "are gone when they wander off screen" (`engine/overworld/wild_mons.asm`). Any ecosystem that expects distant creatures to keep moving needs either a coarser off-window simulation (positions advanced by time, not by steps) or an explicit hand-off when they enter the window.

## Validation of `scene_move` (batch 16) and a latent defect it removed

`qa/tests/test_scene_move.py` plays every rescue of the Fire Night from three squares around each person (nine stances) and checks the end state: the script is not running, no scripted movement is pending (`SCRIPTED_MOVEMENT_STATE` clear), no cinematic effect is left on (`wCinematicFlags` 0), the person is gone and counted, and the decision to run or skip follows the window. **All nine end valid.** Two stances skip by design (the sage seen from his right ends 6 squares to the player's left; the trainer seen from above ends 6 squares below him).

**Latent defect found by this test:** the first-pass Fire Night used a plain `applymovement` for the sage, whose run ends 5 squares left of him; a player standing on his right (a natural place to talk to him) put the destination outside the window and the scene would have hung. It had not been noticed because the earlier test only used one standing square. `scene_move` closes it. Other first-pass scenes with plain `applymovement` and a moving object (none found beyond those converted) should be rechecked in R5.

Resource note: `CinematicMoveCheck` is about 70 bytes of ROMX; ROM0 and WRAM0 are unchanged.
