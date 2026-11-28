# Slice 2: Echoes of the Forest, episode 1 — The Charcoal Seasons (implementation evidence)

The first **slip**: Celebi carries the player to Ilex Forest in the days of its charcoal burners. Everything is playable in the build;
evidence is emulation only. Frames: [`slice2-screens/`](slice2-screens/).

## What was built

| Part | Where | Notes |
|---|---|---|
| **Entry** | `data/events/echoes.asm` (`EchoesShrineCheck`), `maps/IlexForest.asm` | The shrine answers only **at first light (morning), with the Rainbow Feather, until the episode is learned**. Otherwise it is the old shrine text. A yes/no offer ("Hold still?"); "No" changes nothing. The existing GS Ball / Giovanni / time-travel branches run first and are unchanged |
| **The scene** | same | `scene_begin`, green tint, green sparkle, Celebi's cry, white flash, warp. The scene library restores palettes and sprites on end |
| **The past** | `maps/IlexForestPast.asm`, `.ablk` | A separate map (copy of the forest's layout, daylight palette), so the present is never touched. A keeper, a child and a burner each remember **one morning differently**; the bell, the kiln and a line of ash in the glade each agree with only some of them |
| **Notes and state** | `data/events/field_notes.asm`, `constants/adventure_constants.asm` | `ADVC_ECHOES` 0 to 3 (1 slipped, 2 learned everything, 3 saw the present's answer); flags 16 to 23; three Field Notes (the three accounts, what the glade shows, the bell in the present) |
| **Return** | `IlexPastCelebiScript` | Celebi takes the player home **whenever they ask**. Nothing is carried back but what they learned (flags and notes) |
| **The present answers** | `EchoesPresentBellFar`, bell at (9, 24) in Ilex Forest | After learning everything, the old trunk shows the bell tied in cloth in the present; a plain trunk before |
| **Slip rules** | `CheckInSlip`, `SlipMaps`, `SaveMenu` in `engine/menus/save.asm` | A slip has a separate map, one entry under set conditions, an exit on request, **no saving** (a refusal text), and nothing carried back. `SlipMaps` is the registry for later episodes |

The episode does not end in a decision: the player leaves with three accounts, three clues and a bell in the present; the full resolution is
for the later episodes and the Ilex local adventure, as the proposal has it.

## Tests and results

`qa/tests/test_slice2.py` (in `regression`, `general` and `full`):

| Test | What it checks |
|---|---|
| `slice2_echoes_enter_gather_and_return` | the shrine is plain without the feather and in the day; at first light "No" changes nothing; "Yes" slips to the past (episode 1, scene flags off, the map is a registered slip); each account and clue records its flag; accounts alone do not finish; all six raise the episode to 2; Celebi returns to the present; the forest's palettes after the return equal a fresh load; the music is back; the present's bell raises the episode to 3 |
| `slice2_present_bell_waits_for_the_past` | the present's bell does nothing before the episode |
| `slice2_slip_registry_and_save_lock` | the registry holds exactly the charcoal days; the save menu writes nothing to the cartridge in the slip and saves outside it |

`make qa-regression`: **43 of 43**. The Celebi/Ilex time-travel entry, Molly, Alph staging and movie campaigns (`test_campaigns`, `test_movie_events`, `test_story`) pass on this build.

Measured in the slip entry and return scenes (`BudgetWatch`/`LagMeter`): **24 of 40 sprites at most, 4 of 10 on one scanline, 14 of 3,206 frames missed (0.4%)**.

## Known limits, for polish

- The kiln, the ash line and the bell in the past are interaction points on the forest's trees; they have no props of their own yet. A pass of
  small scene props (bell, kiln smoke) belongs with the Echoes episodes 2 to 4 and the Ilex local adventure.
- The past is a copy of the forest's blocks. A distinct charcoal-burner glade layout is better made with the Ilex local adventure.
- Audio is not auditioned; the cry, warp and tint are the only sounds.
- A reset inside the slip returns to the last present save (that is the rule, not a defect).
