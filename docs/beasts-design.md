# The Three Beasts: destinations, adventures and presence (decisions D5, D8, D4, D12, D13)

Status: **design and feasibility investigation. Built so far, first pass: the picture reveal (batch 4) and Entei's Ember Hollow (batch 6, `docs/ember-screens/`).** Raikou's Storm Hollow is built as a first pass (batch 7, `docs/storm-screens/`; the design changed from a timing puzzle to *following the lightning*, a no-fail observation task, to avoid timer engine code in ROM0). Suicune's cove is built as a first pass (batch 8, `docs/cove-screens/`; the drink is a Fresh Water); the lake's visible water-clarity change and the shared route effects are not built. Written for the R3 build. Evidence kinds: STATIC (read from the source), JUDGEMENT (the designer's reasoning). Nothing has been tried on hardware or by a player.

## 1. What the owner decided

D5: Raikou, Entei and Suicune each get **distinct locations, adventures and conclusions** that reflect their identity, abilities, mythology and behaviour; not the same room re-tinted. D8: **visible, dynamic environmental effects** for all three, developed and validated independently, tied to the beast's actual presence and movement where feasible; the roaming and capture mechanics stay. D4: rewards that include **catching or befriending** opportunities, hidden locations, environmental change. D12: consequences. D13: show events; make the legendary visible.

## 2. What exists (STATIC)

| Piece | State |
|---|---|
| Roaming and capture | the base game's roamers (`wRoamMon1-3`), untouched |
| Presence layer | a sighting when conditions hold at the roamer's real position (picture, cry, colour, quake); rumors in towns; the Field Book's **Tracks** (text, by menu); chains of tracks across four maps, then an **end** |
| Ends today | **Entei and Raikou both end in the Burned Tower** (two bg_events: `BurnedTower1F.asm:356`, `BurnedTowerB1F.asm:237`); a text scene each |
| Suicune | **already distinct**: the Quiet Water on the Lake of Rage's south shore (dawn, ten seconds of stillness), now with its picture and cry |
| Rewards | none beyond Field Notes |

## 3. Feasibility (STATIC facts from the source and the measured baseline)

| Question | Finding |
|---|---|
| Can a new map be added? | yes: a `map_const` (group 29, `constants/map_constants.asm`), a row in `data/maps/maps.asm` (tileset, music, palette), attributes, a `.ablk` block file, script file. The Whirl tide cave and sealed hall, the Station and the past maps used exactly this. ROM: about 600 bytes a small map; 2.07 MB is free |
| Does a new map need new art? | no, if it uses an existing tileset. Tilesets available that fit: **`TILESET_VOLCANO`** (lava, warm rock: Cinnabar Volcano), **`TILESET_PEAKS`** (rock and storm-like peaks: Silver Cave, Navel Rock), **`TILESET_JOHTO_OUTLANDS`** (open grass, trees, water: Route 43, Lake of Rage), **`TILESET_QUIET_CAVE`**, **`TILESET_FOREST`**, **`TILESET_SACRED`**. New *tiles* (a scorch mark, a lit rune, a clear-water shimmer) cost a tileset edit and VRAM tiles |
| Props with no new art | `SPRITE_CAMPFIRE` (a flame, for braziers and hearths), `SPRITE_SCENE_PROPS`, `SPRITE_BOULDER_ROCK`, `SPRITE_MON_ICON` (any Pokémon, as a world sprite: used for Entei in the Alph chamber and Suicune on Route 42), `SPRITE_BIG_*` (big Pokémon figures: Lugia, Ho-Oh, Gyarados, Snorlax) |
| Can a legendary appear in the world as a sprite? | yes (`SPRITE_MON_ICON` with the species and a palette: Entei `PAL_MON_RED`, Suicune `PAL_MON_AZURE`); or as a `pokepic` (done); or as a big sprite where one exists (none exists for the three beasts: a new 32x32 sprite would be new art) |
| Environmental effects available | tints and pulses (`scene_tint/pulse`), flashes, shake, **weather** (`scene_weather THUNDERSTORM/RAIN/SNOW...`), camera pans, `changeblock` (swap a tile: a scorch mark, a clear pool), `refreshmap`, shadows and silhouettes, emotes (sparkle, dust, drops), `playsound`, music changes |
| Per-map limits | 40 OAM sprites, 10 a scanline; the Raikou sighting already reached **36 of 40** on a town route, so sprites near the player (followers, NPCs, props, particles) must be budgeted. Objects: the map object limit (about 16, `wObjectStructs` 13 live) |
| Engine code | ROM0 has **146 bytes** free and WRAM0 **9**: no new engine routine may live in ROM0 or take static WRAM0; new routines go in switchable banks (as the Album did) |
| Adventure state | counters 0-63 (about 20 in use) and flags 0-1023 (about 100 in the story range; notes 256+) |
| Music | existing songs only. Candidates: `MUSIC_BURNED_TOWER`, `MUSIC_REVERSAL_MOUNTAIN_W2`, `MUSIC_LAKE_OF_RAGE`, `MUSIC_SUICUNE_BATTLE`, `MUSIC_LIGHTHOUSE`, `MUSIC_KANTO_LEGEND_BATTLE_XY`. A new song is a composition task, not an engineering one |

**Conclusion.** Three new small maps with a purpose-built layout each, props from the existing sprites, effects from the existing library plus `changeblock`, and a handful of new tiles *only if* a destination demands one, are well inside the hardware. The real limits are **OAM near the player, ROM0/WRAM0 for engine code, and the author's time per map**, not ROM capacity.

## 4. Identity and design of each beast

**JUDGEMENT.** Each destination should *play* differently, be a place the player wants to be, and give the beast something to do. Every adventure is optional, ends in a payoff beyond a note, and keeps the Presence layer's chains as its way in. None is a mandatory fight; each ends with an *opportunity* (D4), not a guarantee.

### Entei: the Ember Hollow (fire, loyalty, the first fire)

- **Mythology/behaviour:** born from the Burned Tower's fire; the pack's warmth; runs heat into the ground.
- **Destination:** a new volcanic cavern (`TILESET_VOLCANO`, 16x16 squares, lava pools and warm rock), reached by stairs that the Burned Tower's warm ash opens once Entei's chain of tracks is complete. It replaces the current ash text scene; the ash stays as the entrance.
- **Adventure (a different verb from the other two):** the hollow's three hearths have gone cold. The player carries a spark from the entrance brazier and relights the hearths (campfire props, lit/unlit) in the order the paw prints lead, before Entei will come close. Heat spreads as each hearth lights (the palette warms: `scene_tint` stages; lava tiles brighten with `changeblock`).
- **Conclusion:** Entei steps out (a `SPRITE_MON_ICON` object, then its picture and cry) and lets the player stay by the fire. The player's lead Pokémon reacts (cry and emote). A one-time **gift** (a Fire Stone, or the Charcoal/warm-ash item) and **permanent environmental change**: the Burned Tower's basement stays warm (a palette and a `changeblock` on the ash), and Entei's sightings from then on are a warm presence rather than a stranger.
- **Opportunity (D4):** the hollow becomes a **resting place for Entei**: while the chain is complete the roaming Entei can be found *asleep* there at night: a **catch opportunity** (a normal wild encounter at fixed conditions) that does not remove the roaming one. (Needs the owner's balance check: see §6.)
- **Consequences (D12):** if the player gave the Kurt's-oven Charcoal earlier (note flag), Entei recognises the smell; if the player had disturbed the Whirl hall, no change (keep it local).
- **Cost:** one 8x8-block map (~600 B), three campfire pairs, one MON_ICON, ~25 script lines + text (~1.5 KB), no new art. Risk: low. Needs: the three hearths' positions chosen on the real walkable grid (`utils/slice0/mapgrid.py`).

### Raikou: the Storm Hollow (electricity, speed, the storm line)

- **Mythology/behaviour:** a thunderstorm made flesh; strikes where it runs; leaves static, split trees and glass.
- **Destination:** an open stormy hillside (`TILESET_JOHTO_OUTLANDS` or `TILESET_PEAKS`), reached by following the *ledger* of strikes (the existing four-map chain, thunderstorm only) to a split tree whose root opens a path. It is the one beast place that exists **only in a storm**: outside a thunderstorm the entrance is a split tree and nothing else.
- **Adventure:** lightning strikes the hillside in a repeating pattern (`scene_flash` + `changeblock` scorch marks + thunder); the player crosses between the *safe squares* the strikes have already burnt (a timing and observation puzzle of about thirty seconds; failure only scatters the player back to the edge, never hurts). Raikou crosses the hill in a streak: a fast `SPRITE_MON_ICON` running across the screen (a movement script, `applymovement`) while the screen flashes.
- **Conclusion:** at the top, a struck stone is hot glass shaped like a map; Raikou stops for one breath, picture and cry, and the sky clears (`scene_weather NONE`): the storm ends because it has been found.
- **Opportunity (D4):** a held-item reward (Magnet) and the **sighting rate changes**: after the conclusion, Raikou's storm sightings are *near* (a closer, more detailed scene).
- **Cost:** one 8x8-block map, strike pattern in script (no new engine), a few new scorch tiles *if* the existing set has no suitable one (to check). Risk: medium (OAM and timing; test with the analyzer).

### Suicune: the Quiet Water (water, purification, the north wind)

- **Mythology/behaviour:** purifies water; comes to the patient.
- **Already built:** dawn, stand still ten seconds, the picture and the cry.
- **Planned (D8):** the water **actually clears**: the lake's palette brightens and the south shore's water tiles swap to a clear variant for the rest of the dawn (and the next time the player returns at dawn), through a map callback on the lake map. Ripples (drops emotes) follow the player's step. A second place: a **hidden cove** on the Lake of Rage (`TILESET_JOHTO_OUTLANDS`), reached at dawn by following the clear water, with a still pool where Suicune is *seen* (a MON_ICON on the water) and where the player may *befriend* it: offer a **Berry or a drink** (a Mystic Water, a Fresh Water from the shop): Suicune drinks, a sparkle, a cry; the **opportunity** is a one-time gift (a Mystic Water or a clean-water item) and the lake stays clear in the mornings.
- **Consequence (D12):** having completed Eusine's notebook thread changes his line at the cove.
- **Cost:** a palette callback (~200 B), one small map, no new engine. Risk: low-medium (water tile swap on a large map: only the shore).

## 5. Dynamic presence on the route (D8)

The Presence layer already knows where each roamer is. The feasible first effects, each isolated and testable:

| Beast | Effect when it is on or near the player's map | Mechanism | Hardware |
|---|---|---|---|
| Entei | the grass near the player is warm: a short `scene_tint` red ripple each step; the Tracks entry reports scorch; **scorched tiles** appear where it has crossed (a couple of `changeblock`s along the player's own path) | map callback + `changeblock` | no OAM; map data per route |
| Raikou | in a thunderstorm, an occasional distant strike (flash + thunder) that is *louder when Raikou is close*; Electric-types on the map hum; static on the player's cry | existing lightning plus a hook in the weather timer | none |
| Suicune | water on the map is briefly clearer (palette) as it passes; ripples on the nearest pool | palette scene on the map callback | none |

These touch **many route maps**, so they are implemented by a *shared* callback in a switchable bank reading the roamer position (`engine/events/presence.asm`), not per map. Each effect is its own batch with its own measurement, as D8 asks.

## 6. What needs the owner (when reached)

Nothing in this design is outside the approved direction, but two items are *balance* decisions that the owner may want to see first: (1) **a fixed catch opportunity for Entei** (and whether it removes or adds to the roaming encounter), and (2) **gifts** (Fire Stone, Magnet, Mystic Water): all existing items, one each. Raise before building them.

## 7. Order of work

1. **Entei's Ember Hollow** (verb: carry fire): a full vertical slice (map, warp from the ash, hearths, Entei, reward, album page, tests, analyzer run). It sets the pattern.
2. **Suicune's clear water and cove** (palette and tile swap).
3. **Raikou's Storm Hollow** (timing puzzle; the riskiest for OAM and frame time).
4. The shared route effects (§5), one beast at a time.
5. Presentation polish (R5): silhouettes that resolve, a drawn Entei/Raikou/Suicune big sprite if the budget allows, music.

## 8. Acceptance (per beast)

Distinct place, distinct verb, a visible effect that follows the beast, a conclusion that is not just a note, a reward or opportunity, an Album page with a conclusion, a consequence, tests (regression plus the staged scene run with sprites, scanline and lag measured), and a written account of what is still first-pass. Nothing is "finalized" until the owner approves it at R6.
