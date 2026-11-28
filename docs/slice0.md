# Slice 0: the Prologue and early Johto (implementation evidence)

The first vertical slice of [The Awakening of Johto](johto-expansion-proposal.md): the Ho-Oh dawn sighting, the Rainbow Feather, Prof. Elm's
research (Field Notes, the Research Wall, his questions), early regional discoveries and the Sprout Tower bells. All of it is playable in the
build. Evidence is emulation only; nothing here is physical-cartridge evidence.

## What was built

| Part | Where | Notes |
|---|---|---|
| **The dawn sighting** | `maps/Route29.asm` (`Route29DawnScene`) | The end of the catching tutorial: Lyra stops, the light turns through red, gold, green, blue and violet (`scene_tint`), the camera follows the road west (`scene_pan`) while a black Ho-Oh (the existing big sprite, `scene_silhouette`) crosses the screen, a flash, a feather in the grass. Plays once, from the cinematic library; the player's party, music and palettes come back as they were |
| **The Rainbow Feather** | `engine/events/field_notes.asm`, `data/events/field_notes.asm`, `gfx/sprites/scene_props.png` | A new feather sprite (the unused third frame of `SPRITE_SCENE_PROPS`). It is **not a bag item**: a key item would grow `wKeyItems` and move the save layout. It lives in the Field Book (Field Notes, Rainbow Feather) and shows what *kind* of light there is (indoors, morning, day, night, rain, storm), never a place, and nothing new for the same light twice |
| **Field Notes** | the Field Book's fifth entry | 12 notes (adventure flags 256 to 267) in a table; the reader steps through the known ones |
| **Elm's research** | `data/events/elm_research.asm`, `maps/ElmsLab.asm`, `data/phone/` | After the sighting Elm asks for a journal and the **Research Wall** goes up (two new Lab-tileset metatiles, `utils/slice0/research_wall.py`); three observation questions come by phone (a new special call), each answered by looking |
| **Early discoveries** | `maps/Route30.asm`, `maps/Route31.asm` | Restless birds (Route 30, morning), Hoothoot on the signpost (Route 30, night), ripples on the pond (Route 31, night): each writes a note, advances Elm's counter, and points at Violet City |
| **Violet: the Sprout Tower bells** | `maps/SproutTower{1,2,3}F.asm`, `data/events/sprout_bells.asm`, `audio/sfx.asm` | Three new bell sounds, two sages, a painting that shows a second line to the feather in the morning, and the bells themselves: rung in the order the morning light walks (3F, 2F, 1F) they answer together |

Older saves: the feather lies on Route 29 for any save that has done the catching tutorial and not found it (they take it like anyone), the wall
and notes work for everyone, and nothing is marked finished. A real save from the pre-expansion ROM is covered in [`adventure-state.md`](adventure-state.md).

## Engine findings along the way

- **Only the first callback of each kind in a map runs** (`RunMapCallback`). Route 29's second objects callback never ran; it is now reached
  from Tuscany's.
- **`disappear` and `appear` on an object with no event flag do not stick**: objects need an event flag to be hidden by a callback. Two of the
  16 free event flags were used (see [`event-flags.md`](event-flags.md)).
- **Map-local scripts must be in the map's bank**: an object's or bg event's script pointer is read in the map's bank, so scripts written in the
  expansion's own section are reached through a one-line `farsjump` in the map file.
- **A key item cannot be added** without growing the save (`wKeyItems` holds `NUM_KEY_ITEMS + 1` bytes): the feather is a Field Book feature.
- **The production ROM is now a real 4 MiB image.** Slice 0's content pushed the floating sections past bank `$7f`: bank `$80` holds 228
  symbols and the header says 4 MiB. The test suites ran on it.
- The test harness's `call()` now hooks `MaybeDelayFrame` (see [`rom-banking-4mib.md`](rom-banking-4mib.md)).

## Resources (against the pre-expansion baseline)

| | Baseline | Slice 0 | |
|---|---:|---:|---|
| ROM image | 2 MiB | **4 MiB** (bank `$80` in use) | |
| ROMX used | 2,078,132 | 2,083,429 | +5,297 bytes: scripts, text, maps, one tileset extension (32 tiles), one sprite frame, three sound effects |
| ROM0 free | 146 | 146 | unchanged |
| WRAM0 free | 9 | 9 | unchanged |
| WRAMX used | 25,111 | 25,309 | +198 (the adventure state, field-note cursor, feather memo, bell sequence) |
| SRAM free | 923 | 535 | the adventure state records (earlier phase) |
| HRAM free | 5 | 5 | unchanged |
| Event flags free | 16 | 14 | two objects on Route 29 |
| Adventure counters / flags used | 0 / 0 | 3 / 20 of 64 / 1,024 | |

**Sprites and frame pacing, dawn scene** (`slice0_dawn_scene_feather_and_notes`): at most **24 of 40** sprites on screen and **8 of 10** on one
scanline (sampled every 4 frames over 688 samples); **1.1%** of frames missed over the whole catching tutorial and scene. VRAM is unchanged
(tiles are tilesets and the shared sprite bank); the Research Wall adds 32 tiles to the Lab tileset in VRAM bank 1.

## Tests (`qa/tests/test_slice0.py`; all in `regression` and `general`)

| Test | What it checks |
|---|---|
| `slice0_dawn_scene_feather_and_notes` | New Game: no feather before the scene; the tutorial ends in the dawn; flags and notes; Lyra gone; sprite limits and frame pacing; palettes are the map's own afterwards; the feather can be taken |
| `slice0_feather_for_an_older_save` | a save past the tutorial finds the feather lying there and can take it |
| `slice0_feather_looks_and_field_notes` | the feather's six looks and "same light twice says nothing new"; Field Notes counts what was written |
| `slice0_elm_journal_wall_and_questions` | Elm asks for the journal; the wall goes up and stays up; the call is pending; each observation spot answers only in its light and advances the questions |
| `slice0_elm_research_call_is_wired` | the call is in the special-call table at its id, from Elm, outdoors only, with its script and four texts |
| `slice0_sprout_tower_bells` | the sages' words and notes; a wrong order starts over; the right order restores the tower; a restored bell stays quiet; the feather shows the painting's line in the morning |

`make qa-regression` after Slice 0: **39 of 39** pass on the production ROM. Review frames: [`slice0-screens/`](slice0-screens/) (the sighting,
the Research Wall and Field Notes, the feather, the bells), regenerated by `utils/slice0/capture.py`.

## Not done / next

- **The phone's own ringing** is the existing random timing; it is not driven by a test (the script and table are).
- **Audio** was not reviewed by ear: the three bell tones are chosen as a C-E-G triad from the GB frequency table and shown through the
  existing audio test (`test_av_audio` covers every sound effect against the music engine); a human listening pass is open.
- **Hardware**: bank `$80` running on a real MBC5 cartridge is the first thing to check.
- Violet City's other seeds and the Violet gym-side adventures are not in this slice; Slice 1 (Alph part 1) is next.
