# Slice 10: Beneath the Whirl Islands, part 1 — tides, the beacon, the lookout (implementation evidence)

The first part of [section 6.E](johto-expansion-proposal.md), built on existing maps (no new maps yet: the hidden chambers and the sealed hall are part 2). Playable in the build;
evidence is emulation only. Frames: [`slice10-screens/`](slice10-screens/).

## What was built

| Part | Where | Notes |
|---|---|---|
| **Tides** | `GetTide` in `data/events/sea.asm` | A twelve-hour cycle from the software clock: hours 5 to 7 low, 8 to 10 rising, 11 to 13 high, 14 to 16 falling (and 17 to 19 low again, and so on). Scripts read it with `callasm GetTide` (`TIDE_LOW` to `TIDE_FALLING`); the sea routes and part 2's chambers will use it |
| **The beacon mirrors** | `MirrorTurn`; a mirror at (4, 1) on Olivine Lighthouse 3F, 4F and 5F | Each turns through four angles (city, sea, sky, lamp). A mirror **catches the light only if its angle is right and every mirror below it is**, so the puzzle can be solved by feel, floor by floor; the hint is a keeper's note on the top window's sill (*sky first, then the sea, then up to the lamp*). All three lit: the beam goes out over the sea (gold flashes and a pulse), once |
| **The answer** | the top window, (10, 1) on 6F | Before the beacon burns: the sill's hint. Once it burns: by day nothing answers; **at night three small lights answer from far out** (darkness, three flashes). A Field Note |
| **The lookout** | a telescope at Cianwood City (24, 35) | Reports the tide as it is now (four texts) and writes the tide table into the Field Notes. **At night, after the beacon was answered, it shows a long shadow that is not a ship** (blue tint, a pulse, a far song) |
| **State** | `ADVC_SEA` (9: 1 beacon lit, 2 answered, 3 shadow seen), flags 59 to 62, `wMirrorAngles`/`wMirrorLit` (volatile), four Field Notes | An unsolved mirror puzzle is lost on reset, like any unsolved puzzle |

## Tests and results

`slice10_tides_follow_the_clock` (13 hours checked across the cycle), `slice10_beacon_answer_and_shadow` (the lookout notes the tide and shows no shadow early; a wrong mirror lights nothing; the
three mirrors light the beacon once; no answer by day, the answer at night; no shadow by day, the shadow at night; no scene left on). `make qa-regression`: **60 of 60**.

## Known limits

- The mirrors, the window and the telescope are interaction points without props; the "light answers" are full-screen flashes, not a drawn distant light.
- The test found a sequencing artefact: a first interaction right after a scripted scene may not register; the test repeats it (the game does not misbehave for a player who waits for text to finish).
- Part 2 (hidden chambers at low tide, the sealed hall, Lugia) and the currents on sea routes are not built; neither is Chuck's storm scene.
- Audio is not auditioned.
