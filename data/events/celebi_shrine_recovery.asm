CelebiShrineRecoveryFar:
; The usual Hall of Fame recovery gate. Existing saves can also reach it
; after using up the GS Ball, once all of Kurt's handoff steps are over.
	checklegendary ENGINE_PLAYER_CAUGHT_CELEBI
	iftrue DoNothingScript
	advatleast ADVC_CELEBI_SHRINE, CELEBI_SHRINE_WAITING
	iftruefwd .Ready
	checkevent EVENT_GOT_GS_BALL_FROM_POKECOM_CENTER
	iffalse DoNothingScript
	checkevent EVENT_CAN_GIVE_GS_BALL_TO_KURT
	iftrue DoNothingScript
	checkevent EVENT_GAVE_GS_BALL_TO_KURT
	iftrue DoNothingScript
	checkevent EVENT_FOREST_IS_RESTLESS
	iftrue DoNothingScript
	checkflag ENGINE_HAVE_EXAMINED_GS_BALL
	iftrue DoNothingScript
	checkkeyitem GS_BALL
	iftrue DoNothingScript
.Ready:
	advset ADVC_CELEBI_SHRINE, CELEBI_SHRINE_READY
	end
