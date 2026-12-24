Scriptname DCF_Menu extends SKI_ConfigBase
{Dracula's Castle Fix: page of the patch in the menu of SkyUI, on DCF_MenuQuest. Without SkyUI this script does not
load, so no other script may name it: the global can be set from the console instead.}

GlobalVariable Property FrontDoorLocked Auto
{DCF_FrontDoorLocked.}
DCF_FrontDoor Property FrontDoorQuest Auto

Event OnConfigInit()
	ModName = "Dracula's Castle Fix"
EndEvent

Event OnPageReset(String asPage)
	SetCursorFillMode(TOP_TO_BOTTOM)
	AddToggleOptionST("FrontDoor", "Lock the front door", IsFrontDoorLocked())
EndEvent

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
