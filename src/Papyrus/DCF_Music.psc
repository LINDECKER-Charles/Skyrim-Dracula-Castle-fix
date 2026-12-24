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
