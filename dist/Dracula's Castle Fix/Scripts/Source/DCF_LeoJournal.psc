Scriptname DCF_LeoJournal extends Quest
{Dracula's Castle Fix: on DCF_LeoJournalQuest, a miscellaneous quest whose only objective tracks Leo. Applies
DCF_LeoStoryCompleted and DCF_LeoTrackerHidden to the journal, once the story of HO20_KatsenbergFollowQuest is over.
That quest is never stopped: its dialogue, its packages and its alias are what makes Leo a follower.}

GlobalVariable Property StoryCompleted Auto
{DCF_LeoStoryCompleted: anything but 0 moves the finished story to the completed quests. The game cannot undo it.}
GlobalVariable Property TrackerHidden Auto
{DCF_LeoTrackerHidden: anything but 0 removes the objective that tracks Leo.}
Quest Property Story Auto
{HO20_KatsenbergFollowQuest.}
Actor Property Leo Auto
{HO20_KatsRef.}

; The last stage of the story, set by the last talk with Leo, and its objective "Track Leo".
Int Property StoryEnd = 65 AutoReadOnly
Int Property LeoAliasId = 1 AutoReadOnly
Int Property TrackerObjective = 10 AutoReadOnly

Event OnInit()
	ApplySettings()
EndEvent

Bool Function IsStoryOver()
	Return Story && Story.GetStageDone(StoryEnd)
EndFunction

Bool Function IsStoryCompleted()
	Return Story && Story.IsCompleted()
EndFunction

Bool Function IsTrackerShown()
	Return !TrackerHidden || TrackerHidden.GetValue() == 0.0
EndFunction

Function CompleteStory()
	If StoryCompleted
		StoryCompleted.SetValue(1.0)
		ApplySettings()
	EndIf
EndFunction

Function SetTrackerShown(Bool abShown)
	If TrackerHidden
		TrackerHidden.SetValue((!abShown) as Float)
		ApplySettings()
	EndIf
EndFunction

Function ApplySettings()
	If !IsStoryOver()
		Return
	EndIf
	If StoryCompleted && StoryCompleted.GetValue() != 0.0 && !Story.IsCompleted()
		CloseStory()
	EndIf
	Bool closed = Story.IsCompleted()
	Bool shown = IsTrackerShown()
	ShowObjective(Story, StoryEnd, shown && !closed)
	ShowObjective(Self, TrackerObjective, shown && closed && CanTrackLeo())
EndFunction

; The story can end with older objectives still open, when its steps were not done in order.
Function CloseStory()
	ShowObjective(Story, StoryEnd, False)
	CompleteOpenObjective(16)
	Int objective = 5
	While objective < StoryEnd
		CompleteOpenObjective(objective)
		objective += 5
	EndWhile
	Story.CompleteQuest()
EndFunction

Function CompleteOpenObjective(Int aiObjective)
	If Story.IsObjectiveDisplayed(aiObjective) && !Story.IsObjectiveCompleted(aiObjective)
		Story.SetObjectiveCompleted(aiObjective)
	EndIf
EndFunction

Function ShowObjective(Quest akQuest, Int aiObjective, Bool abShown)
	If akQuest.IsObjectiveDisplayed(aiObjective) != abShown
		akQuest.SetObjectiveDisplayed(aiObjective, abShown)
	EndIf
EndFunction

; Leo is disabled until the player first comes near the castle: the alias may have been left empty at the start.
Bool Function CanTrackLeo()
	If !Leo || Leo.IsDead() || Leo.IsDisabled()
		Return False
	EndIf
	ReferenceAlias tracked = GetAlias(LeoAliasId) as ReferenceAlias
	If tracked && !tracked.GetReference()
		tracked.ForceRefTo(Leo)
	EndIf
	Return tracked != None
EndFunction
