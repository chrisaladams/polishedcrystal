# Review: Cherrygrove, the third bottle (`cherrygrove.bottle3`)

**Evidence level: emulator** (PyBoy 2.9, SameBoy CGB-E cross-check). Nothing here says how the scene looks on a physical Game Boy Color.
Owner decision recorded in `qa/cine/notes/cherrygrove.bottle3.json`: the three simultaneous bottles are intentional; this review does not treat
them as a defect.

## 1. Faithful baseline

| | |
|---|---|
| ROM | `polishedcrystal-3.2.3.gbc`, SHA-1 `68ae5a312198…`, workbench commit `c88e0ded5` (working tree had the review files uncommitted) |
| capture | `qa/cine/out/cherrygrove_bottle3` (PyBoy, 3-frame shots, audio), `…-sameboy-save` (SameBoy CGB-E, booted from the New Game save) |
| staging | **injected**: the two earlier bottle flags, the adventure counter, the hour (06:00) and the position are placed directly; the third bottle is read by button input (44 presses). This proves the scene plays, not that a player reaches it this way |
| replay | PyBoy replay of the op log is identical on every one of 1,108 frames |
| cross-backend | scene beats within one frame of each other on both emulators; the only actor difference at a shared beat is Lyra's draw state one frame apart |
| resources | at most 19 of 40 sprites, 5 on a scanline, 0 frames missed (SameBoy: 14 / 4 / 0) |

Source: `data/events/bottles.asm`, `BottleThreeFar` and `BottleCheck` (the third bottle, then Lyra reads the three messages and runs for the rock).

## 2. What the rendered sequence shows

Overview: [`overview.png`](overview.png) (24 frames across the 15 s scene). Beat by beat (frames from the scene window):

1. **0 to 207** (3.5 s): the bottle text, over the player's tile, one message line at a time: "A bottle, rolling in the foam…", then "WAIT UNDER THE ROCK THAT LOOKS ASLEEP." The player stands still; nothing else on screen changes except the water Pokémon at the left edge.
2. **212 (frame 425)**: **Lyra appears two tiles right of the player, in place**, between one frame and the next ([`lyra-entrance.png`](lyra-entrance.png)). No walk-in.
3. **212 to 765** (9.3 s): Lyra's dialogue ("A bottle! And you've got three?!", reading the three papers aloud, "…It's a treasure map! Or a very sad poem. Both!"). **Nothing moves** for this whole stretch: player, Lyra, camera and palette are constant (measured: 2.0 s of the 15.1 s have anything changing on screen).
4. **765 (frame 978)**: "…Race you to it! Winner…" and **Lyra vanishes in place** between two frames ([`lyra-exit.png`](lyra-exit.png)); the script moves her object 5 tiles right and 3 down, off screen, to the rock in one step (finding F04). The scene ends about 45 frames later with the player alone.
5. Sound: the music id is the town theme for the whole scene (id 8). The captured loudness moves between 21 and 50 with the melody and shows no step at Lyra's entrance (frame 425) or exit (978), so nothing in the capture suggests a sound cue marks either event; confirm by ear.

## 3. Confirmed (source and frames agree)

* **Lyra enters and leaves by teleport, never by walking.** The source confirms it: she is `appear`ed, spoken to, then moved with a single map-object relocation. The detector reports it as *context* (entrance/exit) and a candidate *object-relocated*; it is the same behaviour as ledger **L71**, and is a choreography question rather than a bug (see section 5).

No technical defect was found in this scene. The frames show no sprite over the text box, no palette that is not restored, and no frame missed.

## 4. Artistic observations (separated from the above)

Measured:

* the scene is 15.1 s long and static for most of it (one entrance, one exit; text only in between);
* Lyra stands where the camera cannot show her leave, so the "race" is told rather than shown;
* the tide, bay and the pink-roofed house are the only image: the bottles' map itself is never shown (text only).

Judged from the frames (the owner's eye decides):

* the scene is carried entirely by the writing. The writing is good, the picture is idle: the player's reaction and Lyra's excitement are not staged.

## 5. Proposals (AI, **not decisions**; each needs the owner before any source change)

| # | Proposal | Expected visual/emotional impact | Cost and hardware limits | How to check |
|---|---|---|---|---|
| B1 | Lyra **runs in** from the screen's right edge (`applymovement` four or five run steps, `showemote EMOTE_SHOCK` as she sees the bottle) instead of appearing | the arrival is a beat of its own: urgency, friendship; the eye is led to the right of the picture before she speaks | no new sprites (Lyra's object already exists); a few movement bytes; the scene gets about 1 s longer; OAM is 19 of 40 at most | `launch cherrygrove.bottle3`, check beat table: Lyra's tiles walked rises from 0, no `actor-entrance` finding for her, the follower detectors stay quiet |
| B2 | At "Race you to it!" Lyra **runs off visibly** toward the rock (the route is on screen for several tiles) and the camera stays on the player's reaction (a `showemote` or a turn toward the rock) | the joke lands as an image; the player's decision to follow becomes the cut to the next scene | same: movement bytes, no sprites; her object ends where the existing script puts her (so the later rock scene is untouched) | the `object-relocated` candidate disappears; `compare` against the baseline shows the same final state |
| B3 | A **single sound cue** when Lyra arrives (an existing SFX) | marks the entrance; the scene's only silence gap (the 3.5 s of reading) gets one accent | no ROM cost beyond a `playsound` byte; the audio loudness trace should show one change at the entrance frame | the audio table in the report: a loudness change within a few frames of the entrance |

B1 and B2 change choreography; they are within the owner's preference for natural movement, but they are still **cinematic design changes**, so
they are left unimplemented until the owner says which (if any) to build.

## 6. Before/after workflow for these proposals

1. `python3 -m qa.cine launch cherrygrove.bottle3 --audio --shot-every 3` (already done: the *before*).
2. Edit `data/events/bottles.asm` (the proposal), `make`.
3. Launch again to a new `--out`, then `python3 -m qa.cine compare BEFORE AFTER out.md` (beats, actors at each beat, findings, resources, frame strip) and `replay` the new bundle (it must replay identically).
4. `python3 -m qa.cine export` the pair to `docs/cine-evidence/`, record the owner's reaction with `qa.cine note --author owner --kind decision`.
