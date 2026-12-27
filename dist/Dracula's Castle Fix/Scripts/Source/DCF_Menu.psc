Scriptname DCF_Menu extends SKI_ConfigBase
{Dracula's Castle Fix: page of the patch in the menu of SkyUI, on DCF_MenuQuest. Without SkyUI this script does not
load, so no other script may name it: the globals can be set from the console instead.}

GlobalVariable Property FrontDoorLocked Auto
{DCF_FrontDoorLocked.}
DCF_FrontDoor Property FrontDoorQuest Auto

Event OnConfigInit()
	ModName = "Dracula's Castle Fix"
EndEvent

Event OnPageReset(String asPage)
	SetCursorFillMode(TOP_TO_BOTTOM)
	AddToggleOptionST("FrontDoor", "Lock the front door", IsFrontDoorLocked())
	AddToggleOptionST("TransylvaniaEnemies", "Keep the enemies of Transylvania", DCF_Transylvania.DoEnemiesStay())
	DCF_LeoJournal journal = GetLeoJournal()
	If journal
		Bool over = journal.IsStoryOver()
		Bool completed = journal.IsStoryCompleted()
		AddToggleOptionST("LeoStory", "Move Leo's quest to completed", completed, FlagsIf(over && !completed))
		AddToggleOptionST("LeoTracker", "Track Leo", journal.IsTrackerShown(), FlagsIf(over))
	EndIf
EndEvent

Int Function FlagsIf(Bool abAvailable)
	If abAvailable
		Return OPTION_FLAG_NONE
	EndIf
	Return OPTION_FLAG_DISABLED
EndFunction

; DCF_LeoJournalQuest. No property: saves already hold this script.
DCF_LeoJournal Function GetLeoJournal()
	Return Game.GetFormFromFile(0x00000852, "DraculasCastleFix.esp") as DCF_LeoJournal
EndFunction

Bool Function IsFrontDoorLocked()
	Return FrontDoorLocked && FrontDoorLocked.GetValue() != 0.0
EndFunction

Function SetFrontDoorLocked(Bool abLocked)
	If !FrontDoorLocked
		Return
	EndIf
	FrontDoorLocked.SetValue(abLocked as Float)
	SetToggleOptionValueST(abLocked)
	If FrontDoorQuest
		FrontDoorQuest.ApplySetting()
	EndIf
EndFunction

State FrontDoor
	Event OnSelectST()
		SetFrontDoorLocked(!IsFrontDoorLocked())
	EndEvent

	Event OnDefaultST()
		SetFrontDoorLocked(False)
	EndEvent

	Event OnHighlightST()
		SetInfoText("Off (default): the front door of the castle is unlocked.\nOn: it is locked, as in the original mod. No key is needed: pull the chain to the right of the door.")
	EndEvent
EndState

Function SetTransylvaniaEnemiesStay(Bool abStay)
	DCF_Transylvania.SetEnemiesStay(abStay)
	SetToggleOptionValueST(abStay)
EndFunction

State TransylvaniaEnemies
	Event OnSelectST()
		SetTransylvaniaEnemiesStay(!DCF_Transylvania.DoEnemiesStay())
	EndEvent

	Event OnDefaultST()
		SetTransylvaniaEnemiesStay(False)
	EndEvent

	Event OnHighlightST()
		SetInfoText("Off (default): once the Count is dead, the enemies around the castle in Transylvania leave, like those inside it.\nOn: they stay, as in the original mod.")
	EndEvent
EndState

State LeoStory
	Event OnSelectST()
		If ShowMessage("Move \"A Horrible Night to Have a Curse\" to the completed quests? This cannot be undone.", True, "Yes", "No")
			GetLeoJournal().CompleteStory()
			ForcePageReset()
		EndIf
	EndEvent

	Event OnHighlightST()
		DCF_LeoJournal journal = GetLeoJournal()
		If journal.IsStoryCompleted()
			SetInfoText("Done: \"A Horrible Night to Have a Curse\" is in the completed quests. This cannot be undone.")
		ElseIf journal.IsStoryOver()
			SetInfoText("Off (default): the finished quest stays with the active ones, as in the original mod.\nOn: it moves to the completed quests, and \"Track Leo\" to the miscellaneous ones. Leo stays a follower. This cannot be undone.")
		Else
			SetInfoText("Not available yet: \"A Horrible Night to Have a Curse\" is not finished. Its last step is to talk to Leo after the final fight.")
		EndIf
	EndEvent
EndState

State LeoTracker
	Event OnSelectST()
		SetLeoTracked(!GetLeoJournal().IsTrackerShown())
	EndEvent

	Event OnDefaultST()
		SetLeoTracked(True)
	EndEvent

	Event OnHighlightST()
		If GetLeoJournal().IsStoryOver()
			SetInfoText("On (default): the journal has the objective \"Track Leo\".\nOff: no objective and no marker. Leo stays a follower, and you can turn this on again at any time.")
		Else
			SetInfoText("Not available yet: \"Track Leo\" appears at the end of \"A Horrible Night to Have a Curse\".")
		EndIf
	EndEvent
EndState

Function SetLeoTracked(Bool abTracked)
	GetLeoJournal().SetTrackerShown(abTracked)
	SetToggleOptionValueST(abTracked)
EndFunction
