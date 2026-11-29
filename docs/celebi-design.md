# The four Celebi history episodes (decision D7, continuity C5)

Status: **design. All four episodes are built as redesigned first passes: 4 (batch 9, `docs/echo4-screens/`), 1 (batch 10, `docs/echo1-screens/`), 3 (batch 11, `docs/echo3-screens/`) and 2 (batch 12, `docs/echo2-screens/`).** The three first-pass episodes that exist (`docs/slice2.md`, `slice5.md`, `slice6.md`) are the baseline this redesigns, and Episode 4 does not exist yet. Written for R3 (with R5's presentation work). Evidence kinds: STATIC (source), JUDGEMENT (the designer's reasoning); nothing has been played by a person.

## 1. What the owner decided

D7: *preserve and complete all four planned historical episodes*; differentiate **gameplay, environments, characters, emotional purposes and discoveries**; **avoid the repeated three-clue structure**; time travel must feel like **an actual adventure into Johto's history** rather than reading accounts in reused rooms. D11: humor, danger, wonder and warmth, not only quiet. D12/D10: consequences and real conclusions.

## 2. What exists and what is wrong with it (STATIC + JUDGEMENT)

| Episode | Built | Problem against D7 |
|---|---|---|
| 1 The Charcoal Seasons (Ilex) | `IlexForestPast` (reuses the present layout), three witnesses, three clues, two notes | the structure is *find three clues*; the room is the present's |
| 2 The Fire Night (Burned Tower) | `BurnedTowerPast` (the tower's present layout), three views of the fire, no verdict | the same shape; no danger, no action, nothing to do |
| 3 The Well Before the Well | `SlowpokeWellPast` (the present layout), three people and a pebble | the same shape again; reading accounts |
| 4 The First Scale | not built | planned as "a slip to the first Dragon Clan rite" |

Shared machinery that works and stays: the **slip rules** (`SlipMaps`: a separate map, one entry under set conditions, no saving in a slip, Celebi's exit on request), the entry scenes, `ADVC_ECHOES`/`ADVC_ECHO_FIRE`/`ADVC_ECHO_WELL` state, the Album notes.

## 3. The through-line (C5): one Celebi, the nights things began

**Approved by the owner, 2026-11-29 (decision D21):** The Celebi that carries the player is **the same Celebi as the Ilex shrine's and the *Voice of the Forest* campaign's**: after it was hurt and healed (the movie strand), it is trusting and curious about the player. It never speaks. Each slip is **a night on which something began that Johto still carries**, and each leaves **one object in the present** that the player can see:

| Episode | What began | What the present shows afterwards |
|---|---|---|
| 1 | the muffled bell and the kiln's door (a village learns to keep a forest quiet) | the shrine's wrapped bell (exists) |
| 2 | the three beasts (the fire; three shapes in the rain) | a bent, scorched beam in the Burned Tower (exists as a note) |
| 3 | the first Slowpoke (water returns to a dry Well) | the Well's worn stone lip (exists) |
| 4 | the first scale (the Dragon Clan's first rite) | a scale-shaped stone in the Dragon's Den shrine (new) |

Continuity rules, to apply in R4 (D18): the *Voice of the Forest* Celebi is known to the player as "the one from the forest"; Sammy and Oak's lines acknowledge a player who has followed Celebi through the past; the Rainbow Feather is Ho-Oh's, not Celebi's, and is needed only as the *invitation* (the feather warms near old places).

## 4. Design of each episode

**JUDGEMENT.** Each is a *different kind of play*, in a *place of its own*, with *people who want something*, ending in an *emotional beat and a changed present*.

### Episode 1: The Charcoal Seasons (work and community; warm, funny)

- **Place:** a new Ilex clearing a century ago: a charcoal burners' camp (huts, a kiln, stacked wood, a drying line; `TILESET_FOREST`), not the present's forest layout.
- **Verb:** *pitch in.* The burners take the player for a new apprentice for a day: carry a bundle of wood to the kiln, prop its door, wrap the shrine bell's clapper at dusk so the Farfetch'd-bothering ghost-bell doesn't stir the forest's Pokémon (the villagers' reason for the muffling).
- **People:** the Keeper (gruff), a child (curious, asks about the player's Pokémon), the burner (comic: fusses over the kiln, blames the weather). Humor: a Farfetch'd (an ancestor of the one the player may have herded) that cuts trees and wants a share.
- **Emotional purpose:** a community's quiet habit has a *kind* reason. Warmth and belonging.
- **Discovery:** why the bell is wrapped; a small inheritance (the kiln trick Kurt forgot: it is *taught* here: a link to Kurt's season).
- **Present:** the wrapped bell, plus an Album page entry; Kurt reacts if the player did both (D12).

### Episode 2: The Fire Night (danger and rescue; excitement, loss)

- **Place:** a new Burned Tower (then the Bell Tower's wooden three-floor tower, lit by fire): a vertical rescue on 2-3 small maps that burn as the player passes (`changeblock` the rooms to burnt).
- **Verb:** *get people out.* A sage, a boy and a trainer are trapped on different floors; fire spreads in steps the player can see coming (beams falling in scripted beats, `scene_pan`, shake, flash); choose the order and the route; a Pokémon (a young Rapidash/Ponyta, a Rattata, a Poliwag in a well bucket) must be carried or led.
- **Emotional purpose:** courage, and a loss that cannot be undone: three small Pokémon do not make it; **rain puts out the fire; three shapes rise from the ashes** and run into the storm (Ho-Oh's gift, seen, not told). No verdict about the cause; the rescue is the point.
- **Discovery:** the beasts' origin as an *event the player stood in*.
- **Present:** the bent, scorched beam (exists), the Presence layer's beasts *recognise* the player (a line in the beasts' scenes, D12).
- **Hardware:** the heaviest slip (fire effects, falling beams): analyzer-driven; sprites budgeted (fire = BG tiles or the campfire sprite sparingly).

### Episode 3: The Well Before the Well (puzzle and discovery; humor, wonder)

- **Place:** a dry hillside spring, then the digging site: a new two-level map (the shaft, ledges, stacked stone; `TILESET_CAVE`/`TILESET_QUIET_CAVE`), with the diggers' camp above.
- **Verb:** *dig and channel.* A boulder-and-channel puzzle (the Strength-puzzle machinery the game already has): push stones to turn the diggers' trench so water can reach the shaft; the child's pebble tests the echo.
- **People:** the Keeper (worried), the digger (stubborn and funny: names the shaft), the child (the Slowpoke's friend).
- **Emotional purpose:** patience rewarded; the **first Slowpoke arrives when the water does**, slowly, and takes a very long time to react (a comic beat).
- **Discovery:** the echo is the diggers' signal (kept).
- **Present:** the worn lip; **a gift (D4): the player may find a Slowpoke that wandered up the shaft in the present** (a balance question for the owner, as for the beasts).

### Episode 4: The First Scale (ritual and pride; solemn, then triumphant)

- **Place:** a new Dragon's Den past: torchlit lake and shrine (`TILESET_CAVE`/`TILESET_QUIET_CAVE`; the present Den as reference), with the Elders' gathering.
- **Verb:** *the first trial.* The same four-crest rhythm as the existing Trial of Breath (the mechanic exists and is fair), now as the *origin*: the first clan master (a young woman, *proud and prickly*: the voice sheet's Clair in her ancestor) fails, the player helps her find the rhythm.
- **Emotional purpose:** pride and tradition earned; the first Dratini rises.
- **Discovery:** why the Dragon Clan's scale is a symbol; a hint that the rite needs *listening* (ties to the Dragon Legacy, U-06).
- **Present:** a scale-shaped stone at the Den shrine; **Clair's arc (D6):** if the player has done Episode 4, Clair's later scene has a line that recognises the rite.

## 5. Order, cost and risks

| Episode | New maps | New engine code | Risk |
|---|---|---|---|
| 4 (new) | 1-2 | none | low-medium; **build first: it needs no migration of existing state** |
| 3 | 1-2 | none (boulder machinery exists) | medium (puzzle layout and fairness) |
| 1 | 1 | none | low |
| 2 | 2-3 | maybe a step/timing helper (in a switchable bank) | **highest** (effects, sprites, scripted danger) |

Order: **4, 1, 3, 2** (new content first; the danger episode last, when the cinematic library has been extended for it). Each builds in a batch with: map layout, scenes, a test that plays it by input, frames, the analyzer run, an Album page, a conclusion (D10), a consequence (D12), and an honest "first pass" label.

Migration: the three existing episodes' flags and counters (`ADVC_ECHOES`, `ADVC_ECHO_FIRE`, `ADVC_ECHO_WELL`, `ADVF_ECHO1_*...`) keep their meaning so existing saves and the vigil's use of them are preserved; the old maps stay until a redesigned episode replaces its map, then are retired with the owner's agreement (nothing is removed without consulting you).

## 6. What needs the owner

1. ~~The through-line in §3~~ **approved (D21):** one Celebi throughout, its relationship with the player developed, continuity with the movie campaign kept, each episode leaving a consequence or object in the present.
2. **Gifts** (a Slowpoke, items) are balance decisions, raised when built.
3. ~~Retiring the old slip maps~~ **approved (D21)** provided meaningful content, save compatibility and adventure-state continuity are preserved; retirement is scheduled for R6 (ledger L52), so no save can be stranded.

## 7. Present-day consequences and the relationship with Celebi (status, decision D21)

| Episode | Object or consequence in the present | State |
|---|---|---|
| 1 The Charcoal Seasons | the wrapped bell at the Ilex shrine (it answers); **new:** when Kurt's oven roars the player remembers the burner shouting "Wider!" (`kurt.asm`, `KurtOvenCampText`) | first pass |
| 2 The Fire Night | the scorched beam in the Burned Tower (it answers); **new:** after the night each beast's sighting has a beat where it recognises the player (`presence.asm`, `*KnowsYouText`; `test_consequences.py`) | first pass |
| 3 The Well Before the Well | the worn stone lip (it answers) | **to add:** a present-day Slowpoke callback (a reward question: `rewards-hooks.md`) |
| 4 The First Scale | the scale-shaped stone in the Den shrine | **to add:** Clair's recognition of the rite, in her arc (D6) |
| Celebi's relationship with the player | one Celebi throughout (the slips share its appearance and exit) | **to develop:** small beats across the episodes (it learns the player's name by the fourth), and continuity with the *Voice of the Forest* campaign (Sammy's and Oak's lines acknowledge a player who has followed Celebi through the past): **Sammy's and Oak's lines done (R4-4, batch 32)**; Celebi's beats inside the Echoes remain |
