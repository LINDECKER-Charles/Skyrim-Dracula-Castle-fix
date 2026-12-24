Scriptname DCF_FrontDoorPlayerAlias extends ReferenceAlias
{Dracula's Castle Fix: on the player alias of DCF_FrontDoorQuest. Reads the setting again when a save is loaded, for
players who change the global from the console.}

Event OnPlayerLoadGame()
	DCF_FrontDoor frontDoorQuest = GetOwningQuest() as DCF_FrontDoor
	If frontDoorQuest
		frontDoorQuest.ApplySetting()
	EndIf
EndEvent
