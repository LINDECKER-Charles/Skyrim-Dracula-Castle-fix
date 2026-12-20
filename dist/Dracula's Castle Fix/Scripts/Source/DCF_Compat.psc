Scriptname DCF_Compat Hidden
{Dracula's Castle Fix: soft compatibility with other follower frameworks. No master, no SKSE:
forms are resolved at run time and every function is a no-op when the framework is not loaded.}

; nwsFF_FollowerFac [016EB3:nwsFollowerFramework.esp]: NFF's own membership faction.
Faction Function NffFollowerFaction() global
	Return Game.GetFormFromFile(0x00016EB3, "nwsFollowerFramework.esp") as Faction
EndFunction

; nwsFF_NoImport [5C4445:nwsFollowerFramework.esp]: hides NFF's "[Add to Framework (Import)]".
Faction Function NffNoImportFaction() global
	Return Game.GetFormFromFile(0x005C4445, "nwsFollowerFramework.esp") as Faction
EndFunction

bool Function IsManagedByNff(Actor akActor) global
	If akActor == None
		Return False
	EndIf
	Faction nffFollower = NffFollowerFaction()
	Return nffFollower && akActor.GetFactionRank(nffFollower) >= 0
EndFunction

Function ExcludeFromForeignFrameworks(Actor akActor) global
	If akActor == None
		Return
	EndIf
	Faction nffNoImport = NffNoImportFaction()
	If nffNoImport
		akActor.SetFactionRank(nffNoImport, 0)
	EndIf
EndFunction
