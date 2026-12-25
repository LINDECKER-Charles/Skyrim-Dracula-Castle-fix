Scriptname DCF_LeoJournalPlayerAlias extends ReferenceAlias
{Dracula's Castle Fix: on the player alias of DCF_LeoJournalQuest. Reads the settings again when a save is loaded, for
players who change the globals from the console.}

Event OnPlayerLoadGame()
	DCF_LeoJournal journal = GetOwningQuest() as DCF_LeoJournal
	If journal
		journal.ApplySettings()
	EndIf
EndEvent
