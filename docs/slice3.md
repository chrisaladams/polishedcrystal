# Slice 3: Kurt's season (Azalea) and the Slowpoke Well's late echo (implementation evidence)

A local adventure and a first deepening of the Rocket-story setting. Playable in the build; evidence is emulation only. Frames:
[`slice3-screens/`](slice3-screens/).

## What was built

| Part | Where | Notes |
|---|---|---|
| **Kurt's season** | `data/events/kurt.asm`, `maps/KurtsHouse.asm` (oven at 14, 2), `maps/IlexForest.asm` (pit at 8, 30) | Kurt's oven burns pale and cold: grey char, the flue wheel turned shut (a Field Note, counter `ADVC_KURT` 1). The Ilex charcoal pit, between the Charcoal Master and his apprentice, shows a door held open with a stick and fine black char: *a fire that works is given air* (counter 2). Back at the oven the player can prop the flue open: tint, ember sound, gold pulse, a flash, and Kurt's thanks with a Charcoal (counter 3). The order of the two observations does not matter |
| **Independence** | | Needs no Rainbow Feather and no other adventure. It does echo Echoes episode 1 (the kiln door propped open in the past) without depending on it |
| **Safe reward** | `ADVF_KURT_PAID` | The Charcoal is given once. With a full bag the oven stays fixed and the reward is offered again at the oven (by code reading; not exercised by a test) |
| **The Well's late echo** | `maps/SlowpokeWellB2F.asm` (coord event at 7, 11), `WellEchoFar` | In the lowest chamber a drip returns after it has stopped: a blue tint and pulse, a surf sound, text. Heard once; the Field Note says it has a natural cause (a long, smooth shaft), which Rocket's tail-cutting scheme does not explain, as the plan has it |
| **State and notes** | `constants/adventure_constants.asm`, `data/events/field_notes.asm` | `ADVC_KURT` (17); flags 24 to 28; four Field Notes (oven, air, oven fixed, Well echo) |

## Not in this slice

Silver in the Well and the Rocket executives' scenes belong to the Rocket Conspiracy batch (they sit on the existing Rocket story and need
its flags read carefully). The Well's past episode is Echoes episode 3. The present's pit and the oven have no props yet (see below).

## Tests and results

`qa/tests/test_slice3.py`: `slice3_kurts_season` (oven, then pit, then fix; once only; reward once; scene leaves nothing on),
`slice3_kurts_season_pit_first_and_declining` (the pit first; seeing the oven later does not lower the counter; backing out of the offer changes
nothing), `slice3_well_echo` (heard and noted once, nothing left running). `make qa-regression`: `make qa-regression`: **46 of 46**; the legacy campaign checks pass.

## Known limits

- The pit and the oven are interaction points without scene props of their own; a small props pass belongs with the Ilex local adventure.
- The Well echo is a single moment; the fuller well story is Echoes episode 3.
- Audio not auditioned.
