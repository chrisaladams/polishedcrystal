# Rewards, legendary captures and the hooks prepared for them (decision D22, ledger L53)

Status: **hooks prepared and wired; no reward is given; nothing here is final.** The owner has deferred gifts, additional Pokémon rewards, capture conditions and reward balance to a dedicated whole-game **Rewards, Progression and Pacing Review** that follows the story, adventure and audiovisual refinement passes. This document records the owner's constraints, what exists, the recommendations to bring to that review, and how a reward is attached later without editing adventures.

## Owner's constraints (2026-11-29)

1. **One unique individual per legendary or mythical Pokémon**, accounting for supported forms and variants.
2. Several encounter opportunities are acceptable, but **they must not create duplicate legendary Pokémon through different storylines.**
3. **Trading and multiplayer behaviour is preserved.**
4. Do not finalize gifts, additional Pokémon, capture conditions or balance now. Prepare hooks; document recommendations.

## What exists (STATIC)

`reward_point REWARD_*` (macro in `macros/scripts/cinematic.asm`, ids in `constants/adventure_constants.asm`) is called at the end of ten adventures. It calls `RewardPointFar` (`data/events/rewards.asm`), which today does nothing (`end`).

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

Adventures with no point yet (to add when they are built or finished): Secrets of Alph (parts 1 to 3), the Rocket Research Station and Conspiracy, Beneath the Whirl Islands (sealed hall), the Rite of Scales, Goldenrod's lost and found (it already gives a Silk Scarf), Kurt's season (it already gives a Charcoal), the Sprout Tower bells.

**Existing rewards left as they are:** Kurt's Charcoal, Goldenrod's Silk Scarf (ledger L48: the bag-full path is unverified).

## How a reward is attached later

Write the decision once in `RewardPointFar`: branch on `hScriptVar` (the point), check the conditions (an adventure flag, `checkitem`, a time of day), give (`verbosegiveitem`, a scripted Pokémon encounter, a cosmetic flag, an environmental change flag read by the maps) and set a flag so it is given once. Adventures need no edits. To keep legendary uniqueness, route **every** legendary source through one claim check (below).

## Legendary uniqueness: what the engine can and cannot tell us (recommendation)

Sources of one legendary individual in this game: the base game's roaming and static encounters, the Link Edition's campaigns (Mewtwo, Lugia, the beasts, Celebi's GS Ball path, the Orange Islands' birds), trades and the Cable Club, and any new Awakening encounter. **There is no single "this species has been obtained" record**: the Pokédex *caught* flag is set by any catch including a trade, but it is not cleared if the Pokémon is released or traded away, and it cannot see forms.

Recommendations for the review:

1. **One claim flag per legendary species (and per form where forms differ)** in the adventure state (about 20 flags cover every legendary and mythical Pokémon the game can give), set by *every* source at the moment a new individual is created. A new source asks the flag first and, if set, gives an alternative (an item, a different Pokémon, a cosmetic, the encounter as a shiny-free battle that cannot be caught).
2. **Treat the Pokédex caught flag as a proxy for older saves** (a save that already has the species caught counts as claimed), because the claim flags will not exist in saves made before this build.
3. **Roaming legendaries (Raikou, Entei, Suicune): a catch is a catch.** The new destinations should offer *befriending* (an interaction, a cosmetic, an item) rather than a second capture, unless the review decides one of them replaces the roaming encounter.
4. **Do not lock the roamers.** The roaming encounters stay as in the base game; a claim flag only changes what *additional* sources give.
5. **Trading and multiplayer:** the claim flag is local to a save; a traded-in legendary should set it on arrival (a hook in the trade routine, a small ROM change in a switchable bank) so a player cannot then also receive one by story. Check linked World Championship and Friend Battle teams (they use generated teams, not owned Pokémon).
6. **Forms and variants:** decide per species whether a form is the same "individual" (for example regional or event forms) before choosing the flag count.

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
