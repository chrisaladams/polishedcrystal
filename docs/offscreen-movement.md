# The off-screen scripted-movement stall (ledger L50)

Status: **investigated; mitigated with a cinematic-specific mechanism; a global guard is proposed and awaits consultation.** Evidence kinds: STATIC (code reading), STAGED (measured on the running engine by `qa/tests/test_offscreen.py`; the engine routines are called directly, so these are injected measurements, not gameplay), OBSERVED (the original hang, seen in a batch-11 test run).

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

## What is done (cinematic-specific, no engine rewrite)

- `scene_move OBJ, MOVEMENT` (macro in `macros/scripts/cinematic.asm`, routine `CinematicObjectOnScreen` in `engine/events/cinematic.asm`, ROMX only): the movement is applied **only if** the object has a struct and lies inside the update window; otherwise it is skipped and the script continues. A scene whose cast must move should place the cast with `scene_place` near the player and use `scene_move`.
- `scene_place OBJ, dx, dy` already puts a hidden object relative to the player.
- A test (`test_offscreen.py`) pins the measured window and the three behaviours.

Existing scenes use plain `applymovement` with the cast near the player and were not changed.

## What is proposed, not done (consult first)

A **global guard** in `LoadMovementDataPointer`: after `CheckObjectVisibility`, also test `IsObjectOnScreen` (a `farcall`, about 12 bytes of ROM0, which has 146 free) and return carry if the object is outside the window, so every `applymovement` on an unupdatable object is skipped instead of hanging. Risks: it changes engine behaviour for every script (a script that *works by accident* because the object returns to the window mid-wait would now skip); the window's exact edges need the offset table across both axes; it adds ROM0 bytes that the engine budget has little of. Alternatives: raise the window for scripted movement (no: it costs frame time), or move the object into the window when a movement starts (changes the story's staging).

## Relevance to other work

- **Cinematics and scripted adventures:** any `appear` + `applymovement` pair on a distant object; the Echoes, the beasts' destinations and the Awakening's later scenes should use `scene_place`/`scene_move`.
- **The living Pokémon ecosystem (later 2.1 phase):** wild Pokémon objects are updated only inside the same window, which is also why visible wild Pokémon "are gone when they wander off screen" (`engine/overworld/wild_mons.asm`). Any ecosystem that expects distant creatures to keep moving needs either a coarser off-window simulation (positions advanced by time, not by steps) or an explicit hand-off when they enter the window.
