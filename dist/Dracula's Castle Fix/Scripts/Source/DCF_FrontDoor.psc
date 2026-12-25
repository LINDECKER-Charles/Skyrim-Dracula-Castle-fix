Scriptname DCF_FrontDoor extends Quest
{Dracula's Castle Fix: on DCF_FrontDoorQuest. Applies DCF_FrontDoorLocked to the front door of the castle: once when
the patch is first loaded, then only when the setting has changed. The lock itself stays the player's: a door locked
again with the chain is left as it is.}

GlobalVariable Property FrontDoorLocked Auto
{DCF_FrontDoorLocked: 0 unlocked (default), anything else locked as in the original mod.}
ObjectReference Property FrontDoor Auto
{HO20_CastleFrontDoorRef.}
ObjectReference Property FirstChain Auto
{The chain that unlocks the door once, then gives its place to the second one (HO20_FrontDoorScript).}
ObjectReference Property SecondChain Auto
{HO20_DoorbellSol: locks and unlocks the door. The original mod disables it while the castle is away.}
ObjectReference Property CastleMarker Auto
{HO20_CastleTransportMarker01: disabled while the castle is in Transylvania.}

Int appliedSetting = -1

Event OnInit()
	ApplySetting()
EndEvent

Function ApplySetting()
	If !FrontDoorLocked || !FrontDoor || !FirstChain || !SecondChain || !CastleMarker
		Return
	EndIf
	Int setting = (FrontDoorLocked.GetValue() != 0.0) as Int
	If setting == appliedSetting
		Return
	EndIf
	appliedSetting = setting
	If setting == 1
		FrontDoor.Lock()
	Else
		UnlockAsFirstChain()
	EndIf
EndFunction

; The state the original mod leaves once its first chain has been pulled. The second chain looks the same, hangs in the
; same place, and the original mod hides it while the castle is away: it also serves the locked setting. The NoWait calls
; do not hold up an open menu.
Function UnlockAsFirstChain()
	FrontDoor.Lock(False, True)
	FirstChain.DisableNoWait()
	If IsCastleHere()
		SecondChain.EnableNoWait()
	EndIf
EndFunction

Bool Function IsCastleHere()
	Return CastleMarker.IsEnabled()
EndFunction
