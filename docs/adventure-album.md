# The Adventure Album (decisions D2, D3, D10; roadmap R2)

Status: **first pass, implemented and tested** (staged: routines called with injected flags, plus one input-driven capture). Not reviewed by a person; not finalized. Illustrations, Pokémon imagery and per-adventure conclusions beyond text are later work (R2/R5).

## What the player sees

The Field Book's Notes page (Elm's lab shelf, the Field Book) is now an **Album**: the notes are grouped into one page per adventure. Reading goes note by note as before; the **first known note of a page is preceded by the page's header**, which gives the adventure's name and **a hint while the adventure is open, or its conclusion once the page's flag is set**. The menu gains **Next page** (skips to the next adventure; wraps). Nothing a player had was removed: every one of the 62 notes still appears under the same flag.

Frames: `docs/album-screens/album-reading.png` (header, notes, the three-choice menu, a page showing its conclusion).

## Pages

`ADVALBUM_*` in `constants/adventure_constants.asm`; rows in `AdvAlbumPages`, `data/events/field_notes.asm`: the Rainbow Feather, Sprout Tower's Bells, the Ruins of Alph, Echoes, Kurt's Oven, Lost and Found, the Three Beasts, the Dawn Vigil, the Whirl Islands, the Rite of Scales, the Rocket Station.

## Adding a note or a page

1. A note: add its `ADVF_NOTE_*` flag, its text, and a `field_note flag, text, ADVALBUM_x` row **in page order** (a test checks that the table is grouped).
2. A page: add an `ADVALBUM_*` constant at the end of the list, a row in `AdvAlbumPages` in the same position, and its header text(s). The page's *done flag* is any adventure flag (`-1` for none); when set, the header shows the conclusion text.

## Engineering notes

- The reader and the table moved from `Adventure State Code` (15.7 KB of 16 KB used) into their own section, `Adventure Album` (7 KB), so the code bank has room again. Callers use `farsjump`, unaffected. The album calls `AdventureFlagAction` through `farjp` (all registers preserved).
- New WRAM (volatile, not saved): `wAdvAlbumPage`, `wAdvAlbumNote` (3 bytes, in the adventure state bank next to the notes cursor). No save change.
- Tests: `qa/tests/test_album.py` (grouping, header on the first note of a page, Next page and wrap, open vs concluded header, note text restored after the header; static table checks). Regression: 72 of 72.
- The older bedroom "Adventure Album" (trophies and records) is a different feature with the names `AlbumPages` / `NUM_ALBUM_PAGES`; this one uses the `Adv`/`ADVALBUM` prefix.

## Not done yet (honest list)

- **Hints for adventures the player has not found** cannot live in the Album (a page appears only once it has a note). First pass: Elm points at seven of them when talked to in his lab (`data/events/elm_research.asm`, `refinement-log.md` batch 5). Phone calls, town rumors and changes in the world are still to do (D2).
- **Conclusions** are one paragraph each; five pages have none because their adventures are being redesigned (Echoes, the Beasts, the Whirl Islands, the Vigil's role in the overall ending, and others). D10 is not satisfied by this work alone.
- **Illustrations** and Pokémon imagery on pages (D3): not started.
- A page for the **overall Awakening conclusion** (D16): not started.
