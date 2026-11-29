; Field Notes and the Adventure Album: the Field Book's journal for The Awakening of Johto.
; (engine/events/field_notes.asm has the routines; the flags are in constants/adventure_constants.asm)
; A note shows once its flag is set. Notes are grouped into one page per adventure (ALBUM_*): the first
; known note of a page is preceded by the page's header (AdvAlbumPages): a hint while the adventure is open,
; its conclusion once the page's flag is set.

MACRO field_note
	dw \1 ; adventure flag
	dw \2 ; text
	db \3 ; page (ALBUM_*)
ENDM

FieldNotesTable:
	field_note ADVF_NOTE_FIRST_LIGHT, FieldNoteFirstLight, ADVALBUM_FEATHER
	field_note ADVF_NOTE_FEATHER, FieldNoteFeather, ADVALBUM_FEATHER
	field_note ADVF_NOTE_LYRA_SAW, FieldNoteLyraSaw, ADVALBUM_FEATHER
	field_note ADVF_NOTE_JOURNAL, FieldNoteJournal, ADVALBUM_FEATHER
	field_note ADVF_NOTE_FEATHER_LIGHT, FieldNoteFeatherLight, ADVALBUM_FEATHER
	field_note ADVF_NOTE_ODD_BIRDS, FieldNoteOddBirds, ADVALBUM_FEATHER
	field_note ADVF_NOTE_OLD_TREE, FieldNoteOldTree, ADVALBUM_FEATHER
	field_note ADVF_NOTE_SHORE, FieldNoteShore, ADVALBUM_FEATHER
	field_note ADVF_NOTE_BELLS_SILENT, FieldNoteBellsSilent, ADVALBUM_BELLS
	field_note ADVF_NOTE_BELLS_ORDER, FieldNoteBellsOrder, ADVALBUM_BELLS
	field_note ADVF_NOTE_FEATHER_TOWER, FieldNoteFeatherTower, ADVALBUM_BELLS
	field_note ADVF_NOTE_BELLS_RESTORED, FieldNoteBellsRestored, ADVALBUM_BELLS
	field_note ADVF_NOTE_HALE, FieldNoteHale, ADVALBUM_ALPH
	field_note ADVF_NOTE_HUM, FieldNoteHum, ADVALBUM_ALPH
	field_note ADVF_NOTE_GLYPH, FieldNoteGlyph, ADVALBUM_ALPH
	field_note ADVF_NOTE_REC_SPROUT, FieldNoteRecSprout, ADVALBUM_ALPH
	field_note ADVF_NOTE_REC_BURNED, FieldNoteRecBurned, ADVALBUM_ALPH
	field_note ADVF_NOTE_REC_WELL, FieldNoteRecWell, ADVALBUM_ALPH
	field_note ADVF_NOTE_REC_UNION, FieldNoteRecUnion, ADVALBUM_ALPH
	field_note ADVF_NOTE_REC_ILEX, FieldNoteRecIlex, ADVALBUM_ALPH
	field_note ADVF_NOTE_REC_WHIRL, FieldNoteRecWhirl, ADVALBUM_ALPH
	field_note ADVF_NOTE_ALPH_READING, FieldNoteAlphReading, ADVALBUM_ALPH
	field_note ADVF_NOTE_DECODED, FieldNoteDecoded, ADVALBUM_ALPH
	field_note ADVF_NOTE_ARCHIVE, FieldNoteArchive, ADVALBUM_ALPH
	field_note ADVF_NOTE_WELL_ECHO, FieldNoteWellEcho, ADVALBUM_ECHOES
	field_note ADVF_NOTE_ECHO1_WITNESSES, FieldNoteEcho1Witnesses, ADVALBUM_ECHOES
	field_note ADVF_NOTE_ECHO1_CLUES, FieldNoteEcho1Clues, ADVALBUM_ECHOES
	field_note ADVF_NOTE_ECHO1_WORK, FieldNoteEcho1Work, ADVALBUM_ECHOES
	field_note ADVF_NOTE_ECHO1_NOW, FieldNoteEcho1Now, ADVALBUM_ECHOES
	field_note ADVF_NOTE_ECHO3_DIG, FieldNoteEcho3Dig, ADVALBUM_ECHOES
	field_note ADVF_NOTE_ECHO3_PEOPLE, FieldNoteEcho3People, ADVALBUM_ECHOES
	field_note ADVF_NOTE_ECHO3_SHAFT, FieldNoteEcho3Shaft, ADVALBUM_ECHOES
	field_note ADVF_NOTE_ECHO3_NOW, FieldNoteEcho3Now, ADVALBUM_ECHOES
	field_note ADVF_NOTE_ECHO2_RESCUE, FieldNoteEcho2Rescue, ADVALBUM_ECHOES
	field_note ADVF_NOTE_ECHO2_SAGE, FieldNoteEcho2Sage, ADVALBUM_ECHOES
	field_note ADVF_NOTE_ECHO2_BOY, FieldNoteEcho2Boy, ADVALBUM_ECHOES
	field_note ADVF_NOTE_ECHO2_TRAINER, FieldNoteEcho2Trainer, ADVALBUM_ECHOES
	field_note ADVF_NOTE_ECHO2_NOW, FieldNoteEcho2Now, ADVALBUM_ECHOES
	field_note ADVF_NOTE_ECHO4_RITE, FieldNoteEcho4Rite, ADVALBUM_ECHOES
	field_note ADVF_NOTE_ECHO4_NOW, FieldNoteEcho4Now, ADVALBUM_ECHOES
	field_note ADVF_NOTE_KURT_OVEN, FieldNoteKurtOven, ADVALBUM_KURT
	field_note ADVF_NOTE_KURT_AIR, FieldNoteKurtAir, ADVALBUM_KURT
	field_note ADVF_NOTE_KURT_FIXED, FieldNoteKurtFixed, ADVALBUM_KURT
	field_note ADVF_NOTE_SMOKE, FieldNoteSmoke, ADVALBUM_KURT
	field_note ADVF_NOTE_RING, FieldNoteRing, ADVALBUM_KURT
	field_note ADVF_NOTE_LOST_CLUES, FieldNoteLostClues, ADVALBUM_LOST
	field_note ADVF_NOTE_LOST_SOLVED, FieldNoteLostSolved, ADVALBUM_LOST
	field_note ADVF_NOTE_SAW_RAIKOU, FieldNoteSawRaikou, ADVALBUM_BEASTS
	field_note ADVF_NOTE_SAW_ENTEI, FieldNoteSawEntei, ADVALBUM_BEASTS
	field_note ADVF_NOTE_SAW_SUICUNE, FieldNoteSawSuicune, ADVALBUM_BEASTS
	field_note ADVF_NOTE_TRACKS_RAIKOU, FieldNoteTracksRaikou, ADVALBUM_BEASTS
	field_note ADVF_NOTE_TRACKS_ENTEI, FieldNoteTracksEntei, ADVALBUM_BEASTS
	field_note ADVF_NOTE_TRACKS_SUICUNE, FieldNoteTracksSuicune, ADVALBUM_BEASTS
	field_note ADVF_NOTE_ENTEI_END, FieldNoteEnteiEnd, ADVALBUM_BEASTS
	field_note ADVF_NOTE_RAIKOU_END, FieldNoteRaikouEnd, ADVALBUM_BEASTS
	field_note ADVF_NOTE_EMBER_HOLLOW, FieldNoteEmberHollow, ADVALBUM_BEASTS
	field_note ADVF_NOTE_EMBER_ENTEI, FieldNoteEmberEntei, ADVALBUM_BEASTS
	field_note ADVF_NOTE_STORM_HOLLOW, FieldNoteStormHollow, ADVALBUM_BEASTS
	field_note ADVF_NOTE_STORM_RAIKOU, FieldNoteStormRaikou, ADVALBUM_BEASTS
	field_note ADVF_NOTE_COVE, FieldNoteCove, ADVALBUM_BEASTS
	field_note ADVF_NOTE_COVE_DRINK, FieldNoteCoveDrink, ADVALBUM_BEASTS
	field_note ADVF_NOTE_EUSINE_COVE, FieldNoteEusineCove, ADVALBUM_BEASTS
	field_note ADVF_NOTE_EUSINE_PAGE, FieldNoteEusinePage, ADVALBUM_BEASTS
	field_note ADVF_NOTE_QUIET_WATER, FieldNoteQuietWater, ADVALBUM_BEASTS
	field_note ADVF_NOTE_EUSINE_MORNING, FieldNoteEusineMorning, ADVALBUM_BEASTS
	field_note ADVF_NOTE_VIGIL, FieldNoteVigil, ADVALBUM_VIGIL
	field_note ADVF_NOTE_TIDES, FieldNoteTides, ADVALBUM_SEA
	field_note ADVF_NOTE_BEACON, FieldNoteBeacon, ADVALBUM_SEA
	field_note ADVF_NOTE_ANSWER, FieldNoteAnswer, ADVALBUM_SEA
	field_note ADVF_NOTE_SHADOW, FieldNoteShadow, ADVALBUM_SEA
	field_note ADVF_NOTE_HALL_DISTURBED, FieldNoteHallDisturbed, ADVALBUM_SEA
	field_note ADVF_NOTE_HALL_LEFT, FieldNoteHallLeft, ADVALBUM_SEA
	field_note ADVF_NOTE_HALL_LISTENED, FieldNoteHallListened, ADVALBUM_SEA
	field_note ADVF_NOTE_TIDE_RUN, FieldNoteTideRun, ADVALBUM_SEA
	field_note ADVF_NOTE_STUDENTS, FieldNoteStudents, ADVALBUM_SEA
	field_note ADVF_NOTE_LUGIA_PASSES, FieldNoteLugiaPasses, ADVALBUM_SEA
	field_note ADVF_NOTE_BREATH, FieldNoteBreath, ADVALBUM_DRAGON
	field_note ADVF_NOTE_LEGACY_HALL, FieldNoteLegacyHall, ADVALBUM_DRAGON
	field_note ADVF_NOTE_LEGACY_DONE, FieldNoteLegacyDone, ADVALBUM_DRAGON
	field_note ADVF_NOTE_STATION_FOUND, FieldNoteStationFound, ADVALBUM_STATION
	field_note ADVF_NOTE_STATION_TANKS, FieldNoteStationTanks, ADVALBUM_STATION
	field_note ADVF_NOTE_STATION_EXECS, FieldNoteStationExecs, ADVALBUM_STATION
	field_note ADVF_NOTE_STATION_RECORDS, FieldNoteStationRecords, ADVALBUM_STATION
	field_note ADVF_NOTE_TOWER, FieldNoteTower, ADVALBUM_STATION
	field_note ADVF_NOTE_SIGNAL, FieldNoteSignal, ADVALBUM_STATION
	field_note ADVF_NOTE_ROUTE, FieldNoteRoute, ADVALBUM_STATION
	field_note ADVF_NOTE_ROUTE_LOG, FieldNoteRouteLog, ADVALBUM_STATION
	field_note ADVF_NOTE_RESCUE, FieldNoteRescue, ADVALBUM_STATION
	field_note ADVF_NOTE_OUTLET, FieldNoteOutlet, ADVALBUM_STATION
	field_note ADVF_NOTE_THEATRE, FieldNoteTheatre, ADVALBUM_THEATRE
	field_note ADVF_NOTE_THEATRE_SHOW, FieldNoteTheatreShow, ADVALBUM_THEATRE
	field_note ADVF_NOTE_BOTTLES, FieldNoteBottles, ADVALBUM_BOTTLES
	field_note ADVF_NOTE_BOTTLES_COVE, FieldNoteBottlesCove, ADVALBUM_BOTTLES
	field_note ADVF_NOTE_PARK, FieldNotePark, ADVALBUM_PARK
	field_note ADVF_NOTE_WRECK, FieldNoteWreck, ADVALBUM_WRECK
	field_note ADVF_NOTE_WRECK_DONE, FieldNoteWreckDone, ADVALBUM_WRECK
	field_note ADVF_NOTE_MORTAR, FieldNoteMortar, ADVALBUM_MORTAR
	field_note ADVF_NOTE_MORTAR_DONE, FieldNoteMortarDone, ADVALBUM_MORTAR
	field_note ADVF_NOTE_AWAKENING, FieldNoteAwakening, ADVALBUM_AWAKENING
	dw -1

FieldNoteFirstLight:
	text "First light, Route"
	line "29."
	para "A rainbow in a"
	line "clear sky! Then a"
	cont "shadow went over,"
	cont "far too big for"
	cont "any bird."
	done

FieldNoteFeather:
	text "A feather fell"
	line "where the shadow"
	cont "passed."
	para "I've never seen one"
	line "like it. It isn't"
	cont "any single color."
	cont "Definitely keeping"
	cont "it."
	done

FieldNoteLyraSaw:
	text "Lyra saw it too!"
	para "She says it was"
	line "“bird-shaped,"
	cont "mostly.” She was"
	cont "busy staring at"
	cont "the rainbow."
	cont "Typical."
	done

FieldNoteJournal:
	text "Prof. Elm wants a"
	line "journal."
	para "Not answers, he"
	line "says. Just what I"
	cont "actually see. “The"
	cont "best questions"
	cont "come from small"
	cont "facts!” He said it"
	cont "twice."
	done

FieldNoteFeatherLight:
	text "Held up to the"
	line "sky, the feather's"
	cont "colors move."
	para "They don't point"
	line "anywhere. They"
	cont "just follow the"
	cont "light. Pretty,"
	cont "though!"
	done

FieldNoteOddBirds:
	text "Routes 29 and 30."
	para "The Pidgey and"
	line "Sentret keep"
	cont "looking up. No"
	cont "fighting, no"
	cont "eating. Like"
	cont "they're waiting for"
	cont "something."
	done

FieldNoteOldTree:
	text "Route 30, at"
	line "night."
	para "Every Hoothoot on"
	line "the signpost faces"
	cont "east. They stay"
	cont "that way all"
	cont "night."
	done

FieldNoteShore:
	text "Route 31, the"
	line "pond, at night."
	para "No wind, but the"
	line "ripples all roll"
	cont "the same way:"
	cont "toward Violet"
	cont "City."
	done

FieldNoteBellsSilent:
	text "Sprout Tower."
	para "Three bells, one"
	line "on each floor."
	cont "None has rung"
	cont "since the wind"
	cont "changed. The tower"
	cont "feels strange"
	cont "without them."
	done

FieldNoteBellsOrder:
	text "Sprout Tower."
	para "The painting's"
	line "second line shows"
	cont "a light stepping"
	cont "down three floors."
	cont "The sages say the"
	cont "bells ring in the"
	cont "order the light"
	cont "walks. Top floor"
	cont "first!"
	done

FieldNoteBellsRestored:
	text "Sprout Tower."
	para "All three bells"
	line "rang together, and"
	cont "the whole tower"
	cont "hummed along. Even"
	cont "the sages grinned."
	done

FieldNoteFeatherTower:
	text "Sprout Tower, in"
	line "the morning light."
	para "Under the feather's"
	line "glow, the painting"
	cont "shows a second"
	cont "line of writing."
	cont "It wasn't there"
	cont "before!"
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
	ifequalfwd 1, .Page
.Note:
	repeattext
	loadmenu .NextMenu
	verticalmenu
	closewindow
	ifequal 1, .Show
	ifequalfwd 2, .NextPage
.Close:
	endtext
.Page:
	callasm FieldNotesHeader
	repeattext
	promptbutton
	callasm FieldNotesNoteText
	sjump .Note
.NextPage:
	callasm FieldNotesNextPage
	sjump .Show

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
	menu_coords 0, 0, 12, 9
	dw .NextChoices
	db 1
.NextChoices:
	db STATICMENU_CURSOR
	db 3
	db "Next note@"
	db "Next page@"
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
	line "Prof. Hale studies"
	cont "the Unown, and his"
	cont "daughter Molly"
	cont "says they whisper."
	para "He asked me two"
	line "things. Do the"
	cont "ruins hum at"
	cont "night? Is there"
	cont "writing scratched"
	cont "into a wall, not"
	cont "carved?"
	done

FieldNoteHum:
	text "The ruins hum."
	para "Night, outside. A"
	line "low sound with no"
	cont "source. It got"
	cont "louder when I"
	cont "stopped walking."
	cont "Creepy, but kind"
	cont "of nice."
	done

FieldNoteGlyph:
	text "The entrance"
	line "chamber wall."
	para "Scratches turned"
	line "into letters and"
	cont "floated off the"
	cont "stone! I don't know"
	cont "any of them. They"
	cont "hold still when I"
	cont "look straight at"
	cont "them."
	done

FieldNoteEcho1Witnesses:
	text "Ilex Forest, long"
	line "ago. Three people,"
	cont "three stories."
	para "The keeper says"
	line "the bell rang and"
	cont "everything"
	cont "stopped. The child"
	cont "says it rang once,"
	cont "low. The charcoal"
	cont "burner says it"
	cont "never rang at all."
	done

FieldNoteEcho1Clues:
	text "Ilex Forest, long"
	line "ago."
	para "The bell's clapper"
	line "was wrapped in"
	cont "cloth. The kiln"
	cont "door was propped"
	cont "open. Ash was"
	cont "carried to the"
	cont "shrine."
	para "Nobody's story was"
	line "completely right,"
	cont "but nobody was"
	cont "lying either."
	done

FieldNoteEcho1Now:
	text "Ilex Forest, now."
	para "The shrine's bell"
	line "still hangs at its"
	cont "foot, gone grey,"
	cont "the clapper"
	cont "wrapped in old"
	cont "cloth. I know why"
	cont "now."
	done

FieldNoteKurtOven:
	text "Azalea, Kurt's"
	line "workshop."
	para "The oven burns"
	line "pale and cold. The"
	cont "charcoal is grey."
	cont "The flue wheel is"
	cont "turned shut."
	done

FieldNoteKurtAir:
	text "Ilex Forest, the"
	line "charcoal pit."
	para "The door is"
	line "propped open with"
	cont "a stick. The"
	cont "charcoal inside is"
	cont "black and fine."
	para "A good fire needs"
	line "air!"
	done

FieldNoteKurtFixed:
	text "Azalea, Kurt's"
	line "oven."
	para "With the flue"
	line "propped open the"
	cont "flame turned gold"
	cont "and roared! Kurt"
	cont "says his old"
	cont "teachers in Ilex"
	cont "taught him that,"
	cont "and he forgot. He"
	cont "looked"
	cont "embarrassed."
	done

FieldNoteWellEcho:
	text "Slowpoke Well, the"
	line "lowest water."
	para "A drip comes back"
	line "as an echo after"
	cont "the sound has"
	cont "stopped. The shaft"
	cont "is long and the"
	cont "walls are smooth."
	cont "Just stone and"
	cont "water. Probably."
	done

FieldNoteSawRaikou:
	text "Raikou, in the"
	line "storm!"
	para "A flash, a long"
	line "yellow and violet"
	cont "body, and every"
	cont "Electric-type near"
	cont "me humming. It was"
	cont "gone before the"
	cont "thunder came."
	done

FieldNoteSawEntei:
	text "Entei, at night!"
	para "A shape the color"
	line "of embers at the"
	cont "field's edge. The"
	cont "ground steamed."
	cont "When it left, the"
	cont "grass stayed warm."
	done

FieldNoteSawSuicune:
	text "Suicune, at dawn!"
	para "The water near me"
	line "ran clear to the"
	cont "bottom, and"
	cont "something pale and"
	cont "blue crossed it"
	cont "without a ripple."
	done

FieldNoteEcho3People:
	text "The Well, long"
	line "ago. Three people,"
	cont "three stories."
	para "The keeper says"
	line "the spring failed"
	cont "in a drought. The"
	cont "digger says it"
	cont "took six winters"
	cont "to dig down to the"
	cont "water. The child"
	cont "says the Slowpoke"
	cont "came for the water"
	cont "left at the lip."
	done

FieldNoteEcho3Shaft:
	text "The Well, long"
	line "ago."
	para "A pebble dropped"
	line "down the shaft"
	cont "comes back late,"
	cont "from far below."
	cont "The diggers built"
	cont "it that way, so"
	cont "they'd know the"
	cont "water was still"
	cont "there."
	done

FieldNoteEcho3Now:
	text "The Well, now."
	para "The stone lip is"
	line "worn smooth by"
	cont "hands that left"
	cont "water out for"
	cont "generations. The"
	cont "echo is the"
	cont "diggers' signal."
	cont "Neat!"
	done

FieldNoteEcho2Sage:
	text "The fire night."
	line "The sage's story."
	para "Lightning struck a"
	line "beam of the tower."
	cont "The fire climbed"
	cont "down from the"
	cont "roof."
	done

FieldNoteEcho2Boy:
	text "The fire night."
	line "The boy's story."
	para "A lantern was left"
	line "by a window and"
	cont "tipped over. The"
	cont "fire started low."
	done

FieldNoteEcho2Trainer:
	text "The fire night."
	line "The trainer's"
	cont "story."
	para "Rain put out the"
	line "fire. Three shapes"
	cont "ran out of the"
	cont "ashes and into the"
	cont "storm."
	done

FieldNoteEcho2Now:
	text "The Burned Tower,"
	line "now."
	para "The burn climbs"
	line "the wall, then"
	cont "bends toward one"
	cont "beam. No single"
	cont "story explains"
	cont "both marks. I"
	cont "wonder who's right."
	done

FieldNoteRecSprout:
	text "Another scratched"
	line "record! Sprout"
	cont "Tower, at night."
	para "It says: “We are"
	line "the quiet between"
	cont "two bell strokes.”"
	cont "Hale will want to"
	cont "see this."
	done

FieldNoteRecBurned:
	text "Another scratched"
	line "record! The Burned"
	cont "Tower, below."
	para "It says: “We are"
	line "what is left when"
	cont "a thing is"
	cont "burned.” Hale will"
	cont "want to see this."
	done

FieldNoteRecWell:
	text "Another scratched"
	line "record! Slowpoke"
	cont "Well, the lowest"
	cont "water."
	para "It says: “We are"
	line "the echo. We come"
	cont "back after the"
	cont "sound is gone.”"
	cont "Hale will want to"
	cont "see this."
	done

FieldNoteRecUnion:
	text "Another scratched"
	line "record! Union"
	cont "Cave, lower floor."
	para "It says: “We are a"
	line "road between two"
	cont "places that never"
	cont "meet.” Hale will"
	cont "want to see this."
	done

FieldNoteRecIlex:
	text "Another scratched"
	line "record! Ilex"
	cont "Forest, at dawn."
	para "It says: “We are"
	line "the names the"
	cont "forest has for its"
	cont "own things.” Hale"
	cont "will want to see"
	cont "this."
	done

FieldNoteAlphReading:
	text "Hale and I laid"
	line "the records side"
	cont "by side."
	para "No two of them"
	line "agree on what the"
	cont "Unown are! He"
	cont "asked which"
	cont "reading I trust"
	cont "most, and I told"
	cont "him."
	done

FieldNoteDecoded:
	text "We laid the six"
	line "records in the"
	cont "hollows of the"
	cont "annex table. Only"
	cont "one order reads,"
	cont "and it depends on"
	cont "what you think"
	cont "they are. Mine"
	cont "read."
	done

FieldNoteArchive:
	text "The Archive asked"
	line "three things:"
	cont "walk, wait, carry."
	cont "I answered each"
	cont "with my feet and"
	cont "my patience. Then"
	cont "every glyph in the"
	cont "hall turned to"
	cont "face me, and said"
	cont "thank you."
	done

FieldNoteTower:
	text "I met all four of"
	line "them in the tower,"
	cont "and none of them"
	cont "fought me. A"
	cont "cleaner who was"
	cont "Petrel, a boaster,"
	cont "a schedule and a"
	cont "man with a very"
	cont "neat desk."
	done

FieldNoteSignal:
	text "I put the lever"
	line "down. The signal"
	cont "stopped and the"
	cont "lake went quiet."
	cont "Lance stayed"
	cont "behind at the"
	cont "tanks, and I let"
	cont "him."
	done

FieldNoteTideRun:
	text "Under the hall's"
	line "pool: three pools,"
	cont "two channels, and"
	cont "a wheel in every"
	cont "pool. A channel"
	cont "runs one way in a"
	cont "flood and the"
	cont "other in an ebb."
	cont "The wheels turn"
	cont "the tide."
	done

FieldNoteStudents:
	text "Chuck's students"
	line "each sat on a rock"
	cont "in a different"
	cont "pool, and each"
	cont "thanked me"
	cont "politely. One"
	cont "apologised to the"
	cont "rock."
	done

FieldNoteLugiaPasses:
	text "Lugia rose under"
	line "me once, and what"
	cont "it did, it did"
	cont "because of what I"
	cont "did in the hall. I"
	cont "will be a long"
	cont "time forgetting"
	cont "it."
	done

FieldNoteTheatre:
	text "Five sisters, five"
	line "needs, one stage."
	cont "Naoko leads from"
	cont "an edge, Sayo"
	cont "keeps her beat,"
	cont "Zuki shows her"
	cont "hairpin, Kuni"
	cont "copies Zuki and"
	cont "Miki must stay"
	cont "awake. They all"
	cont "stood still at"
	cont "once, and Naoko"
	cont "checked for rain."
	done

FieldNoteTheatreShow:
	text "Each time I watch,"
	line "the dance has a"
	cont "figure more. It"
	cont "dances what I have"
	cont "seen: the fire,"
	cont "the three roads,"
	cont "the dawn, the"
	cont "deep. Morty says"
	cont "it has always"
	cont "grown."
	done

FieldNoteBottles:
	text "Bottles on"
	line "Cherrygrove's"
	cont "shore: SENT AT"
	cont "DUSK. COME HOME."
	cont "WAIT UNDER THE"
	cont "ROCK THAT LOOKS"
	cont "ASLEEP. Lyra says"
	cont "it is a treasure"
	cont "map or a sad poem."
	cont "Both."
	done

FieldNoteBottlesCove:
	text "Behind the sleepy"
	line "rock there was a"
	cont "cove, and at dusk"
	cont "the old harbor"
	cont "sent its bottles"
	cont "out one more time."
	cont "I wrote four words"
	cont "and sent one back."
	done

FieldNotePark:
	text "The National Park's"
	line "cartographer draws"
	cont "what he wishes was"
	cont "there. A fountain"
	cont "that is a sleeping"
	cont "Slowpoke, a"
	cont "reserved bench"
	cont "that is a"
	cont "Snubbull. I am to"
	cont "check four places"
	cont "and tell him."
	done

FieldNoteWreck:
	text "Jasmine took me"
	line "down a hatch under"
	cont "Olivine's pier to a"
	cont "flooded ship."
	cont "Amphy's spark wakes"
	cont "the doors. Amphy"
	cont "does not like"
	cont "rust, and Jasmine"
	cont "asked me not to"
	cont "make her."
	done

FieldNoteWreckDone:
	text "A Staryu in a net,"
	line "a Shellder in a"
	cont "crate, a Lanturn"
	cont "in a dry tank. All"
	cont "out. Jasmine said"
	cont "four sentences in"
	cont "a row, and I did"
	cont "not interrupt"
	cont "once."
	done

FieldNoteMortar:
	text "Kiyo trains behind"
	line "Mt. Mortar's falls."
	cont "Boulders to push,"
	cont "three stones to"
	cont "raise with the"
	cont "right stance, and"
	cont "a Machop who"
	cont "telegraphs. The"
	cont "head turns before"
	cont "the fist."
	done

FieldNoteMortarDone:
	text "I fought Kiyo"
	line "after the training"
	cont "and won. He"
	cont "admitted it"
	cont "loudly. He says a"
	cont "boulder beat him"
	cont "once, and he will"
	cont "not let a trainer"
	cont "do it as well."
	done

FieldNoteRoute:
	text "A freight hatch in"
	line "the cliff south of"
	cont "Lake of Rage opens"
	cont "into a tunnel to"
	cont "the Station. Four"
	cont "guards, two lamp"
	cont "breakers, and"
	cont "sight lines with"
	cont "gaps in them. I"
	cont "could fight, or I"
	cont "could sneak."
	done

FieldNoteRouteLog:
	text "The route's"
	line "logbook: tank"
	cont "water, feed, a"
	cont "crate marked TANKS"
	cont "for a man called"
	cont "Archer. What the"
	cont "logbook says about"
	cont "the records"
	cont "depends on what I"
	cont "did with them."
	done

FieldNoteRescue:
	text "Each tank needed"
	line "something"
	cont "different: a"
	cont "soothing word, a"
	cont "cable cut or a"
	cont "valve turned, a"
	cont "Magikarp carried"
	cont "square by square."
	cont "Not one of them"
	cont "was angry. They"
	cont "were all"
	cont "frightened."
	done

FieldNoteOutlet:
	text "The drain runs out"
	line "to the lake."
	cont "Magikarp flip at"
	cont "the surface and a"
	cont "Gyarados rests in"
	cont "the shallows. A"
	cont "fisherman says the"
	cont "run hasn't come in"
	cont "years. Maybe it"
	cont "will."
	done

FieldNoteSmoke:
	text "Now that Kurt's"
	line "oven burns, the"
	cont "pit in Ilex Forest"
	cont "smolders and its"
	cont "smoke leans west,"
	cont "through a gap in"
	cont "the trees. It"
	cont "leans there every"
	cont "time."
	done

FieldNoteRing:
	text "Behind the gap: a"
	line "ring of old"
	cont "stones, black with"
	cont "smoke, and a"
	cont "Slugma asleep in"
	cont "the hearth. The"
	cont "third stone leans"
	cont "where somebody"
	cont "once leaned. I"
	cont "know who."
	done

FieldNoteAwakening:
	text "Elm pinned the"
	line "Album up beside"
	cont "the Research Wall"
	cont "and called it a"
	cont "field book. He"
	cont "said nothing is"
	cont "finished, and that"
	cont "this is the good"
	cont "kind of not"
	cont "finished."
	done

FieldNoteVigil:
	text "The Tin Tower, at"
	line "dawn."
	para "After the rain I"
	line "held the feather"
	cont "up at the top of"
	cont "the tower and"
	cont "waited. Something"
	cont "huge crossed the"
	cont "light. It didn't"
	cont "say a word. It"
	cont "didn't have to."
	done

FieldNoteLostClues:
	text "Goldenrod, lost"
	line "and found."
	para "Gloves, scarves,"
	line "umbrellas, all"
	cont "gone missing. Each"
	cont "one has a corner"
	cont "bitten off."
	cont "Neatly."
	done

FieldNoteLostSolved:
	text "Goldenrod, case"
	line "closed!"
	para "A Meowth had made"
	line "a nest of lost"
	cont "scarves under the"
	cont "station's trolley."
	cont "It only ever took"
	cont "what people left"
	cont "behind. Honest"
	cont "thief."
	done

FieldNoteTides:
	text "Cianwood lookout."
	line "The tides."
	para "Low tide from five"
	line "to eight, high"
	cont "near noon, twice a"
	cont "day. The sea"
	cont "routes follow it."
	done

FieldNoteBeacon:
	text "Olivine"
	line "Lighthouse."
	para "Three mirrors, one"
	line "on each floor. The"
	cont "light only climbs"
	cont "if each is turned"
	cont "right after the"
	cont "last."
	para "Sky, sea, lamp."
	done

FieldNoteAnswer:
	text "Olivine"
	line "Lighthouse, at"
	cont "night."
	para "Three small lights"
	line "far out past the"
	cont "harbor answered"
	cont "the beam. Somebody"
	cont "out there is"
	cont "signaling back!"
	done

FieldNoteShadow:
	text "Cianwood lookout,"
	line "at night."
	para "Under the water, a"
	line "long shadow that"
	cont "isn't a ship,"
	cont "moving with the"
	cont "tide."
	done

FieldNoteRecWhirl:
	text "Another scratched"
	line "record! The Whirl"
	cont "Islands, the tide"
	cont "cave."
	para "It says: “We are"
	line "the current. We"
	cont "carry what is"
	cont "dropped far from"
	cont "where it began.”"
	cont "Hale will want to"
	cont "see this."
	done

FieldNoteHallDisturbed:
	text "The sealed hall."
	para "I stirred the"
	line "water. Something"
	cont "huge rose, looked"
	cont "at me, and left."
	cont "The pool is empty"
	cont "now. I hope that"
	cont "was okay."
	done

FieldNoteHallLeft:
	text "The sealed hall."
	para "I left the water"
	line "alone and went"
	cont "home. Whatever is"
	cont "down there is"
	cont "still sleeping."
	done

FieldNoteHallListened:
	text "The sealed hall."
	para "I stood still and"
	line "listened. A slow"
	cont "breath came from"
	cont "far below, in step"
	cont "with the tide."
	done

FieldNoteBreath:
	text "Dragon's Den, the"
	line "lake. The Trial of"
	cont "Breath."
	para "The water gave a"
	line "slow pattern and I"
	cont "answered it with"
	cont "my own hands. It's"
	cont "about listening,"
	cont "not about force."
	done

FieldNoteEusinePage:
	text "A page from"
	line "Eusine's notebook,"
	cont "sent on by Elm."
	para "“Day 3,650 of"
	line "chasing Suicune."
	cont "Nothing! Again!!”"
	para "“New theory: it"
	line "only shows up when"
	cont "I stop to eat"
	cont "lunch. Must test."
	cont "Pack more"
	cont "sandwiches.”"
	done

FieldNoteQuietWater:
	text "A lake at dawn."
	para "I stood perfectly"
	line "still, and the"
	cont "water went clear"
	cont "to the bottom."
	cont "Something pale and"
	cont "blue stood on the"
	cont "far shore! Eusine's"
	cont "sandwich theory"
	cont "holds up."
	done

FieldNoteEusineMorning:
	text "Suicune!"
	para "I have to tell"
	line "Eusine. He'll fall"
	cont "over. He'll"
	cont "probably also say"
	cont "“I told you so.”"
	done

FieldNoteTracksRaikou:
	text "Raikou's tracks."
	para "Grass combed flat"
	line "in long streaks, a"
	cont "split tree, static"
	cont "in the air. Light,"
	cont "fast, and high. My"
	cont "hair is standing"
	cont "up."
	done

FieldNoteTracksEntei:
	text "Entei's tracks."
	para "Wide, deep paw"
	line "prints with"
	cont "scorched edges."
	cont "Heavy, and still"
	cont "warm long after it"
	cont "passed."
	done

FieldNoteTracksSuicune:
	text "Suicune's tracks."
	para "A line of clear,"
	line "wet prints that"
	cont "don't dry, even on"
	cont "dry ground."
	done

FieldNoteEnteiEnd:
	text "Entei's place."
	para "I followed its"
	line "tracks from road"
	cont "to road. They"
	cont "ended in the"
	cont "Burned Tower's warm"
	cont "ash."
	para "It runs back to"
	line "where it was made."
	done

FieldNoteRaikouEnd:
	text "Raikou's ledger."
	para "Strike after"
	line "strike on road"
	cont "after road. Every"
	cont "line met in the"
	cont "Burned Tower's"
	cont "lower hall, fused"
	cont "into glass."
	done

FieldNoteEmberHollow:
	text "Under the Burned"
	line "Tower."
	para "The warm ash"
	line "opened like a"
	cont "door! Steps lead"
	cont "down to a cave"
	cont "full of red light"
	cont "and three cold"
	cont "stone hearths."
	done

FieldNoteEmberEntei:
	text "The Ember Hollow."
	para "I carried a spark"
	line "from the steps to"
	cont "light all three"
	cont "hearths. Then"
	cont "Entei walked out"
	cont "of the dark and"
	cont "settled by the"
	cont "fire, like it had"
	cont "been waiting for"
	cont "someone to bring"
	cont "the warmth back."
	done

FieldNoteStormHollow:
	text "Under the Burned"
	line "Tower."
	para "The glass map in"
	line "the stone cracked"
	cont "open. Below it is"
	cont "a windy hill in"
	cont "the middle of a"
	cont "thunderstorm. Don't"
	cont "ask me how."
	done

FieldNoteStormRaikou:
	text "The Storm Hollow."
	para "Every bolt struck"
	line "where I had to go"
	cont "next, so I just"
	cont "followed the"
	cont "lightning. At the"
	cont "top Raikou ran"
	cont "right past me, and"
	cont "the storm went"
	cont "with it."
	done

FieldNoteCove:
	text "Behind the Lake of"
	line "Rage."
	para "After the water"
	line "cleared, flat"
	cont "stones showed"
	cont "under it, like"
	cont "steps. They lead"
	cont "to a hidden cove,"
	cont "and Suicune is"
	cont "standing in the"
	cont "middle of it."
	done

FieldNoteCoveDrink:
	text "The cove."
	para "I gave Suicune a"
	line "Fresh Water. It"
	cont "drank, and the"
	cont "whole cove"
	cont "shimmered! Eusine's"
	cont "lunch theory needs"
	cont "a footnote: bring"
	cont "a drink."
	done

FieldNoteEcho4Rite:
	text "The Dragon's Den,"
	line "long ago."
	para "A young master"
	line "couldn't answer the"
	cont "water, and the"
	cont "Elder wouldn't help"
	cont "her. So I counted"
	cont "the beats with"
	cont "her. She said not"
	cont "to tell anyone."
	cont "When the water"
	cont "answered, a"
	cont "Dratini rose."
	done

FieldNoteEcho4Now:
	text "The Dragon's Den,"
	line "now."
	para "There's a"
	line "scale-shaped stone"
	cont "set into the"
	cont "shrine's wall that"
	cont "wasn't there"
	cont "before. Or it was"
	cont "always there, and"
	cont "I never looked. I"
	cont "know whose it is."
	done

FieldNoteEcho1Work:
	text "Ilex, long ago."
	para "I spent a day with"
	line "the charcoal"
	cont "burners. Wood to"
	cont "the kiln, a stick"
	cont "to prop its door,"
	cont "and cloth around"
	cont "the bell's clapper"
	cont "at dusk so it"
	cont "wouldn't wake the"
	cont "forest. The"
	cont "Farfetch'd wanted a"
	cont "cut."
	done

FieldNoteEcho3Dig:
	text "The Well, long"
	line "ago."
	para "The diggers' four"
	line "stones each moved"
	cont "their neighbors"
	cont "too. The trick was"
	cont "to free the ends."
	cont "When the water"
	cont "came back, a"
	cont "Slowpoke took ages"
	cont "to notice, and"
	cont "ages more to look"
	cont "pleased."
	done

FieldNoteEcho2Rescue:
	text "The Fire Night."
	para "The Bell Tower was"
	line "burning, and I got"
	cont "a boy, a sage and"
	cont "a trainer down the"
	cont "stairs before the"
	cont "fire reached them."
	cont "When the rain"
	cont "came, three shapes"
	cont "rose out of the"
	cont "ashes and ran off"
	cont "into the storm. I"
	cont "think I know who"
	cont "they became."
	done

FieldNoteEusineCove:
	text "Eusine's morning."
	para "He waited behind"
	line "the trees at the"
	cont "cove since before"
	cont "dawn, and his legs"
	cont "fell asleep. When"
	cont "Suicune came he"
	cont "didn't say a single"
	cont "word. For Eusine,"
	cont "that's a record. He"
	cont "gave me his"
	cont "notebook. The last"
	cont "page is blank."
	done

FieldNoteLegacyHall:
	text "The Elders' Hall."
	para "The Elders asked"
	line "me to be Clair's"
	cont "second, and to"
	cont "show them the rite"
	cont "of the torches. I"
	cont "had to copy the"
	cont "order the flames"
	cont "came in. It was 2,"
	cont "1, 3. I think. I'm"
	cont "writing it down"
	cont "just in case."
	done

FieldNoteLegacyDone:
	text "The Dragon Legacy."
	para "I dueled Clair in"
	line "front of the"
	cont "Elders, and she"
	cont "asked me what she"
	cont "should do. Then"
	cont "there was a"
	cont "festival, Lance"
	cont "showed up late (on"
	cont "purpose), and"
	cont "Silver pretended"
	cont "he wasn't there."
	done

FieldNoteStationFound:
	text "Behind the Lake of"
	line "Rage."
	para "In the storm's"
	line "static a rock face"
	cont "slid open. A"
	cont "hidden Rocket"
	cont "station! The"
	cont "Gyarados"
	cont "experiments were"
	cont "run here."
	done

FieldNoteStationTanks:
	text "The Station's tanks"
	line "held #mon made"
	cont "to evolve, and"
	cont "they were in"
	cont "distress."
	para "Not every"
	line "disturbance in"
	cont "Johto is nature's."
	done

FieldNoteStationExecs:
	text "The executives, by"
	line "what they left"
	cont "behind."
	para "Archer: a very"
	line "neat desk. Ariana:"
	cont "a cold schedule."
	cont "Proton: loud"
	cont "boasts. Petrel:"
	cont "costumes. So many"
	cont "costumes."
	done

FieldNoteStationRecords:
	text "The Station's"
	line "records."
	para "The pages tie"
	line "forced evolution"
	cont "to the Cinnabar"
	cont "cloning work. What"
	cont "I did with them is"
	cont "on me."
	done

; The Adventure Album's pages: the header shown before a page's first known note.
; done flag (-1: none), the header while the adventure is open, the header once it is done.

MACRO adv_album_page
	dw \1 ; done flag
	dw \2 ; header while open
	dw \3 ; header when done
ENDM

AdvAlbumPages:
	adv_album_page -1, AlbumHeaderFeather, AlbumHeaderFeather
	adv_album_page ADVF_NOTE_BELLS_RESTORED, AlbumHeaderBellsOpen, AlbumHeaderBellsDone
	adv_album_page ADVF_NOTE_ARCHIVE, AlbumHeaderAlphOpen, AlbumHeaderAlphDone
	adv_album_page -1, AlbumHeaderEchoes, AlbumHeaderEchoes
	adv_album_page ADVF_NOTE_KURT_FIXED, AlbumHeaderKurtOpen, AlbumHeaderKurtDone
	adv_album_page ADVF_NOTE_LOST_SOLVED, AlbumHeaderLostOpen, AlbumHeaderLostDone
	adv_album_page -1, AlbumHeaderBeasts, AlbumHeaderBeasts
	adv_album_page -1, AlbumHeaderVigil, AlbumHeaderVigil
	adv_album_page ADVF_NOTE_LUGIA_PASSES, AlbumHeaderSea, AlbumHeaderSeaDone
	adv_album_page ADVF_NOTE_LEGACY_DONE, AlbumHeaderDragonOpen, AlbumHeaderDragonDone
	adv_album_page ADVF_NOTE_SIGNAL, AlbumHeaderStationOpen, AlbumHeaderStationDone
	adv_album_page ADVF_NOTE_THEATRE_SHOW, AlbumHeaderTheatreOpen, AlbumHeaderTheatreDone
	adv_album_page ADVF_NOTE_BOTTLES_COVE, AlbumHeaderBottlesOpen, AlbumHeaderBottlesDone
	adv_album_page ADVF_PARK_DONE, AlbumHeaderParkOpen, AlbumHeaderParkDone
	adv_album_page ADVF_WRECK_DONE, AlbumHeaderWreckOpen, AlbumHeaderWreckDone
	adv_album_page ADVF_NOTE_MORTAR_DONE, AlbumHeaderMortarOpen, AlbumHeaderMortarDone
	adv_album_page ADVF_NOTE_AWAKENING, AlbumHeaderAwakeningOpen, AlbumHeaderAwakeningDone

AlbumHeaderFeather:
	text "The Rainbow"
	line "Feather"
	para "A rainbow, a"
	line "shadow and a"
	cont "feather. Elm is"
	cont "collecting small"
	cont "facts, and he"
	cont "phones when he has"
	cont "a question."
	done

AlbumHeaderBellsOpen:
	text "Sprout Tower's"
	line "Bells"
	para "The tower's bells"
	line "have gone silent."
	cont "The sages might"
	cont "know why. Mornings"
	cont "seem to matter."
	done

AlbumHeaderBellsDone:
	text "Sprout Tower's"
	line "Bells"
	para "The three bells"
	line "ring together"
	cont "again. The sages"
	cont "say the tower"
	cont "sounds like"
	cont "itself."
	done

AlbumHeaderAlphOpen:
	text "The Ruins of Alph"
	para "Prof. Hale wants"
	line "to know what the"
	cont "ruins do at night,"
	cont "and where writing"
	cont "turns up scratched"
	cont "on walls. Other"
	cont "old places may"
	cont "have some."
	done

AlbumHeaderAlphDone:
	text "The Ruins of Alph"
	para "We laid the"
	line "records in an"
	cont "order that reads,"
	cont "and then went down"
	cont "to the Archive. It"
	cont "asked three"
	cont "things, and"
	cont "answered. Hale"
	cont "could not be"
	cont "happier."
	done

AlbumHeaderEchoes:
	text "Echoes"
	para "Some old places"
	line "seem to remember."
	cont "The feather may"
	cont "help you listen,"
	cont "at the right hour."
	done

AlbumHeaderKurtOpen:
	text "Kurt's Oven"
	para "Kurt's oven burns"
	line "cold. A charcoal"
	cont "pit in Ilex Forest"
	cont "might explain why."
	done

AlbumHeaderKurtDone:
	text "Kurt's Oven"
	para "The oven burns"
	line "gold again. Kurt"
	cont "acts like he knew"
	cont "all along."
	done

AlbumHeaderLostOpen:
	text "Lost and Found"
	para "Things keep"
	line "vanishing in"
	cont "Goldenrod, each"
	cont "with a neat bite"
	cont "out of it. Time to"
	cont "play detective."
	done

AlbumHeaderLostDone:
	text "Lost and Found"
	para "Case closed. The"
	line "thief was a"
	cont "Meowth, and a very"
	cont "good nest-builder."
	done

AlbumHeaderBeasts:
	text "The Three Beasts"
	para "Raikou, Entei and"
	line "Suicune roam"
	cont "Johto. People"
	cont "trade rumors about"
	cont "them, and the"
	cont "ground shows where"
	cont "they have been."
	done

AlbumHeaderVigil:
	text "The Dawn Vigil"
	para "After the rain,"
	line "from the top of"
	cont "the Tin Tower, at"
	cont "first light."
	done

AlbumHeaderSea:
	text "Whirl Islands"
	para "The sea around"
	line "Olivine and"
	cont "Cianwood keeps odd"
	cont "hours. Watch the"
	cont "tide and the"
	cont "lighthouse."
	done

AlbumHeaderSeaDone:
	text "Beneath the Whirl"
	line "Islands"
	para "I read the tides,"
	line "lit the beacon,"
	cont "listened at the"
	cont "hall, and went"
	cont "down to the Run."
	cont "Lugia rose under"
	cont "me once, and"
	cont "answered."
	done

AlbumHeaderDragonOpen:
	text "The Rite of Scales"
	para "The lake answered"
	line "patience, not"
	cont "power. The Elders"
	cont "in the shrine say"
	cont "there is more to"
	cont "the rite, for"
	cont "those who listen."
	done

AlbumHeaderDragonDone:
	text "The Dragon Legacy"
	para "The rite is"
	line "complete: a"
	cont "festival, a new"
	cont "stone in the clan's"
	cont "wall, and Clair"
	cont "knows what she is"
	cont "doing."
	done

AlbumHeaderStationOpen:
	text "Rocket Station"
	para "A hidden Rocket"
	line "station behind the"
	cont "Lake of Rage."
	cont "There is more in"
	cont "here to find."
	done

AlbumHeaderStationDone:
	text "Rocket Station"
	para "The records are"
	line "read, and what I"
	cont "did with them is"
	cont "on me. The signal"
	cont "is off, the lake"
	cont "is quiet, and the"
	cont "people who ran it"
	cont "have gone."
	done

AlbumHeaderTheatreOpen:
	text "Ecruteak's Dance"
	line "Theatre"
	para "The sisters are"
	line "rehearsing an old"
	cont "dance and cannot"
	cont "agree where anyone"
	cont "stands. Morty is"
	cont "watching, with a"
	cont "Gastly."
	done

AlbumHeaderTheatreDone:
	text "Ecruteak's Dance"
	line "Theatre"
	para "The dance has"
	line "grown to hold what"
	cont "I have seen. The"
	cont "sisters will"
	cont "perform it"
	cont "whenever someone"
	cont "watches."
	done

AlbumHeaderBottlesOpen:
	text "Messages in"
	line "Bottles"
	para "Bottles keep"
	line "washing up on"
	cont "Cherrygrove's"
	cont "shore, each with a"
	cont "line of old"
	cont "handwriting. Lyra"
	cont "has opinions."
	done

AlbumHeaderBottlesDone:
	text "Messages in"
	line "Bottles"
	para "The bottles led to"
	line "a hidden cove and"
	cont "a harbor's last"
	cont "dusk. I sent one"
	cont "back."
	done

AlbumHeaderParkOpen:
	text "The Cartographer"
	para "A man in the"
	line "National Park"
	cont "draws it from"
	cont "memory, and gets"
	cont "it wrong in"
	cont "interesting ways."
	cont "He wants four"
	cont "places checked."
	done

AlbumHeaderParkDone:
	text "The Cartographer"
	para "The map is redrawn"
	line "with the Slowpoke"
	cont "in the middle. It"
	cont "is a better map."
	done

AlbumHeaderWreckOpen:
	text "The Wreck at"
	line "Olivine"
	para "Jasmine and Amphy"
	line "found a ship under"
	cont "the pier. There"
	cont "are #mon stuck"
	cont "in it."
	done

AlbumHeaderWreckDone:
	text "The Wreck at"
	line "Olivine"
	para "Three #mon"
	line "freed, and Jasmine"
	cont "said what she"
	cont "meant. Amphy"
	cont "glowed the whole"
	cont "time."
	done

AlbumHeaderMortarOpen:
	text "Kiyo's Training"
	para "The Karate King"
	line "trains behind the"
	cont "falls on Mt."
	cont "Mortar. He wants a"
	cont "trainer who will"
	cont "do it properly."
	done

AlbumHeaderMortarDone:
	text "Kiyo's Training"
	para "Rocks, stones and"
	line "a sparring Machop,"
	cont "and then the"
	cont "battle. I am a"
	cont "better trainer,"
	cont "and my partner is"
	cont "a better partner."
	done

AlbumHeaderAwakeningOpen:
	text "The Awakening"
	para "Elm is waiting at"
	line "the lab, with"
	cont "something pinned"
	cont "to the wall."
	done

AlbumHeaderAwakeningDone:
	text "The Awakening"
	para "A dawn on the"
	line "tower, and Elm"
	cont "with my Album"
	cont "pinned up. The"
	cont "good kind of not"
	cont "finished."
	done

