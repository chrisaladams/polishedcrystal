# Rewards, legendary captures and the hooks prepared for them (decision D22, ledger L53)

Status: the owner approved implementation following the review at `c0a5cb4`. The [v1.0 implementation record](v1-rewards-implementation.md) supersedes this earlier design where they differ. The shared `claim_adventure_reward FLAG` helper expects an open textbox and a success value from the grant command. A failed grant closes the current script, leaving the claim available. The owner has deferred gifts, additional Pokémon rewards, capture conditions and reward balance to a dedicated whole-game **Rewards, Progression and Pacing Review** that follows the story, adventure and audiovisual refinement passes. This document records the owner's constraints, what exists, the recommendations to bring to that review, and how a reward is attached later without editing adventures.

The first active hooks are `REWARD_WRECK`, `REWARD_ECHO2_SHAPES`, `REWARD_ECHO3_WATER` and `REWARD_BOTTLES`. The two historical hooks can grant their rewards only after visiting the present-day conclusion. The Sprout Tower lesson uses the existing event tutor.

## Original design notes (2026-11-29)

1. **One unique individual per legendary or mythical Pokémon**, accounting for supported forms and variants.
2. Several encounter opportunities are acceptable, but **they must not create duplicate legendary Pokémon through different storylines.**
3. **Trading and multiplayer behaviour is preserved.**
4. Do not finalize gifts, additional Pokémon, capture conditions or balance now. Prepare hooks; document recommendations.

## What exists (STATIC)

`reward_point REWARD_*` (macro in `macros/scripts/cinematic.asm`, ids in `constants/adventure_constants.asm`) is called at the end of twenty-one adventures. It calls `RewardPointFar` (`data/events/rewards.asm`), which today does nothing (`end`).

| Point | Where it is called | The moment |
|---|---|---|
| `REWARD_EMBER_ENTEI` | `data/events/ember_hollow.asm` | Entei comes to the fire |
| `REWARD_STORM_RAIKOU` | `data/events/storm_hollow.asm` | Raikou crosses the hill, the storm ends |
| `REWARD_COVE_SUICUNE` | `data/events/suicune_cove.asm` | Suicune drinks |
| `REWARD_QUIET_WATER` | `data/events/quiet_water.asm` | the water clears |
| `REWARD_ECHO1_BELL` | `data/events/echoes_ilex.asm` | the bell is wrapped |
| `REWARD_ECHO2_SHAPES` | `data/events/echoes_fire.asm` | the three shapes rise |
| `REWARD_ECHO3_WATER` | `data/events/echoes_well.asm` | the pebble answers (the water runs) |
| `REWARD_ECHO4_SCALE` | `data/events/echoes_scale.asm` | the first scale |
| `REWARD_VIGIL` | `data/events/vigil.asm` | the Tin Tower dawn |
| `REWARD_EUSINE_COVE`, `REWARD_LEGACY_DONE` | `eusine_cove.asm`, `legacy.asm` | Eusine's morning; the Dragon Legacy's festival |
| `REWARD_ARCHIVE`, `REWARD_SIGNAL` | `archive.asm`, `tower.asm` | the Archive answers; the Station's signal is shut down |
| `REWARD_AWAKENING` | `data/events/awakening.asm` | Elm presents the Album after the vigil |
| `REWARD_OUTLET` | `data/events/rescue.asm` | the released Pokémon seen swimming out at the lake |
| `REWARD_MORTAR` | `data/events/mortar.asm` | the training completed (Tyrogue stays Kiyo's existing gift until R5b) |
| `REWARD_WRECK` | `data/events/wreck.asm` | the wreck is emptied |
| `REWARD_PARK` | `data/events/park.asm` | the cartographer's map is corrected |
| `REWARD_BOTTLES` | `data/events/bottles.asm` | a bottle sent back from the hidden cove |
| `REWARD_THEATRE` | `data/events/theatre.asm` | the first performance at the dance theatre |
| `REWARD_WHIRL_LUGIA` | `data/events/tide_run.asm` | Lugia rises beneath the player (**a sighting, not a capture**: the Tide Run never starts a battle, gives a Pokémon or sets a caught flag; the chamber's Lugia and its uniqueness are untouched) |

Adventures with no point yet (to add when they are built or finished): Secrets of Alph (parts 1 to 3), the Rocket Research Station and Conspiracy, Beneath the Whirl Islands (sealed hall), the Rite of Scales, Goldenrod's lost and found (it already gives a Silk Scarf), Kurt's season (it already gives a Charcoal), the Sprout Tower bells.

**Existing rewards left as they are:** Kurt's Charcoal, Goldenrod's Silk Scarf (ledger L48: the bag-full path is unverified).

## How a reward is attached later

Write the decision once in `RewardPointFar`: branch on `hScriptVar` (the point), check the conditions (an adventure flag, `checkitem`, a time of day), give (`verbosegiveitem`, a scripted Pokémon encounter, a cosmetic flag, an environmental change flag read by the maps) and set a flag so it is given once. Adventures need no edits. To keep legendary uniqueness, route **every** legendary source through one claim check (below).

## Legendary uniqueness: the architecture to prepare (owner's note, 2026-11-29)

**The Pokédex *caught* flag is not current ownership.** It is set by any catch, hatch or trade, is never cleared if the Pokémon is later released, traded away or lost, cannot tell which *form* was caught, and cannot tell how many individuals exist. The policy ("one unique individual per legendary or mythical Pokémon, accounting for supported forms and variants, with several encounter opportunities that never create duplicates through different storylines") therefore needs two *different* facts, kept apart:

| Fact | Question it answers | Source of truth |
|---|---|---|
| **Claimed** | has a storyline or encounter already produced this individual for this save? | a permanent per-species-and-form flag in the adventure state, set the moment any source creates the individual, and **never cleared** (so a released legendary is not handed out again) |
| **Owned now** | does the player have one in hand? | a scan of the party, the PC boxes, the daycare, and (if kept) held mail/Egg state; computed on demand, never stored |

**What the scan must read** (STATIC: `docs/newbox_format.md`, `engine/pc/bills_pc.asm`, `constants/pokemon_data_constants.asm`): the party (`wPartyMon*` species and `MON_FORM`); the PC, which is **not** fixed-slot boxes but 16 "newbox" boxes of 20 slots whose metadata (`sNewBox1...`) points into **two Pokémon databases of 167 entries each** in SRAM banks, entries reused out of order, with a per-box 3-byte bank bitmap: the scan reads each box's 20 pointers, resolves each through its bank bit and reads `SAVEMON_SPECIES` and `SAVEMON_FORM`; the daycare's two Pokémon and its Egg; and the Pokémon currently *in a link or trade session* (not present on the cartridge while a trade is pending: the scan runs only outside link states). The scan is a switchable-bank routine (ROM0 has 146 free bytes; WRAM0 9): it needs SRAM bank switching, so it must not run mid-battle or while a save is in progress.

**Older saves.** A save made before the claim flags exist has none. On load (`FinishAdventureLoad` already migrates adventure state) run a one-time **migration**: for each legendary species and form, set *claimed* if (a) the Pokédex marks it caught, **or** (b) the scan finds one owned. (a) over-claims a legendary that was caught and released: that is the *safe* error (the player simply does not get a second one), and it matches the owner's preference. Record the migration in the adventure record's version so it runs once.

**Trading and the Cable Club.** A legendary arriving by trade is a new individual the player did not obtain by story: it must set *claimed* on arrival (a hook in the trade routine in a switchable bank) so a trade-in followed by a story encounter cannot produce two. A legendary *leaving* by trade does **not** clear *claimed*. The linked World Championship and Friend Battle teams are generated, not owned: they never touch the flags. Verify with the existing link tests (`test_world_link.py`, `test_friend_battles.py`) plus a new trade test.

**Released Pokémon.** Release never clears *claimed*. If the owner prefers "re-obtainable after release", the only change is whether the claim flag is cleared on release (a decision for the review), but the scan above already supports either.

**Forms and variants.** Decide per species what counts as the same individual before choosing the flag count: the species list the engine supports (`MON_FORM`, `PLAIN_FORM` and the named forms, `data/pokemon/` form tables) gives the candidates; a form that is only a cosmetic variant of the same legendary (for example a colour variation) should share the species flag; a regional or alternate form that is a *different* Pokémon in the game's own terms (for example an alternate-form legendary) should have its own. About 20 flags cover every legendary and mythical Pokémon the game can give.

**Roaming legendaries (Raikou, Entei, Suicune).** The base game's roaming encounters stay as they are and set *claimed* on capture. New sources ask the flag first: *claimed* → give an alternative (an item, a cosmetic, a befriending interaction, an uncatchable encounter); *unclaimed* → a story source may offer the individual **only if** it is the one that retires the roamer (so the same individual cannot also be roaming). That coupling is the part that needs the owner's decision in the review.

**Where it plugs in.** Every legendary source calls one routine, `ClaimLegendary` (species, form) → carry if it was already claimed, and every offer calls `LegendaryClaimed` first; both are in the same file as `RewardPointFar`. No adventure script needs to know the rules. **Nothing of this is implemented yet** (decision D22: rewards and capture rules are final only after the review); this section is the design to implement from, and the claim flags and the scan can be built and tested independently of any reward.

**Tests to write when it is built:** migration from older saves (a save with a caught-and-released legendary, one with a box-resident legendary, one with none); a trade-in then a story offer; a released legendary; forms; and that the roamers and capture still work unchanged.

## Reward options to evaluate (not decided; all use existing items or assets)

| Moment | Options | Notes |
|---|---|---|
| Entei at the fire | a Fire Stone; a Charcoal-like item; a night encounter with Entei asleep (not a second capture) | balance against Fire Stone availability; uniqueness rule above |
| Raikou's storm | a Magnet; Raikou's "near" sightings thereafter | cosmetic/ambient options need no balance |
| Suicune's drink | a Mystic Water; the cove stays bright at dawn | a Fresh Water is already consumed |
| Echo 1 (bell) | a bell-shaped cosmetic in the Album; the Kurt callback | no material reward needed |
| Echo 2 (shapes) | the beasts recognising the player (done as ambient text in the Presence layer later) | no material reward |
| Echo 3 (water) | a Slowpoke at the present Well (one individual, a normal species) | ordinary species: no uniqueness issue, economy issue only |
| Echo 4 (scale) | a Dragon Scale or Clair's recognition scene | economy: the Dragon Scale is a trade-evolution item |
| Vigil | a Rainbow-Wing-related cosmetic; the conclusion scene (D16) | Ho-Oh stays a unique encounter |

## Inputs the review will need

A whole-game map of reward sources by badge (items, Pokémon, money), the economy (shop prices, cup rewards: `docs/cup-rewards-review.md`), Pokémon availability by area, and the playtest notes from R6. The review's own scope is whole-game, not only the Awakening.
