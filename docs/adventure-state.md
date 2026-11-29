# Adventure state: counters and flags beyond the event flags

The event flags are full (2,304 bits, 16 free; see [`event-flags.md`](event-flags.md) and ledger L42), and their save size is locked.
New story state lives in its own record. This document describes the design as built (a prototype, pending the owner's final approval of
the allocation), how it fits the save, how older saves migrate, and the tests.

## What it is

| | |
|---|---|
| **64 counters** | one byte each, 0 to 255: "how far along" an adventure is. A story only moves forward, so scripts *raise* a counter and never lower it. |
| **1,024 flags** | independent bits in the same layout as event flags (discoveries, field notes, visited places, one-off events) |
| **Record** | marker (`$c3`), version (1), 64 counter bytes, 128 flag bytes: 194 bytes |
| **RAM** | WRAM bank 5, `wAdventureCounters` / `wAdventureFlags` (192 bytes) and `wAdventureLoaded` |
| **SRAM** | main save: `sAdventureState` at bank 1 `$ab84`; backup save: `sBackupAdventureState` at bank 0 `$bd84`; both in the padding that already existed between each save's options and its checksum |
| **Existing flags** | untouched: same meaning, same layout, same save version (`SAVE_VERSION` does not change) |

`constants/adventure_constants.asm` holds the sizes, the allocation plan and the reserved test slots. `engine/events/adventure_state.asm` holds the
accessors. `engine/menus/save.asm` holds the integration.

## Allocation against the whole 2.1 roadmap

| Range | Use |
|---|---|
| counters 0 to 15 | Johto main adventures (about 10 in the v2 proposal) |
| counters 16 to 31 | Johto optional and local adventures (about 14) |
| counters 32 to 47 | characters, research, relationships |
| counters 48 to 61 | living-world and 2.1 systems (ecology, recurring events, achievements that need a stage) |
| counters 62, 63 | reserved for the tests (`ADVC_MIGRATION_TEST`, `ADVC_TEST`) |
| flags 0 to 255 | Johto story discoveries |
| flags 256 to 511 | Field Notes and Research Wall entries |
| flags 512 to 767 | legendary acquisition evidence (two bytes from bit 512 and migration bit 528), local adventures, hidden places, recurring events |
| flags 768 to 1,021 | living world and 2.1 systems |
| flags 1,022, 1,023 | reserved for the tests |

Demand estimated from [the v2 proposal](johto-expansion-proposal.md): about 44 counters and 480 flags. The other roadmap phases (8 ecology, 10
recurring activities, 12 persistent multiplayer, 13 Adventure Album, 14 legendary investigations) keep most of their state elsewhere: ecology
is transient or already in the roamer structs; Friend Teams, the World Link and the link card have records of their own; the Adventure Album
derives most pages from existing flags and the Pokédex. Phase 14's legendary investigations are the Johto adventures. So the 64 and 1,024 fit
with about 30% and 50% to spare. **If more is needed,** the version byte allows a version 2 that grows the record by up to about 190 bytes
(for example another 128 counters or 1,500 flags) in the padding that remains (198 bytes at each location), with no relayout and a migration
that copies version 1.

## How the record stays in step with the rest of the save

The existing save keeps a main copy (bank 1) and a backup copy (bank 0), each with a 16-bit checksum written *last*. The main copy
commits when its checksum is written; the backup is written afterwards. Loading uses the main copy if its checksum verifies, otherwise the
backup. That design guarantees that a copy is either wholly one save or fails its check.

The adventure record joins the same commit. **Each copy's checksum now covers its game data and its record, as a single sum:**

    stored = sum(game data) + sum(record)

- The record is written before the checksum (marker last), so a save cut short leaves the copy failing its check and the other copy is used;
  the story state can never be combined with the party, inventory or world of a different save.
- The record's sum is never 0 (its marker is nonzero, and the total is under 65,536), so it cannot be mistaken for "no record".
- **A copy saved before the record existed has `stored = sum(game data)`.** It still verifies, with an empty record. Whatever bytes sit in the
  padding of an old save (zeros, `$ff`, leftover data, even something that looks like a record) are ignored: the old-format check passes first.
- A copy whose record is damaged, truncated, or from a different save fails the check (neither sum matches). The loader falls to the other
  copy. If both fail, Continue reports the save as corrupted, as it does for any corrupted game data.
- `SaveAfterLinkTrade` commits the traded party and the legendary acquisition bytes in each copy before updating that copy's checksum. Other fields in the adventure record retain their previous saved values.
- A game saved with this record and loaded by an older ROM would fail the old checksum: older ROMs are not supported (there is no downgrade).

### Load

`VerifyChecksum` / `VerifyBackupChecksum` verify as above and, on success, stage the record into WRAM (or clear the state and mark it "not from a
record"). After the game data is loaded, `FinishAdventureLoad` runs the migration if there was no record.

### New game and reset

`ResetWRAM` (New Game) clears the state. A soft reset loses unsaved state and Continue restores the saved one, like the rest of the game.

## Migration of older saves

`AdventureMigrations` (a short table) raises counters when an existing event flag is set: *if event X is set, raise counter C to V*. It is for
progress that older play genuinely implies. **It never marks a new adventure finished** because the player has badges or earlier events: at most
it marks "available" or "a prerequisite is done". Until real adventures exist, one row exists for the test: `ADVC_MIGRATION_TEST` is raised to 1 when
Falkner is beaten.

A player on an older save therefore starts every new adventure at its beginning (the content checks badges and flags directly to decide whether the
adventure is *available*), and the first save after loading writes the record.

## Script interface

Seven new commands (ids `$e0` to `$e6`, in `macros/scripts/events.asm`, handlers in `engine/overworld/scripting.asm`):

| Macro | Effect |
|---|---|
| `advget COUNTER` | `hScriptVar` = counter |
| `advset COUNTER, value` | set (for resets and tests) |
| `advraise COUNTER, value` | the counter becomes the larger of both (use this for progress) |
| `advatleast COUNTER, value` | `hScriptVar` = TRUE if counter >= value |
| `advflagset FLAG` / `advflagclear FLAG` | set or clear a flag |
| `advflagcheck FLAG` | `hScriptVar` = TRUE if set |

The macros assert at assembly time that the counter or flag is in range; at run time an out-of-range index changes nothing. Names are defined with
`DEF` constants in `constants/adventure_constants.asm` as content is written. Callable from assembly: `GetAdventureCounter`, `SetAdventureCounter`,
`RaiseAdventureCounter` (c = counter, b = value) and `AdventureFlagAction` (b = action, de = flag).

## Cost

ROM: about 0.4 KB in a ROMX bank, 7 table entries and the checksum changes; **ROM0 unchanged (146 bytes free)**. WRAM: 193 bytes in a bank-5 gap.
SRAM: 388 bytes of the existing padding, leaving 198 and 199 bytes free at the two locations.

## Tests

`qa/tests/test_adventure_state.py` (suites `general`, `regression`, `full`; the power-cut test is in `hardware`):

| Test | What it checks |
|---|---|
| `adventure_accessors_and_bounds` | set, raise (never lowers), get; flag set, clear and check; indexes past the arrays change nothing |
| `adventure_script_commands` | the seven commands consume their operands and return the right results |
| `adventure_save_and_continue` | the record is written to both copies; Continue restores the state and the rest of the save exactly; saving twice changes nothing |
| `adventure_corrupted_records` | ten single-record corruptions (marker, version, counters, flags, checksum, in either copy) all load the intact copy's state; both damaged: Continue refuses |
| `adventure_stale_record_is_not_mixed` | an older save's record beside newer game data never loads: the other copy loads; both mixed: refuses |
| `adventure_older_saves_migrate` | legacy saves (four padding patterns, with and without Falkner) load with only the migration row set and flags clear; a later save keeps its record and does not migrate again |
| `adventure_new_game_starts_clean` | New Game on a cartridge with adventure state starts with none, and its first save holds only its own state |
| `adventure_leaves_neighbouring_records_alone` | Friend Teams, the World Link record, the Friend Team levels and the link card are untouched and do not overlap the record |
| `adventure_reset_discards_unsaved_state` | a soft reset loses unsaved state; Continue restores the saved state |
| `adventure_power_cut_never_mixes_generations` (SameBoy) | cuts before many cartridge-RAM writes of a save that changes both the story state and the game data, including every write to a record or a checksum: every outcome is wholly the old save or wholly the new one |

## Results (emulation)

- All ten PyBoy tests pass, and the SameBoy power-cut test passes: a save performs 7,732 cartridge-RAM writes, 493 of them to a record or a checksum; 105 cuts
  (including the first and last writes to each record and checksum) loaded **45 times wholly the old save and 60 times wholly the new one, never a mix, never a refusal**.
- **A real save made by the pre-expansion ROM** (the `qa-baseline-2.1-pre` build, sha1 `53dc05aa…`, rebuilt from the tag: it reproduces the same hash) loads on this ROM, derives
  the migration row (Falkner beaten), saves with a record, and reloads with the state intact.
- The same checks passed on the 4 MiB stress images (see [`rom-banking-4mib.md`](rom-banking-4mib.md)).

## Limits and decisions that remain

- Emulation only; power-cut behavior on a cartridge's battery SRAM is untested on hardware.
- `SaveAdventureState` writes the record in one pass; a record larger than one SRAM bank region would need a different protocol (none planned).
- The allocation (section above) is the owner's to confirm; changing it later costs a version bump, not a relayout.
