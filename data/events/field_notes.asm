; Field Notes and the Rainbow Feather: the Field Book's pages for The Awakening of Johto.
; (engine/events/field_notes.asm has the routines; the flags are in constants/adventure_constants.asm)

MACRO field_note
	dw \1 ; adventure flag
	dw \2 ; text
ENDM

FieldNotesTable:
	field_note ADVF_NOTE_FIRST_LIGHT, FieldNoteFirstLight
	field_note ADVF_NOTE_FEATHER, FieldNoteFeather
	field_note ADVF_NOTE_LYRA_SAW, FieldNoteLyraSaw
	field_note ADVF_NOTE_JOURNAL, FieldNoteJournal
	field_note ADVF_NOTE_FEATHER_LIGHT, FieldNoteFeatherLight
	field_note ADVF_NOTE_ODD_BIRDS, FieldNoteOddBirds
	field_note ADVF_NOTE_OLD_TREE, FieldNoteOldTree
	field_note ADVF_NOTE_SHORE, FieldNoteShore
	field_note ADVF_NOTE_BELLS_SILENT, FieldNoteBellsSilent
	field_note ADVF_NOTE_BELLS_ORDER, FieldNoteBellsOrder
	field_note ADVF_NOTE_BELLS_RESTORED, FieldNoteBellsRestored
	field_note ADVF_NOTE_FEATHER_TOWER, FieldNoteFeatherTower
	field_note ADVF_NOTE_HALE, FieldNoteHale
	field_note ADVF_NOTE_HUM, FieldNoteHum
	field_note ADVF_NOTE_GLYPH, FieldNoteGlyph
	field_note ADVF_NOTE_ECHO1_WITNESSES, FieldNoteEcho1Witnesses
	field_note ADVF_NOTE_ECHO1_CLUES, FieldNoteEcho1Clues
	field_note ADVF_NOTE_ECHO1_NOW, FieldNoteEcho1Now
	field_note ADVF_NOTE_KURT_OVEN, FieldNoteKurtOven
	field_note ADVF_NOTE_KURT_AIR, FieldNoteKurtAir
	field_note ADVF_NOTE_KURT_FIXED, FieldNoteKurtFixed
	field_note ADVF_NOTE_WELL_ECHO, FieldNoteWellEcho
	field_note ADVF_NOTE_SAW_RAIKOU, FieldNoteSawRaikou
	field_note ADVF_NOTE_SAW_ENTEI, FieldNoteSawEntei
	field_note ADVF_NOTE_SAW_SUICUNE, FieldNoteSawSuicune
	field_note ADVF_NOTE_ECHO3_PEOPLE, FieldNoteEcho3People
	field_note ADVF_NOTE_ECHO3_SHAFT, FieldNoteEcho3Shaft
	field_note ADVF_NOTE_ECHO3_NOW, FieldNoteEcho3Now
	field_note ADVF_NOTE_ECHO2_SAGE, FieldNoteEcho2Sage
	field_note ADVF_NOTE_ECHO2_BOY, FieldNoteEcho2Boy
	field_note ADVF_NOTE_ECHO2_TRAINER, FieldNoteEcho2Trainer
	field_note ADVF_NOTE_ECHO2_NOW, FieldNoteEcho2Now
	field_note ADVF_NOTE_REC_SPROUT, FieldNoteRecSprout
	field_note ADVF_NOTE_REC_BURNED, FieldNoteRecBurned
	field_note ADVF_NOTE_REC_WELL, FieldNoteRecWell
	field_note ADVF_NOTE_REC_UNION, FieldNoteRecUnion
	field_note ADVF_NOTE_REC_ILEX, FieldNoteRecIlex
	field_note ADVF_NOTE_ALPH_READING, FieldNoteAlphReading
	field_note ADVF_NOTE_VIGIL, FieldNoteVigil
	field_note ADVF_NOTE_LOST_CLUES, FieldNoteLostClues
	field_note ADVF_NOTE_LOST_SOLVED, FieldNoteLostSolved
	field_note ADVF_NOTE_TIDES, FieldNoteTides
	field_note ADVF_NOTE_BEACON, FieldNoteBeacon
	field_note ADVF_NOTE_ANSWER, FieldNoteAnswer
	field_note ADVF_NOTE_SHADOW, FieldNoteShadow
	field_note ADVF_NOTE_REC_WHIRL, FieldNoteRecWhirl
	field_note ADVF_NOTE_HALL_DISTURBED, FieldNoteHallDisturbed
	field_note ADVF_NOTE_HALL_LEFT, FieldNoteHallLeft
	field_note ADVF_NOTE_HALL_LISTENED, FieldNoteHallListened
	field_note ADVF_NOTE_BREATH, FieldNoteBreath
	field_note ADVF_NOTE_EUSINE_PAGE, FieldNoteEusinePage
	field_note ADVF_NOTE_QUIET_WATER, FieldNoteQuietWater
	field_note ADVF_NOTE_EUSINE_MORNING, FieldNoteEusineMorning
	field_note ADVF_NOTE_TRACKS_RAIKOU, FieldNoteTracksRaikou
	field_note ADVF_NOTE_TRACKS_ENTEI, FieldNoteTracksEntei
	field_note ADVF_NOTE_TRACKS_SUICUNE, FieldNoteTracksSuicune
	field_note ADVF_NOTE_ENTEI_END, FieldNoteEnteiEnd
	field_note ADVF_NOTE_RAIKOU_END, FieldNoteRaikouEnd
	field_note ADVF_NOTE_STATION_FOUND, FieldNoteStationFound
	field_note ADVF_NOTE_STATION_TANKS, FieldNoteStationTanks
	field_note ADVF_NOTE_STATION_EXECS, FieldNoteStationExecs
	field_note ADVF_NOTE_STATION_RECORDS, FieldNoteStationRecords
	dw -1

FieldNoteFirstLight:
	text "First light."
	line "Route 29."

	para "A rainbow stood in"
	line "a clear sky."

	para "Then a shadow, far"
	line "too big for any"
	cont "bird, passed over."
	done

FieldNoteFeather:
	text "The feather."

	para "It fell where the"
	line "shadow passed."

	para "No bird I know"
	line "has one like it."
	cont "It has no single"
	cont "color."
	done

FieldNoteLyraSaw:
	text "Lyra saw it too."

	para "She says it was"
	line "“bird-shaped,"
	cont "mostly.”"

	para "She was looking at"
	line "the rainbow when"
	cont "it went over."
	done

FieldNoteJournal:
	text "Prof. Elm's"
	line "request."

	para "He asked for a"
	line "journal. Not"
	cont "answers: what I"
	cont "actually see."

	para "He says the best"
	line "questions come"
	cont "from small facts."
	done

FieldNoteFeatherLight:
	text "In the light."

	para "Held up to the"
	line "sky, the feather's"
	cont "colors move."

	para "They don't point"
	line "anywhere. They"
	cont "change with the"
	cont "light."
	done

FieldNoteOddBirds:
	text "Restless birds."
	line "Routes 29 to 30."

	para "Pidgey and Sentret"
	line "keep looking up."
	cont "They don't fight"
	cont "and don't feed."
	done

FieldNoteOldTree:
	text "The signpost."
	line "Route 30, night."

	para "Hoothoot roosted"
	line "on it. Every one"
	cont "faced east. All"
	cont "night."
	done

FieldNoteShore:
	text "The pond."
	line "Route 31, night."

	para "No wind, but the"
	line "water kept"
	cont "rippling the same"
	cont "way: to Violet."
	done

FieldNoteBellsSilent:
	text "Sprout Tower."
	line "The bells."

	para "Three bells hang"
	line "in the tower, one"
	cont "to a floor."

	para "None of them has"
	line "rung since the"
	cont "wind changed."
	done

FieldNoteBellsOrder:
	text "Sprout Tower."
	line "The order."

	para "The elder says the"
	line "tower's bells"
	cont "ring in the order"
	cont "the light climbs."
	done

FieldNoteBellsRestored:
	text "Sprout Tower."
	line "The chime."

	para "The three bells"
	line "rang together."
	cont "The whole tower"
	cont "answered."
	done

FieldNoteFeatherTower:
	text "Sprout Tower,"
	line "morning light."

	para "Under the feather"
	line "the painting"
	cont "shows a second"
	cont "line of writing."
	done

FieldNotesNone:
	text "Nothing in my"
	line "notes yet."

	para "Elm says it's"
	line "the small things."
	done

FieldBookFieldNotes:
	advatleast ADVC_FEATHER, 1
	iffalsefwd .Notes
	loadmenu .TopMenu
	verticalmenu
	closewindow
	ifequalfwd 2, FieldBookFeather
	ifnotequal 1, .Close
.Notes:
	callasm FieldNotesBegin
	iffalse_jumpopenedtext FieldNotesNone
.Show:
	callasm FieldNotesNext
	repeattext
	loadmenu .NextMenu
	verticalmenu
	closewindow
	ifequal 1, .Show
.Close:
	endtext

.TopMenu:
	db MENU_BACKUP_TILES
	menu_coords 0, 0, 17, 7
	dw .TopChoices
	db 1
.TopChoices:
	db STATICMENU_CURSOR
	db 2
	db "Notes@"
	db "Rainbow Feather@"

.NextMenu:
	db MENU_BACKUP_TILES
	menu_coords 0, 0, 12, 7
	dw .NextChoices
	db 1
.NextChoices:
	db STATICMENU_CURSOR
	db 2
	db "Next note@"
	db "Close@"

FieldBookFeather:
	callasm RainbowFeatherLook
	closetext
	ifequalfwd FEATHER_LOOK_SAME, .Same
	ifequalfwd FEATHER_LOOK_INDOORS, .Indoors
	ifequalfwd FEATHER_LOOK_MORNING, .Morning
	ifequalfwd FEATHER_LOOK_DAY, .Day
	ifequalfwd FEATHER_LOOK_NIGHT, .Night
	ifequalfwd FEATHER_LOOK_RAIN, .Rain
	; a storm
	scene_begin
	scene_pulse TINT_PURPLE
	scene_flash 1
	showtext FeatherStormText
	scene_end
	sjumpfwd .Noted
.Rain:
	scene_begin
	scene_pulse TINT_BLUE
	showtext FeatherRainText
	scene_end
	sjumpfwd .Noted
.Morning:
	scene_begin
	scene_pulse TINT_GOLD
	showtext FeatherMorningText
	scene_end
	sjumpfwd .Noted
.Day:
	scene_begin
	scene_pulse TINT_WHITE
	showtext FeatherDayText
	scene_end
	sjumpfwd .Noted
.Night:
	scene_begin
	scene_pulse TINT_BLUE
	showtext FeatherNightText
	scene_end
	sjumpfwd .Noted
.Indoors:
	jumptext FeatherIndoorsText
.Same:
	jumptext FeatherSameText
.Noted:
	; the first time the feather shows anything outdoors, it goes in the notes
	advflagset ADVF_FEATHER_LIGHT
	advflagset ADVF_NOTE_FEATHER_LIGHT
	end

FeatherSameText:
	text "The light hasn't"
	line "changed since you"
	cont "last looked. The"
	cont "colors are the"
	cont "same."
	done

FeatherIndoorsText:
	text "Indoors, the"
	line "feather only holds"
	cont "the dull glow of"
	cont "the room."
	done

FeatherMorningText:
	text "In the morning"
	line "light the colors"
	cont "climb, red to"
	cont "violet, like a"
	cont "slow breath."
	done

FeatherDayText:
	text "In the open day"
	line "the feather is"
	cont "almost plain. One"
	cont "edge keeps a pale"
	cont "blue."
	done

FeatherNightText:
	text "At night it gives"
	line "back a little"
	cont "light of its own,"
	cont "steady and cool."
	done

FeatherRainText:
	text "In the rain the"
	line "colors scatter"
	cont "into a faint arc,"
	cont "then pull back"
	cont "together."
	done

FeatherStormText:
	text "In the storm the"
	line "feather hums."
	cont "Every color"
	cont "flickers at once."
	done

FieldNoteHale:
	text "Ruins of Alph."
	line "Prof. Hale."

	para "He studies the"
	line "Unown. His girl,"
	cont "Molly, says they"
	cont "whisper."

	para "He asked: does it"
	line "hum at night? Is"
	cont "there writing"
	cont "scratched on a"
	cont "wall?"
	done

FieldNoteHum:
	text "The ruins hum."
	line "Night, outside."

	para "A low sound, from"
	line "no one place."
	cont "It rose when I"
	cont "stopped moving."
	done

FieldNoteGlyph:
	text "The entrance"
	line "chamber wall."

	para "Scratches, then"
	line "letters, floating"
	cont "off the stone."

	para "They're not any"
	line "word I know. They"
	cont "hold still when I"
	cont "look straight at"
	cont "them."
	done

FieldNoteEcho1Witnesses:
	text "Ilex, long ago."
	line "Three accounts."

	para "The keeper: the"
	line "bell rang and all"
	cont "stopped. The"
	cont "child: it rang,"
	cont "low, once."
	cont "The burner: it"
	cont "never rang."
	done

FieldNoteEcho1Clues:
	text "Ilex, long ago."
	line "The glade."

	para "The bell's clapper"
	line "was muffled. The"
	cont "kiln door was"
	cont "propped open. Ash"
	cont "was carried to the"
	cont "shrine."

	para "Not one account is"
	line "wholly right."
	done

FieldNoteEcho1Now:
	text "Ilex, now."
	line "The shrine's bell."

	para "It still hangs at"
	line "the shrine's foot,"
	cont "gone grey, the"
	cont "clapper wrapped in"
	cont "old cloth."
	done

FieldNoteKurtOven:
	text "Azalea. Kurt's"
	line "workshop."

	para "The oven's flame"
	line "burns pale and"
	cont "cold. The char in"
	cont "the grate is grey."
	cont "Its flue wheel is"
	cont "turned shut."
	done

FieldNoteKurtAir:
	text "Ilex, the charcoal"
	line "pit."

	para "Its door is held"
	line "open with a stick."
	cont "The char inside is"
	cont "black and fine."

	para "A fire that works"
	line "is given air."
	done

FieldNoteKurtFixed:
	text "Azalea. Kurt's"
	line "oven."

	para "With its flue"
	line "propped open the"
	cont "flame turned gold"
	cont "and roared."

	para "Kurt says his old"
	line "teachers in Ilex"
	cont "taught him that,"
	cont "and he forgot."
	done

FieldNoteWellEcho:
	text "Slowpoke Well."
	line "The lowest water."

	para "A drip returns as"
	line "an echo after the"
	cont "sound has stopped."

	para "The shaft is long"
	line "and the walls are"
	cont "smooth. Nothing"
	cont "stranger than"
	cont "stone and water."
	done

FieldNoteSawRaikou:
	text "Raikou, in the"
	line "storm."

	para "A flash, a long"
	line "yellow and violet"
	cont "body, and every"
	cont "Electric-type near"
	cont "me humming."

	para "It was gone before"
	line "the thunder came."
	done

FieldNoteSawEntei:
	text "Entei, at night."

	para "A shape the color"
	line "of embers at the"
	cont "field's edge. The"
	cont "ground steamed."

	para "When it left, the"
	line "grass stayed warm."
	done

FieldNoteSawSuicune:
	text "Suicune, at dawn."

	para "The water near me"
	line "ran clear to the"
	cont "bottom, and"
	cont "something pale and"
	cont "blue crossed it"
	cont "without a ripple."
	done

FieldNoteEcho3People:
	text "The Well, then."
	line "Three people."

	para "The keeper: the"
	line "spring failed in a"
	cont "drought."

	para "The digger: six"
	line "winters to dig"
	cont "down to the water."

	para "The child: the"
	line "Slowpoke came for"
	cont "water left at the"
	cont "lip."
	done

FieldNoteEcho3Shaft:
	text "The Well, then."
	line "The shaft."

	para "A pebble dropped"
	line "down it comes back"
	cont "late, from far"
	cont "below."

	para "The diggers meant"
	line "it so, to know the"
	cont "water was still"
	cont "there."
	done

FieldNoteEcho3Now:
	text "The Well, now."
	line "The stone lip."

	para "Worn smooth by"
	line "hands that left"
	cont "water here for"
	cont "generations."

	para "The echo is the"
	line "diggers' signal."
	done

FieldNoteEcho2Sage:
	text "The fire night."
	line "The sage's view."

	para "Lightning struck a"
	line "beam of the tower."
	cont "The fire climbed"
	cont "from the roof."
	done

FieldNoteEcho2Boy:
	text "The fire night."
	line "The boy's view."

	para "A lantern was"
	line "left by a window"
	cont "and tipped. The"
	cont "fire started low."
	done

FieldNoteEcho2Trainer:
	text "The fire night."
	line "The trainer's view."

	para "Rain put out the"
	line "fire. Three shapes"
	cont "left the ashes and"
	cont "ran into the"
	cont "storm."
	done

FieldNoteEcho2Now:
	text "The tower, now."
	line "A scorched beam."

	para "The burn climbs"
	line "the wall, then"
	cont "bends toward the"
	cont "beam."

	para "No one account"
	line "explains both."
	done

FieldNoteRecSprout:
	text "Record: Sprout"
	line "Tower, at night."

	para "A tower keeper:"
	line "we are the quiet"
	cont "between two bell"
	cont "strokes."
	done

FieldNoteRecBurned:
	text "Record: Burned"
	line "Tower, below."

	para "A watcher in the"
	line "fire: we are what"
	cont "is left when a"
	cont "thing is burned."
	done

FieldNoteRecWell:
	text "Record: the Well,"
	line "the lowest water."

	para "A digger: we are"
	line "the echo. We come"
	cont "back after the"
	cont "sound is gone."
	done

FieldNoteRecUnion:
	text "Record: Union"
	line "Cave, lower floor."

	para "A traveler: we are"
	line "a road between two"
	cont "places that never"
	cont "meet."
	done

FieldNoteRecIlex:
	text "Record: Ilex"
	line "Forest, at dawn."

	para "A forest keeper:"
	line "we are the names"
	cont "the forest has for"
	cont "its own things."
	done

FieldNoteAlphReading:
	text "Hale and I put the"
	line "records side by"
	cont "side."

	para "No two agree on"
	line "what Unown are."
	cont "I wrote down which"
	cont "reading I trust."
	done

FieldNoteVigil:
	text "Tin Tower, dawn."

	para "After rain, I held"
	line "the feather up at"
	cont "the top of the"
	cont "tower and waited."

	para "Something vast"
	line "crossed the light."
	cont "It did not explain"
	cont "itself."
	done

FieldNoteLostClues:
	text "Goldenrod, lost"
	line "and found."

	para "Things go missing:"
	line "gloves, scarves,"
	cont "umbrellas. Each"
	cont "has a corner"
	cont "bitten off,"
	cont "neatly."
	done

FieldNoteLostSolved:
	text "Goldenrod, solved."

	para "A Meowth had made"
	line "a nest of lost"
	cont "scarves under the"
	cont "station's trolley."

	para "It only ever took"
	line "what was left"
	cont "behind."
	done

FieldNoteTides:
	text "Cianwood lookout."
	line "The tides."

	para "Low from five to"
	line "eight, high near"
	cont "noon, twice a day."
	cont "The sea routes"
	cont "follow it."
	done

FieldNoteBeacon:
	text "Olivine tower."

	para "Three mirrors, one"
	line "on each floor. The"
	cont "light only climbs"
	cont "if each is right"
	cont "after the last."

	para "Sky, sea, lamp."
	done

FieldNoteAnswer:
	text "Olivine tower,"
	line "at night."

	para "Three small"
	line "lights, far out"
	cont "beyond the harbor,"
	cont "answered the beam."
	done

FieldNoteShadow:
	text "Cianwood lookout,"
	line "at night."

	para "Under the water,"
	line "a long shadow that"
	cont "is not a ship,"
	cont "moving with the"
	cont "tide."
	done

FieldNoteRecWhirl:
	text "Record: the tide"
	line "cave, Whirlpools."

	para "A sailor: we are"
	line "the current. We"
	cont "carry what is"
	cont "dropped far from"
	cont "where it began."
	done

FieldNoteHallDisturbed:
	text "The sealed hall."

	para "I disturbed the"
	line "water. Something"
	cont "vast rose, looked,"
	cont "and left. The"
	cont "pool is empty now."
	done

FieldNoteHallLeft:
	text "The sealed hall."

	para "I left the water"
	line "alone and went"
	cont "home. It is still"
	cont "there, sleeping."
	done

FieldNoteHallListened:
	text "The sealed hall."

	para "I stood still. A"
	line "slow breath came"
	cont "from far below, in"
	cont "step with tide."
	done

FieldNoteBreath:
	text "Dragon's Den, the"
	line "lake. Trial of"
	cont "Breath."

	para "The water gave a"
	line "slow pattern, and"
	cont "I answered it with"
	cont "my own hands. It"
	cont "is about listening"
	cont "and not force."
	done

FieldNoteEusinePage:
	text "A page of Eusine's"
	line "notebook, sent on"
	cont "by Elm."

	para "I chased it for"
	line "years. It never"
	cont "came. It only came"
	cont "on the mornings I"
	cont "stopped."
	done

FieldNoteQuietWater:
	text "A lake, at dawn."

	para "I stood still."
	line "The water went"
	cont "clear to the"
	cont "bottom, and I did"
	cont "nothing at all."
	done

FieldNoteEusineMorning:
	text "Eusine would know"
	line "this morning."

	para "He taught me, by"
	line "his page, that"
	cont "some things come"
	cont "only to those who"
	cont "stop."
	done

FieldNoteTracksRaikou:
	text "Reading tracks:"
	line "Raikou."

	para "Grass combed flat"
	line "in long streaks,"
	cont "a split tree, and"
	cont "static in the air."
	cont "Light, fast, and"
	cont "high."
	done

FieldNoteTracksEntei:
	text "Reading tracks:"
	line "Entei."

	para "Wide, deep paw"
	line "prints with the"
	cont "edges scorched."
	cont "Heavy, and warm"
	cont "long after it has"
	cont "passed."
	done

FieldNoteTracksSuicune:
	text "Reading tracks:"
	line "Suicune."

	para "A line of clear,"
	line "wet prints that do"
	cont "not dry, even on"
	cont "dry ground."
	done

FieldNoteEnteiEnd:
	text "Entei's place."

	para "I followed its"
	line "tracks road to"
	cont "road. They ended"
	cont "in the Burned"
	cont "Tower's warm ash."

	para "It runs back to"
	line "where it was made."
	done

FieldNoteRaikouEnd:
	text "Raikou's ledger."

	para "Strike on strike,"
	line "on road after"
	cont "road, and every"
	cont "line met"
	cont "in the Burned"
	cont "Tower's lower hall,"
	cont "fused to glass."
	done

FieldNoteStationFound:
	text "Behind the Lake of"
	line "Rage."

	para "Under the storm's"
	line "static a rock face"
	cont "opened. A hidden"
	cont "Rocket station:"
	cont "the Gyarados"
	cont "experiments."
	done

FieldNoteStationTanks:
	text "The Station's tanks"
	line "held Pokemon made"
	cont "to evolve, in"
	cont "distress. Not all"
	cont "disturbance in"
	cont "Johto is nature's."
	done

FieldNoteStationExecs:
	text "The executives, by"
	line "what they left:"

	para "Archer, a loyal"
	line "man's neat desk."
	cont "Ariana, a cold"
	cont "schedule. Proton,"
	cont "loud boasts."
	cont "Petrel, costumes."
	done

FieldNoteStationRecords:
	text "The Station's"
	line "records."

	para "Their pages tie"
	line "forced evolution"
	cont "to the Cinnabar"
	cont "cloning work. What"
	cont "I did with them"
	cont "is on me."
	done
