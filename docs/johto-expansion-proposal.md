# The Awakening of Johto — revised adventure plan (v2, for approval)

Nothing in this document is implemented. It replaces v1 of the proposal after the owner's direction of November 2026.
The technical foundations it depends on (4 MiB banking, the adventure-state record) are described in
[`rom-banking-4mib.md`](rom-banking-4mib.md) and [`adventure-state.md`](adventure-state.md); resource figures come from
[`johto-technical-investigation.md`](johto-technical-investigation.md) and the [master roadmap](link-edition-master-roadmap.md).

Legend: **[EXISTING]** is in the game now and stays; **[EXTENDS]** adds to something that exists; **[NEW]** is new.
**Main Road** means content a player meets on the normal path to the League; **Optional** means content a player can leave
untouched without losing access to anything on the League path.

## 0. What changed from v1

| v1 | v2 |
|---|---|
| An ancient covenant of the Unown explained every legendary | **Removed.** Each legendary has its own identity, habitat, motives and history. Mythology connects them; no single crisis explains them. The Unown are a presence of their own and explain nothing. |
| The player renews the covenant at a Rite of Renewal | **Removed.** The player is a witness, an investigator and sometimes a helper, never a chosen savior. |
| One spectacular finale with every legendary | **Replaced by several conclusions**, one per adventure, plus a Ho-Oh conclusion at the Tin Tower assembled from what the player actually discovered. |
| Team Rocket as the spark behind the disturbances | Rocket is **one cause among several**: some phenomena are natural, some ancient, some caused by people (and Rocket's interference is often an exploitation of something it did not create). |
| Three time-slip glimpses in Ilex | **Playable historical adventures** in self-contained past versions of Johto locations. |
| Legendaries as sightings tied to flags | **A presence layer** tied to where the roaming beasts actually are, so the world reacts to them rather than to a story switch. |
| About 213 KB, 25 maps, about 14 hours | About **745 KB, about 89 maps, about 3 hours on the Main Road and about 34 hours of Optional content** (section 12; estimates, not limits). |

## 1. Pillars

1. **The League stays the main road.** Everything here enriches the journey; nothing here is a gate to the Elite Four.
2. **Many mysteries, not one.** Johto has an old mythology (the Ecruteak towers, the bells, the beasts), and legends overlap, but
   most questions have local answers, and some are deliberately left open.
3. **Observation over errands.** The core verbs are looking, listening, comparing and deducing: reading a trail, tuning a radio,
   noticing that two records disagree. Fetch quests and padding dialogue are out.
4. **The world is alive.** The legendary beasts are Pokémon that travel; towns, forests and caves have their own stories that
   do not need a legend to justify them; characters have lives that move on with the clock and the story.
5. **Faithful look, ambitious presentation.** Generation II art language throughout, with expressive staging that pushes what the
   Game Boy Color can do (section 10).
6. **Existing saves keep working** and can experience the new adventures (see [`adventure-state.md`](adventure-state.md)). Nothing
   new is marked finished because an older save has badges.

## 2. Main Road and Optional content

The Main Road adds only short, self-contained moments; a player who ignores everything Optional plays the game as before, with a
slightly richer opening. All of the following are **Main Road (about 3 hours added, mostly cinematic and in passing)**:

| Where | What | Length |
|---|---|---|
| Route 29, first morning | The Ho-Oh sighting and the dropped Rainbow Feather (cinematic, non-interactive but short) | 2 min |
| Elm's Lab | Elm's request for a field journal, introduction of Field Notes and the Research Wall | 5 min |
| Ruins of Alph Research Center | Prof. Hale and Molly introduced as the researchers they are (replacing a bare lab visit) | 5 min |
| Slowpoke Well, Radio Tower, Mahogany base | **The existing Rocket story**, with executives' personalities and Silver's presence deepened in scenes the player already passes through | +20 min |
| Burned Tower | The existing reveal, with a stronger staging of the beasts' release and Eusine's presence | +10 min |
| Cianwood storm | A short Cianwood scene when the player arrives for Chuck (Chuck's gym is Main Road; the storm is the backdrop) | 10 min |
| Blackthorn | The Dragon Clan's Elders' Hall as a visible place and Clair's gym introduction deepened | +15 min |

Everything else below is **Optional**. Optional adventures are announced by observation (Field Notes entries, rumors, a Rainbow
Feather shimmer), never by a mandatory prompt, and each has its own conclusion.

## 3. Badge progression

"Available from" means the earliest point at which an adventure can be found. It remains available afterwards; nothing expires
except where noted. Adventures are independent: none requires another, though discoveries in one enrich others.

| Stage | Main Road beats | Optional adventures that open | Legendary presence |
|---|---|---|---|
| **Before Badge 1** | Dawn sighting; Elm's journal; Hale and Molly | The Rainbow Feather (first thread); Elm's research opportunities | Ho-Oh (sighting); odd animal behavior on Routes 29 to 31 |
| **Badges 1 to 2** | Violet and Azalea as in Crystal | Secrets of Alph (part 1: the Ruins and the first records); local adventures in Violet and Azalea; Slowpoke Well deepened | Unown (unexplained) |
| **Badges 2 to 3** | Ilex Forest, Goldenrod | Echoes of the Forest (first historical episode); local adventures (Ilex kiln, Goldenrod underground) | Celebi (never battled here) |
| **Badges 3 to 4** | Ecruteak, the Burned Tower, the beasts' release [EXISTING] | Ecruteak legends; Eusine's Journey (part 1); The Three Beasts (part 1: tracks, trails, sightings) | Raikou and Entei begin to roam [EXISTING]; the presence layer starts to show their trails; Ho-Oh in legend |
| **Badges 4 to 5** | Cianwood, Chuck | Beneath the Whirl Islands (part 1: the sea, the lookout, the beacon); Eusine's Journey (part 2) | Lugia (shadow, song); Suicune near water [EXISTING scenes] |
| **Badges 5 to 6** | Olivine | The Three Beasts (parts 2 to 3: following each beast to a meeting); Secrets of Alph (part 2: records elsewhere in Johto); Echoes (second episode) | Entei, Raikou, Suicune at set places; presence follows the roamers |
| **Badges 6 to 7** | Mahogany, Lake of Rage | The Rocket Conspiracy (Research Station and radio); Echoes (third episode); local adventures | Raikou's static and Rocket's radio; ecological disruption |
| **Badges 7 to 8** | Blackthorn, Dragon's Den | The Dragon Legacy (Rite of Scales; Silver and Clair); Beneath the Whirl Islands (part 2: the deep chambers); Echoes (fourth episode) | Lugia's deep chambers |
| **Before the Elite Four** | Victory Road as usual | Conclusions: each adventure's ending; the Tin Tower dawn (Ho-Oh) | Ho-Oh |
| **Postgame** | The four movie campaigns [EXISTING] | Deeper conclusions to open questions; recurring events | all |

### 3.1 Story beats in order

M = Main Road (short, in passing); O = Optional. Beats within one adventure are in order; adventures interleave by the player's choices.

| # | Stage | Beat | |
|---:|---|---|---|
| 1 | Before Badge 1 | Dawn on Route 29: a rainbow, something huge overhead, a fallen feather | M |
| 2 | Before Badge 1 | Elm asks for a field journal; the Research Wall's first pins | M |
| 3 | Before Badge 1 | Wild Pokémon on Routes 29 to 31 behave oddly; Elm's first research question by phone | O |
| 4 | Before Badge 1 | Violet, Sprout Tower: the feather shows something in the right light; the bells (local adventure) | O |
| 5 | Badges 1 to 2 | Alph: Hale and Molly at the Research Center; the first hum; the annex opens (Secrets of Alph part 1) | M then O |
| 6 | Badges 1 to 2 | Union Cave inscription room; first glyph record | O |
| 7 | Badges 1 to 2 | Azalea: Slowpoke Well scenes with Silver and the Rockets [existing path, deepened]; Kurt's season | M, O |
| 8 | Badges 2 to 3 | Ilex Forest: the shrine at dawn; **Echoes episode 1** (The Charcoal Seasons) | O |
| 9 | Badges 2 to 3 | Goldenrod: Radio Tower story [existing], Raikou static heard in the broadcasts (a first, unexplained detail) | M |
| 10 | Badges 3 to 4 | Ecruteak: the Kimono Girls and Morty tell the legends [existing]; the Burned Tower reveal and release of Raikou and Entei [existing, staged more strongly] | M |
| 11 | Badges 3 to 4 | The first trails: scorch on a route, a struck tree, a ring of clear water; rumors begin | O |
| 12 | Badges 3 to 4 | Eusine part 1: the notebook, Route 36, Suicune seen from afar [existing scenes] | O |
| 13 | Badges 4 to 5 | Cianwood: Chuck and the storm [existing gym, new backdrop scene]; the lookout opens | M, O |
| 14 | Badges 4 to 5 | Olivine lighthouse: Jasmine and the beacon; sailors' legends (Beneath the Whirl Islands part 1) | O |
| 15 | Badges 4 to 5 | A shadow beneath the boat; Lugia's Song at night | O |
| 16 | Badges 5 to 6 | The beasts' chases: Entei's trail, Raikou's storm line, Suicune's quiet water (Three Beasts parts 2 to 3) | O |
| 17 | Badges 5 to 6 | Alph part 2: records found around Johto; they begin to disagree | O |
| 18 | Badges 5 to 6 | **Echoes episode 2** (The Fire Night) | O |
| 19 | Badges 6 to 7 | Mahogany and the Lake of Rage: the forced-evolution Gyarados [existing]; the signal | M |
| 20 | Badges 6 to 7 | The Research Station: power, signal, stealth; the executives; Silver | O |
| 21 | Badges 6 to 7 | **Echoes episode 3** (The Well Before the Well) | O |
| 22 | Badges 7 to 8 | Blackthorn: the Elders' Hall; Clair and Lance [existing, deepened] | M |
| 23 | Badges 7 to 8 | The Rite of Scales: Breath, Scale, Fang; Silver's attempt; **Echoes episode 4** (The First Scale) | O |
| 24 | Badges 7 to 8 | Whirl Islands part 2: the hidden chambers and the sealed hall | O |
| 25 | Badges 7 to 8 | Alph part 3: the Archive | O |
| 26 | Before the Elite Four | Conclusions play as each adventure ends; the Tin Tower dawn, assembled from what the player found | O |
| 27 | Postgame | Four movie campaigns [existing]; recurring events; deeper answers | O |

## 4. The legendaries as individuals

Each of these is a character first. Behavior and environment effects are specified so that they can be driven by what the
Pokémon is actually doing (section 5), not by a story flag alone.

### Ho-Oh: renewal, and what comes after endings
- **Nature:** a wanderer of cycles. It appears where something has just ended (a fire, a storm) and something begins.
- **Habitat and motion:** rarely seen low; an occasional high pass across Johto at dawn after rain. [EXISTING: Tin Tower roof.]
- **History in Johto:** the Burned Tower fire, the three beasts' revival, the Tin Tower's rainbow legend. What exactly Ho-Oh *did*
  at the Burned Tower is told differently by the Kimono Girls, the Ecruteak sages and the Alph records. The game does not settle
  it.
- **Environment:** rainbow light after rain at certain hours; a feather's shimmer; warm updrafts on the Tin Tower roof.
- **Encounters:** the dawn sighting; glimpses from the Burned Tower and the roads; the Tin Tower dawn (section 8). The capture at
  the roof [EXISTING] is unchanged.

### Entei: the land
- **Nature:** proud, solitary, restless. It runs. It does not choose to harm; its heat burns what it crosses.
- **Habitat:** the open routes (it roams already), ruins and cliffs.
- **Behavior:** moves from route to route; wild Pokémon flee ahead of it; fire-type Pokémon follow at a distance.
- **Environment:** a **scorch trail**: grass blackened on the tiles it crossed, warm stone, ash drifting for a few in-game hours;
  heat shimmer near it; Pokémon on its map shift to flee or gather behavior.
- **Encounters:** (observe) a crossing at dusk; a track you can read; (chase) a hunt through ruins; (meeting) a scripted battle.

### Raikou: the sky
- **Nature:** fast, edgy, drawn to storms and high places. It is where thunder is.
- **Behavior:** appears in thunderstorms (the weather system supports them); Electric-type Pokémon in its range charge and
  jitter; metal and wire sing.
- **Environment:** lightning that strikes the same tree twice; static on the Pokégear radio and in the Goldenrod Radio Tower's
  broadcasts; a light-flicker in houses nearby. (Rocket's equipment *amplifies* this static; it did not make it.)
- **Encounters:** (observe) a silhouette in a flash; a struck tree with a clue; (chase) following a storm front; (meeting) a
  scripted battle in a storm.

### Suicune: the waters
- **Nature:** serene, watchful, reflective. It appears at still water and leaves it clearer.
- **Behavior:** drawn to lakes, rivers and coasts; water-type Pokémon gather at shorelines it visits.
- **Environment:** clouded water clears in a ring; a reflection that does not match the sky; fish rising.
- **Encounters:** tied to **Eusine** (below): it comes when pursuit stops. [EXISTING: Suicune scenes at Route 42, Route 36,
  Cianwood and the Tin Tower fight, after which it roams.]

### Lugia: the sea and its depths
- **Nature:** a guardian of what lies below, wary of the surface. It acts for its own reasons.
- **Behavior:** shapes storms and currents; avoids ships; sings.
- **Environment:** disturbed currents (strong, directional, changing with the tide), storms with a set pattern, a song on the
  wind (*Lugia's Song* [EXISTING music]).
- **Encounters:** a shape beneath a boat; a deep chamber; the existing capture [EXISTING: Whirl Islands chamber]. Its own story
  (why the Whirl Islands, what the sailors owed) is local and independent.

### Celebi: time, and the forest's memory
- **Nature:** curious, gentle, unpredictable. It does not summon the past to teach lessons; it follows what interests it, and the
  player is sometimes carried along.
- **Behavior:** appears near places where something old is still alive.
- **Environment:** green motes, a pale shift in color, a sound like leaves in the wrong season.
- **Encounters:** time-slip episodes (section 6.C). The GS Ball encounter and the Celebi movie campaign are unchanged.

### The Unown: a presence of their own
- **Nature:** unexplained. They are not a summary of the other legendaries and never explain them. They *record*, perhaps; they
  speak only through their surroundings.
- **Behavior:** appear in glyphs, in the radio hiss at night, in rooms that are not where they should be.
- **Environment:** floating glyphs, tiles that rearrange, a hum; distant stations on the radio; spatial anomalies in the Ruins.
- **What they leave you with:** records that sometimes disagree. Interpretation is the player's.

### How they relate
The legends overlap (the Ecruteak towers, the bells, the beasts' revival, the sea's sailors' songs), and characters in the
world connect them, sometimes wrongly. Ho-Oh, the beasts, Lugia and Celebi never gather and are never explained as parts of one
plan. Mystery is part of the design.

## 5. The Presence layer: how legends affect the world

**Design goal:** legendary Pokémon feel like actual creatures traveling through Johto. The world's reaction should follow *where
they are and what they are doing*, not a one-time story flag.

### Rules
1. **Existing roaming is untouched.** Raikou and Entei [EXISTING: initialized at level 40 by the Burned Tower event, starting on
   Route 42 and Route 37] and Suicune [EXISTING: roams after the Tin Tower fight] keep their random movement
   (`wRoamMon1` to `wRoamMon3`, `RoamMaps` for Routes 29 to 39 and 42 to 46), their encounters in grass and their capture rules.
2. **A presence marker follows each roamer.** While a beast roams, the map it is currently on is "in its presence". The marker is
   the roamer's actual position, which the engine already keeps; the presence layer reads it.
3. **Effects follow the marker and decay with the clock.** A beast that crosses a route leaves a **trail** of effects (scorch,
   static, clarity) that fade over some in-game hours (the software clock), so the world shows where it has been, in what order.
4. **Local effects:** wild Pokémon behavior profiles (the eight existing ones) are switched for the map while it is in presence
   (flee, gather, freeze, charge); weather and palette overrides apply (storm, heat tint, clear-water tint); small sprite
   details (embers, sparks, ripples) appear.
5. **Scripted sightings** play when the player stands on a map that is in presence under the right condition (dusk, a storm,
   dawn at a lake), at most once per condition per day. They are observation scenes with no battle; the beast then moves on so
   that a sighting never doubles as an encounter.
6. **Scripted meetings** (adventure payoffs) are separate, one per beast, available only after the corresponding adventure and
   only while the beast has not been caught (below).

### Synchronization, duplicates and caught Pokémon
- A scripted meeting reads and writes the **same roamer slot** as the random roaming: its species, level, HP and status. A beast
  weakened in one is weakened in the other; a beast defeated or caught in a meeting is removed from roaming through the existing
  `ENGINE_PLAYER_CAUGHT_*` flags; a beast that flees follows the existing relocation (`RespawnRoaming*`).
- **No duplicate captures:** a meeting is offered only if the species is not already caught; the existing caught flags decide.
- **Rarity and challenge:** a meeting uses the same level and moves as roaming; a capture is never easier than in the wild.
- **Players who already caught the beast** get a different scene, not a blank one:
  - **In the party:** the beast appears from the player's own Pokémon (its sprite and cry), reacts to the place, and the scene is
    played through it (Entei runs the trail beside you; Suicune clears the water you stand beside).
  - **In a box:** the beast is acknowledged by the people in the scene (Eusine asks to hear about it) and the beast's moment is
    staged as the player's memory of it, built from the player's own Pokédex entry and cry, never as an unexplained apparition.
  - **Released:** releasing a beast from the PC already makes it roam again [EXISTING `RespawnRoaming*` in Bill's PC], so it
    is simply an uncaught beast again and the meeting is available again.
  - In every case the adventure reaches its conclusion and Eusine, Morty and the others respond to what the player owns.

### Fit with the living Pokémon world (roadmap phases 8 to 10)
- The presence marker is a **general "world agent" record** (map, trail, activity), not a story flag, so the ecology phase can
  attach other agents (a migrating flock, a territorial boss) to the same layer without conflicting.
- Effects use the **wild behavior profiles and palette/weather hooks that already exist**, so the later ecosystem work extends
  them rather than replacing them.
- Set pieces respect the **40 OAM sprite limit** (ledger L36): every scene lists its sprite budget, and followers are put away
  where a scene needs the room.

## 6. The adventures

Each adventure lists its premise, structure, playable mechanics, maps, characters, conclusion, and persistent consequences.
All are Optional unless a Main Road beat is named in section 2.

### 6.A The Rainbow Feather and Prof. Elm's field research (thread across the game)

**Premise.** At dawn, as the player leaves New Bark Town, a rainbow crosses the sky and something enormous passes above it.
A feather falls on Route 29. Elm, who sent the player on an errand for Mr. Pokémon, now has a second request: keep a field
journal. Elm is not a mission giver; he is a scientist whose questions grow as the player brings back evidence.

**Elm becomes a research station [EXTENDS].**
- **Field Notes [NEW page in the existing Field Book]:** discoveries, observations and open questions, written as notes, not a
  checklist. Entries appear when the player *sees* something (a behavior, a track, a record, a rumor), not when they reach a place.
- **The Research Wall [NEW, Elm's Lab]:** a wall that fills as notes accumulate: sketches, string between pins, photographs
  of places. It is a readable summary of the player's own discoveries, and it changes as the game goes on (Hale's letters from
  Alph, a sea chart from Cianwood, a map of beast tracks).
- **Research opportunities [NEW]:** Elm phones with questions that need *looking*, not fetching. Examples: "Do Hoothoot at
  Route 30's old tree behave differently on the night of a full storm?"; "Can you check the shore at low tide on Route 31?";
  "Hale says the Ruins radio is on at night; is anything on it?". Each is answered by going, watching and writing it down, and
  each can be answered in more than one way. Rewards are knowledge (Elm's replies, a new Research Wall piece, an item or TM at
  larger milestones), never a mandatory unlock.
- **Elm's regional mysteries:** over the game Elm asks about regional puzzles (the Ruins, the forest, the beasts, the sea); his
  replies connect discoveries from different places and are sometimes wrong, which is part of the fun.

**The Rainbow Feather [NEW key item, distinct from the existing Rainbow Wing].** A single rainbow-colored feather found on
Route 29. It is not a quest marker.
- It **reacts to conditions**, not locations: held up in the right light (a clear dawn after rain, a sunset, a storm), its color
  shifts and it describes what kind of thing is near in general terms: warm and dry, charged, clear and cold, tidal. It does not
  point or name a place.
- It **cannot be used more than once per area per day**, and sometimes shows only ordinary light, so it never becomes a radar.
- It **helps interpretation**: at certain records and shrines it shows a hidden detail (a second, rainbow-lit line of an
  inscription; an altered shadow), which Elm's notes then use.
- **Conclusion:** at the Tin Tower dawn (section 8), the feather is part of what Ho-Oh responds to; the scene depends on how the
  player used it.

**Maps:** Elm's Lab [EXISTING, remodeled interior with the Research Wall]. **State:** 2 counters, about 60 flags (Field Notes).
**ROM:** about 40 KB (page UI, wall, phone content, feather logic, dawn cinematic).

### 6.B Secrets of Alph

**Premise.** The Ruins of Alph [EXISTING: outside, entrance chamber, puzzle chamber, four word-room chambers, the Sinjoh
chamber, the research center, Union Cave] become the heart of an investigation that continues across Johto. The Unown are not an
explanation for the other legendaries. They are a mystery in their own right.

**Structure.**
- **Part 1 (Badges 1 to 2): The Ruins speak.** Prof. Hale and Molly are the researchers the player meets early [EXTENDS:
  they appear in the Research Center from the start, strengthening the later Spell of the Unown campaign]. A research annex
  is added to the site. The player discovers that the Unown **communicate through their surroundings**: a hum at the
  right hour, floating glyphs, a tile that moves when you are not looking at it.
- **Part 2 (Badges 5 to 6): Records elsewhere.** Glyph records are found across Johto (Sprout Tower pillar, Burned Tower
  basement, a Whirl Islands wall, Ilex's shrine base, the Slowpoke Well's depths, Mt. Mortar's waterfall, the Dragon's Den
  lake, the Tin Tower roof). They are **fragments, written from different points of view**, and some disagree. The player
  compares them, learns what each unit of the writing means and works out which accounts can be trusted.
- **Part 3 (Badges 7 to 8): The Archive.** The records open an Archive (a set of rooms) that holds more than answers: it holds
  questions the player can now ask. Some stay unanswered at the end.

**Playable mechanics.**
- **Observation puzzles:** a room whose glyphs only appear in the dark; a corridor that is longer from one side; a door that
  opens only when two puzzles are seen at the same moment.
- **Radio phenomena:** the Pokégear's Alph frequency carries a faint nightly broadcast that changes with what has been
  discovered. Tuning in at the right hour and place plays a short, strange piece of "speech". [EXISTING: the Unown radio
  signal is already used in Spell of the Unown.]
- **Spatial anomalies:** a chamber whose exit is inside itself; a map that, once seen from the past, shows a change in the
  present.
- **Glyph effects [NEW cinematic effect]:** letters rising from the floor, tinting the room.
- **Existing puzzles are preserved** (the four sliding puzzles, the Unown caught in the chambers, and the word rooms).

**Maps [NEW]:** research annex (2), hidden chambers (3), Archive (4), the Union Cave inscription room (1), Sprout Tower
pillar niche (1).
**Characters:** Hale and Molly [EXISTING in Spell of the Unown, shown earlier]; Alph researchers [EXISTING].
**Conclusions (several, no single one):** (1) The Ruins' hidden chambers and the annex; (2) the gathered records and the
player's interpretation (recorded in the Research Wall); (3) the Archive and its unanswered questions.
**Consequences:** the research annex grows with discoveries; the Ruins' hours and radio change; Elm's Research Wall gains the
records.
**Connections:** Spell of the Unown (postgame, Entei illusion and Molly): see section 9.
**State:** 4 counters, about 60 flags. **ROM:** about 60 KB.

### 6.C Echoes of the Forest: playable historical adventures

**Premise.** Celebi carries the player to moments of Johto's past, one place and one question at a time. **These are playable
adventures with maps, people and problems, not cutscenes.** There is **no free time travel**: each episode has a fixed entry
(a specific shrine, bell or tree under specific conditions), a self-contained set of maps, a clear exit back to the exact
present moment, and rules that cannot spill into the main game's progression.

**How a slip works.**
- The player enters at the place where the episode begins (the shrine in Ilex at dawn; the Burned Tower's basement after
  the beasts have been seen; the Slowpoke Well's lowest chamber; Blackthorn's shrine).
- The past is a **separate set of maps** (a historical copy of the location with different layouts, objects, palette and
  music) so the present is never altered by the player walking around in it.
- **Saving is off during a slip** and a reset returns the player to the present entry point (Continue loads the last present
  save): no save can ever hold a half-finished slip.
- The player's party is with them; a battle can occur if the episode calls for it, but nothing from the past is carried back,
  except **knowledge** (notes, a drawn sketch, an answer).
- The player is a **bystander**: nobody in the past is changed in a way that rewrites the present, and the episodes are written
  that way. The mystery is answered in the past, then *checked* in the present.

**Planned episodes (each self-contained, any one may be skipped):**
1. **The Charcoal Seasons (Ilex Forest, past):** the forest as it was when the shrine's keepers first planted it and a
   village stood near the glade. The player follows a child who keeps losing a bell, discovers how the Ilex shrine's
   traditions began and why the forest has the paths it has. *Mystery solved in the past:* where the "wrong" tree in the present
   came from; *then checked in the present.*
2. **The Fire Night (Burned Tower, past):** the night of the fire as different eyewitnesses saw it. The player moves between
   viewpoints (a sage, a boy, a passing trainer) to reconstruct what happened; the accounts are written to disagree in ways that
   match the Ecruteak Kimono Girls' and sages' differing legends, and the episode ends without declaring one version true.
3. **The Well Before the Well (Slowpoke Well, past):** a spring, a ritual and a drought; the player sees how the well became
   a place of Slowpoke and why its water sounds the way it does in the present.
4. **The First Scale (Blackthorn, past):** the earliest Dragon Clan hall and the first rite, an episode that gives the Dragon
   Legacy's tradition its origin without depending on it.

**Differences past/present (observation):** buildings that have moved, trees that have grown, a path that was a stream,
inscriptions at their original brightness. A *Then and Now* page in the Field Notes records these.

**Preserved:** the GS Ball encounter with Celebi [EXISTING] and the **Celebi: Voice of the Forest** campaign [EXISTING].
The slips are a different, earlier experience with Celebi and do not change either.

**Maps [NEW, historical variants]:** about 14 (Ilex past 3, Burned Tower past 3, Slowpoke Well past 2, Blackthorn past 3,
shared hubs 3). **Characters:** historical figures introduced per episode (a keeper, a child, a sage, a young Dragon
elder). **State:** 4 counters, 40 flags. **ROM:** about 85 KB.

### 6.D The Three Beasts: Entei, Raikou, Suicune

**Premise.** The beasts are Pokémon that travel. The player can *observe* them without ever battling, learn how each one lives,
and, if wanted, follow each to a meeting. All three keep roaming exactly as today.

**Observation layer (the Presence layer of section 5).** From the Ecruteak legends onward (Badges 3 to 4) the roads show
signs of the beasts as they actually pass: scorched grass, static and struck trees, clear rings in water. Wild Pokémon react. NPCs
tell rumors that follow the beasts' real map ("a big orange thing went through Route 37 this morning"), so rumors are
**useful and true to the current state**.

**Entei: Fire on the Ridge.** A trail through the roads, then through ruins.
- *Playable:* reading tracks (identify by size, depth and heat), following a trail across a route as it cools, finding a
  place where the heat is still high.
- *Observe:* Entei at the edge of a field at dusk, scattering everything in front of it.
- *Meeting (optional):* a scripted battle at the end of the trail, in the open.
- *Conclusion:* Entei's own story, told through the places it runs to (a ridge, an old foundry, a hot spring).

**Raikou: The Storm Line.** A chase that follows thunderstorms.
- *Playable:* using the weather to find the storm's path; discovering where lightning has struck twice; tuning the radio to
  the static and triangulating the next strike; using a lightning strike to open a sealed door at the end.
- *Observe:* a silhouette in a flash, the Electric-types around it humming.
- *Meeting (optional):* a scripted battle in a thunderstorm.
- *Conclusion:* Raikou's ledger of strikes, ending in a place that feels like its own.

**Suicune: The Quiet Water (with Eusine).** The story that most closely follows Eusine.
- *Playable:* learning where Suicune goes *when it is not pursued*; waiting as a mechanic (the water clears only for those who
  stop); reading reflections; finding the place where it is calmest.
- *Observe:* Suicune clearing a lake at dawn while the player and Eusine watch.
- *Meeting (optional):* a scripted battle only for a player who has been patient.
- *Conclusion:* depends on what Eusine learns (below) and on whether the player has caught Suicune.

**Eusine's Journey [EXTENDS substantially].**
- Eusine is a fan, then a scholar, then someone who learns to put the chase down. He appears across Johto
  (Route 36, Burned Tower, Cianwood, Cianwood Lookout, Lake of Rage, Whirl Islands shore, Tin Tower), with notebook entries the player can read and
  contribute to; the notebook is a **page in the Field Notes** the player shares with him.
- His arc: obsession, near-despair when he repeatedly just misses it, a conversation with the player that changes what he
  looks for, a morning at a lake that he does not interrupt.
- **Conclusions:** (a) the player has not caught Suicune: Eusine and the player see it together and he lets it go; (b) the
  player caught it: Eusine recognises it in the player's party and the scene turns to what Suicune is like when not wild;
  (c) the player skipped the thread: Eusine has his own morning and mentions it afterward.

**Maps [NEW]:** about 12 (storm hollow, forge ruin, hot-spring path, pool, lookout stages, three meeting sites).
**Characters:** Eusine [EXTENDS], Morty [EXTENDS], Silver [EXTENDS], rumor NPCs [NEW, ordinary Johto people].
**State:** 6 counters, 70 flags. **ROM:** about 110 KB.

### 6.E Beneath the Whirl Islands

**Premise.** The sea is not one thing. It has storms, currents, a lighthouse, legends, a shadow, and a guardian with its own
story. This is a maritime adventure, not a dungeon.

**Structure.**
- **Part 1 (Badges 4 to 5): The beacon and the lookout.** Olivine's lighthouse and Jasmine (and Amphy) take on a larger
  role: the beacon lamp must be aligned to answer a signal; sailors tell the harbor's legends. In Cianwood, Chuck's storm
  scene and a **lookout [NEW]** with a telescope. The player observes the sea at different tides and times.
- **Part 2 (Badges 7 to 8): The deep.** The Whirl Islands' **hidden chambers** open at low tide and during certain currents,
  leading to a sealed hall.

**Playable mechanics.**
- **Tides and currents [NEW]:** the sea has a tide state derived from the software clock; currents on the sea routes change
  with it (directional push tiles; whirlpool positions shift), and some paths exist only at low tide.
- **The beacon puzzle [NEW]:** aligning three mirrors at three floors of the lighthouse so Amphy's light reaches the sea;
  at night, a pattern of light answers from the Whirl Islands (a palette-animated flash).
- **The lookout [NEW]:** a telescope to observe ships, currents and a shadow that is not a ship.
- **Environmental challenge:** a coastal storm that rearranges the sea route for a day.
- **Cinematics:** Lugia beneath the boat; the first opening of a sealed hall (earthquake, light).

**Characters:** Jasmine, Amphy, Chuck [EXTENDS]; sailors, a lighthouse keeper's daughter [NEW].
**Lugia as a character:** a guardian that acts for its own reasons; the player's role is to watch and to listen
(*Lugia's Song* [EXISTING]), and at the sealed hall to choose whether to disturb something that has been left alone.
**Preserved:** the Whirl Islands' Lugia capture [EXISTING] and **The Power of One** [EXISTING].
**Maps [NEW]:** about 9 (beacon room, lookout, tide caves, three hidden chambers, sealed hall, boat-view scene).
**Conclusions:** (1) the beacon answered; (2) the lookout's chart; (3) the sealed hall and what the player leaves behind.
**State:** 4 counters, 40 flags. **ROM:** about 70 KB.

### 6.F The Rocket Conspiracy

**Premise.** Team Rocket is a real danger and a real source of trouble, but **not the cause of every disturbance**. Some things
in Johto are natural, some ancient, some caused by people. Rocket exploits and worsens what it did not make.

**Structure.**
- **Slowpoke Well [EXTENDS, Main Road]:** deeper scenes; Silver is present; the well's strange echoes (from the past, section
  6.C episode 3) have a natural cause that Rocket's tail-cutting scheme does not explain.
- **The Radio Tower and the signal [EXTENDS, Main Road]:** Rocket's broadcast is amplified by an existing phenomenon (Raikou's
  static) rather than invented from nothing.
- **Forced evolution [EXTENDS]:** the Lake of Rage Gyarados [EXISTING] is shown as the result of an experiment whose records
  and consequences can be followed.
- **The Research Station [NEW, Optional dungeon].** A hidden Rocket facility (location to be approved; proposed behind Lake
  of Rage) with:
  - *Environmental storytelling:* logs, tanks with evolved Pokémon in distress, a canteen with pictures of staff; the executives'
    personalities visible in how they run it.
  - *Mechanics:* **power routing** (reroute the station's power to open doors in the right order); **signal strength** (the
    Pokégear radio as a detector; interference from the real Raikou static can hide or reveal the station's signal); **stealth
    zones** where Rocket cameras and patrols are avoided without battles; **a puzzle of lights** at the heart of the station.
  - *Encounters:* no corridors-full-of-trainers. Trainer battles are used where the story needs them (the executives; a
    few grunts as obstacles); the rest is exploration and discovery.
  - *Consequences:* released or recovered Pokémon; the station's records can be handed over (Elm, the police) or left.
- **Executives' personalities [EXTENDS]:** Archer (loyal, wounded), Ariana (precise, cold), Proton (insecure, loud), Petrel
  (a performer who hides in disguises): each gets one scene that shows what drives them.
- **Silver [EXTENDS]:** his path through the Rocket story is personal (his father's organization); he is more than a rival
  who appears to be beaten.
- **Mewtwo connection [EXTENDS]:** the Station's older records tie its forced-evolution work to the Cinnabar cloning project
  [EXISTING Mewtwo Strikes Back campaign] without changing that campaign.

**Maps [NEW]:** about 12 (the Station's floors, entrance, a signal tower, and two ecological-disruption areas that recover).
**State:** 4 counters, 40 flags. **ROM:** about 90 KB.

### 6.G The Dragon Legacy

**Premise.** The Dragon Clan [EXISTING: Blackthorn, Dragon Shrine, Dragon's Den, the Speech House, Clair and the elders] have
history, traditions and a particular relationship with Dragon-type Pokémon. The Rite of Scales is a coming-of-age and an
examination of how people and dragons live together.

**Structure.**
- **The clan [EXTENDS]:** architecture (an Elders' Hall, a tradition wall), oral history told by a storyteller, a seasonal
  festival. The clan's history intersects the other legends **only where it fits** (the dragon in the Whirl Islands' songs; the
  fire in the Burned Tower story).
- **The Rite of Scales [NEW, Optional].** Three trials, mechanically distinct:
  1. **Trial of Breath:** a rhythm and timing trial at the Den's lake, using the tide-like wave pattern of the water and your
     Pokémon's cry as a tool (no battle).
  2. **Trial of Scale:** a reflection and light puzzle with mirror-scales in a hall; solved by observation.
  3. **Trial of Fang:** a restricted duel against an elder where the rules force a different way of using a team (for
     example, one Pokémon at a time, no switching, a stated goal that is not "win").
- **Clair [EXTENDS]:** her tension between family duty and her own path; the player's relationship with her is shown through
  what she lets the player see.
- **Lance [EXTENDS]:** a mentor with a stake in the clan and in Rocket's work; appears in the Den and at the Station.
- **Silver [EXTENDS]:** he arrives to prove something, fails the first trial, resents it, comes back. His progress is a
  gradual and unforced change consistent with his personality (curt, proud, driven by his father's shadow). He ends the arc
  respecting something he did not before and remains the player's rival.

**Maps [NEW]:** about 12 (Elders' Hall 2, festival grounds 1, trial chambers 5, storyteller house 1, tradition wall 1,
underground lake path 2). **State:** 4 counters, 30 flags. **ROM:** about 70 KB.

### 6.H Local adventures: towns, routes and caves with their own stories

Not everything involves a legend. These are **seeds** to be selected and refined; each is a small story with a discovery, a
payoff, and no fetch-quest padding.

| Place | Seed |
|---|---|
| Cherrygrove and the Route 30 to 31 shore | **Messages in bottles**: drifts of stories wash up at low tide; the player pieces together a local history and finds the hidden cove they came from |
| Violet and Sprout Tower | **The bells**: restoring the tower's bells as a sound-and-memory puzzle (feeds into the Rainbow Feather's later behavior) |
| Azalea | **Kurt's season**: Apricorn gathering as a seasonal event with a workshop mystery (what is making the oven fail?) |
| Ilex Forest | **The charcoal kiln**: a forest craft, timing and smoke patterns that reveal a hidden path |
| Goldenrod | **The lost and found**: investigating a series of misplaced Pokémon and items across the department store, the underground and the station |
| National Park | **The cartographer**: someone redrawing the park from memory and getting it wrong in telling ways |
| Ecruteak | **The dance theatre**: the Kimono Girls' rehearsal as a record of old movements (ties to the 18 Kimono types [EXISTING]) |
| Routes 38 to 39 | **The night watch** at the Miltank ranch: sleeping Pokémon behaviors observed over a night |
| Olivine | **The harbor**: a ship wreck that appears only at low tide |
| Cianwood | **The herbarium**: finding rare herbs by observing where they grow, not by fetching them |
| Lake of Rage | **The fishing season**: a migration of Magikarp that changes the lake's day |
| Mt. Mortar | **The waterfall echo**: a hermit's studies of sound |
| Mahogany and the Ice Path | **The smugglers' route**: a hidden route and its logbook |
| Blackthorn | **The archivist**: a move-teaching master whose records can help or mislead |

Cost: each seed is about 4 to 7 KB of ROM and 1 counter or about 8 flags.

## 7. Characters: development across Johto

| Character | Today | In this plan |
|---|---|---|
| **Prof. Elm** (27 maps) | The starter and the Egg | A field research network; the Research Wall; research opportunities by phone; he reacts to discoveries and sometimes misreads them; a conclusion in which he presents the player's notes |
| **Silver** (25 maps) | Rival | A development arc across the Rocket story and the Dragon Clan, consistent with his personality; he remains the rival at the end |
| **Lyra** (24 maps) | Friendly rival and companion | Witness and companion in observation scenes (Alph, Cianwood, the Whirl Islands shore); her own small adventure |
| **Eusine** (8 maps) | Suicune's pursuer | A substantial multi-chapter arc (section 6.D), a shared notebook page |
| **Kurt** | Ball maker, GS Ball | A workshop story; a connection to the Ilex forest keepers |
| **Morty** | Ecruteak gym leader | Interpreter of the Ecruteak legends; seeker of the rainbow; a partner and foil for Eusine |
| **Jasmine, Amphy** | Olivine gym, lighthouse | The beacon; Jasmine's courage in the storm |
| **Chuck** | Cianwood gym | Storm-hardened trainer and watcher of the sea; the lookout |
| **Clair, Lance, elders** (14 maps) | Dragon Clan | The Rite of Scales; family and mentorship |
| **Hale and Molly** | Spell of the Unown campaign | Introduced early as the Alph researchers |
| **Rocket executives** | Gym-like bosses | One scene each that shows personality and motive |
| **New** | none | A forest keeper, a sage archivist, a lighthouse keeper's daughter, a Station technician; mostly reusing existing sprites with recolors and small edits |

Characters appear in different places according to time of day, weather and story state, and react by phone and in person
to discoveries. A page in the Field Book lists each person's current thread without spoiling it.

## 8. The Ho-Oh conclusion at the Tin Tower, and the other conclusions

The finale is **not** a gathering of legends. Each adventure ends on its own terms, and the **Tin Tower dawn** is one more
conclusion, about Ho-Oh, that happens to draw on more than one adventure.

### Conclusions by adventure (each a short scene of its own)
| Adventure | Conclusion |
|---|---|
| Alph | The Archive's unanswered questions, shown on the Research Wall |
| Echoes | Each episode's answer, checked against the present |
| Entei | The place it runs to |
| Raikou | The ledger of strikes |
| Suicune | Eusine's morning |
| Whirl Islands | The sealed hall and what the player leaves behind |
| Rocket | The Station's records handed over or left |
| Dragon | The Rite's completion and Clair's choice |
| Local adventures | A small payoff each |

### The Tin Tower dawn [NEW, Optional, replaces nothing on the League path]
The Tin Tower and the Rainbow Wing sage [EXISTING] stay as they are; the Ho-Oh battle on the roof [EXISTING] stays. A new
**dawn vigil** can be held on the roof when the player returns after rain at sunrise (an optional, discoverable event).
- The scene is **assembled from segments**, each a 20 to 30 second moment, one per thing the player discovered or someone they
  helped: the Rainbow Feather's shimmer, the Kimono Girls' dance, Morty's interpretation, the Fire Night episode, Eusine's
  account, Alph's record about rainbows, the Rocket rescue of the tower's birds, Lyra's memory of the first sighting, Elm's note.
  A player who found nothing gets a quiet, shorter dawn that still ends the same way.
- Ho-Oh arrives, acts, and leaves in a way that does not depend on the player having done everything. **It does not explain
  itself.** Ho-Oh does not reveal a plan or a covenant.
- The battle and capture are as before; the scene does not force either. It does not block the Elite Four, requires no
  optional adventure, and does not require any other legendary to appear.

## 9. Connections to existing postgame content (all preserved)

| Existing campaign | What the expansion adds (non-gating; the campaign is unchanged) |
|---|---|
| **Spell of the Unown** | The player already knows Hale and Molly and the Ruins as living places; **the real Entei leaves a scorch trail, the Entei illusion does not**: observation that Entei's presence is not what it appears is a clue for attentive players |
| **The Power of One** | Earlier Whirl Islands experiences, sailors' legends and Lugia's Song set up Melody and the storm as part of a longer sea story; the Lugia of Johto and the campaign's Lugia are not explained as the same or different |
| **Celebi: Voice of the Forest** | The Ilex episodes and the forest keepers set up the corrupted forest; the Marauder, the shrine healing and Celebi's departure are unchanged |
| **Mewtwo Strikes Back** | The Research Station's older records trace the forced-evolution work to the Cinnabar project; the clone battle and Mewtwo are unchanged |

## 10. Presentation: pushing the Game Boy Color

New assets are authorized in a consistent Generation II style. The cinematic library [EXISTING] is extended where content
needs it. The capabilities below use hardware techniques the engine already employs in places (HBlank effects in the summary
screen, palette animation, composite sprites).

| Technique | Use | Cost |
|---|---|---|
| **Palette animation (BG and OBJ)** | Rainbow arcs, beacon pulses, aurora over lakes, time-slip color bleed, Unown glow | small code (1 to 2 KB) |
| **HBlank scroll and palette effects** | Heat shimmer near Entei, water ripple, a sky gradient for dawn and sunset, a lightning flicker on only part of the screen | 2 to 3 KB |
| **Composite large sprites** | Large legendary presentations from the existing big sprites (Ho-Oh, Lugia) and new ones for the beasts (2x2 to 4x4 objects) | tiles and OAM budget per scene |
| **Weather and light overrides per map** | Storms around Raikou, clear water tint near Suicune, heat tint near Entei | reuses weather system |
| **Presence-driven tile variants** | Scorch, struck trees, clear rings | one extra tile set per area |
| **Historical map variants** | The past versions of locations | map data only, tiles shared |
| **Particle effects** | Embers, sparks, ripples, floating glyphs (extends dust and drops) | small |
| **Music** | New tracks for the major scenes (about 10 to 14), and SFX (about 20): recorded in the existing music engine, 2 to 4 KB per track | section 12 |
| **Pokémon animation** | Large cries, entrance animations and idle motion for scene Pokémon | reuses the existing animation system |

Every set piece lists its OAM budget (the 40-entry limit is real; see ledger L36). Followers are put away for scenes that need
the sprites.

### 10.1 Cinematic sequences (planned)

Each lists its OAM budget (sprites on screen at once, of 40) and the techniques it uses.

| Sequence | Where | OAM | Techniques |
|---|---|---:|---|
| The dawn sighting | Route 29 | 14 | sky gradient (HBlank), rainbow palette animation, large Ho-Oh silhouette crossing, a feather falling |
| The Research Wall's first pins | Elm's Lab | 8 | camera pan, string drawn between pins |
| First glyph record | Alph | 12 | glyphs rising, room tint, hum |
| Entei at dusk | a Johto route | 22 | heat shimmer (HBlank), fleeing Pokémon, scorch spreading, large Entei |
| The storm line | Routes 38 to 39 | 20 | lightning flicker, Electric-types charging, silhouette in a flash |
| Suicune at the lake | a lake at dawn | 16 | water-clearing ring (tile swap), reflection, Eusine and the player at the shore |
| The shadow beneath the boat | Route 41 | 10 | shadow reveal, current swirl, Lugia's Song |
| The beacon answered | Olivine lighthouse | 8 | palette-animated flash, distant answer |
| The Fire Night | Burned Tower, past | 24 | three viewpoints, tint changes, fire sprites |
| A slip begins and ends | any episode | 6 | white haze, green motes, leaf sound |
| The sealed hall | Whirl Islands | 12 | earthquake, light opening, large Lugia |
| The Station's alarm | Research Station | 16 | red pulse, doors closing in sequence |
| The Rite's third trial | Dragon's Den | 14 | scale-lit hall, restricted duel staging |
| Eusine's morning | a lake | 14 | the player not acting is the scene |
| The Tin Tower dawn | Tin Tower roof | up to 24 | modular segments, rainbow arc, large Ho-Oh |

## 11. Persistent world consequences

Examples (final list to be confirmed in vertical slices): Elm's Research Wall grows; Sprout Tower's bells ring; Ilex's paths
and a glade stay open; scorch trails fade but leave a few permanent scars; the lighthouse beacon operates nightly and the
harbor lights up; the Cianwood lookout is staffed; the Whirl Islands' low-tide shortcuts exist; the Research Station is
dismantled and the Lake of Rage's mood changes; the Dragon Clan's Elders' Hall and festival stay; the Pokégear radio gains
new stations (an Alph broadcast, a maritime weather report, a nightly *Field Notes Hour*); characters' locations and phone
calls change.

## 12. Estimates (all preliminary; not caps)

Figures follow the cost model in [`johto-technical-investigation.md`](johto-technical-investigation.md) and include scripts,
text, map data and art for each part.

| Part | New maps | ROM (KB) | New sprites | State (counters, flags) | Playtime if fully engaged |
|---|---:|---:|---:|---|---|
| Prologue, Elm, Field Notes, Research Wall, Rainbow Feather | 2 | 40 | 3 | 2, 60 | about 2 h of research opportunities across the game (Main Road prologue not counted) |
| Secrets of Alph | 11 | 60 | 4 | 4, 60 | 4 to 5 h |
| Echoes of the Forest | 14 | 85 | 6 | 4, 40 | 3 to 4 h |
| The Three Beasts and Eusine | 12 | 110 | 8 (beasts, trackers) | 6, 70 | 6 to 8 h |
| Beneath the Whirl Islands | 9 | 70 | 5 | 4, 40 | 3 to 4 h |
| The Rocket Conspiracy | 12 | 90 | 6 | 4, 40 | 3 to 4 h |
| The Dragon Legacy | 12 | 70 | 5 | 4, 30 | 2.5 to 3 h |
| Tin Tower dawn and conclusions | 3 | 35 | 2 | 2, 30 | 1 h |
| Local adventures (14 seeds) | 14 | 70 | 4 | 14, 110 | 6 to 10 h |
| Shared systems (presence layer, tide and currents, Field Notes and Wall UI, slip framework, radio tuning, glyph and heat effects, state macros) | 0 | 55 | 0 | 0 | 0 |
| Music (10 to 14 tracks), SFX (about 20), large presentations | 0 | 60 | 0 | 0 | 0 |
| **Total** | **about 89** | **about 745 (range 520 to 900)** | **about 43** | **about 44 counters, 480 flags** | **Main Road about 3 h; Optional about 34 h (28 to 42)** |

- **ROM:** about 745 KB is about 36% of the 2,099,000 bytes free in the 4 MiB layout; it fits with large margin.
- **State:** about 44 of 64 counters and about 480 of 1,024 flags are used; see the allocation in
  [`adventure-state.md`](adventure-state.md). A version-2 record can grow the record by up to about 190 bytes with no re-layout.
- **Playtime** is an estimate from content volume; it will be measured in the slices.

## 13. Implementation dependencies

| Dependency | Status |
|---|---|
| 4 MiB banking correct and verified | **Done in emulation** (two defects found and fixed; see [`rom-banking-4mib.md`](rom-banking-4mib.md)); physical cartridge not yet tested |
| Adventure-state record, macros, save integration | **Done as a prototype** (see [`adventure-state.md`](adventure-state.md)); pending final approval of the allocation |
| Field Notes page and Research Wall | next; needed by almost every adventure |
| Presence layer (roamer-driven world agents, trails) | needed by the Three Beasts, Raikou/Rocket, Suicune, Ho-Oh |
| Slip framework (historical map sets, return rules, save lock) | needed by Echoes only |
| Tide and currents | needed by the Whirl Islands, the Rite of Scales, local adventures |
| Radio tuning | needed by Alph, Raikou, Rocket |
| New cinematic effects (glyphs, heat shimmer, beacon, aurora) | needed progressively; each is added with its first use |
| Presentation assets (beast sprites, new large sprites, tiles) | before the relevant adventure |
| Owner approval of this plan | **needed before content work begins** |

### Proposed vertical slices (once approved)
1. **Slice 0:** Prologue, Elm, Field Notes, Research Wall, Rainbow Feather (Route 29 to Violet; Sprout Tower bells local adventure).
2. **Slice 1:** Secrets of Alph part 1 with Hale and Molly early, annex, first records.
3. **Slice 2:** Ilex Forest, Echoes episode 1, Slowpoke Well deepening, local adventures in Azalea.
4. **Slice 3:** Ecruteak legends, the Presence layer, scorch/static/clear effects, the first sightings, Eusine part 1.
5. **Slice 4:** the sea (tides, lookout, beacon), Cianwood storm.
6. **Slice 5 onward:** beasts' meetings, Alph part 2, Echoes 2 to 4, Rocket Station, Dragon Legacy, Tin Tower dawn.
Every slice keeps the game buildable and playable and runs the critical regression suite.

## 14. Additional creative opportunities (beyond v1)

1. **Rumor system tied to the roamers' real positions**, recorded as Field Notes (useful, true to current state).
2. **Observation research by phone** that answers questions the game itself raises, not a checklist.
3. **Then and Now** pages that compare the past (slips) with the present.
4. **The radio as a storytelling instrument** (an Alph frequency, a maritime report, Raikou static, a *Field Notes Hour*).
5. **Tides and a software-clock calendar** that make the sea, the Whirl Islands and some festivals time-dependent.
6. **Track reading** (footprints by species, depth, heat) as an observation mechanic.
7. **Records that disagree**: the player decides how to read them; the Research Wall shows the player's own interpretation.
8. **Companions in observation scenes** (Lyra, Eusine, Morty) with reactions that depend on choices.
9. **A weekly "Ho-Oh calendar"**: a rainbow at a specific place on a specific weekday after rain.
10. **A Legends Atlas** in the Adventure Album that fills from the player's own discoveries (extends Phase 13).
11. **Bug-Catching Contest and festival side events** that tie into local adventures.
12. **Phone calls from characters** that react to what the player just found.

## 15. Decisions requested

1. **Approve the direction as revised** (individual legendaries, no universal covenant, several conclusions, the Presence layer).
2. **Main Road scope** (section 2): the additions to the vanilla path are short and mostly cinematic. Confirm the list.
3. **Echoes of the Forest:** confirm the four episodes; confirm that saving is disabled during a slip.
4. **Research Station location** and its mechanics (power routing, signal strength, stealth zones).
5. **Eusine's arc** (observation, near-despair, letting go) and its three conclusions.
6. **Silver's arc** across the Rocket story and the Rite of Scales; confirm that he remains the rival throughout.
7. **Local adventures:** choose which of the 14 seeds to develop and add your own.
8. **Presentation:** approve new music and graphics per slice in the Gen II style; confirm whether you prefer to review assets
   as they are made.
9. **First slice:** confirm Slice 0 (Prologue, Elm, Field Notes, Research Wall, Rainbow Feather) as the start.

## 16. Risks

- **OAM and sprite pressure** in set pieces (ledger L36): budgeted per scene.
- **Scope:** the plan is large; it is built in slices and is not a fixed target.
- **Saves:** protected by the checksummed record and migration (see [`adventure-state.md`](adventure-state.md)).
- **Interactions with the movie campaigns:** new lines read the new state without changing progression or rewards.
- **Upstream merges:** new engine hooks are small and in ROMX; the home bank has 146 bytes free.
- **Physical hardware:** 4 MiB banking and everything here are verified in emulation only; see
  [`rom-banking-4mib.md`](rom-banking-4mib.md) for what to check on the cartridge.
