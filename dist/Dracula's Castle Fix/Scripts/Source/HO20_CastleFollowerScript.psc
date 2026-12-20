; Original script: Dracula's Castle by ayrasci.
; Modified by Dracula's Castle Fix. Declarations (properties, flags) are unchanged; only function bodies
; changed and functions were added.
; - DismissAnimalActor(Actor): dismisses the actor spoken to instead of whatever the shared alias holds;
;   a None alias no longer reports a fake success (followers BUG 1).
; - DismissAnimalActor: never touches a pet another follower framework (NFF) still manages; releases our
;   alias only and tells the player where to dismiss it (followers BUG 1).
; - DismissAnimalActor: SetPlayerTeammate(false) + StopCombatAlarm on dismiss; the pet no longer stays a
;   teammate offered to foreign frameworks' Import (followers BUG 2).
; - DismissAnimalActor: sends the pet home through its HO20_PetHomeScript (followers BUG 4/6).
; - DismissAnimal(): kept for HO20_AnimalAliasScript, now a wrapper over DismissAnimalActor (followers BUG 1).
; - SetAnimal: excludes the pet from NFF's Import and dismisses the familiar already in the single Animal
;   alias instead of silently displacing it (followers BUG 2/3).
; - DismissFollower: None guard on the (unfilled) follower alias (followers BUG 1 pattern).
Scriptname HO20_CastleFollowerScript extends Quest Conditional

GlobalVariable Property pPlayerFollowerCount Auto
ReferenceAlias Property pFollowerAlias Auto
ReferenceAlias property pAnimalAlias Auto
Faction Property pDismissedFollower Auto
Faction Property pCurrentHireling Auto
Message Property  FollowerDismissMessage Auto
Message Property AnimalDismissMessage Auto
Message Property  FollowerDismissMessageWedding Auto
Message Property  FollowerDismissMessageCompanions Auto
Message Property  FollowerDismissMessageCompanionsMale Auto
Message Property  FollowerDismissMessageCompanionsFemale Auto
Message Property  FollowerDismissMessageWait Auto
SetHirelingRehire Property HirelingRehireScript Auto

;Property to tell follower to say dismissal line
Int Property iFollowerDismiss Auto Conditional

; PATCH 1.9: 77615: remove unplayable hunting bow when follower is dismissed
Weapon Property FollowerHuntingBow Auto
Ammo Property FollowerIronArrow Auto


Function SetFollower(ObjectReference FollowerRef)

	actor FollowerActor = FollowerRef as Actor
	FollowerActor.RemoveFromFaction(pDismissedFollower)
	If FollowerActor.GetRelationshipRank(Game.GetPlayer()) < 3 && FollowerActor.GetRelationshipRank(Game.GetPlayer()) >= 0
		FollowerActor.SetRelationshipRank(Game.GetPlayer(), 3)
	EndIf
	FollowerActor.SetPlayerTeammate()
	;FollowerActor.SetAV("Morality", 0)
	pFollowerAlias.ForceRefTo(FollowerActor)
	pPlayerFollowerCount.SetValue(1)
	
EndFunction

Function SetAnimal(ObjectReference AnimalRef)

	actor AnimalActor= AnimalRef as Actor
	If AnimalActor == None
		Return
	EndIf
	DCF_Compat.ExcludeFromForeignFrameworks(AnimalActor)
	Actor previous = pAnimalAlias.GetActorRef()
	If previous && previous != AnimalActor && !previous.IsDead()
		DismissAnimalActor(previous)
	EndIf
	;don't allow lockpicking
	AnimalActor.SetAV("Lockpicking", 0)
	AnimalActor.SetRelationshipRank(Game.GetPlayer(), 3)
	AnimalActor.SetPlayerTeammate(abCanDoFavor = true)
	pAnimalAlias.ForceRefTo(AnimalActor)
	AnimalActor.AllowPCDialogue(True)
	
EndFunction

Function FollowerWait()

	actor FollowerActor = pFollowerAlias.GetActorRef() as Actor
	FollowerActor.SetAv("WaitingForPlayer", 1)
	;SetObjectiveDisplayed(10, abforce = true)
	;follower will wait 3 days
	pFollowerAlias.RegisterForUpdateGameTime(72)

EndFunction

Function AnimalWait()

	actor AnimalActor = pAnimalAlias.GetActorRef() as Actor
	AnimalActor.SetAv("WaitingForPlayer", 1)
	;SetObjectiveDisplayed(20, abforce = true)
	;follower will wait 3 days
	pAnimalAlias.RegisterForUpdateGameTime(72)

EndFunction

Function FollowerFollow()

	actor FollowerActor = pFollowerAlias.GetActorRef() as Actor
	FollowerActor.SetAv("WaitingForPlayer", 0)
	SetObjectiveDisplayed(10, abdisplayed = false)

EndFunction

Function AnimalFollow()

	actor AnimalActor = pAnimalAlias.GetActorRef() as Actor
	AnimalActor.SetAv("WaitingForPlayer", 0)
	SetObjectiveDisplayed(20, abdisplayed = false)

EndFunction

Function DismissFollower(Int iMessage = 0, Int iSayLine = 1)

	If pFollowerAlias && pFollowerAlias.GetActorRef() && pFollowerAlias.GetActorRef().IsDead() == False
		If iMessage == 0
			FollowerDismissMessage.Show()
		ElseIf iMessage == 1
			FollowerDismissMessageWedding.Show()
		ElseIf iMessage == 2
			FollowerDismissMessageCompanions.Show()
		ElseIf iMessage == 3
			FollowerDismissMessageCompanionsMale.Show()
		ElseIf iMessage == 4
			FollowerDismissMessageCompanionsFemale.Show()
		ElseIf iMessage == 5
			FollowerDismissMessageWait.Show()
		Else
			;failsafe
			FollowerDismissMessage.Show()
		EndIf
		actor DismissedFollowerActor = pFollowerAlias.GetActorRef() as Actor
		DismissedFollowerActor.StopCombatAlarm()
		DismissedFollowerActor.AddToFaction(pDismissedFollower)
		DismissedFollowerActor.SetPlayerTeammate(false)
		DismissedFollowerActor.RemoveFromFaction(pCurrentHireling)
		DismissedFollowerActor.SetAV("WaitingForPlayer", 0)	

		; PATCH 1.9: 77615: remove unplayable hunting bow when follower is dismissed
		DismissedFollowerActor.RemoveItem(FollowerHuntingBow, 999, true)
		DismissedFollowerActor.RemoveItem(FollowerIronArrow, 999, true)
		; END Patch 1.9 fix

		;hireling rehire function
		HirelingRehireScript.DismissHireling(DismissedFollowerActor.GetActorBase())
		If iSayLine == 1
			iFollowerDismiss = 1
			DismissedFollowerActor.EvaluatePackage()
			;Wait for follower to say line
			Utility.Wait(2)
		EndIf
		pFollowerAlias.Clear()
		iFollowerDismiss = 0
		;don't set count to 0 if Companions have replaced follower
		If iMessage == 2
			;do nothing
		Else
			pPlayerFollowerCount.SetValue(0)
		EndIf
	EndIf

EndFunction

Function DismissAnimal()

	If pAnimalAlias
		DismissAnimalActor(pAnimalAlias.GetActorRef())
	EndIf

EndFunction

Function DismissAnimalActor(Actor akPet)

	If akPet == None || akPet.IsDead()
		Return
	EndIf

	; Ownership is decided before anything is cleared: Clear() strips the alias' CurrentFollowerFaction.
	Bool inOurAlias = pAnimalAlias.GetActorRef() == akPet
	Bool foreign = DCF_Compat.IsManagedByNff(akPet)
	If !foreign && !inOurAlias
		foreign = akPet.GetFactionRank(Game.GetForm(0x0005C84E) as Faction) >= 0 ; CurrentFollowerFaction
	EndIf

	If foreign
		If inOurAlias
			pAnimalAlias.UnregisterForUpdateGameTime()
			pAnimalAlias.Clear()
			Debug.Notification("This companion is also managed by another follower framework: dismiss it there too.")
		Else
			Debug.Notification("This companion is managed by another follower framework: dismiss it there.")
		EndIf
		Return
	EndIf

	; Ours, or a stale teammate left behind by the original script: full cleanup.
	akPet.SetActorValue("WaitingForPlayer", 0)
	akPet.SetActorValue("Variable04", 0)
	akPet.StopCombatAlarm()
	akPet.SetPlayerTeammate(false)
	If inOurAlias
		pAnimalAlias.UnregisterForUpdateGameTime()
		pAnimalAlias.Clear()
	EndIf
	AnimalDismissMessage.Show()

	HO20_PetHomeScript home = (akPet as ObjectReference) as HO20_PetHomeScript
	If home
		home.SendHome()
	Else
		akPet.EvaluatePackage()
	EndIf

EndFunction

