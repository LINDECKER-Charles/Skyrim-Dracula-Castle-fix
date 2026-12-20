; Original script: Dracula's Castle by ayrasci.
; Modified by Dracula's Castle Fix. Declarations (properties) are unchanged.
; - Never Add() the castle MusicType: the global push leaked castle music into every dungeon (scripts 1).
; - The organ's silence (_NONE) only applies while the organ's cell is attached; it was global and
;   persistent, muting the whole game (scripts 1).
; - OnCellAttach purges the castle music push leaked by the original script in existing saves (scripts 1).
; - OrganMusic: 1 = normal cell music, 0 = muted in the organ's cell.
Scriptname HO20_CastleOrganScript extends ObjectReference  

MusicType Property HO20_CastleEntrance Auto
MusicType Property NoMusic Auto
int Property OrganMusic = 1 Auto


Event OnCellAttach()

	HO20_CastleEntrance.Remove()
	ApplyOrganMusic()

EndEvent

Event OnCellDetach()

	NoMusic.Remove()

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

; Remove before Add keeps a single _NONE entry on the music stack whatever was pushed before.
Function ApplyOrganMusic()

	if OrganMusic == 0
		NoMusic.Remove()
		NoMusic.Add()
	else
		NoMusic.Remove()
	endif

EndFunction
