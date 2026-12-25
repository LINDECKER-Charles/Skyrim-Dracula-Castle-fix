Scriptname DCF_Music Hidden
{Dracula's Castle Fix: music helpers. Forms are resolved at run time: a property added to a script that already runs
in a save may stay empty.}

; Where HO20_CastleEntrance is the music of the place itself: the castle interiors (HO20_CastleLocation) and
; Transylvania (aaaHO20TransylvaniaWorld, whose cells have no location).
bool Function IsCastleMusicArea(Actor akActor) global
	Location castle = Game.GetFormFromFile(0x00229E13, "DraculasCastle.esp") as Location
	WorldSpace transylvania = Game.GetFormFromFile(0x004B1A2E, "DraculasCastle.esp") as WorldSpace
	Return (castle && akActor.IsInLocation(castle)) || (transylvania && akActor.GetWorldSpace() == transylvania)
EndFunction

Bool Function IsCastleLocation(Location akLocation) global
	Return akLocation && akLocation == Game.GetFormFromFile(0x00229E13, "DraculasCastle.esp") as Location
EndFunction

; The footprint of the castle in Tamriel, at any height: no castle door is far from it.
Bool Function IsOnCastleGrounds(Actor akActor) global
	If akActor.GetWorldSpace() != Game.GetFormFromFile(0x0000003C, "Skyrim.esm") as WorldSpace
		Return false
	EndIf
	Float x = akActor.GetPositionX()
	Float y = akActor.GetPositionY()
	Return x > -62000.0 && x < -52500.0 && y > 84000.0 && y < 98000.0
EndFunction

; Outside, on the walkways between the towers. The lowest is at -5440; the ground below and the front door are under -12700.
Bool Function IsOnCastleWalkway(Actor akActor) global
	Return akActor.GetPositionZ() > -6000.0 && IsOnCastleGrounds(akActor)
EndFunction

; DCF_WalkwayMusic: a copy of HO20_CastleEntrance. Removing it never takes away the entry of a castle cell.
MusicType Function WalkwayMusic() global
	Return Game.GetFormFromFile(0x00000831, "DraculasCastleFix.esp") as MusicType
EndFunction

; DCF_OrganSilence: a silent music type that takes priority over the castle music.
MusicType Function OrganSilence() global
	Return Game.GetFormFromFile(0x00000830, "DraculasCastleFix.esp") as MusicType
EndFunction
