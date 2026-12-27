Scriptname DCF_Transylvania Hidden
{Dracula's Castle Fix: the enemies around the castle in Transylvania. They all have DCF_TransylvaniaEnemiesMarker as
enable parent.}

; Safe to call at any time: before the Count's death, long after it, or in a save that is new to the patch.
Function UpdateEnemies() Global
	ObjectReference countDeath = Game.GetFormFromFile(0x00299D46, "DraculasCastle.esp") as ObjectReference
	ObjectReference enemies = Game.GetFormFromFile(0x00000860, "DraculasCastleFix.esp") as ObjectReference
	If !countDeath || !enemies
		Return
	EndIf
	Bool present = countDeath.IsDisabled() || DoEnemiesStay()
	If present && enemies.IsDisabled()
		enemies.Enable()
	ElseIf !present && enemies.IsEnabled()
		enemies.Disable()
	EndIf
EndFunction

Bool Function DoEnemiesStay() Global
	GlobalVariable setting = GetSetting()
	Return setting && setting.GetValue() != 0.0
EndFunction

Function SetEnemiesStay(Bool abStay) Global
	GlobalVariable setting = GetSetting()
	If setting
		setting.SetValue(abStay as Float)
		UpdateEnemies()
	EndIf
EndFunction

; DCF_TransylvaniaEnemiesStay.
GlobalVariable Function GetSetting() Global
	Return Game.GetFormFromFile(0x00000862, "DraculasCastleFix.esp") as GlobalVariable
EndFunction
