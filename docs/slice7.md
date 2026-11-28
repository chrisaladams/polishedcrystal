# Slice 7: Secrets of Alph, part 2 — glyph records elsewhere in Johto (implementation evidence)

Part 2 of [Secrets of Alph](johto-expansion-proposal.md): records are found across Johto, written from different points of view, and they disagree. Playable in the build; evidence is
emulation only. Frames: [`slice7-screens/`](slice7-screens/).

## What was built

| Part | Where | Notes |
|---|---|---|
| **Five records** | `data/events/alph_records.asm`; one `bg_event` + one-line `farsjump` in each of Sprout Tower 3F (4, 0), Burned Tower B1F (4, 8), Slowpoke Well B2F (11, 11), Union Cave B2F (2, 4), Ilex Forest (11, 24) | Each needs the **first glyph** (slice 1); some also need their hour or place: **Sprout Tower at night**, **the Well after its echo was heard**, **Ilex at dawn**. A record whose condition is wrong is faint, not lost. Reading one plays the glyph effect (letters rise: purple tint, sparkle, flash), writes a Field Note and counts it |
| **Different voices** | the texts | A tower keeper (*we are the quiet between two bell strokes*), a watcher in the fire (*what is left when a thing is burned*), a digger (*the echo*), a traveler (*a road between two places that never meet*), a forest keeper (*the names the forest has for its own things*). None is declared right |
| **Hale's comparison** | `AlphHaleRecordsFar`, from Hale's script in the Research Center | After three records Hale lays them side by side and asks which reading the player trusts: **a message, a place or a memory**. The choice is kept as a flag (one of three) and a Field Note ("recorded in the Research Wall's notes"); Alph reaches stage 4 |
| **State** | `ADVC_ALPH_RECORDS` (7: how many read), flags 43 to 51, six Field Notes | `CountGlyphRecords` counts the contiguous record flags |
| **Tool** | `utils/slice0/mapgrid.py` | prints a map's walkable grid (and what is reachable on foot from a square) to choose where events go |

## Not in this slice

Three records still to place (Whirl Islands wall, Mt. Mortar's waterfall, the Dragon's Den lake, the Tin Tower roof, which belong with those maps' batches), the Alph annex and Archive
(new maps), and the Union Cave inscription room. The reading the player chose will color later Archive scenes.

## Tests and results

`slice7_glyph_records`: all five are plain stone before the first glyph, faint at the wrong hour or before their condition, read once at the right one, noted and counted, and leave nothing
on. `slice7_hale_compares_the_records`: not offered after two records; after three Hale asks for a reading, exactly one is kept, Alph reaches 4, and the conversation closes.
`make qa-regression`: **54 of 54**.

## Known limits

Records are interaction points on rock or wall faces without props of their own; audio is not auditioned.
