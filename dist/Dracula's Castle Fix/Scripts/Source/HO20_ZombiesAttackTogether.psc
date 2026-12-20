; Original script: Dracula's Castle by ayrasci.
; Modified by Dracula's Castle Fix. Declarations (properties) are unchanged.
; - (aeCombatState == 1 || 2) was always true: the partner attacked the player on every combat state change,
;   including leaving combat. Now only on entering combat, against the actual target, if the partner is alive
;   and enabled (hostility B6).
Scriptname HO20_ZombiesAttackTogether extends ObjectReference  

Actor Property OtherZombie Auto

Event OnCombatStateChanged(Actor akTarget, int aeCombatState)

	if aeCombatState == 1 && akTarget && OtherZombie && !OtherZombie.IsDead() && !OtherZombie.IsDisabled()

		OtherZombie.StartCombat(akTarget)

	endif

EndEvent
