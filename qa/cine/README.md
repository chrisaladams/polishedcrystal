# Cinematic review workbench

Find, launch, replay, watch and compare scenes of the built ROM, and keep the evidence next to the owner's notes: the working tool of the
[cinematic milestone](../../docs/cinematic-workbench.md). Everything it produces is **emulator evidence** (PyBoy, which is not cycle-exact, and
SameBoy as a second backend); nothing here says how a scene looks, sounds or behaves on a physical console.

```sh
make                                              # the ROM and its .sym must match
python3 -m qa.cine list [-v] [--all]              # authored scenes, and every script found in the source (launchable from a generated plan)
python3 -m qa.cine launch route29.dawn            # run a scene, write a bundle to qa/cine/out/route29_dawn/
python3 -m qa.cine launch src.alph.AlphHumSpotScriptFar --audio --shot-every 3   # any discovered script: staged from its source plan
python3 -m qa.cine serve [--port 8765]            # the local interface: search, launch, play, comment, compare, download a review package
python3 -m qa.cine coverage [--only SUBSTR]       # launch every scene through its staging and tabulate the checks (docs/cine-evidence/coverage.md)
python3 -m qa.cine validate --old-rom OLD.gbc     # the workbench against injected faults and the historical Lake of Rage defect
python3 -m qa.cine rebuild BUNDLE...              # re-run detectors and rewrite reports from existing traces
python3 -m qa.cine replay qa/cine/out/route29_dawn  # re-run its input log: must be identical, frame for frame
python3 -m qa.cine compare A_BUNDLE B_BUNDLE out.md # beat by beat, resources, findings, and a frame strip
python3 -m qa.cine strip BUNDLE out.png --range 3000:4000 --count 12
python3 -m qa.cine export BUNDLE docs/cine-evidence/ID --kinds follower-respawn
python3 -m qa.cine note SCENE --author owner|ai --kind observation|artistic|suggestion|decision --text "..."
python3 -m qa.cine selftest                       # the detectors on synthetic traces (no ROM needed)
```

Options: `--rom PATH` (the `.sym` must sit beside it), `--out DIR`, `--shot-every N` (3 plays back smoothly), `--audio` (writes `audio.wav`, per-frame loudness), `--backend sameboy --start save` (needs `export SAMEBOY_DIR=$HOME/gbdev/SameBoy` and `sh qa/setup.sh sameboy`; the save start works on either backend).

## What a bundle holds

| File | Contents |
|---|---|
| `review.html` | self-contained viewer: frame step (arrow keys), play, a timeline with beat and finding marks, findings that jump to their frames, the actors at each frame, ledger status, notes, source, run details |
| `report.md` | the same, as text: provenance, injections, resources, beats, ledger status, source evidence, findings, notes |
| `findings.json` | everything above, machine-readable |
| `trace.json` | one row per frame: map, position, running script label, camera, palettes, brightness, OAM budget, frame pacing, every actor (tile, screen position, facing, visibility), the map-object table, text box and sprite checks |
| `ops.json` | the input log (see Replay) |
| `audio.wav` | with `--audio`: 48 kHz stereo; each trace row also has the loudness of its frame (`rms`) |
| `frames/` | PNGs: every sixth frame, and every frame where the script, palette or brightness changes |

## Launching any scene, and what "tested" means

`stage.py` reads the repository and builds a plan for any script label: the trigger that starts it, the story conditions on the way (events, adventure
flags, time of day, items), the objects its scripts move, and the way in: **interaction** (stand beside the object or sign and press A), **step-on** (walk
onto a coord event), **map-arrival** (the scene runs as the map loads) or **injected-script** (the script pointer is set directly: nothing in the game
started it). Conditions it cannot work out are listed as unresolved, never guessed. After the run the bundle's *Staging and checks* block says whether the
script **entered**, then whether it **validated**: ran to its end, every scene command ran (PyBoy hooks the engine routine behind each), the expected actors
were drawn, no unexpected battle. A scene is **reviewed** only when a person or AI has read its frames and recorded a note with evidence. A script that merely ran is never called tested.
Authored scenes (`recipes.py`) and generated ones use the same checks and bundles; `registry.find(id)` returns either.

## Provenance and what a recipe proves

A *recipe* (`recipes.py`) stages a scene: it uses injections (memory writes, routine calls, warps) to reach it quickly. Every op in the log
is labelled `gameplay` (a button press) or `injected`, and the report lists the injections, so **a staged run is never evidence that a player can reach the
scene naturally**. Each recipe's `natural` field says what is placed directly and what is played by input. The starting state is a New Game played by
button input to the bedroom, cached per ROM hash.

Staging can also be wrong. Playing the Route 29 dawn without clearing `EVENT_LYRA_ROUTE_29` (which Elm's Lab clears) runs the whole scene
without Lyra; the first draft of the recipe did exactly that, and so does the repository's older slice-0 test. A recipe should be checked
against the frames before its result is trusted.

Walking scenes can be spoiled by a visible wild Pokémon. Those recipes inject a Repel, and `run_recipe` retries with a recorded timing offset
if a battle still comes; a bundle whose battle was unexpected says so.

## Replay and comparison

The emulator is deterministic, so replaying the op log on the same ROM and starting state must give the same run. `replay` compares a hash of
each frame's state (map, position, script, palette, brightness, camera, every actor) and reports the first difference. On a different ROM it
reports the difference instead of failing: that is a comparison. `compare` aligns two bundles of one scene by story beat and lists the
findings that appear or disappear.

## Findings are candidates, not verdicts

Detectors (`detect.py`) flag frames for a person to look at: the player hidden or not drawn while the screen is lit (with the facing before and
after), an object moved by script (on screen or off), an actor appearing or vanishing in place (listed as *context*), white flashes, sprites drawn
white, sprites drawn over an open text box, frame stalls, OAM line overflow, a background palette not restored, and the follower (absent after the
player has walked, left behind, drawn on the player or on someone, respawned at a map change). Overworld detectors skip battle frames and
frames faded to black. `selftest` checks each detector on synthetic traces, including what it must leave alone.

Four kinds of statement are kept apart: **source** (what the script text says, looked up in the repository when the report is written),
**detector** (the above), **owner** (observations, artistic feedback and decisions) and **AI** (suggestions, always proposals). Owner and AI notes
live in `notes/<scene>.json` and never mix into a bundle's findings. The three simultaneous bottles are an owner decision recorded in
`notes/cherrygrove.bottle3.json`.

## Artistic evidence

`artistic.py` measures, it does not rate: pacing (stillness, text-box time), composition (actor positions against the middle of the picture at each beat), choreography (tiles walked, turns, relocations), atmosphere (brightness, fades, palettes, music ids, loudness, silences, visual events against sound changes). Each block names what only a person can judge; there is no beauty score.

## Layout

`core.py` recorder, tracer, bundle run · `recipes.py` the authored scenes · `stage.py` plans, generated recipes and the checks on a run · `detect.py` detectors ·
`review.py` report, viewer, strip, export · `artistic.py` measurements · `compare.py` replay and comparison · `registry.py` source discovery · `coverage.py` launch coverage ·
`server.py` the local interface · `validate.py` validation of the workbench · `notes/` annotations · `selftest.py`.

## Known limits

* PyBoy and SameBoy only: no physical captures. Per-command script and scene hooks need PyBoy; SameBoy gets the scene-active flag only.
* 46 of 112 scenes do not validate yet (menus, answers and values returned by called scripts decide their paths): the analyzer reports them as unresolved; see `docs/cine-evidence/coverage.md`.
* Actor visibility is read from the object structs and the shadow OAM; an actor off screen has no struct and the map-object table covers where it is.
* The detectors use fixed thresholds (`detect.py`); `validate` shows what they do and do not see. Not validated at runtime: frame stalls, the scanline limit, sprites over the text box, the follower detectors (synthetic checks only).
* A state cached without sound carries that setting with it: runs with `--audio` use their own cached state.
