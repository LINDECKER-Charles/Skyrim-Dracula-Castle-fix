; Original script: Dracula's Castle by ayrasci.
; Modified by Dracula's Castle Fix.
; - Dismiss the speaker (akSpeaker) instead of whatever the shared Animal alias holds (followers BUG 1).
;BEGIN FRAGMENT CODE - Do not edit anything between this and the end comment
;NEXT FRAGMENT INDEX 1
Scriptname HO20_CF01 Extends TopicInfo Hidden

;BEGIN FRAGMENT Fragment_0
Function Fragment_0(ObjectReference akSpeakerRef)
Actor akSpeaker = akSpeakerRef as Actor
;BEGIN CODE
(GetOwningQuest() as HO20_CastleFollowerScript).DismissAnimalActor(akSpeaker)
;END CODE
EndFunction
;END FRAGMENT

;END FRAGMENT CODE - Do not edit anything between this and the begin comment
