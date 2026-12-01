# Hardware validation plan (decision D20)

**Status: formal sign-off pending.** [Release readiness](v1-release-readiness.md) tracks emulator and static evidence. The [owner's playtest observations](issue-ledger.md#visual-playtest-observations) are separate from the checklist below. Use this plan for release validation (R7) and for targeted checks on earlier builds that affect cartridge, link or graphics behavior.

## What to bring

- An original GBC (and ideally a GBA/GBA SP, since AGB timing differs: see ledger L30).
- A flash cartridge or reproduction cartridge that supports **4 MiB MBC5 with the full 32 KiB SRAM** the game uses (4 banks). Confirm the cart's mapper and RAM size match the ROM header.
- A second console and cartridge, and a link cable, for the multiplayer tests.
- Headphones or a speaker for the audio checks.

## Tests

| # | Test | Why emulation cannot settle it | Pass looks like |
|---|---|---|---|
| H1 | Boots and plays on original GBC, GBA/SP | CGB timing, palette hardware, AGB differences | title screen to New Game to first town on each model; no corruption |
| H2 | 4 MiB bank switching across all content banks (`$80` and up) | cart mapper behaviour | a scene from each Awakening adventure plays; the Field Book opens; no crash after many map changes |
| H3 | Save and reload with Awakening state | real SRAM, battery | adventure counters, flags, notes persist across power cycles; slip maps refuse saving as designed |
| H4 | Power cut during a save | real power loss | the game recovers to the previous save, as the SameBoy power-cut test predicts |
| H5 | Existing 2.0 and 3.2.x saves | real save carts | a 2.0 save loads, plays and gains adventure state without loss |
| H6 | Link: Friend Battle, trade, Cable Club, linked World Championship on **4 MiB images** | link timing and cables | each format starts, finishes, and records; unplugging mid-exchange recovers (ledger L1, L3) |
| H7 | Scene performance on real hardware | frame pacing, sprite flicker (40 OAM / 10 per line) | the beast sightings, the vigil, the Whirl hall, and every new cinematic play without visible flicker or slowdown |
| H8 | Audio | new sound has only been traced, never heard | music loops cleanly; new sound effects and cries are not harsh or clipped |
| H9 | Clock-dependent content | the software world clock and the tides | tides, dawn and night events happen at the expected times; rest and wake behave |
| H10 | Phone ringing | timing never observed | Elm's calls ring and can be answered at sensible moments |
| H11 | Natural playthrough (decision D19) | no person has played the new content from New Bark to the League | the owner (or testers) play as a casual player, an explorer and a completionist and note what drags, confuses or delights |

## How results should be recorded

Record each result in [release readiness](v1-release-readiness.md) with date, hardware model, cartridge, ROM hash, commit, result and notes. Label emulator results separately.

## Dependencies on development phases

Run H11 at the R6 finalization checkpoint (it informs it). Run H1-H10 in R7 on the final build, and earlier on any batch that changes the engine, banking, save layout or link code.
