Scriptname SKI_ConfigBase extends Quest Hidden
{The members of SkyUI that DCF_Menu uses, declared for the compiler only. Never compiled nor shipped: the real script
comes with SkyUI, and a copy of this one would break every menu.}

String Property ModName Auto
Int Property TOP_TO_BOTTOM = 2 AutoReadOnly
Int Property OPTION_FLAG_NONE = 0x00 AutoReadOnly
Int Property OPTION_FLAG_DISABLED = 0x01 AutoReadOnly

Event OnConfigInit()
EndEvent

Event OnPageReset(String a_page)
EndEvent

Event OnSelectST()
EndEvent

Event OnDefaultST()
EndEvent

Event OnHighlightST()
EndEvent

Function SetCursorFillMode(Int a_fillMode)
EndFunction

Function AddToggleOptionST(String a_stateName, String a_text, Bool a_checked, Int a_flags = 0)
EndFunction

Function SetToggleOptionValueST(Bool a_checked, Bool a_noUpdate = False, String a_stateName = "")
EndFunction

Function SetInfoText(String a_text)
EndFunction

Function ForcePageReset()
EndFunction

Bool Function ShowMessage(String a_message, Bool a_withCancel = True, String a_acceptLabel = "$Accept", String a_cancelLabel = "$Cancel")
EndFunction
