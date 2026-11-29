# Editorial standard for new and revised text (decisions D1, D11, D18)

Used for every line written or revised in 2.1. It is a standard to write toward and to review against, not a gate that counts words. Evidence kinds: the generated [`review/voice-analysis.md`](review/voice-analysis.md) measures the writing (STATIC); whether it is good is a judgement that needs a reader.

## 1. What Pokémon text sounds like

Short lines. A person who wants something. Plain words, a little humor, an exclamation where someone is actually excited. Ordinary life next to the strange thing (Whitney's tears, Lyra's "Yay! I won!", a Pikablu, "Today we're dancing for no reason"). Wonder comes from specific, concrete images (*"Grass combed flat in long streaks, a split tree, static in the air"*), not from abstraction.

## 2. Rules

1. **A character speaks like themselves** (voice sheets below). If two characters could swap a line, rewrite it.
2. **Show it, don't narrate it.** If the screen can show the event (a figure, a silhouette, a pulse, a Pokémon cry), the text should carry what a person would *say or feel* about it, not describe it. (Scenes written before the cinematic library grows keep their description until R5 gives them pictures; they are listed in the status file, not forgotten.)
3. **No moral at the end** of a note or a scene. The player draws it. No "some things come only to those who stop".
4. **No artificial ambiguity.** Mystery is a *question the world poses*; it is not a sentence that withholds a fact the speaker would obviously say. Keep the mysteries that make the story better (what the Unown are; what Celebi's time travel is).
5. **Vary sentence shapes.** No repeated frames across scenes ("The scratches lift from the stone as letters" six times is five too many). A repeated *event* gets repeated *by place*.
6. **Distinct narrators.** The Field Book is the player's own notebook. It records what the player saw, plainly, with the player's reactions. Another person's words appear only as a quote from that person.
7. **Expand where a conversation deserves it; trim where it repeats.** No word limits either way (D1). A scene is the right length if every line earns its place.
8. **Every adventure has a smile in it** and at least one line that is about ordinary life (D11).
9. **Hints come from people and places** (D2): a rumor, a sage, Elm's phone call, a change in the world. A note records what happened; it does not tell the player where to go next.
10. **Continuity:** if a character has met the player, they remember it (D18). When an earlier line contradicts a later one, one of them changes and the ledger records which ([`continuity-ledger.md`](continuity-ledger.md)).

Format constraints (not style): 18 columns per line (`utils/check_text_width.py`), `#mon` for Pokémon, existing control codes and flags unchanged unless the batch says so.

## 3. Voice sheets (major characters)

Grounded in the shipped Polished Crystal text, to preserve canon characterization (D6). Lines per character in the base game: `review/dialogue/characters/*`.

| Character | Voice | Does | Never |
|---|---|---|---|
| **Elm** | kind, flustered, over-excited professor; trails off with "…", says "Hm!" and "Isn't that fascinating?"; apologizes; trusts the player | asks small questions, gets thrilled by small facts, trips over cables | lectures; speaks in riddles |
| **Lyra** | bright, competitive, quick, a little show-off; exclamation points; "Yay!" | runs ahead, talks too fast, asks to battle, cheers | mopes; explains the plot |
| **Hale** | absent-minded Unown scholar; precise when it matters; delighted by data; kind to his daughter | "Mind the cables!", measurements, "Fascinating!", owes Molly apologies | pronounces on the unknowable |
| **Molly** | a child; sure of what she hears; wants to be believed; "Papa" | insists, gets thrilled when believed | speaks like an adult scholar |
| **Kurt** | gruff, proud, short-tempered old craftsman with a soft spot for Pokémon | "Grr!", grumbles when he is wrong, hides that he is moved | sentimental speeches |
| **Eusine** | eager, humble, a bit goofy enthusiast; exclamation points; delighted ("Awesome! Too awesome, even!") | chases Suicune, makes theories, thanks the player too much | wistful, tragic, or world-weary (a canon contradiction) |
| **Silver (rival)** | angry, defensive, short, cutting; hides care behind contempt; grows by deeds, not speeches | scoffs, challenges, leaves; one honest line per arc stage | monologues; apologizes in words |
| **Lance** | calm, warm, dramatic, a mentor who is also a showman; a little dry | sees the big picture, says little, acts decisively | idle lore |
| **Clair** | proud, prickly, short-fused heiress to the Dragon Masters; proves herself through battle | demands respect, wounded by doubt, then honest | meek self-doubt without cause |
| **Jasmine** | shy, gentle, steel inside; "…Um" | short lines, cares for Pokémon | loud |
| **Whitney** | cute, loud, sulky and competitive; cries when beaten | "Waaaaah!", Attract pitch | philosophy |
| **Rocket executives** | Petrel: costumes and cheek; Proton: loud boasts; Archer: loyal and neat; Ariana: cold, schedule-driven | show themselves in scenes, not traces | explain their plan unprompted |
| **Orange Crew** | cheerful, athletic, each with a single clear passion and a catchphrase; teachers by nature | Cissy: surf and speed; Danny: ice and grit; Rudy: dance and rhythm; Luana: balance and patience; Drake: stories of the sea | read the rules and leave |
| **Sages (Sprout Tower)** | formal, kindly, quietly funny | answer a question with a question | riddles for their own sake |
| **Ordinary NPCs** | one idea per person, an opinion, a quirk | complain about the weather, brag about a Pokémon | narrate the legend |

## 4. Representative samples (before and after)

These are real lines in the build.

**Field Note (voice, no moral).** Before: *"I stood still. The water went clear to the bottom, and I did nothing at all."* After: *"I stood perfectly still, and the water went clear to the bottom. Something pale and blue stood on the far shore! Eusine's sandwich theory holds up."* (`data/events/field_notes.asm`: plain journal voice, a reaction, a joke that is also a hint.)

**Character (Eusine, canon).** Before: *"I chased it for years. It never came. It only came on the mornings I stopped."* After: *"Day 3,650 of chasing Suicune. Nothing! Again!! New theory: it only shows up when I stop to eat lunch. Must test. Pack more sandwiches."* (ten years, an eager man, a hint to the Quiet Water.)

**Character (Hale).** Before: *"I'm Hale. I study the Unown, the letters drifting in the ruins. Molly keeps me honest."* After: *"Mind the cables! I keep telling everyone that, and I keep tripping on them myself."* …*"I say, prove it! Stand outside after dark and listen."*

**Scene (variety by place, no repeated frame).** Before, six times: *"The scratches lift from the stone as letters."* After, by place: *"Scorch marks on the wall rearrange themselves into letters, glowing like embers."*, *"Salt-crusted scratches by the water lift off the rock as letters. They drip like the tide."*, and four more.

**Hint in the world (D2).** Elm's call: *"…Hoothoot roost on it at night. Could you take a look?"* (a person asks; the note only records it).

## 5. Measuring the standard

`python3 utils/review/build_review.py voice` regenerates the layer metrics. Guides, not gates: exclamations and ordinary-speech share should approach the base game's; narration share of non-note blocks should fall as scenes gain pictures; the abstract-word rate (a crude lexicon that includes *still*, *once*, *again*, *far*, *small*) should fall where the text is description rather than action. **A metric moving is not evidence that the writing improved**; it is a prompt for a reader.
