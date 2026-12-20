; Original script: Dracula's Castle by ayrasci.
; Modified by Dracula's Castle Fix. Declarations (properties) are unchanged.
; - Acts on Self instead of the HalloPet property, correct for every reference of the base (followers BUG 4).
; - Never teleports an actor that follows the player (teammate or CurrentFollowerFaction) (followers BUG 4).
; - No sound/teleport when the actor is already home; teleport guarded against re-entry (followers BUG 4).
; - SendHome(): called by the fixed castle dismiss to send a dismissed familiar home (followers BUG 1/6).
Scriptname HO20_PetHomeScript extends ObjectReference  

Actor Property HalloPet Auto
Package Property HalloPackage Auto
ObjectReference Property PetHomeMarker Auto
Sound Property MAGConjurePortal Auto
VisualEffect  Property MGTeleportOutEffect Auto

Event OnPackageStart(Package akNewPackage)

	if (akNewPackage == HalloPackage)

		SendHome(false)

	endif

EndEvent

; abEvaluate: re-evaluate the AI when already home. False from OnPackageStart, where the package
; has just started and a re-evaluation would only restart it.
; The Teleporting state covers the guards too: the dismiss and the package start it triggers arrive together.
Function SendHome(Bool abEvaluate = true)

	GoToState("Teleporting")
	TeleportHome(abEvaluate)
	GoToState("")

EndFunction

Function TeleportHome(Bool abEvaluate)

	Actor pet = (Self as ObjectReference) as Actor
	If pet == None || pet.IsDead() || PetHomeMarker == None
		Return
	EndIf
	If pet.IsPlayerTeammate() || pet.GetFactionRank(Game.GetForm(0x0005C84E) as Faction) >= 0 ; CurrentFollowerFaction
		Return
	EndIf
	If IsAtHome(pet)
		If abEvaluate
			pet.EvaluatePackage()
		EndIf
		Return
	EndIf

	MAGConjurePortal.Play(pet)
	MGTeleportOutEffect.Play(pet, 3)
	Utility.Wait(2)
	pet.MoveTo(PetHomeMarker)
	pet.EvaluatePackage()

EndFunction

Bool Function IsAtHome(Actor akPet)

	If PetHomeMarker.IsInInterior()
		Cell homeCell = PetHomeMarker.GetParentCell()
		Return homeCell && akPet.GetParentCell() == homeCell
	EndIf
	WorldSpace homeWorld = PetHomeMarker.GetWorldSpace()
	Return homeWorld && akPet.GetWorldSpace() == homeWorld && akPet.GetDistance(PetHomeMarker) < 2048.0

EndFunction

State Teleporting

	Event OnPackageStart(Package akNewPackage)
	EndEvent

	Function SendHome(Bool abEvaluate = true)
	EndFunction

EndState
