# The remaining local adventures, evaluated one by one (decision D27)

Status: **evaluation for your decision. Nothing here is built.** Evidence kinds: STATIC (what is in the source and docs), JUDGEMENT (my reasoning). Written after the Whirl Islands batch (batch 20), as you asked, before R4 begins.

## Where this stands

The approved seed list (`johto-expansion-proposal.md` §6.H) has **14 local adventures**. Three are built (Violet's bells, Azalea's Kurt, Goldenrod's lost and found). The Ilex kiln is partly covered (Kurt's oven, and the Charcoal Seasons camp). **Eleven seeds remain**, listed below. I judge each against what you have asked for every adventure: **meaningful gameplay, a satisfying conclusion, distinctive character interactions, consequences, no exposition for its own sake, and a distinct kind of play** (so that nothing repeats the "find three clues" shape or the same mechanic as a neighbouring adventure). Cost in the proposal is **4 to 7 KB of ROM and about one counter or eight flags** per seed; a *real* version (a new map, a verb of its own) costs more, and I have used the measured costs of batches 17 to 20 instead (one to two maps, 10 to 25 KB, one batch each).

**How to read the recommendations.** *Build* = a good adventure that earns its place now. *Fold* = better as part of an adventure that exists, because it overlaps or is that adventure's missing aftermath. *Defer* = better built together with a later 2.1 system (the clock, recurring activities, the living Pokémon ecosystem) or after the Rewards review. *Ask* = I need your direction first.

## Summary

| # | Seed | Recommendation | Why, in one line |
|---|---|---|---|
| 1 | Ecruteak dance theatre | **Build (highest)** | It connects more threads than any other seed: Morty, the Kimono Girls, the Fire Night, Ho-Oh and Lugia, and it has a stage |
| 2 | Cherrygrove: messages in bottles | **Build** | The tide is already in the game and Cherrygrove has no adventure of its own |
| 3 | National Park: the cartographer | **Build (small)** | A cheap, funny, low-risk one with a verb of its own (correcting a map by walking) |
| 4 | Olivine: the harbor wreck | **Ask** (build, or extend the Whirl Islands) | Same tide logic as the Tide Run; a wreck is a good place, but is it a new adventure or the Whirl Islands' missing chambers? |
| 5 | Lake of Rage: the fishing season | **Fold** into the Rocket Conspiracy's aftermath | It is the natural *visible aftermath* you asked to revisit |
| 6 | Mahogany: the smugglers' route | **Fold** into the Rocket Conspiracy's infiltration | It is the infiltration route you asked to revisit |
| 7 | Ilex: the charcoal kiln | **Fold** into Kurt and the Charcoal Seasons (R5) | The kiln is already two adventures' centre; a third would repeat it |
| 8 | Routes 38-39: the night watch | **Defer** to the living ecosystem | It is observing natural behaviour, which is that system's job |
| 9 | Cianwood: the herbarium | **Defer** to the clock and recurring activities | Herbs that open at certain hours are a recurring activity |
| 10 | Mt. Mortar: the waterfall echo | **Ask** (probably merge or drop) | A third "sound" adventure after the Well and the Archive; it needs a reason to exist |
| 11 | Blackthorn: the archivist | **Defer** to R5b, or reshape | A move tutor whose advice can mislead touches balance, which is deferred |

If you agree, the next builds before R4 are **1, 2 and 3** (three batches), plus your answer on **4**. Items 5 and 6 are then not separate work: they are part of the Rocket Conspiracy gameplay revisit you reserved.

## The evaluations

### 1. Ecruteak: the dance theatre (Build, highest priority)

**Seed:** the Kimono Girls' rehearsal as a record of old movements. **STATIC:** the theatre exists (the 18 Kimono types, the base game's Surf and dance scenes); Morty and the Burned Tower are next door; the Fire Night, the three beasts and Ho-Oh are all Ecruteak's.
**Verb (JUDGEMENT):** *learn the movements by watching and joining in a rehearsal*, not by repeating a rhythm (the Trial of Breath and the Bells already did that): the five sisters each dance one old story, and the player **takes a place in the formation** (a position puzzle on the stage floor: where each dancer stands and turns, read from a screen of lanterns). Different from every existing verb.
**Characters:** the Kimono Girls (each with a manner), **Morty as interpreter of the Ecruteak legends** (a thin character you flagged); a rehearsal that goes wrong comically before it goes right (D11).
**Consequence (D12):** the dance *changes with what the player has done*: after the Fire Night the sisters dance three shapes rising from ashes; after the Tide Run they dance a Lugia (by the hall choice: the storm, the stillness, the song); after the vigil, Ho-Oh. That makes the theatre a place where every earlier adventure is **recognised**, which is the integration R4 wants anyway.
**Cost:** one map (the stage) plus changes to the existing theatre scripts; one batch. **Risk:** low to medium (it edits an existing building; the choreography is the hard part). **Open question:** do you want the dance to be a *puzzle* (formation) or a *cinematic you take part in* (a short sequence with a few choices)? I recommend the formation puzzle with a cinematic reward.

### 2. Cherrygrove: messages in bottles (Build)

**Seed:** stories wash up at low tide; the player pieces together a local history and finds the hidden cove they came from. **STATIC:** `GetTide` (a twelve-hour cycle) exists; Cherrygrove and Route 30 to 31 are plain shore with nothing of their own.
**Verb:** *read the drift.* Each bottle is found at a different tide and carries **where it was dropped**; the drift lines, read with the tide (the same logic as the Tide Run's flood and ebb), converge on a **hidden cove** (a new small map). The discovery is by action and observation, not by reading a history; the history is what the cove *shows* (an old harbor's last day).
**Risk (JUDGEMENT):** this is the seed most at risk of becoming exposition (a page of text per bottle). The remedy: each bottle is *one line and one direction*, and the cove tells its story in a scene.
**Cost:** one map, about 12 KB, one batch. **Dependency:** none. **Open question:** a reward is natural (the bottle cap? a rare shore item), but rewards are deferred, so I would build a hook only.

### 3. National Park: the cartographer (Build, small)

**Seed:** someone redrawing the park from memory, getting it wrong in telling ways. **STATIC:** the park and the Bug-Catching Contest exist; the proposal links local adventures to contest days.
**Verb:** *correct the map by walking*: the cartographer's map is wrong in ways that reveal what people wish for (a bench where someone lost something, a pond that was a pond only once). The player walks the park and tells him what is actually there; each correction is a small reveal, and the corrected map shows a hidden path.
**Characters:** the cartographer (vain, then humble); a funny, warm one, and cheap.
**Cost:** no new map (existing park, a few objects and a map-change); about 6 KB, a small batch. **Risk:** low. It also feeds Elm's research wall naturally (a corrected map hung beside it).

### 4. Olivine: the harbor wreck (Ask)

**Seed:** a ship wreck that appears only at low tide. **STATIC:** the lighthouse, Jasmine, Amphy and the sailors are built into the beacon (batch of slice 10); the Whirl Islands' "extra hidden chambers" are listed as not done.
**Question for you:** the wreck is a good *exploration* site (a flooded cabin, a ship's log, a sailor who stayed), and it uses the tide. But the Tide Run already uses the tide. I can either **(a)** build it as Olivine's own adventure with Jasmine (her courage in the storm is on the character list), with the log answering the *beacon*; or **(b)** make it the Whirl Islands' further hidden chamber. I lean to (a): it gives Jasmine something, and its verb can be *diving a flooded room by timing the tide*, which the Tide Run is not.
**Cost:** one to two maps, 15 to 20 KB. **Risk:** medium (it must not feel like the Tide Run again).

### 5. Lake of Rage: the fishing season (Fold into the Rocket Conspiracy aftermath)

**Seed:** a migration of Magikarp that changes the lake's day. **JUDGEMENT:** you have reserved *the visible environmental aftermath* of the Rocket Conspiracy for revisiting. The lake is calmer now (one NPC says so). A Magikarp **season returning after the signal stops** is exactly that aftermath, and it is better told as a consequence of the player's act than as a standalone seed. It needs the clock (a season), so it is also the pilot for recurring activities.
**Recommendation:** do not build it separately; design it as part of the Rocket gameplay revisit, with a visible lake (not only a line of text).

### 6. Mahogany: the smugglers' route (Fold into the Rocket Conspiracy infiltration)

**Seed:** a hidden route and its logbook. **JUDGEMENT:** you want to revisit **infiltration**. A smugglers' route into the Station, with a logbook that names who supplied what, *is* the infiltration route, and the logbook is where a **deleted** record's missing page could be found (the continuity note C10). Building it separately would duplicate the idea.
**Recommendation:** keep it as the first design candidate for the Rocket revisit (stealth, lights, the executives met on the way instead of at the top).

### 7. Ilex: the charcoal kiln (Fold into Kurt and the Charcoal Seasons)

**Seed:** a forest craft, timing and smoke patterns that reveal a hidden path. **STATIC:** Kurt's oven and the Ilex charcoal pit are one adventure; the Charcoal Seasons camp (Echoes 1) is built around a kiln, and R5 is to give it a working kiln (D25). A *third* kiln would repeat.
**Recommendation:** fold the one idea that is new (smoke direction revealing a hidden path in the present Ilex Forest) into the Echoes 1 presentation work as an optional secret, and do not build a separate adventure.

### 8. Routes 38-39: the night watch (Defer to the living ecosystem)

**Seed:** sleeping Pokémon behaviours observed over a night at the Miltank ranch. **JUDGEMENT:** it is observation over time, which the Presence layer and the Quiet Water already use, and it is *natural behaviour*, which is exactly the later living-ecosystem work (per-zone spawning, natural behaviour). Built now it would be hand-scripted behaviour that the ecosystem would replace.
**Recommendation:** defer, and use it as that system's first test case.

### 9. Cianwood: the herbarium (Defer to the clock and recurring activities)

**Seed:** finding rare herbs by observing where they grow, not by fetching. **JUDGEMENT:** the observation is good, but "where they grow" at what hour or season is the clock-based recurring activity you listed for later 2.1. The risk now is a fetch-quest in disguise.
**Recommendation:** defer; it is the best candidate for the recurring-activities phase.

### 10. Mt. Mortar: the waterfall echo (Ask)

**Seed:** a hermit's studies of sound. **JUDGEMENT:** this would be the *third* sound adventure (the Well's echo, the Archive's hum). The hermit could be a person worth meeting, but the seed gives me no verb that is not already used, and nothing it connects to.
**Question:** is there a character or discovery you want here? If not, I recommend dropping it or merging the hermit into the Archive's story (Hale's sound studies), not building a separate one.

### 11. Blackthorn: the archivist (Defer to R5b, or reshape)

**Seed:** a move-teaching master whose records can help or mislead. **JUDGEMENT:** misleading advice about moves touches **balance** (what a tutor teaches), which you have deferred to R5b. The idea of records that help or mislead is good, and Blackthorn already has the Dragon Legacy's clan history.
**Recommendation:** hold it until the Rewards review; or reshape it as the keeper of the Dragon Clan's *tradition wall* (already in the Dragon Legacy design), where the misleading is in the story, not the moves.

## Also thin (from the proposal's character list)

Not seeds, but they came up while evaluating: **Lyra** has no adventure of her own; **Morty** is only an interpreter in the dance theatre if that is built; **Jasmine** is only the beacon, and the harbor wreck (4) would give her more. I would not add separate work for them, only use them in 1, 2 and 4.

## What I propose, and what I need from you

1. **Your decision on the table above.** My recommendation: build 1, 2 and 3 now; fold 5, 6 and 7 into the reserved Rocket and R5 work; defer 8, 9 and 11; and answer 4 and 10.
2. **Two open design questions:** the dance theatre's form (puzzle with a cinematic reward, or a cinematic with choices) and the harbor wreck (Olivine's own, or the Whirl Islands' chamber).
3. After those three batches I would begin **R4** (whole-game integration), with the Ecruteak theatre doing much of the "recognition" work.

Until you decide, I will not start any of these. I will continue with testing and documentation of what exists.
