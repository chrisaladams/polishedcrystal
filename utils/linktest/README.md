# Link battle test harness

`linktest.py` links two emulated Game Boys with a virtual cable and plays a
link battle between two saves: both talk to the Pokémon Center 2F battle desk,
save, sit at the Colosseum table and fight (each picks its moves in rotation
and sends in the next healthy Pokémon when one faints). At the start of every
turn each side records both active Pokémon and both parties' HP; the two
records must agree, mirrored, or the battle has desynced.
The check fails if setup never reaches a shared action exchange, a side
times out, or a finished battle changes either real party. After a finished
battle each side must also have kept the other's team for Friend Battles
(sFriendTeam1 or 2: the species and forms sent, the format, a good
checksum), except after a Random Battle, where neither keeps one.

`--corrupt N` adds line noise: about 1 in N bytes side B receives during the
battle gets one bit flipped. `--rom-b` runs side B on a different ROM.

Use `--rules normal`, `random`, `rising`, or `unrestricted` to choose the
format. The harness checks the level on both ends and the fixed team sizes
for Random and Rising Star. Use `--rules rising --party-size 3` to test with
three Pokémon from each save. Use `--rules rising,unrestricted --party-size 3
--expect-rejection mismatch` to exercise the desk's format mismatch check.

`--trade` sends both sides to the trade desk instead, and passes when both
reach the Trade Center (held items are taken off in memory first: the desk
turns away Pokémon carrying mail). Add `--trade-first` to complete a trade
by input and verify both resulting parties. Use disposable saves with
different, non-evolving leads and at least one other healthy Pokémon each.
The harness writes the resulting battery data to the output directory.
`--last-rules A,B` sets each cartridge's
last battle rules at boot, as a Championship session leaves them:
`--trade --last-rules world,normal` and `--trade --last-rules world` check
that a trade straight after the Championship neither starts a Championship
session nor is refused for different rules (the trade room checks neither).

## The cable

PyBoy's own shared-memory link swaps bytes whenever both sides finish a
transfer, even when neither drives the clock, which real hardware can't do.
In Pokémon that makes both games think they drive the clock, and their link
battles desync on the first speed tie. `pyboy_cable/` replaces PyBoy's serial
link with one that follows the hardware: only the internal-clock side drives a
transfer, an external-clock side completes only when the clock side delivers a
byte to it, and the two emulators run in lockstep (within 128 cycles).

`pyboy_cable/serial.py` and `serial.pxd` are modified from PyBoy 2.9
(LGPL-3.0, https://github.com/Baekalfen/PyBoy).

## Running

    pip install cython
    sh utils/linktest/pyboy_cable/build.sh /tmp/pyboy_cable
    make
    PYTHONPATH=/tmp/pyboy_cable python3 utils/linktest/linktest.py A.sav B.sav --turns 20

Run `python3 utils/linktest/test_link_card.py SAVE.sav` against a built ROM
to check the Trainer Card, per-opponent records, older saves, the yearly reset
and the full roster. The test uses an in-memory copy of the supplied save.

## Battle setup regression (L69)

Build both cartridges from the same source for each run. Use the two verified
first-career saves below for Standard. Use `both_A.sav` and `both_B.sav` from
the linked Championship suite with `--rules world` for a finals replay. Keep
each ROM's symbol file beside it.

```sh
LINKTEST_TRACE_SETUP=1 PYTHONPATH=/tmp/pyboy_cable \
  python3 utils/linktest/linktest.py A.sav B.sav --rom PATH/BASELINE.gbc \
  --rules normal --turns 2 --seconds 45 --out /tmp/link-before
LINKTEST_TRACE_SETUP=1 PYTHONPATH=/tmp/pyboy_cable \
  python3 utils/linktest/linktest.py A.sav B.sav --rom PATH/FIXED.gbc \
  --rules normal --turns 2 --seconds 45 --out /tmp/link-after
python3 test/test_link_setup_verdict.py
```

Compare `A.log` and `B.log` at the local verdict, `wLinkVerdictRecv` and the
first action. The observed baseline has a leading `$FE` ahead of valid `$FD`
framing and four `$1A` approvals on the clock side. It starts a retry while
its peer starts the battle. The fixed parser accepts that packet. If a clean
baseline run happens to pass, set `LINKTEST_INJECT_VERDICT_PREFIX=1` on both
commands to stage the observed leading byte on the clock side just before
parsing. Injection tests the ROM's handling of the byte. A clean run leaves
the virtual cable and receive buffer alone. See [QA Phase 2 for the backend
and ABI comparison](../../docs/v1-release-readiness.md#qa-phase-2--multiplayer-synchronization).

Run `--unplug 1,1,12` and `--unplug 1,1,1100` separately for brief and sustained
cable recovery after the first action. For a trade after linked play, pass the linked
finalists' output saves with `--trade --trade-first --last-rules world,normal`.
A small `--turns` cap gives a setup smoke test. Let the whole battle finish to
verify party restoration and Friend Battle records.

## Cutting the cable at the Championship desk

Create three verified saves on the current build if prepared cartridges are unavailable.

```sh
python3 utils/linktest/make_championship_fixtures.py /tmp/championship-fixtures
python3 utils/linktest/test_world_prize.py /tmp/championship-fixtures/A.sav
PYTHONPATH=/tmp/pyboy_cable python3 utils/linktest/test_world_link.py \
  /tmp/championship-fixtures/A.sav /tmp/championship-fixtures/B.sav \
  /tmp/championship-fixtures/C.sav --out /tmp/championship-results
```

The builder injects teams and progression prerequisites. The game's New Game, manual Save and Continue create and verify the cartridges. The saves start with no bracket and distinct trainer IDs. The linked suite then registers at the Cable Club, plays the rounds and claims the prize at Indigo Plateau. The single-cartridge prize test stages bracket records for reset, full-Bag and checksum boundaries.

Run `python3 utils/linktest/test_world_link.py A.sav B.sav --interruptions-only`
with the same virtual cable setup and saves with no active bracket. The
harness unplugs the cable at the start of each Championship desk exchange,
checks that both players get control back and that neither bracket record
changes, then retries from the two saved cartridges. Add a third player's
save and omit `--interruptions-only` to run the full Championship suite.

`--unplug-desk N,FRAMES` unplugs the cable as byte N of the linked
Championship session starts (counted on side A from `Special_WorldLinkSession`),
for FRAMES frames. A session is 118 bytes: the first exchange is bytes 1-55,
the second (the plans, each side's check echoed) 56-118, its data ending near
byte 110. `LINKTEST_TRACE=WorldLinkSwap,WorldLinkCommit` logs the byte count
at each step.

`test_world_cuts.py A.sav B.sav --out DIR [--quick]` cuts at each boundary in a
registration session and a results session, then links cleanly, and checks
that every session ends at the desk, no cut leaves two brackets, and the clean
session leaves both cartridges in one bracket with every result kept and
heard. The full run is 18 cuts (36 sessions, two at a time); `--quick` is 7.

## Physical GBC cable sign-off

1. Use two original GBC consoles, a known-good Game Boy Color link cable and
   compatible 4 MiB MBC5 battery-backed cartridges. Flash the same Phase 2
   release image on both and record its hash, console and cartridge models,
   and cable used. Work on copies of a fresh and an established save.
2. Enter Standard from the Cable Club on both sides. Talk and sit at
   deliberately different times, then repeat with the player order swapped.
   Confirm both reach the first action, see each other's choices and damage,
   finish the match, and recover their original parties. Repeat for
   Random, Rising Star and Unrestricted. Replay a retained Friend team.
3. Register for World together, qualify both, and play the linked final.
   Save/reset before claiming, then claim at Indigo, save and reload.
   Verify one award, the linked plaque and no replayed claim. Reconnect
   champion and runner-up to the same bracket. Check the solo plaque from a
   separate solo win. Trade a Pokémon and verify both parties after Continue.
4. On disposable saves, briefly disconnect and reconnect during room setup,
   a Championship desk exchange and early in battle. Try a longer battle
   cut as well. During battle, both consoles should wait and then resume
   when the cable returns. At the desk, confirm both players can recover
   and start a clean session. Keep the cable connected during normal saves.
   Use disposable save copies to check backup recovery.
5. Record both consoles if there is a retry, stalled first turn or mismatch.
   Note the format, which room and dialog each console reached, seat order,
   cut timing and whether a new session worked. Compare a second cable if
   the result is intermittent.
