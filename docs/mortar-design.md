# Mt. Mortar: the waterfall training (decision D28, local adventure 10: redesigned)

Status: **design approved (D29); built as a first pass in batch 25** (`refinement-log.md`, `mortar-screens/`). Evidence kinds: STATIC (source), JUDGEMENT (the designer's reasoning). Nothing is built.

## 1. What the owner asked

*Not another sound or historical investigation.* A martial-arts and Pokémon-training adventure at Mt. Mortar's waterfalls, centred on the Karate King and the existing Fighting-type content: **physical training challenges, rock-moving puzzles, traversal, Pokémon interactions and a satisfying trainer battle**; the Karate King's **personality**; **continuity with the existing Tyrogue encounter**; an adventure about **becoming a better trainer**. Proceed if it fits the existing progression and the approved direction.

## 2. What exists (STATIC)

- **Kiyo, the Karate King** stands on Mt. Mortar B1F at (16, 4) (`maps/MountMortarB1F.asm`, `MountMortarB1FKiyoScript`): an intro text, one trainer battle (`loadtrainer KARATE_KING, KIYO`), then **Tyrogue** as a gift (`givepoke TYROGUE ... PREMIER_BALL`, `EVENT_GOT_TYROGUE_FROM_KIYO`), and a closing line. Nothing else.
- B1F is a large cave with a waterfall pool; a Hiker teaches a move; the existing Strength and Surf progression reaches it (Mt. Mortar is entered by Surf from Route 42, then inside).
- The Fighting Dojo (Saffron) and the Fighting-type trainers are separate content and stay untouched.

## 3. The design (JUDGEMENT)

**Place.** A new map, **the Training Falls**, reached by a doorway in B1F beside Kiyo (so the existing route and gating are unchanged): a rock ledge under a waterfall, a pool, a sparring mat and three marked stations. It is *his* place, and it shows who he is (worn mats, a boulder with a boot-shaped dent).

**Kiyo.** Loud and warm, a man who kicked a boulder once and "the boulder won"; laughs at himself first; hates the word *shortcut*; calls every Pokémon "partner". He **does not lecture**: each trial is shown by doing it, and his lines are short. Gruff on the outside, visibly moved when a trainee's partner does something well.

**Three trials, three different kinds of play** (none repeats a mechanic used elsewhere in the expansion):

1. **The Rock Run (rock-moving puzzle).** Four boulders block the ledge path between the entrance and the mat. The player pushes them with Strength (the existing machinery); the ledge is narrow enough that the order matters (one wrong push seals a boulder against the wall, and a pull-lever in the wall resets the ledge, so nothing is lost). Kiyo's line: "Every rock has a way. Find the way it doesn't want to go."
2. **The Falls (traversal).** The path continues behind the waterfall along a ledge that is cut off by a gap; the stepping-stones across the gap appear one by one as the player's *lead Pokémon's* cry is used (the existing `cry` and scene tools): a short interactive beat in which the player chooses a stance for the partner (a menu), and a wrong stance only gets the player a splash and another go. The point is partnership, not luck. Traversal is the *route* to the mat.
3. **The Sparring (reading an opponent).** Kiyo's Machop spars with the player's lead Pokémon in three rounds. The Machop *telegraphs*: it turns toward the player before it strikes, and Kiyo says the one rule ("The head turns before the fist"): facing up is a high punch (Duck), facing down is a low sweep (Hop), facing sideways is a shoulder charge (Brace). The player chooses the answer from a menu each round. A wrong answer is a comic tumble and the round repeats; the rounds are deterministic and fair. Different from the Trial of Breath (a rhythm) and the Bells (a sequence): it is **reading and reacting**.

**The bout.** After the three trials, Kiyo's **battle** is the final examination: the existing Karate King team (the battle is not changed in this design; any team change is a balance decision for R5b) with a proper entrance (he takes off his headband) and win and loss lines that show who he is. **Losing is only a retry.** Winning gives **Tyrogue exactly as today** (same flag, same Premier Ball): the reward is **preserved, not changed**, and a player who already has it (older saves) is offered the training for its own sake, with no second gift.

**Consequence and character (D12).** Kiyo remembers: he says what each trial taught, by what the player did (a player who reset the ledge several times gets a different line from one who solved it cleanly: a few lines, not branches). Tyrogue's line afterwards ("Keep training: it evolves into something tougher") stays.

**What it is not.** A history, a legend, a fetch quest, or a duel of dialogue. No new legendary, no new reward.

## 4. Does it fit? (STATIC + JUDGEMENT)

| Constraint | Fits? |
|---|---|
| Progression: reached only where Kiyo already is, after Surf and the existing Strength, no new gating | **yes** |
| Rewards: Tyrogue unchanged; nothing new; hook only (`REWARD_MORTAR`) | **yes** (R5b) |
| Saves: new flags in the adventure record; `EVENT_GOT_TYROGUE_FROM_KIYO` and `EVENT_BEAT_KIYO` keep their meaning | **yes** |
| Hardware: one new map; two boulders' worth of objects; a Machop (small sprite) and Kiyo; far under the 40-sprite limit | **yes** |
| Distinct from the Tide Run, the theatre and the bottles | **yes** (reading and reacting; a rock puzzle with a reset) |
| Not another sound or historical investigation | **yes** |
| Engineering: Strength boulders exist; menus and `cry` exist; one new map | **yes** (no new engine code expected) |

## 5. Costs and risks

One new map (about 12 x 12 blocks), about 12 KB, one batch. **Risk: low to medium** (the rock puzzle must be fair, and the reset must make dead ends impossible). **Open questions for the owner, none blocking:** whether you would like Kiyo's battle team changed (I recommend not now); whether the Fighting Dojo in Saffron should later acknowledge a trainee who finished the Falls (an R4 recognition beat).
