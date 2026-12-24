Scriptname DCF_MaintenancePlayerAlias extends ReferenceAlias
{Dracula's Castle Fix: on the player alias of DCF_MaintenanceQuest. Repairs, on every game load, the state
the original scripts leaked into existing saves.}

MusicType Property CastleMusic Auto
{HO20_CastleEntrance: pushed globally by the original organ script.}
MusicType Property NoMusic Auto
{_NONE: pushed globally by the original organ script.}
ObjectReference Property CastleOrgan Auto
{The organ reference (HO20_CastleOrganScript).}
Actor[] Property Familiars Auto
{Scourge, Pazuzu and the two friendly castle guards.}
ObjectReference[] Property TestCellDuplicates Auto
{Stray copies in the author's test cell, without enable parent.}
Faction Property PlayerPotentialAnimalFaction Auto
Faction Property CurrentFollowerFaction Auto

Event OnInit()
	Maintain()
EndEvent

Event OnPlayerLoadGame()
	Maintain()
EndEvent

Event OnUpdate()
	PurgeCastleMusic()
EndEvent

Function Maintain()
	PurgeCastleMusic()
	PurgeOrganSilence()
	ReleaseFamiliars()
	DisableTestCellDuplicates()
	CatchUpIchigatoQuest()
	PoseNocturnalShrine()
EndFunction

; MusicType.Remove() drops one entry of the type from the engine's queue, whoever added it: the leaked push, or the
; entry of the cell the player is in. The engine only adds a cell's entry again when the music type changes from one
; cell to the next, so a Remove() inside the castle mutes all of it. Hence outside only; when the save was loaded
; inside, wait until the player leaves.
Function PurgeCastleMusic()
	If !CastleMusic
		Return
	EndIf
	If DCF_Music.IsCastleMusicArea(Game.GetPlayer())
		RegisterForSingleUpdate(10.0)
	Else
		CastleMusic.Remove()
	EndIf
EndFunction

; The organ's silence never outlives its cell. _NONE (older versions) is also the music of Tamriel itself: removing
; that entry leaves silence, so it changes nothing there.
Function PurgeOrganSilence()
	If !CastleOrgan || Game.GetPlayer().GetParentCell() == CastleOrgan.GetParentCell()
		Return
	EndIf
	MusicType silence = DCF_Music.OrganSilence()
	If silence
		silence.Remove()
	EndIf
	HO20_CastleOrganScript organ = CastleOrgan as HO20_CastleOrganScript
	If NoMusic && organ && organ.OrganMusic == 0
		NoMusic.Remove()
	EndIf
EndFunction

; Familiars not currently following: no foreign recruit, no foreign Import, no stale teammate flag.
Function ReleaseFamiliars()
	If !Familiars
		Return
	EndIf
	Int i = Familiars.Length
	While i > 0
		i -= 1
		Actor familiar = Familiars[i]
		If familiar && !familiar.IsDead()
			If PlayerPotentialAnimalFaction
				familiar.RemoveFromFaction(PlayerPotentialAnimalFaction)
			EndIf
			DCF_Compat.ExcludeFromForeignFrameworks(familiar)
			If CurrentFollowerFaction && familiar.GetFactionRank(CurrentFollowerFaction) < 0 && familiar.IsPlayerTeammate()
				familiar.SetPlayerTeammate(false)
			EndIf
		EndIf
	EndWhile
EndFunction

Function DisableTestCellDuplicates()
	If !TestCellDuplicates
		Return
	EndIf
	Int i = TestCellDuplicates.Length
	While i > 0
		i -= 1
		ObjectReference duplicate = TestCellDuplicates[i]
		If duplicate && duplicate.IsEnabled()
			duplicate.Disable()
		EndIf
	EndWhile
EndFunction

; HO20_IchiRef: his badge may have been looted without the quest advancing. No property: saves already hold this script.
Function CatchUpIchigatoQuest()
	HO20_IchiLootScript ichigato = Game.GetFormFromFile(0x002955B4, "DraculasCastle.esp") as HO20_IchiLootScript
	If ichigato
		ichigato.CatchUp()
	EndIf
EndFunction

; Daedric Shrines (man_ShrineOfNocturnal is a record of its own) makes the hall's statue too tall: the marker swaps
; the shrine of Nocturnal for a smaller reference. No property: saves already hold this script.
Function PoseNocturnalShrine()
	ObjectReference marker = Game.GetFormFromFile(0x00000820, "DraculasCastleFix.esp") as ObjectReference
	If !marker
		Return
	EndIf
	Bool replaced = Game.GetFormFromFile(0x00005A98, "man_DaedricShrines.esp") != None
	If replaced && marker.IsDisabled()
		marker.Enable()
	ElseIf !replaced && !marker.IsDisabled()
		marker.Disable()
	EndIf
EndFunction
