# Story Atlas

The Story Atlas is an optional view of the existing regional Town Map. It shows learned story locations and distinguishes available, active, completed and reward-pending stories from the same data the game already uses. Phase 2 adds filters, shared-pin story lists and single-story focus. Phase 3 adds a story log with learned chapters, current hints and a way to jump to known pins.

## Controls

| Screen | Input | Action |
|---|---|---|
| Pokégear Map card or wall Town Map | Start | Open the Atlas in the current region. |
| Ordinary map | Select | Open the existing Quest Map. |
| Atlas | Left or Right | Cycle learned regions. Johto is always available. Kanto follows the first Fast Ship trip and the Orange Islands follow the Orange Ticket. The region the player is in is available. |
| Atlas | Up or Down | Move between visible pins in screen order. The selected pin has four corner dots. |
| Atlas | A | Open the selected pin's list of stories and their current states. |
| Pin list | Up, Down, A | Choose a story and focus the map on its known pins. B returns to the map. |
| Pin list | Select | Read the selected story's log. |
| Story log | Up or Down | Choose a learned chapter to see its state, location and current hint. |
| Story log | A | Focus the story and move the regional map cursor to the chapter's current pin. |
| Story log | B | Return to the same row in the pin list. |
| Atlas | Select | Open the filter menu. All stories restores the mixed view. Icon & state key opens the visual guide. |
| Atlas key | B or Select | Return to the filter menu. |
| Focused map | B | Clear the story focus and return to the current category. |
| Atlas map | B | Return to the ordinary map when no story is focused. |
| Anywhere in the Atlas | Start | Return to the ordinary map. |

Filters are Main story, Legendary tales, Celebi echoes, Ruins & Dragon, Team Rocket, Local adventures, Movie campaigns, and Cups & leagues. Story focus and the category filter stay active when switching regions. Each region starts on its first eligible pin. Reopening the Atlas resets it to All stories. The map restores the previous cursor and player marker on exit. Ordinary Fly selection remains on the native map.

## Story identities and predicates

The banked [story and site table](../data/events/story_atlas.asm) defines 37 stable identities and 47 landmark entries. Additional sites may share an identity. The red pin also follows the current Johto or Kanto main destination from the existing Field Book lead. The first matching rule at each site determines its state. Representative gates are listed below, with all exact rule names in the table.

| Icon and color | Identities | Progression and landmarks |
|---|---|---|
| Red flag | Johto, Kanto | The existing main lead points at its current destination. The first Elite Four win and Red's MysticTicket mark completion at Indigo Plateau and Mt. Silver. |
| Gold feather | Awakening of Johto, Tin Tower vigil | Elm's notes and the feather and vigil flags govern New Bark and Tin Tower. |
| Gold star | Entei, Raikou, Suicune, Tide Run | The beast story flags govern Burned Tower and Lake of Rage. Tide Run stages and the cache claim govern Whirl Islands. |
| Green leaf | Charcoal Seasons, Fire Night, Well Before the Well, First Scale | Each echo begins with its own discovered or entered flag. Present-day resolution and the relevant claims govern Ilex, Burned Tower, Slowpoke Well and Dragon's Den. |
| Amber rune | Secrets of Alph | Hale's introduction, the glyph, completed Archive and fossil claim govern the Ruins of Alph. |
| Dark-purple R | Radio Tower, Rocket Research Station, Lake of Rage outlet | The Radio Tower Card Key and its clearance govern Goldenrod. The station and outlet discoveries and outcomes govern Lake of Rage. The rescued Grimer pin waits for Lance's debrief. |
| Indigo dragon | Dragon Legacy | Trial of Breath opens the Dragon's Den pin. The festival closes the story and First Scale enables its unclaimed lesson. |
| Blue exclamation | Sprout Tower bells, Kurt's kiln, Goldenrod lost and found, Dance Theatre, Cherrygrove bottles, National Park cartographer, Olivine wreck, Mt. Mortar training | Each local lead uses its own discovery and first milestone. Completion and any outstanding gift, encounter or lesson have separate conditions. |
| Purple Unown eye | Spell of the Unown | Hale and the post-Red gate reveal Alph. Molly, Hale's rescue and the patch claim set the later states. |
| Purple music note | Celebi: Voice of the Forest | Time travel and the post-Red gate reveal the Marauder at Ilex. Defeating him directs the pin to Pallet and Sammy's reveal and prize are tracked separately. |
| Purple spiral | Mewtwo Strikes Back | Hale's rescue, the Marauder's defeat and a Cinnabar visit reveal the mansion. Reading the clone report reveals Cerulean Cave. The clone battle controls completion. |
| Purple bolt | The Power of One | The Orange Ticket and Shamouti visit reveal the keeper. The briefing reveals the untuned beacons and the three tuned beacons reveal the shrine. Restoration closes the story there. |
| Orange crown | Orange League | Shamouti opens the initial Crew leads. Valencia waits until the existing Ivy milestone. The Crew, Drake and the unclaimed prize govern Shamouti. |
| Orange trophy | Rising Star, Rental, Kimono, Dragon Masters, Whirl Cup, local World Championship | Existing area visits and tournament gates control availability. Win records and pending prize flags control completion and reward markers. |
| Orange crossed flags | Pallet Invitational | The existing Red, Orange League, movie and Whirl Cup prerequisites reveal Pallet. Its win event marks completion. |

Undiscovered sites are hidden. A thin outline highlights an active marker, a muted gray check indicates completion, and a diamond and bottom line mark a waiting reward. The inset top-right corner means multiple records visible under the current filter occupy the same tile. The tile displays the highest-priority state in this order: reward, active, available, complete. Art order breaks ties. The pin list shows each story's own state and combines duplicate records for the same story and tile. Acquiring a legendary does not stand in for completing its story or collecting a reward.

## Story logs and hints

The log opens at the chapter for the selected pin. Each story site has a caption and each progression rule can provide its own hint. The Johto and Kanto current-lead chapters reuse the live Quest Map caption. Actionable sites can be focused from the log in any learned region.

Completed milestones such as the Cinnabar flight log, tuned beacons and the Orange Crew remain readable in the log after their pins clear. The existing report gates the Cerulean Cave chapter. The keeper's briefing gates the beacon chapters, and the shrine return appears after all three beacons are tuned. Unclaimed rewards point to their current pickup or lesson. Local stories at a single landmark use one chapter with hints that change as their goals advance.

## Rendering and resource use

The overlay draws over the original Town Map geometry and uses the original landmark coordinates. It recolors terrain with three background palettes and groups category inks into the other five. The 15 8×8 silhouettes and their state variants occupy 92 tiles, or 1,472 bytes, in VRAM bank 1 at `$9000`. Phase 2 generates another 92 tiles at `$8800` while the LCD is off. Their corner dots show selection while retaining the original color and state glyphs. The Atlas uses zero OAM sprites.

The modal reuses the Quest Map region byte, the existing tile and attribute buffers and the normal palette restoration path. The filters and pin list use 49 bytes and the log uses seven more in the existing Pokégear WRAM union, beyond the Quest Map's lead list. The renderer and log share the same progression resolver. Chapter titles and hints are stored in banked ROM, with assembly checks for the six-row log and text widths. No save bits are allocated.

| Linked resource | Rewards `3a63118` | Phase 1 `65299c747` | Phase 2 `70e6bd84f` | Phase 3 |
|---|---:|---:|---:|---:|
| ROMX used | 2,161,030 B | 2,164,664 B | 2,166,600 B | 2,172,364 B (+5,764 B) |
| ROMX banks used | 132 | 133 | 133 | 133 |
| ROM0 free | 146 B | 146 B | 146 B | 146 B |
| WRAM0 free | 4 B | 4 B | 4 B | 4 B |
| WRAMX free | 3,028 B | 3,028 B | 3,028 B | 3,028 B |
| HRAM free | 5 B | 5 B | 5 B | 5 B |
| SRAM free across four banks | 535 B | 535 B | 535 B | 535 B |

The linked cartridge image remains 4 MiB MBC5.

## Validation

See the emulator scenes for [Johto](story-atlas/johto.png), [Kanto](story-atlas/kanto.png), [Orange Islands](story-atlas/orange.png) and the [icon key](story-atlas/key.png). The browsing examples show the [filter menu](story-atlas/filter-menu.png), [Team Rocket filter](story-atlas/rocket-filter.png), [shared Ruins of Alph pin](story-atlas/pin-stories.png) and the [focused Power of One map](story-atlas/power-of-one.png). The log examples show [Alph's pending reward](story-atlas/alph-journal.png) and [the beacon chapters](story-atlas/beacon-journal.png). These are captures from the running ROM at native resolution.

The [focused emulator test](../utils/anime_events/test_story_atlas.py) opens the maps through button input after continuing an existing save. Story gates are staged in WRAM. It checks hidden leads, all drawn states, pin priority, BG palette attributes, selection tiles, empty filters, shared pins, single-story focus and cross-region map jumps. It also checks chapter visibility before and after the clone report and keeper briefing, past chapters, evolving shipwreck hints, pending rewards, map restoration, the wall map, ordinary Fly and an unchanged cartridge save.

The Atlas and existing Quest Map play-throughs passed in PyBoy. The focused QA selections passed all three Adventure Album cases and the Field Book case. `make test` passed the debug and release builds, bank-call, SRAM layout, text width and palette checks, and direct ROM AI checks.

## Remaining scope

Completed pins use a common check. Local stories and cups share a category icon, while the four movies have distinct symbols. The World Championship pin tracks the local tournament. Linked-bracket leads remain available in the Quest Map. Adventure Album navigation is a later checkpoint. Original GBC display and color validation and the full milestone regression run remain open.
