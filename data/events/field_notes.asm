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
