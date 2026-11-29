# Character arcs and the remaining approved adventures (decisions D6, D9, D12, D26)

Status: **design, plus built first passes: Eusine's morning (batch 15), the Dragon Legacy with Clair, Lance and Silver (batch 17, `docs/legacy-screens/`) Secrets of Alph part 3, the annex and the Archive (batch 18, `docs/archive-screens/`) the Rocket Conspiracy's signal tower (batch 19, `docs/tower-screens/`) and the Whirl Islands' Tide Run with Chuck and Lugia (batch 20, `docs/tide-run-screens/`).** The rest is planned. Evidence kinds: STATIC (source facts), JUDGEMENT (the designer's reasoning). Nothing has been played by a person. The owner's rules for all of it: development through **actions, encounters, relationships, battles and memorable moments, not exposition**; **canon characterization preserved**; each adventure with **meaningful gameplay, a satisfying conclusion and distinctive character interactions**; **no exposition added merely to connect storylines**; consequences and recognition after the historical and legendary adventures; and the order in `creative-decisions-2.1.md` (D26).

## 1. What the base game already gives these characters (STATIC: `docs/review/dialogue/characters/*`)

| Character | In Polished Crystal | Voice (`editorial-standard.md`) |
|---|---|---|
| **Silver** (the rival) | meets the player at Cherrygrove, Azalea, the Burned Tower, the Goldenrod Underground, the Mahogany base, Victory Road, the Dragon's Den and Mt. Moon; angry and defensive, he grows by losing | short, cutting, hides care behind contempt |
| **Eusine** | chases Suicune (Burned Tower, Cianwood, Tin Tower); in Polished Crystal he goes home to Celadon to research the beasts and later leaves for Ho-Oh | eager, humble, a little goofy |
| **Lance** | the Lake of Rage Gyarados, the Mahogany base, Champion | calm, warm, a showman |
| **Clair** | the Blackthorn gym, the Den's quiz, the TM | proud, prickly |

## 2. Eusine: built (first pass, batch 15)

**Eusine's morning.** After Suicune has drunk at its cove, Eusine in Celadon hears of it and asks to see it; he waits behind the trees at the cove at the next dawn and meets Suicune at last: one very long silence from a man who never stops talking; he gives the player his notebook (last page blank). Facts: `data/events/eusine_cove.asm`, the Celadon script's single branch (`maps/EusinesHouse.asm`), `test_eusine.py`. **To add:** Eusine reacting at the Ember Hollow and the Storm Hollow (a line each once he knows), his recognition of the Fire Night's beasts, and a farewell that links to his base-game departure for Ho-Oh. No reward is attached (hook `REWARD_EUSINE_COVE`).

## 3. Clair and the Dragon Legacy (the Elders' Hall), with Lance

**The shape.** Clair's arc is *pride, doubt, earning the name*: the proud heir who, in Blackthorn, has never been sure she earned her badge. Echoes 4 already showed her ancestor Rin failing the water and being helped. The Legacy completes this in the present.

- **Place:** the *Elders' Hall*, a new hall behind the Den shrine (a torchlit cave of the sacred tileset, with the clan's scale-wall and a practice lake), opened by the Rising Badge and the Trial of Breath (both exist).
- **Gameplay (new verbs):** the **Trial of Scale and Fang**: a restricted duel (a chosen two of the player's Pokémon against Clair's, with one rule that changes the play: for example *no repeated move*), the existing rhythm of the Trial of Breath as the entry, and a *light puzzle* (torches that reflect into the scale-wall in the right order: a spatial puzzle quite unlike the bells).
- **Characters and relationships:** Clair (prickly, wounded by doubt, honest at last); the Elders (formal, quietly funny: they answer questions with questions); **Lance** as a mentor who is also a showman (he arrives late, dramatically, and then says almost nothing: he came to *watch her*). **Silver** appears at the festival's edge, unwilling to be seen to care.
- **Clair's choice:** after the trial the Elders offer her the clan's seat; she can **take it** (she stays: Blackthorn's gym gets a line and a small changed scene) or **decline it** (she goes on travelling with Lance's blessing: a different line); neither is wrong, both are remembered afterwards (D12).
- **Recognition (D21):** if the player has done *Echoes 4*, Clair recognises the rite ("The first scale. …Someone helped her, didn't they?"), a line only that player gets.
- **Conclusion:** a festival at dusk (a cinematic: torches, the lake, a Dratini rising), the Elders' scale-wall gaining one stone, Clair's own scale (a cosmetic, not an item) added to the Album.
- **Cost:** two maps (hall and lake), about 12 scenes, one restricted-duel setup (battle rules exist: check), a torch puzzle. Risk: medium (the restricted duel).

## 4. Silver

**The shape.** Silver's arc is *contempt turning into respect without a speech*: the base game ends with him conceding in his own gruff way. The Awakening should give him **three small actions, not a monologue**.

1. **The Rocket Conspiracy (the Station):** the player finds Silver already at the Station's edge: he has been tracking the Rocket research on his own and will not say why (his father). He *leaves a clue* (a gate left open, a terminal wiped) rather than talking.
2. **The Dragon Legacy's festival:** Silver stands at the edge, unwilling to be seen; if the player speaks to him he says one honest line and then insults them to cover it.
3. **After the League:** one last meeting where he hands over a Pokémon-care item and *doesn't say why* (a gesture: item balance left to the Rewards review).
Voice: five words a line, never an apology; the player's earlier battles are remembered ("You again.").

## 5. Lance

The Champion as a *person who came to see something*: he is **present, not narrating**: at the Dragon Legacy he arrives late and says almost nothing; at the Rocket Conspiracy his Lake of Rage Gyarados history gets one beat (he looks at the Station's tanks and goes quiet, then acts). One distinctive interaction each: a **battle** (Lance as the restricted-duel referee), a **gesture** (he catches Clair's Dratini's egg before it falls, no line), and **recognition** (he remembers the player from the Lake).

## 6. Secrets of Alph, part 3 (the annex and the Archive)

- **Place:** the annex and the Archive: a research annex off the Research Center and an Archive of Unown glyph-stones beneath it (new maps, the Ruins of Alph tileset).
- **Gameplay:** *decoding*: the six glyph records the player collected are laid on a table and arranged into a sentence (a word-order puzzle with the player's own **reading** (message / place / memory) deciding how the sentence is read: a real consequence of D12), then the Archive's rooms of questions (each asks for one of the three readings' *answers* by action: walk to a place, wait at a sound, carry a letter).
- **Characters:** Hale (delighted, absent-minded; he was a prisoner of the Unown's spell later in the *Spell of the Unown* strand: continuity C4: here he has already met the player), Molly (certain she is believed).
- **Conclusion:** the Research Wall gains the answers; Molly's *Spell of the Unown* introduction later acknowledges the reading (continuity C9).

## 7. The Rocket Conspiracy (the Station, part 2)

- **Place:** the Station's signal tower and the lower tanks (new maps in the hideout tileset).
- **Gameplay:** *stealth and lights* (optional, per D9: only if the first pass feels flat): a light-switch route the player completes without being seen by the **executives**, who now appear **in scenes** (Petrel's costumes, Proton's boasts, Archer's neat desk, Ariana's schedule), and a **consequence for the records choice** (ledger C10): given to Elm, deleted, or left: each has an outcome the player meets later (Elm's reaction exists; a deleted record means a missing page in the Rocket's own evidence later; a left record is found by Silver).
- **Conclusion:** the signal tower shut down, one executive *named and met*, the Station's tanks released, the lake calmer (an environmental change).

## 8. Beneath the Whirl Islands

- **Existing:** the beacon (chained mirrors), the tides on the clock, the lookout, the tide cave, the sealed hall (disturb, leave or listen).
- **To add:** **currents** (sea routes that change with the tide), **Chuck's storm** (Chuck as a person, not only a gym: he comes out to the water in a storm to check on his students), the **boat shadow** and a final **Lugia scene** that *answers the player's hall choice* (D12: disturb, leave and listen each give a different Lugia moment).
- **Conclusion:** a quiet cinematic: Lugia seen beneath the player's boat once, close enough to feel, then gone; Chuck's line.

## 9. Recognition and consequences (the integration list for R4)

| After | Who recognises it | How |
|---|---|---|
| Echoes 1 | Kurt | (built) the player thinks of the camp when the oven roars |
| Echoes 2 | the three beasts | (built) a recognising beat in each sighting |
| Echoes 3 | the Slowpoke Well's keeper | a line; the Slowpoke itself is a reward question |
| Echoes 4 | Clair | in the Dragon Legacy |
| Eusine's morning | Elm, Lyra | a phone line each |
| The glyph reading | Hale, Molly, the *Spell of the Unown* | partly built; the movie strand's Molly introduction to follow |
| The hall choice | Lugia (Whirl Islands), Chuck | designed above |
| The records choice | Elm, Silver, the Rocket Conspiracy | designed above |

## 10. Order of work

1. Clair and the Dragon Legacy (with Lance and Silver as supporting beats): it is the lull in late Johto (D17) and carries the most characters.
2. ~~Secrets of Alph part 3 (decoding and the glyph-reading consequence)~~ **built as a first pass (batch 18)**; Molly's *Spell of the Unown* acknowledgement (C9) remains for R4.
3. ~~The Rocket Conspiracy and Silver's Station beat~~ **built as a first pass (batch 19)**; the optional stealth route and the deleted-record consequence remain (R4/R5).
4. ~~The Whirl Islands' remaining parts~~ **built as a first pass (batch 20)**: currents and sluices, Chuck's storm, Lugia beneath the player, answering the hall choice. Next: the per-adventure evaluation of the remaining approved local adventures (D27), written in [`local-adventures-evaluation.md`](local-adventures-evaluation.md), for your decision before R4.
5. Eusine's remaining beats; recognition and consequences throughout; then whole-game narrative integration (R4).

Each is built in a vertical slice with its test, frames, analyzer figures, Album page, conclusion, a reward hook (no reward) and an honest "first pass" label.

## Endings (R4-6, batch 34): Mom's letters

After Red, Mom hands over one letter from each of Eusine, Clair, Lance and Silver whose story the player reached (once each; the writer's own manner; no recounting). This is the *closure*; it is not a replacement for the beats still to add: Eusine at the Ember and Storm Hollows and his departure for Ho-Oh, Silver's and Lance's farewells in the world. Facts: `data/events/letters.asm` (generated by `utils/letters/gen_letters.py`), `maps/PlayersHouse1F.asm` (Mom's branch), `test_letters.py`.

Update (batches 35 and 36): the endings now have places: Clair at Olivine Port (when she went on travelling), Lance in the Champion's room, Silver at the Plateau Pokemon Center, Eusine in Celadon. Each is a line or a short scene, said once where it would repeat.
