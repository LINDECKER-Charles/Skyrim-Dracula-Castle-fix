; Original script: Dracula's Castle by ayrasci.
; Modified by Dracula's Castle Fix. Declarations (properties) are unchanged.
; - Taking the badge advances the quest too: loot menus (QuickLoot) empty a body without activating it.
; - The quest advances once and never goes back: re-activating Ichigato no longer re-sets stage 15 and its
;   objectives (scripts 3).
Scriptname HO20_IchiLootScript extends ObjectReference  

Quest Property HO20_KatsenbergFollowQuest Auto

Event OnActivate(ObjectReference akActionRef)

	If akActionRef == Game.GetPlayer()
		AdvanceQuest()
	EndIf

EndEvent

Event OnItemRemoved(Form akBaseItem, int aiItemCount, ObjectReference akItemReference, ObjectReference akDestContainer)

	If akDestContainer == Game.GetPlayer() && akBaseItem == SoulReaperBadge()
		AdvanceQuest()
	EndIf

EndEvent

; For the maintenance quest: a badge taken before this script listened to it.
Function CatchUp()

	Form badge = SoulReaperBadge()
	If badge && Game.GetPlayer().GetItemCount(badge) > 0
		AdvanceQuest()
	EndIf

EndFunction

; HO20_SoulReaperBadge, resolved here because a property added to a script that a save already holds may stay None.
Form Function SoulReaperBadge()
	Return Game.GetFormFromFile(0x002955B3, "DraculasCastle.esp")
EndFunction

Function AdvanceQuest()

	Quest katsQuest = HO20_KatsenbergFollowQuest
	If !katsQuest || katsQuest.GetStageDone(15)
		Return
	EndIf

	Int stage = katsQuest.GetStage()
	If stage < 15
		katsQuest.SetObjectiveCompleted(10)
		katsQuest.SetObjectiveDisplayed(15)
		katsQuest.SetStage(15)
		Return
	EndIf

	; The story went on without him (killing the hall's necromancers sets stage 25): only settle the objectives.
	If katsQuest.IsObjectiveDisplayed(10) && !katsQuest.IsObjectiveCompleted(10)
		katsQuest.SetObjectiveCompleted(10)
	EndIf
	; Leo only talks about Ichigato, which completes objective 15, before stage 35.
	If stage < 35 && !katsQuest.IsObjectiveDisplayed(15) && !katsQuest.IsObjectiveCompleted(15)
		katsQuest.SetObjectiveDisplayed(15)
	EndIf

EndFunction
