Scriptname DCF_BridgeRescue extends ObjectReference
{Dracula's Castle Fix: on the trigger box under the castle bridge, where the ceiling is too low for an actor.
A follower that stays in it while the player is up on the bridge is put back at the end of the bridge.}

ObjectReference Property BridgeEnd Auto
{Marker on the bridge, at the end away from the castle.}
Float Property BridgeLevel Auto
{A player standing above this height is on the bridge or its approaches, not under it.}
Float Property Patience = 5.0 Auto
{Seconds between two checks: a follower that only walks through is left alone.}

Actor[] Inside

Event OnTriggerEnter(ObjectReference akActionRef)
	Actor follower = akActionRef as Actor
	If follower && follower != Game.GetPlayer() && follower.IsPlayerTeammate()
		Remember(follower)
		RegisterForSingleUpdate(Patience)
	EndIf
EndEvent

Event OnTriggerLeave(ObjectReference akActionRef)
	Actor follower = akActionRef as Actor
	If follower
		Forget(follower)
	EndIf
EndEvent

; The player left before the last check: a follower still remembered is checked again on return.
Event OnCellAttach()
	RegisterForSingleUpdate(Patience)
EndEvent

Event OnUpdate()
	If !Inside || Game.GetPlayer().GetWorldSpace() != GetWorldSpace()
		Return
	EndIf
	Bool playerOnBridge = Game.GetPlayer().GetPositionZ() > BridgeLevel
	Bool someoneWaits = false
	Int i = Inside.Length
	While i > 0
		i -= 1
		Actor follower = Inside[i]
		If follower
			If follower.IsDead() || !follower.IsPlayerTeammate() || !follower.Is3DLoaded()
				Inside[i] = None
			ElseIf playerOnBridge
				Inside[i] = None
				follower.MoveTo(BridgeEnd)
			Else
				someoneWaits = true
			EndIf
		EndIf
	EndWhile
	If someoneWaits
		RegisterForSingleUpdate(Patience)
	EndIf
EndEvent

Function Remember(Actor follower)
	If !Inside
		Inside = new Actor[16]
	EndIf
	If Inside.Find(follower) < 0
		Int free = Inside.Find(None)
		If free >= 0
			Inside[free] = follower
		EndIf
	EndIf
EndFunction

Function Forget(Actor follower)
	If Inside
		Int i = Inside.Find(follower)
		If i >= 0
			Inside[i] = None
		EndIf
	EndIf
EndFunction
