; Original script: Dracula's Castle by ayrasci.
; Modified by Dracula's Castle Fix. Declarations (properties) are unchanged.
; - Never Add() the castle MusicType: the global push leaked castle music into every dungeon (scripts 1).
; - Never Remove() it either: MusicType.Remove() also drops the entry of the current cell, and the engine does not
;   add it again between two castle cells, so the whole castle stayed silent.
; - The organ's silence only applies while the organ's cell is attached; it was global and persistent, muting the
;   whole game (scripts 1).
; - OrganMusic: 1 = normal cell music, 0 = muted in the organ's cell.
Scriptname HO20_CastleOrganScript extends ObjectReference  

MusicType Property HO20_CastleEntrance Auto
MusicType Property NoMusic Auto
int Property OrganMusic = 1 Auto


Event OnCellAttach()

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

; Remove before Add keeps a single entry on the music stack whatever was pushed before.
Function ApplyOrganMusic()

	NoMusic.Remove()
	if OrganMusic == 0
		NoMusic.Add()
	endif

EndFunction
