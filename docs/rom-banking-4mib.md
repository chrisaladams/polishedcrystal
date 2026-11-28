# 4 MiB MBC5: banking audit and validation

The Link Edition targets a **4 MiB MBC5 cartridge**. The build, the linker layout (banks `$00` to `$FF`) and the header were already set up for
it, but the ROM on disk is 2 MiB until its first 128 banks fill, so **no code or data had ever run above bank `$7f`**. This document records the
audit of everything that handles bank numbers, the two defects it found, and the evidence that the engine now works with the extra banks.
Everything here is emulation and static analysis. Nothing is physical-cartridge evidence (see "Physical cartridge requirements").

## Header and mapper

| | |
|---|---|
| Cartridge type (`$0147`) | `$1B` MBC5 + RAM + battery |
| ROM size (`$0148`) | `$06` (2 MiB) today; `rgbfix` writes `$07` (4 MiB) as soon as the image grows past 2 MiB, and the stress images below carry `$07` |
| RAM size (`$0149`) | `$03` (32 KiB, four 8 KiB banks) |
| ROM bank select | the game writes `rROMB` (`$2000`) only; `$3000` (bit 8) is never written, so it stays 0 and exactly banks `$00` to `$FF` are addressable |
| RAM enable and bank | `rRAMG` (`$0000`) and `rRAMB` (`$4000`), through `GetSRAMBank` / `CloseSRAM` |
| Real-time clock | not used (the world clock is software) |

Bank switching is one routine (`Bankswitch`, `rst $08`): `ldh [hROMBank], a` then `ld [rROMB], a`, so the full 8-bit bank is stored and written. The only other write
to `rROMB` is at boot (`Init`, to select the bank that holds `_Init`).

## What was audited

| Area | Method | Result |
|---|---|---|
| Writes to the bank register | grep of `rROMB`, `$2000`, `$3000` | two sites, both full-byte |
| Bank bytes stored in data | every `dba` / `dab` / `dbw` use; every WRAM variable named `*Bank*` (29 of them) and `hROMBank`, `hScriptBank` | all store the full byte |
| Bit 7 of an address used as a flag | `farcall`/`farjp` (`dab` pointers, `res 7, d`), far text pointers | the flag is on the *address's* high byte (ROM addresses never have it), not on the bank: fine |
| Bit 7 of a **bank** byte used as a flag, or masked off | grep of `res 7`, `set 7`, `bit 7`, `and $7f`, `and ' '` (the space character is `$7f` in this charmap), `or $80`, in context of bank values; then every hit read | **two real defects (below)** |
| Arithmetic on bank numbers (`BANK(x) + n`, `inc` on a bank) | grep | none (only `assert`s comparing banks) |
| Sentinels that a valid bank could equal (`$ff`) | read of each `cp $ff` / `cp -1` near bank data | none apply to banks |
| Saved data containing banks or ROM pointers | the saved WRAM ranges (`wPlayerData`, `wCurMapData`, `wPokemonData`) | only map-script pointers, which are rewritten at every map load, as with any ROM version |
| Tools and tests that assume ROM size or bank range | grep of build tools and the QA harness | `qa/gb/sweep.py` masked bank bytes with `0x7f` (fixed); `tools/bankends`, `utils/memory_report.py` and `utils/mapreader.py` already count 256 banks |
| Dynamic check | two stress ROMs that run **all** game code and data above `$7f` (below) | found the same two defects independently, and passes after the fixes |

### Defects found and fixed

1. **Map setup commands (`engine/overworld/map_setup.asm`).** The bank byte of every map-setup command was split into a 7-bit bank and a
   "has a parameter" flag in bit 7 (documented in a comment as "left unused"; no command uses it). Any command in bank `$80` or above was treated
   as having a parameter and called with the bank `and $7f`: a jump into the wrong bank. It froze the game before the New Game intro finished.
   **Fix:** use the whole byte; remove the unused parameter feature.
2. **Script callbacks (`engine/overworld/scripting.asm`).** `CallCallback` set bit 7 of the saved script bank and `ExitScriptSubroutine` cleared it with
   `and ' '` (`$7f`). Nothing ever read the mark. With a script bank of `$80` or above, every map callback return went to the wrong bank.
   **Fix:** neither the mark nor the mask.

Neither defect could appear in the 2 MiB build, because every bank number was below `$80`. After the fixes the 2 MiB build is behaviorally unchanged
(the regression suite passes; the ROM0 free space is unchanged at 146 bytes).

## Stress ROMs: code and data above bank `$7f`

`utils/bank_stress.py` links the game's own object files with two layouts, so that every part of the game runs from a bank of `$80` or above in at least one:

| Image | Layout | Where things are |
|---|---|---|
| `hi` | the sections that `layout.link` pins to banks `$01` to `$4A` are moved up by `$80` | those sections: banks `$81` to `$CA`; the rest: below `$80` |
| `lo` | pinned sections stay; filler banks occupy `$4B` to `$7F` | all the floating sections (maps, scripts, text, graphics, most engine code): banks `$80` to `$B4` |

Both images have the real header (MBC5+RAM+battery, ROM size `$07`, 4 MiB) and are exactly 4,194,304 bytes. Before the two fixes the `hi` image could not finish
a New Game (`never reached the bedroom`); after them:

| Suite (on both `hi` and `lo`) | Result |
|---|---|
| `make qa-regression` (23 tests: Lake of Rage on PyBoy and SameBoy CGB-0/CGB-E/AGB, Rising Cup HUD, follower budgets, callbacks, Violet Outskirts, the four map-edge shards, save layout, and more) | **23 of 23 pass on both** |
| `qa general` (static checks, header and mapper, save round trip, backup recovery, fuzz) | **15 of 15 pass on both** |
| `qa map` (all-map smoke, connections, map edges, the interaction sweep, warps, wild zones) | **25 of 30 pass on both**; the five failures are identical on both images and on the pre-expansion ROM: the four warp shards report the known data anomalies of ledger L37, and sweep shard 3 reports the Tin Tower 1F softlock (new ledger entry L43, also present on the pre-expansion ROM), so none is caused by banking |
| `make qa-regression` after adding the adventure-state tests (33 tests) | **33 of 33 pass on both rebuilt images and on the normal ROM** |

To reproduce: `make`, then `python3 utils/bank_stress.py OUT`, then
`QA_ROM=OUT/hi/stress.gbc QA_CACHE=OUT/cache_hi python3 qa/run.py regression` (and `lo`).

## Existing saves, SRAM and multiplayer

- **Saves.** The 4 MiB change alters no save layout: SRAM is still 32 KiB, and `check_sram_layout.py` verifies that 1,513 save labels have not moved. The earlier
  phase's checks of old-save and backup recovery (software clock, the `qa general` save tests) pass on both stress ROMs.
- **Multiplayer.** The link protocol's build check compares builds as before. The previous phase ran link battles and World Championship sessions on a
  `$80`-bank stress build; those need the patched virtual cable (`utils/linktest/pyboy_cable`, built with Cython), which is not available in the cloud environment, so
  **the link runs on the new stress ROMs are not repeated here** and remain an item for the Mac environment. The persistent-record layout (Friend Teams, World Link, link card)
  is unchanged and is covered by `adventure_leaves_neighbouring_records_alone` (see [`adventure-state.md`](adventure-state.md)).

## Physical cartridge requirements

| Requirement | Value |
|---|---|
| ROM | 4 MiB (32 Mbit) once content passes 2 MiB; until then a 2 MiB image runs on either size |
| Mapper | **MBC5** (header `$1B`), or an MBC5-compatible board. MBC3 boards only work with 256 ROM banks if they are "MBC30" (an 8-bit bank register at `$2000`); the game never uses the RTC, so an MBC3/MBC30 board that accepts an 8-bit bank number also runs it, but the header says MBC5 |
| Bank register | 8 bits at `$2000`; **bit 8 at `$3000` must power up as 0** (MBC5 does) |
| SRAM | 32 KiB (256 Kbit), battery-backed, four 8 KiB banks selected at `$4000` |
| Flash cartridges | set the mapper from the header; the owner's "no RTC" 4 MiB (32 Mbit) flash board with 32 KiB SRAM matches this |
| Not required | RTC, rumble |

Still to verify on hardware (the owner): flashing the 4 MiB image; that a bank-`$80`+ script, map and text run correctly (play through the Johto expansion
slices); a save copied onto a cartridge loads; and an interrupted save on battery SRAM.

## Decisions for the owner

- The ROM on disk stays 2 MiB until its content passes bank `$7f`. If a 4 MiB image is wanted earlier (for flashing and testing the cartridge), `utils/bank_stress.py`'s
  `lo` image is a valid 4 MiB test image; a build option can force 4 MiB if preferred.
- Hardware validation of the 4 MiB banking is the first thing to do when the first content reaches bank `$80`.
