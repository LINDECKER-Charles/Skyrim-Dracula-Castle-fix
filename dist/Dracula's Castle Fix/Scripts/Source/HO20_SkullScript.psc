; Original script: Dracula's Castle by ayrasci.
; Modified by Dracula's Castle Fix. Declarations (properties) are unchanged.
; - Cities menu "Back" button showed the main menu without handling its result (dead end); it now reopens
;   the travel menu (scripts 2).
Scriptname HO20_SkullScript extends ObjectReference  

ObjectReference Property HO20_GlowingSkullMarker Auto
Message Property HO20_SkullMenuBox Auto
Message Property HO20_CastleLocMenuBox01 Auto
Message Property HO20_CitiesMenuBox Auto
Message Property HO20_TownsMenuBox Auto
ObjectReference Property HO20_DawnTravMarker Auto
ObjectReference Property HO20_FalkTravMarker Auto
ObjectReference Property HO20_MarkTravMarker Auto
ObjectReference Property HO20_MortTravMarker Auto
ObjectReference Property HO20_RiftTravMarker Auto
ObjectReference Property HO20_SoliTravMarker Auto
ObjectReference Property HO20_WhitTravMarker Auto
ObjectReference Property HO20_WindTravMarker Auto
ObjectReference Property HO20_WintTravMarker Auto
ObjectReference Property HO20_DragTravMarker Auto
ObjectReference Property HO20_HelgTravMarker Auto
ObjectReference Property HO20_IvarTravMarker Auto
ObjectReference Property HO20_KartTravMarker Auto
ObjectReference Property HO20_RiveTravMarker Auto
ObjectReference Property HO20_RoriTravMarker Auto
ObjectReference Property HO20_ShorTravMarker Auto
ObjectReference Property HO20_GalTravMarker Auto
ObjectReference Property HO20_ArmTravMarker Auto
ObjectReference Property HO20_CQTravMarker Auto
ObjectReference Property HO20_CavTravMarker Auto
ObjectReference Property HO20_CastleTransportMarker01 Auto
ObjectReference Property HO20_CQTransTravMarker Auto
Sound Property HO20_TravelSound Auto
VisualEffect Property HO20_TravelVisFX Auto
VisualEffect Property HO20_TravelVisFX01 Auto
Idle Property HO20_TravelIdle Auto

Function HO20_TravelFX()

		Game.ForceThirdPerson()
		HO20_GlowingSkullMarker.Enable()
		Game.GetPlayer().PlayIdle(HO20_TravelIdle)
		HO20_TravelSound.Play(self)
		HO20_TravelVisFX.Play(Game.GetPlayer(), 3)
		Utility.Wait(2.5)
		Game.FadeOutGame(false, true, 0.5, 0.5)
		Game.EnableFastTravel()

EndFunction

Event OnActivate(ObjectReference akActionRef)

	HO20_SkullTravelMenu()

EndEvent

Function HO20_SkullTravelMenu(int aiButton = 0)

	aiButton = HO20_SkullMenuBox.Show()

	if aiButton == 0

	elseif aiButton == 1

		HO20_CastleTravelMenu01()

	elseif aiButton == 2

		HO20_CityTravelMenu()

	elseif aiButton == 3

		HO20_TownTravelMenu()

	endif

EndFunction

Function HO20_CastleTravelMenu01(int aiButton = 0)

	aiButton = HO20_CastleLocMenuBox01.Show()

	if aiButton == 0

		HO20_SkullTravelMenu()

	elseif aiButton == 1

		HO20_TravelFX()
		Game.GetPlayer().MoveTo(HO20_ArmTravMarker)
		HO20_GlowingSkullMarker.Disable()
		HO20_TravelVisFX01.Play(Game.GetPlayer(), 2)

	elseif aiButton == 2

		HO20_TravelFX()
		Game.GetPlayer().MoveTo(HO20_GalTravMarker)
		HO20_GlowingSkullMarker.Disable()
		HO20_TravelVisFX01.Play(Game.GetPlayer(), 2)

	elseif aiButton == 3

		HO20_TravelFX()
		Game.GetPlayer().MoveTo(HO20_CavTravMarker)
		HO20_GlowingSkullMarker.Disable()
		HO20_TravelVisFX01.Play(Game.GetPlayer(), 2)

	elseif aiButton == 4

		if HO20_CastleTransportMarker01.IsEnabled()

			HO20_TravelFX()
			Game.GetPlayer().MoveTo(HO20_CQTravMarker)
			HO20_GlowingSkullMarker.Disable()
			HO20_TravelVisFX01.Play(Game.GetPlayer(), 2)

		else

			HO20_TravelFX()
			Game.GetPlayer().MoveTo(HO20_CQTransTravMarker)
			HO20_GlowingSkullMarker.Disable()
			HO20_TravelVisFX01.Play(Game.GetPlayer(), 2)

		endif

	endif

EndFunction

Function HO20_CityTravelMenu(int aiButton = 0)

	aiButton = HO20_CitiesMenuBox.Show()

	if aiButton == 0

		HO20_SkullTravelMenu()

	elseif aiButton == 1

		HO20_TravelFX()
		Game.FastTravel(HO20_DawnTravMarker)
		HO20_GlowingSkullMarker.Disable()
		HO20_TravelVisFX01.Play(Game.GetPlayer(), 2)

	elseif aiButton == 2

		HO20_TravelFX()
		Game.FastTravel(HO20_FalkTravMarker)
		HO20_GlowingSkullMarker.Disable()
		HO20_TravelVisFX01.Play(Game.GetPlayer(), 2)

	elseif aiButton == 3

		HO20_TravelFX()
		Game.FastTravel(HO20_MarkTravMarker)
		HO20_GlowingSkullMarker.Disable()
		HO20_TravelVisFX01.Play(Game.GetPlayer(), 2)

	elseif aiButton == 4

		HO20_TravelFX()
		Game.FastTravel(HO20_MortTravMarker)
		HO20_GlowingSkullMarker.Disable()
		HO20_TravelVisFX01.Play(Game.GetPlayer(), 2)

	elseif aiButton == 5

		HO20_TravelFX()
		Game.FastTravel(HO20_RiftTravMarker)
		HO20_GlowingSkullMarker.Disable()
		HO20_TravelVisFX01.Play(Game.GetPlayer(), 2)

	elseif aiButton == 6

		HO20_TravelFX()
		Game.FastTravel(HO20_SoliTravMarker)
		HO20_GlowingSkullMarker.Disable()
		HO20_TravelVisFX01.Play(Game.GetPlayer(), 2)

	elseif aiButton == 7

		HO20_TravelFX()
		Game.FastTravel(HO20_WhitTravMarker)
		HO20_GlowingSkullMarker.Disable()
		HO20_TravelVisFX01.Play(Game.GetPlayer(), 2)

	elseif aiButton == 8

		HO20_TravelFX()
		Game.FastTravel(HO20_WindTravMarker)
		HO20_GlowingSkullMarker.Disable()
		HO20_TravelVisFX01.Play(Game.GetPlayer(), 2)

	elseif aiButton == 9

		HO20_TravelFX()
		Game.FastTravel(HO20_WintTravMarker)
		HO20_GlowingSkullMarker.Disable()
		HO20_TravelVisFX01.Play(Game.GetPlayer(), 2)

	endif

EndFunction

Function HO20_TownTravelMenu(int aiButton = 0)

	aiButton = HO20_TownsMenuBox.Show()

	if aiButton == 0

		HO20_SkullTravelMenu()

	elseif aiButton == 1

		HO20_TravelFX()
		Game.FastTravel(HO20_DragTravMarker)
		HO20_GlowingSkullMarker.Disable()
		HO20_TravelVisFX01.Play(Game.GetPlayer(), 2)

	elseif aiButton == 2

		HO20_TravelFX()
		Game.FastTravel(HO20_HelgTravMarker)
		HO20_GlowingSkullMarker.Disable()
		HO20_TravelVisFX01.Play(Game.GetPlayer(), 2)

	elseif aiButton == 3

		HO20_TravelFX()
		Game.FastTravel(HO20_IvarTravMarker)
		HO20_GlowingSkullMarker.Disable()
		HO20_TravelVisFX01.Play(Game.GetPlayer(), 2)

	elseif aiButton == 4

		HO20_TravelFX()
		Game.FastTravel(HO20_KartTravMarker)
		HO20_GlowingSkullMarker.Disable()
		HO20_TravelVisFX01.Play(Game.GetPlayer(), 2)

	elseif aiButton == 5

		HO20_TravelFX()
		Game.FastTravel(HO20_RiveTravMarker)
		HO20_GlowingSkullMarker.Disable()
		HO20_TravelVisFX01.Play(Game.GetPlayer(), 2)

	elseif aiButton == 6

		HO20_TravelFX()
		Game.FastTravel(HO20_RoriTravMarker)
		HO20_GlowingSkullMarker.Disable()
		HO20_TravelVisFX01.Play(Game.GetPlayer(), 2)

	elseif aiButton == 7

		HO20_TravelFX()
		Game.FastTravel(HO20_ShorTravMarker)
		HO20_GlowingSkullMarker.Disable()
		HO20_TravelVisFX01.Play(Game.GetPlayer(), 2)

	endif

EndFunction
