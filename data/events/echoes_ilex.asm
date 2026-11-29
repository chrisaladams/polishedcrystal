; Echoes of the Forest, episode 1 redesigned: The Charcoal Seasons (The Awakening of Johto; docs/celebi-design.md). Instead of three accounts and
; three clues, the player spends a day in the charcoal burners' camp a century ago and pitches in: wood from the pile to the kiln (and the stick
; that props its door), then cloth from the line to wrap the bell's clapper at dusk so it will not wake the forest. The verb is carrying; the
; tone is warm and a little funny. A slip: no saving, Celebi brings the player home on request. State: ADVC_ECHOES 1 slipped, 2 the bell is
; wrapped, 3 the present's bell has answered. (Objects of maps/IlexClearingPast.asm: the Keeper, the child, the burner, the woodpile, the
; Farfetch'd, Celebi, the kiln's fire.)

EchoIlexKeeperFar:
	faceplayer
	advflagcheck ADVF_ECHO1_BELL
	iftrue_jumptextfaceplayer EchoIlexKeeperDoneText
	advflagcheck ADVF_ECHO1_KEEPER
	iftruefwd .Again
	advflagset ADVF_ECHO1_KEEPER
	jumptextfaceplayer EchoIlexKeeperText
.Again:
	jumptextfaceplayer EchoIlexKeeperAgainText

EchoIlexChildFar:
	faceplayer
	advflagcheck ADVF_ECHO1_BELL
	iftrue_jumptextfaceplayer EchoIlexChildDoneText
	advflagset ADVF_ECHO1_CHILD
	jumptextfaceplayer EchoIlexChildText

EchoIlexBurnerFar:
	faceplayer
	advflagcheck ADVF_ECHO1_KILN
	iftrue_jumptextfaceplayer EchoIlexBurnerDoneText
	advflagset ADVF_ECHO1_BURNER
	jumptextfaceplayer EchoIlexBurnerText

EchoIlexFarfetchdFar:
	cry FARFETCH_D
	jumptext EchoIlexFarfetchdText

EchoIlexWoodFar:
	advflagcheck ADVF_ECHO1_KILN
	iftrue_jumptext EchoIlexWoodDoneText
	advflagcheck ADVF_ECHO1_KEEPER
	iffalse_jumptext EchoIlexWoodAskText
	advflagcheck ADVF_ECHO1_WOOD
	iftrue_jumptext EchoIlexWoodHaveText
	advflagset ADVF_ECHO1_WOOD
	jumptext EchoIlexWoodText

EchoIlexKilnFar:
	advflagcheck ADVF_ECHO1_KILN
	iftrue_jumptext EchoIlexKilnDoneText
	advflagcheck ADVF_ECHO1_WOOD
	iffalse_jumptext EchoIlexKilnHungryText
	showtext EchoIlexKilnStackText
	scene_begin
	scene_tint TINT_RED
	pause 10
	scene_pulse TINT_GOLD
	scene_flash 1
	scene_end
	showtext EchoIlexKilnRoarText
	advflagclear ADVF_ECHO1_WOOD
	advflagset ADVF_ECHO1_KILN
	end

EchoIlexClothFar:
	advflagcheck ADVF_ECHO1_BELL
	iftrue_jumptext EchoIlexClothDoneText
	advflagcheck ADVF_ECHO1_KILN
	iffalse_jumptext EchoIlexClothLaterText
	advflagcheck ADVF_ECHO1_CLOTH
	iftrue_jumptext EchoIlexClothHaveText
	advflagset ADVF_ECHO1_CLOTH
	jumptext EchoIlexClothText

EchoIlexBellFar:
	advflagcheck ADVF_ECHO1_BELL
	iftrue_jumptext EchoIlexBellDoneText
	advflagcheck ADVF_ECHO1_CLOTH
	iffalse_jumptext EchoIlexBellBareText
	showtext EchoIlexBellWrapText
	scene_begin
	scene_tint TINT_DARK
	pause 20
	scene_pulse TINT_BLUE
	scene_end
	showtext EchoIlexBellQuietText
	advflagclear ADVF_ECHO1_CLOTH
	advflagset ADVF_ECHO1_BELL
	advflagset ADVF_NOTE_ECHO1_WORK
	advraise ADVC_ECHOES, 2
	reward_point REWARD_ECHO1_BELL
	end

EchoIlexKeeperText:
	text "Keeper: A new pair"
	line "of hands? Good."
	cont "The light is"
	cont "going, and the"
	cont "kiln is hungry."
	para "Wood from the pile"
	line "to the kiln. Then"
	cont "cloth from the"
	cont "line, for the"
	cont "bell. In that"
	cont "order. Don't"
	cont "dawdle, and don't"
	cont "drop anything."
	done

EchoIlexKeeperAgainText:
	text "Keeper: Still"
	line "here? The kiln,"
	cont "then the cloth,"
	cont "then the bell. In"
	cont "that order."
	done

EchoIlexKeeperDoneText:
	text "Keeper: Quiet."
	line "Good. The forest"
	cont "sleeps easy when"
	cont "the bell does."
	para "Whoever you are,"
	line "you're welcome back"
	cont "any harvest."
	done

EchoIlexChildText:
	text "Kid: Are you from"
	line "far away? What's"
	cont "that Pokémon? Does"
	cont "it bite?"
	para "The bell's the loud"
	line "one. If it rings"
	cont "at night,"
	cont "everything wakes"
	cont "up cross. Even the"
	cont "Oddish. Especially"
	cont "the Oddish."
	done

EchoIlexChildDoneText:
	text "Kid: Shh! Listen"
	line "how quiet that is."
	cont "We did it."
	done

EchoIlexBurnerText:
	text "Burner: Don't look"
	line "at me like that."
	cont "The kiln smokes"
	cont "when the weather's"
	cont "rude. That's all."
	para "…Fine. It's me. I"
	line "keep forgetting to"
	cont "prop the door."
	done

EchoIlexBurnerDoneText:
	text "Burner: A fire"
	line "needs air. My"
	cont "teacher said so,"
	cont "and I'll never"
	cont "forget it again."
	cont "Probably."
	done

EchoIlexFarfetchdText:
	text "The Farfetch'd"
	line "waves its leek at"
	cont "a tree and looks"
	cont "at you as if you"
	cont "owe it a share of"
	cont "the charcoal."
	done

EchoIlexWoodAskText:
	text "A pile of split"
	line "logs. Maybe ask"
	cont "someone before you"
	cont "take any."
	done

EchoIlexWoodText:
	text "You pick up an"
	line "armful of split"
	cont "wood. It's heavier"
	cont "than it looks. To"
	cont "the kiln!"
	done

EchoIlexWoodHaveText:
	text "You've already got"
	line "wood. The kiln is"
	cont "waiting!"
	done

EchoIlexWoodDoneText:
	text "A smaller pile"
	line "now. Enough for"
	cont "tonight."
	done

EchoIlexKilnHungryText:
	text "The kiln glows low"
	line "and sulky. It"
	cont "wants wood, and"
	cont "some air."
	done

EchoIlexKilnStackText:
	text "You stack the wood"
	line "in the kiln. The"
	cont "burner shoves the"
	cont "door open with a"
	cont "stick and shouts,"
	cont "“Wider! No,"
	cont "wider!”"
	done

EchoIlexKilnRoarText:
	text "The flame turns"
	line "gold and roars!"
	para "Burner: A fire"
	line "needs air, kid. My"
	cont "teacher said so. I"
	cont "only forgot for… a"
	cont "few years."
	done

EchoIlexKilnDoneText:
	text "The kiln roars,"
	line "gold and steady."
	done

EchoIlexClothLaterText:
	text "Cloth drying on a"
	line "line. The kiln"
	cont "comes first."
	done

EchoIlexClothText:
	text "You take a length"
	line "of soft wool from"
	cont "the line. The"
	cont "child said it was"
	cont "for the bell."
	done

EchoIlexClothHaveText:
	text "You've got the"
	line "cloth. The bell's"
	cont "waiting."
	done

EchoIlexClothDoneText:
	text "A line of drying"
	line "cloth."
	done

EchoIlexBellBareText:
	text "A bronze bell"
	line "hangs low on the"
	cont "trunk. Touch it,"
	cont "and it'd ring loud"
	cont "enough for the"
	cont "whole forest to"
	cont "hear. Not yet."
	done

EchoIlexBellWrapText:
	text "The child holds"
	line "the bell still"
	cont "while you wind the"
	cont "cloth around its"
	cont "clapper: once,"
	cont "twice, three"
	cont "times."
	done

EchoIlexBellQuietText:
	text "The bell gives a"
	line "sound like a held"
	cont "breath. Somewhere"
	cont "in the trees, an"
	cont "Oddish sighs and"
	cont "goes back to"
	cont "sleep."
	para "The whole forest"
	line "settles. So that's"
	cont "why."
	done

EchoIlexBellDoneText:
	text "The bell hangs"
	line "wrapped and quiet."
	done

