; Presence layer v1: the observation scenes and the rumor (engine/events/presence.asm; docs/slice4.md).
; Each scene is a few seconds of weather, color, sound and text; none is a battle. The beast moves on afterwards.

RaikouSightingScript:
	scene_begin
	musicfadeout MUSIC_NONE, 8
	scene_tint TINT_DARK
	pause 15
	scene_flash 2
	pokepic RAIKOU
	cry RAIKOU
	earthquake 20
	scene_pulse TINT_PURPLE
	waitsfx
	closepokepic
	scene_flash 1
	scene_end
	showtext RaikouSightingText
	advatleast ADVC_ECHO_FIRE, 2
	iffalsefwd .NoKnow
	showtext RaikouKnowsYouText
.NoKnow:
	advflagset ADVF_SAW_RAIKOU
	advflagset ADVF_NOTE_SAW_RAIKOU
	advraise ADVC_BEASTS, 1
	setval 0
	callasm PresenceMoveOn
	end

EnteiSightingScript:
	scene_begin
	musicfadeout MUSIC_NONE, 8
	scene_tint TINT_RED
	pause 20
	pokepic ENTEI
	cry ENTEI
	earthquake 30
	scene_pulse TINT_GOLD
	waitsfx
	closepokepic
	scene_end
	showtext EnteiSightingText
	advatleast ADVC_ECHO_FIRE, 2
	iffalsefwd .NoKnow
	showtext EnteiKnowsYouText
.NoKnow:
	advflagset ADVF_SAW_ENTEI
	advflagset ADVF_NOTE_SAW_ENTEI
	advraise ADVC_BEASTS, 1
	setval 1
	callasm PresenceMoveOn
	end

SuicuneSightingScript:
	scene_begin
	musicfadeout MUSIC_NONE, 8
	scene_tint TINT_BLUE
	pause 20
	showemote EMOTE_SPARKLE_GREEN, PLAYER, 15
	pokepic SUICUNE
	cry SUICUNE
	scene_pulse TINT_WHITE
	waitsfx
	closepokepic
	scene_end
	showtext SuicuneSightingText
	advatleast ADVC_ECHO_FIRE, 2
	iffalsefwd .NoKnow
	showtext SuicuneKnowsYouText
.NoKnow:
	advflagset ADVF_SAW_SUICUNE
	advflagset ADVF_NOTE_SAW_SUICUNE
	advflagset ADVF_EUSINE_PAGE
	advflagset ADVF_NOTE_EUSINE_PAGE
	advraise ADVC_BEASTS, 1
	setval 2
	callasm PresenceMoveOn
	end

PresenceRumorFar:
; a rumor, true to where a beast is now: farsjump from an ordinary person's script
	opentext
	callasm PresenceRumor
	ifequalfwd 1, .raikou
	ifequalfwd 2, .entei
	ifequalfwd 3, .suicune
	writetext RumorNothingText
	waitbutton
	closetext
	end
.raikou
	writetext RumorRaikouText
	waitbutton
	closetext
	end
.entei
	writetext RumorEnteiText
	waitbutton
	closetext
	end
.suicune
	writetext RumorSuicuneText
	waitbutton
	closetext
	end

RaikouSightingText:
	text "A flash, and in it"
	line "a long body of"
	cont "yellow and violet"
	cont "crosses the road."

	para "Every Electric-"
	line "type near you"
	cont "hums at once."

	para "The thunder comes"
	line "after it is gone."
	done

EnteiSightingText:
	text "At the field's"
	line "edge, a vast shape"
	cont "the color of"
	cont "embers stands in"
	cont "the dark."

	para "The ground steams"
	line "under it. Then it"
	cont "is gone, and the"
	cont "grass is warm."
	done

SuicuneSightingText:
	text "In the dawn light"
	line "the nearest water"
	cont "runs clear to the"
	cont "bottom."

	para "Something pale and"
	line "blue crosses it"
	cont "without a ripple."

	para "The day begins."
	done

RumorNothingText:
	text "Nothing unusual"
	line "has gone through"
	cont "lately."
	done

RumorRaikouText:
	text "They say a yellow"
	line "thing, all static,"
	cont "was seen around"
	cont "@"
	text_ram wStringBuffer1
	text "."
	done

RumorEnteiText:
	text "They say something"
	line "big and warm like"
	cont "a bonfire went"
	cont "through"
	cont "@"
	text_ram wStringBuffer1
	text "."
	done

RumorSuicuneText:
	text "They say clear"
	line "water follows"
	cont "something pale"
	cont "blue around"
	cont "@"
	text_ram wStringBuffer1
	text "."
	done

FieldBookTracks::
; The Field Book's Tracks: look at the ground where you stand. A beast that is on this map now leaves fresh tracks; one that has just
; left leaves cooling ones. Reading each kind for the first time is written down. (Reads the roamers' real positions: engine/events/presence.asm.)
	callasm PresenceTracks
	callasm PresenceTracksChain
	ifequalfwd 1, .RaikouNow
	ifequalfwd 2, .EnteiNow
	ifequalfwd 3, .SuicuneNow
	ifequalfwd 4, .RaikouOld
	ifequalfwd 5, .EnteiOld
	ifequalfwd 6, .SuicuneOld
	jumptext TracksNothingText
.RaikouNow:
	advflagset ADVF_TRACKS_RAIKOU
	advflagset ADVF_NOTE_TRACKS_RAIKOU
	jumptext TracksRaikouNowText
.EnteiNow:
	advflagset ADVF_TRACKS_ENTEI
	advflagset ADVF_NOTE_TRACKS_ENTEI
	jumptext TracksEnteiNowText
.SuicuneNow:
	advflagset ADVF_TRACKS_SUICUNE
	advflagset ADVF_NOTE_TRACKS_SUICUNE
	jumptext TracksSuicuneNowText
.RaikouOld:
	advflagset ADVF_TRACKS_RAIKOU
	advflagset ADVF_NOTE_TRACKS_RAIKOU
	jumptext TracksRaikouOldText
.EnteiOld:
	advflagset ADVF_TRACKS_ENTEI
	advflagset ADVF_NOTE_TRACKS_ENTEI
	jumptext TracksEnteiOldText
.SuicuneOld:
	advflagset ADVF_TRACKS_SUICUNE
	advflagset ADVF_NOTE_TRACKS_SUICUNE
	jumptext TracksSuicuneOldText

TracksNothingText:
	text "You look at the"
	line "ground. Nothing"
	cont "unusual has passed"
	cont "here."
	done

TracksRaikouNowText:
	text "Grass is combed"
	line "flat in long"
	cont "streaks. A tree is"
	cont "split, still warm,"
	cont "and the air"
	cont "prickles."

	para "Something fast and"
	line "yellow is close."
	done

TracksEnteiNowText:
	text "Deep paw prints,"
	line "scorched at the"
	cont "edges. The ground"
	cont "is hot to touch."

	para "Something heavy"
	line "and warm is close."
	done

TracksSuicuneNowText:
	text "A line of clear"
	line "wet prints on dry"
	cont "ground. They are"
	cont "not drying."

	para "Something pale and"
	line "cool is close."
	done

TracksRaikouOldText:
	text "Streaks in the"
	line "grass and a split"
	cont "tree gone cold. A"
	cont "little static"
	cont "clings: it was"
	cont "here, and went on."
	done

TracksEnteiOldText:
	text "Deep paw prints,"
	line "the scorch gone"
	cont "grey, the ground"
	cont "cooling: it was"
	cont "here, and went on."
	done

TracksSuicuneOldText:
	text "Wet prints, fading"
	line "at last. It was"
	cont "here, and went on."
	done

RaikouKnowsYouText:
	text "For a breath"
	line "Raikou's eyes find"
	cont "yours, and"
	cont "something in them"
	cont "says it remembers"
	cont "the rain."
	done

EnteiKnowsYouText:
	text "Entei's ears turn"
	line "toward you. It"
	cont "knows the smell of"
	cont "that night, and of"
	cont "you."
	done

SuicuneKnowsYouText:
	text "Suicune stops at"
	line "the water's edge"
	cont "and looks back. It"
	cont "remembers who"
	cont "stood in the hall."
	done

