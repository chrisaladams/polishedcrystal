# The Rocket Conspiracy: gameplay refinement (decisions D27, D28)

Status: **design; built as first passes in batches 26 (the route, the executive battles) and 27 (the rescues, the outlet).** See `refinement-log.md` for what was built and what is still open (richer stealth, the Station's changed interior, a recurring season). Evidence kinds: STATIC (source), JUDGEMENT (the designer's reasoning). The narrative foundation (the Station, the tower, the executives, Silver, Lance, the records) is approved; this is the gameplay you reserved: **executive battles, infiltration, interactive Pokémon rescues and the visible environmental aftermath**, with the Mahogany smugglers' route and the Lake of Rage fishing season folded in (D28 items 5 and 6). The Rocket story is to **contrast with the quiet historical adventures through active play and danger**.

## What exists (STATIC)

Station 1F (power switches, B-A-C order), Station 2F (three tanks, the executives' traces, the records choice, Lance after the signal), the signal tower (four executives met by talking; Archer's reaction by the records; the lever), the Lake of Rage Gramps line after the signal is off. Nothing is a battle and nothing can hurt the player. The executives' trainer data exists (`PROTON2`, `PETREL2`, `ARCHER2`, `ARIANA2`; the base game uses `PETREL1`/`ARCHER1` in the Radio Tower and `ARIANA2`/`PETREL2` in the Mahogany base).

## 1. Infiltration: the smugglers' route (new)

**Place.** A freight tunnel from the Mahogany side to the Station: a new map (`SmugglersRoute`, the hideout tileset). It is a **second way in** (the storm door stays), and the way the player takes if they prefer stealth to a thunderstorm.
**Play.** *Slip past patrols.* Four grunts walk set beats across the tunnel's crates and lamps; **being seen starts a battle** (the engine's trainer sight lines). Three **lamp switches** in the tunnel plunge a stretch into darkness, and grunts do not see into the dark (the sight lines of the objects in that stretch are *shortened by changing which object stands there*: a lit-stretch grunt is replaced by a sleepy one when its lamp is off: a technique already used for the Fire Night's shapes). The player may fight, sneak, or mix. A **logbook** at the end is the investigation: it names who supplied what to the Station (this is where a **deleted** record's missing page is later found missing: D12).
**Hardware.** One map, four trainers plus crates; far under the sprite limits; no new engine code.

## 2. Executive battles (the tower and the Station)

The four executives become **battles**, in the order the player meets them, each staged by its character and **never repeating a fight the player already knows**: **Petrel** (the costume, a two-part fight when he drops the disguise), **Proton** (boasts first, a fast aggressive team), **Ariana** (her schedule: a *sequenced* fight with scripted breaks), **Archer** (the tower, last, after the records scene: his reaction by the records stays, and the fight follows only if the player chooses to; a player who gave the records may choose to *not* fight and still shut the signal). Teams are the existing second-version teams (no balance change: R5b). Losing is the normal whiteout (the existing battle rule); each executive is **never fought twice** (flags).

## 3. Interactive Pokémon rescues (the tanks)

Opening a tank is no longer one prompt. Each of the three tanks is a short **rescue with the player's own Pokémon**: Tank 1 (Gyarados, scarred): *calm it*: the player's lead Pokémon's cry and a choice (a distress read from its posture, as in Machop's sparring); Tank 2 (half-evolved Gyarados): a **field move** (Cut a net or Strength a grate: the party's own moves; a **valve wheel** is the fallback when the party lacks the move, so nobody is stuck); Tank 3 (the lone Magikarp): a **gentle** release (the player carries it to the grating one square at a time, a small guided walk). The tanks keep their flags and the Album notes; the Pokémon go to the lake (Section 4).

## 4. The visible aftermath at the Lake of Rage

When the signal is off *and the tanks are empty*, the lake **visibly changes**: Magikarp and a Gyarados school swim in the lake (map objects in the water), a **fisherman** appears on the shore (the first step of the fishing season: *the migration is recorded as a hook for the clock phase*), Gramps's line already changes, and the Red Gyarados area is calmer. Migrations and seasons are **later 2.1 work** (the clock and the living ecosystem): this batch only makes the aftermath **visible** and leaves the hook. **Lance** (already at the tanks) is seen on the shore afterwards.

## 5. Consequences of the records decision

*Given to Elm:* an officer at the Station entrance thanks the player afterwards (the Station is cordoned; Elm already reacts). *Deleted:* the logbook's page is missing; Archer's evidence is gone in the Station's own cabinet; a Rocket grunt on the route says the executives have "no paperwork to answer to". *Left:* Silver's tower beat stands; the logbook has a thumbprint he left. No reward in any outcome (R5b).

## 6. What needs the owner

Nothing blocking. Two choices I will make unless you say otherwise: **Archer's fight is optional after a *given* records choice** (the others fight him), and **the tank rescues use the party's field moves with a valve fallback**.

## 7. Order, cost and risk

Batch 26: the smugglers' route and the executive battles (one map, four trainers, the battles in place). Batch 27: the tank rescues and the Lake of Rage aftermath (objects in an existing map, small scenes). Risk: medium (the lamp-switch stealth is the novel part: if it feels fragile in play the sight lines fall back to plain patrols, which already give a stealth game); the field-move rescues need the valve fallback to avoid soft locks.
