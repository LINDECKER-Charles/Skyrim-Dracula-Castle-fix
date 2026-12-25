; Original script: Dracula's Castle by ayrasci.
; Modified by Dracula's Castle Fix. Declarations (properties) are unchanged.
; - Never Add() the castle MusicType: the global push leaked castle music into every dungeon (scripts 1).
; - Never Remove() it either: MusicType.Remove() also drops the entry of the current cell, and the engine does not
;   add it again between two castle cells, so the whole castle stayed silent.
; - The organ's silence only applies while the organ's cell is attached; it was global and persistent, muting the
;   whole game (scripts 1). It is DCF_OrganSilence: _NONE (NoMusic) has a lower priority than the castle music now.
; - OrganMusic: 1 = normal cell music, 0 = muted in the organ's cell.
Scriptname HO20_CastleOrganScript extends ObjectReference  

MusicType Property HO20_CastleEntrance Auto
MusicType Property NoMusic Auto
int Property OrganMusic = 1 Auto


Event OnCellAttach()

	ApplyOrganMusic()

EndEvent

Event OnCellDetach()

	RemoveSilence()

EndEvent

Event OnActivate(ObjectReference akActionRef)

	if akActionRef == Game.GetPlayer()

		if OrganMusic == 1
			OrganMusic = 0
		else
			OrganMusic = 1
		endif
		ApplyOrganMusic()

	endif

EndEvent

; Remove before Add keeps a single entry on the music stack whatever was pushed before.
Function ApplyOrganMusic()

	RemoveSilence()
	if OrganMusic == 0
		MusicType silence = DCF_Music.OrganSilence()
		if silence
			silence.Add()
		endif
	endif

EndFunction

; NoMusic: pushed by the original script and by version 1.0.0 of the fix.
Function RemoveSilence()

	NoMusic.Remove()
	MusicType silence = DCF_Music.OrganSilence()
	if silence
		silence.Remove()
	endif

EndFunction
