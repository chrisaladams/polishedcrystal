# Game Design, Narrative and Adventure Review: plan for the next phase

> **Archived reference.** This plan led to the completed [creative review](review/README.md) and [owner decisions](creative-decisions-2.1.md).

> **Done.** The review was held ([`review/master-creative-review.md`](review/master-creative-review.md)); the owner answered the decisions on 2026-11-29 ([`creative-decisions-2.1.md`](creative-decisions-2.1.md)). This plan is kept for history.

Purpose: judge Pokémon Polished Crystal: Link Edition **as a complete game**, and make it exceptional: immersive, memorable, natural and enjoyable, **without overwhelming the player**. The aim is
not more content. This phase refines, reorders, merges, or (only with the owner's agreement) trims; it finishes the outstanding narrative and gameplay decisions; and it ends with finalized content. Only
then does comprehensive QA begin. Regression testing stays incremental throughout.

Ground rules (from the owner): nothing existing is removed, no approved feature is abandoned, and no significant creative decision is made without consulting the owner. This document proposes the *method*; the
decisions are the owner's.

## 1. Scope: the whole game

| Area | What is reviewed |
|---|---|
| **Johto** | the original route and gyms plus the new adventures ([checkpoint](johto-checkpoint.md)): where adventures appear along the road, pacing between badges, optional vs main road |
| **Kanto** | the post-Red journey and its existing content; where Johto's new threads (feather, notes, beasts, Rocket) continue or stop |
| **Orange Islands** | the island campaign, its Cup and league, tone and pacing |
| **The four movie campaigns** | Mewtwo Strikes Back, Celebi: Voice of the Forest, the Alph/Lawrence ("Spell of the Unown" with Molly) and Shamouti/Lugia ones: dialogue, cinematics, hand-offs to the new Johto content (Hale and Molly now appear early; Celebi's slips are distinct from the movie) |
| **Endgame** | the League, the Cups, the Quest Map, the Tin Tower dawn, Red, the postgame loop and what the player is left with |
| **Cross-cutting** | the Field Book and Field Notes UX, rewards and the economy of surprise, discoverability, cinematic presentation, music and sound use, the clock/time-of-day dependencies |

## 2. What is evaluated (criteria)

1. **Dialogue quality**: voice consistency, brevity, subtext, humour, whether each line earns its page; repeated phrasings and tics ("It never explained", "Hold still?").
2. **Character personalities**: Elm, Lyra, Silver, Eusine, Hale, Molly, Kurt, Morty, Clair, Jasmine, Chuck, the executives; are they themselves, and do arcs have a beginning, middle and end?
3. **Narrative coherence**: the legends told several ways without contradiction the game does not intend; continuity across the movies, the new adventures and the existing story.
4. **Pacing**: the density of new content per badge; rhythm of wonder, quiet, challenge and reward; whether any stretch is overloaded or empty.
5. **Player freedom and discoverability**: how the player learns an adventure exists (the feather, hours, weather); whether the game guides enough and never blocks.
6. **Adventure mechanics**: variety (observation, waiting, rhythm, routing, choice, following), whether each is fun for its own sake, fairness, retry cost, accessibility of timing (the rhythm trial).
7. **Exploration**: whether the world feels inhabited and rewarding to walk; placement of interaction points; the reuse of layouts (past maps, Station).
8. **Cinematic presentation**: the tints, pulses and pans as drama; where a drawn animation is worth its cost; GBC limits; the quiet scenes.
9. **Rewards**: items, knowledge, access, Pokémon behavior, cosmetic; "natural, not padded".
10. **Overall enjoyment and restraint**: a play-through judgment of the whole, not the parts: what to merge, move, shorten or leave out.

## 3. Method

1. **Reading pass.** Read [`review/johto-v2-dialogue.md`](review/johto-v2-dialogue.md) (generated from the source; regenerate any time) as a script, then the original story's dialogue for tone comparison. Mark lines to keep, tighten, rewrite.
2. **Guided play-throughs.** Play the new game on the 4 MiB build in order, one stretch at a time (New Bark to Violet; Azalea to Goldenrod; and so on), with a short written reaction after each; the agent can stage saves at each
   stretch with `qa/gb/fixtures.py` and capture frames. A natural play-through log is also the open ledger item L9.
3. **Adventure table review.** For each adventure, answer five questions: is it discoverable, fun, memorable, in the right place, and worth its size? (The checkpoint table is the starting sheet.)
4. **Decision register.** The ten open decisions in the checkpoint plus any raised become a numbered register: options, a recommendation from the agent, the owner's choice, and the work it triggers.
5. **Refinement batches.** Small, reviewable changes (text, ordering, hints, rewards, merges), each with its incremental regression run and updated reading copy. No wide rewrites without sign-off.
6. **Finalization gate.** The owner declares the content final. Only then: comprehensive QA (static, map, battle, hardware, the full regression and the legacy campaign checks), including the hardware items for the owner's machine.

## 4. Materials ready

- [`johto-checkpoint.md`](johto-checkpoint.md): what exists, what is unfinished, limits, results, open decisions.
- [`review/johto-v2-dialogue.md`](review/johto-v2-dialogue.md): 258 text blocks of the new content in reading order (regenerate with `python3 utils/review/export_new_text.py > docs/review/johto-v2-dialogue.md`).
- `docs/slice*-screens/`: review frames for the cinematic and scene work.
- [`johto-expansion-proposal.md`](johto-expansion-proposal.md): the approved plan and creative direction to review *against*.
- The regression suite (`make qa-regression`, 70 tests) and the legacy checks, to run after every refinement batch.
- Not yet prepared (to be built with the owner's go-ahead, because they need choices): exports of the *existing* game's dialogue by area (Kanto, Orange Islands, the movies) in the same reading format; a pacing chart of badges against adventures; a discoverability map.

## 5. Proposed order of work (for the owner's agreement)

1. Owner reads the checkpoint and the reading copy; first impressions, the ten decisions marked.
2. A joint session on the decision register (voice, gating, notes, rewards, scale of the arcs).
3. Existing-game reading copies generated; the Kanto, Orange Islands and movie reviews done region by region, then the endgame, each ending in a short list of changes proposed.
4. A natural play-through of Johto with the agent staging saves and capturing frames; a second pass after refinements.
5. Refinement batches by agreed priority; incremental regression after each.
6. Content declared final; then the comprehensive QA cycle.
