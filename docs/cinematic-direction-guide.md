# Cinematic direction guide

How to direct a scene in Link Edition on an original Game Boy Color. It is creative guidance drawn from what the engine can do and from rendered evidence
(the [Phase 2 reviews](cine-evidence/reviews/README.md) and the Phase 3 restorations). It is **not a checklist**: a scene that breaks a guideline on purpose is
fine if it earns it. The owner directs the artistic vision; where this guide says "prefer", the owner's decision overrides it.

The measure of a scene is what a player feels, so every principle here ends in something to look at in the rendered scene. Use `python3 -m qa.cine launch ID --full`
and watch `video.mp4` with the sound on before changing anything, and again after.

## 1. What the engine gives you

| Need | Use | Cost |
|---|---|---|
| A character comes on or goes off | `scene_enter OBJ, DIR` (walks in), `applymovement` with `run_step_*` / `step_*` / `fast_step_*`, `turnobject`, `disappear` only off screen | movement bytes, no sprites |
| Acting | `showemote EMOTE_SHOCK / QUESTION / HAPPY / SAD / HEART / BOLT / SLEEP`, `turnobject`, `turn_head_*`, `step_sleep_*` (a held beat), a bump or shake (`step_bump`, `step_shake`) | one 16x16 emote sprite at a time |
| Pokémon alongside people | the follower (put away by `scene_pan` and `follow`), `scene_clone OBJ, n` (a map object that looks like a party Pokémon), `cry` | one to four OAM sprites per Pokémon |
| Reveal | `scene_shadow OBJ` then `scene_unshadow OBJ` (one character black, then in colour), `scene_silhouette` (everyone black) | palette only |
| Light | `scene_tint TINT_*` (a fade halfway to a colour in 8 frames; two tints compound), `scene_pulse`, `scene_flash n`, `scene_restore` (fast), `scene_end` (fade back) | palette only: no OAM, VRAM or sprites |
| Weather | `scene_weather OW_WEATHER_*` (rain, thunderstorm, snow, sandstorm, cherry blossoms) | weather particles are OAM sprites: about 20 in a thunderstorm |
| Camera | `scene_pan DIR, n` and `scene_pan_back` (the player is hidden and walked; 1 to 15 steps; about 33 frames a tile) | the follower is put away, the player is not visible |
| Title | `scene_title` | one line, 18 characters |
| Shake and sound | `earthquake n`, `playsound`, `cry`, `musicfadeout`, `playmusic`, `waitsfx` | none in OAM |

Limits to design around: **40 OAM sprites and 10 per scanline**; a thunderstorm uses about 20 of the 40; every `scene_*` palette change touches all eight BG palettes
and the object palettes; there are no sky tiles on the overworld (a "sky" is the ground seen from above); the text box covers the bottom of the screen (rows
12 to 17); Flash & Shake off removes `scene_flash`, `scene_pulse` and the shake, so a beat must not depend on them alone.

## 2. Character acting

* **A character who matters arrives and leaves by moving.** Appearing in place or vanishing in place (the 2.0 bottle scene, Lyra at frames 425 and 978) reads as a
  cut, not a character. Prefer `scene_enter` or a run in from the screen's edge, and `applymovement` out. Vanish in place only when the story says so (a
  legendary dissolving, a teleport) and say it with an effect.
* **A reaction before a line.** An emote (`!`, `?`, a heart) or a turn of the head, then the text. People notice, then speak.
* **Facing is meaning.** Turn toward what a character looks at; turn to the player to speak; restore the player's facing after any camera work (`scene_pan_back` does).
* **A pause is acting.** A held half second (`pause 20` to `pause 40`) after a shock or before a reply lets the beat land. Dead air is a still picture with nothing
  at stake; a held beat has a reason you can name.
* **Movement has an intention.** Run when excited, step when thoughtful, walk away when sad. Do not add movement for its own sake: if removing a move changes
  nothing the player feels, remove it.
* **Pokémon act too.** A cry when it appears, a turn, a hop (a bump or shake); the follower belongs in a scene about the player and their partner unless it is
  put away for a reason. Keep each character's established personality: Lyra is eager and teasing, Lawrence is grave, Melody is gentle.

## 3. Camera direction

* **Establish, then close in.** Show where we are before the event; the first shot of a scene should answer "where" and "who" in a glance.
* **A camera move needs a subject.** Pan toward something, or to reveal something. A pan that crosses empty ground for ten seconds is a transition, not a shot.
  The Route 29 dawn's 18.4 s pan was measured with the player and Lyra off screen, no text and no sound for the whole of it.
* **Keep the subject in the middle two thirds** while it matters; the text box takes the bottom third. Put the reveal in the upper half, where the box will not cover it.
* **Do not repeat a move** unless the repetition is the point (two passes of the same flight read as a repeat, not a build).
* **Continuity.** Return the camera, the facing, the follower, the palettes and the music to where the scene found them, unless the story changed them.

## 4. Lighting and atmosphere

* **Light carries emotion for free.** A tint is a few script bytes and no sprites. Use colour with meaning (`TINT_GOLD` sunrise and Ho-Oh, `TINT_BLUE` sea and Lugia,
  `TINT_RED` fire, `TINT_PURPLE` psychic power, `TINT_GREEN` Celebi, `TINT_DARK` night and storms, `TINT_WHITE` memory and mist).
* **Ease, do not switch.** A step of more than about 20 brightness in one frame is a cut. Fade between moods. Passing through full daylight on the way from one dark
  mood to another (the 1.4 s of bright daylight with rain in the Shamouti storm) breaks the mood.
* **Silhouette before reveal.** A black shape builds anticipation; the colour reveal is the payoff and needs a moment in which nothing else competes with it.
* **Legendaries change their surroundings.** Tint the world to the legend's colour while it is present, and return the light slowly after it leaves.
* **Time of day.** A dawn should look like a dawn: warm, low, a little darker than day. Measure it (the 2.0 dawn was 81% of daylight brightness, with no warm colour except the rainbow).
* **Weather is part of the picture and part of the budget.** Raise it over time, not at once; clear it on a beat the player can feel.

## 5. Audio direction

* **Sound is half of a reveal.** The cry arrives with the shape, not before or after; `cry` plus `waitsfx` keeps the picture and the sound together.
* **Silence is a choice.** Fade the music down (`musicfadeout`) for a hush, and bring something back for the payoff. Accidental silence (the 18.4 s of the 2.0 dawn pan,
  where nothing restarts the music before `scene_end`) feels like a missing track, not a hush.
* **Mark meaningful actions** with one existing sound effect: an arrival, a flash, a footstep for a run. Not every action.
* **Music tells the scene where it is.** A new track for the climax; the map's music comes back at `scene_end`. Check that a track change lands on a picture change.
* **Check sound in the capture**: `--audio` records both emulators; compare loudness against the beats in the report.

## 6. Storytelling

* **Show it, then say it.** If something happens, let the player see it before the text explains it. The text can be shorter when the picture carries the event.
* **Anticipation before a reveal.** A sound, a shadow, a character looking up, then the thing.
* **Each major encounter gets one memorable image** and its own palette and music identity; do not reuse the same recipe (tint, flash, silhouette, text) for every scene.
* **Pace for a handheld.** A scene the player will see once must hold attention without being skipped; text speed is the player's, motion is yours. Let motion carry the long
  stretches and keep dialogue boxes short.
* **Preserve the story.** A restoration changes how a scene is shown, not what happens or what flags it sets. Check the end state (flags, positions, music, follower).

## 7. Hardware discipline

* Budget per scene: sprites at most 40 (leave headroom for the follower, weather and emotes), at most 10 per scanline; **check on SameBoy**, which applies the scanline limit exactly.
* Prefer **palette effects, tile animation on the background and careful actor placement** over more sprites. Reuse a sprite (`scene_clone`, an existing `MON_ICON`) before adding one.
* Weather density is the largest single cost in a storm; raising it late and clearing it early frees sprites for the climax.
* Never remove a scene's content to save space or sprites without the owner's approval: change when and how it is drawn first.

## 8. Reviewing a scene

1. `launch ID --full`; watch `video.mp4`; read `ai/timeline.md` and the contact sheets.
2. Write what you *felt* first (separate from numbers), then measure: pacing, composition, choreography, atmosphere (`report.md`).
3. Technical findings and artistic observations stay in separate lists; proposals are labelled as proposals; the owner's decisions are recorded as decisions.
4. After a change: `compare BEFORE AFTER`, read the aligned beats, the light and audio tables, then watch both. Revise or revert what did not work.


## 9. In-world first (Phase 2 owner direction)

Prefer cinematics in the live map with the player and actors visible. Keep the full-screen engine (`scene_sky`) for ceremonies, endings, visions and distant
events. Reusable pieces: `scene_flight` (sprite-overlay airborne actor from existing follower art, synchronized ground shadow, sparkle trail, falling
object, BG-tile effect, borrowed sprite palettes, a daily flag for aftermath). The techniques, their costs and applications (Lugia and others): `docs/cinematic-phase2-ho-oh.md` sections 7, 8 and 10.


## 10. Legendary passes (Phase 2 Batch 2)

A creature crossing the live map costs a data-driven pass (`scene_flyby`, `engine/events/flyby.asm`, `utils/cinematic/make_flybys.py`): own palettes, shadow, element particles and sounds, a movement profile by waypoints.
A large existing map object can be the creature and the pass only its effects. Water can be made temporarily (`ShamoutiPool`). Rain shares the sprite budget: stop it while a pass plays. See
`docs/cinematic-phase2-power-of-one.md` sections 3, 4 and 7.
