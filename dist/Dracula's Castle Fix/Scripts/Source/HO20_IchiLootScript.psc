; Original script: Dracula's Castle by ayrasci.
; Modified by Dracula's Castle Fix. Declarations (properties) are unchanged.
; - Only the player's first activation advances the quest; re-activating Ichigato no longer re-sets
;   stage 15 and its objectives (scripts 3).
Scriptname HO20_IchiLootScript extends ObjectReference  

Quest Property HO20_KatsenbergFollowQuest Auto

Event OnActivate(ObjectReference akActionRef)

if akActionRef == Game.GetPlayer() && !HO20_KatsenbergFollowQuest.GetStageDone(15)

	HO20_KatsenbergFollowQuest.SetObjectiveCompleted(10)
	HO20_KatsenbergFollowQuest.SetObjectiveDisplayed(15)
	HO20_KatsenbergFollowQuest.SetStage(15)

endif

EndEvent
