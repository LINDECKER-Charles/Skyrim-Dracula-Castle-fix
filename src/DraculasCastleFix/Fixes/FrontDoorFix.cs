using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Skyrim;
using static DraculasCastleFix.Fixes.ScriptEntries;

namespace DraculasCastleFix.Fixes;

/// <summary>
/// The front door asks for a key although a chain next to it opens it. DCF_FrontDoorQuest unlocks it as that chain does,
/// unless DCF_FrontDoorLocked asks for the original behavior. The door itself is not overridden: it keeps the lock level
/// and the key that this behavior needs.
/// </summary>
internal sealed class FrontDoorFix : IFix
{
    public const string SettingEditorId = "DCF_FrontDoorLocked";
    public const string QuestEditorId = "DCF_FrontDoorQuest";
    public const string MenuEditorId = "DCF_MenuQuest";
    public const string MenuScript = "DCF_Menu";

    /// <summary>Script of SkyUI, which the player may not have: it registers the menu again when a save is loaded.</summary>
    public const string SkyUiPlayerScript = "SKI_PlayerLoadGameAlias";

    private const int Persistent = (int)PlacedObject.DefaultMajorFlag.Persistent;

    public string Id => "front-door";

    public string Title => "Porte d'entrée verrouillée : une clé est demandée alors qu'une chaîne l'ouvre";

    public IReadOnlyList<ExpectedChange> Expected { get; } = [];

    public void Apply(PatchContext context)
    {
        foreach (var key in new[] { Forms.CastleFrontDoor, Forms.FrontDoorFirstChain, Forms.FrontDoorSecondChain, Forms.CastleTransportMarker })
        {
            var target = context.LinkCache.Resolve<IPlacedObjectGetter>(key);
            Overrides.Require((target.MajorRecordFlagsRaw & Persistent) != 0, Id, $"{key} devait être persistante");
        }

        var door = context.LinkCache.Resolve<IPlacedObjectGetter>(Forms.CastleFrontDoor);
        Overrides.Require(door.Lock is not null, Id, $"{Forms.CastleFrontDoor} devait être verrouillée");
        AddRecords(context.Patch);
    }

    internal static void AddRecords(SkyrimMod patch)
    {
        patch.Globals.Add(new GlobalShort(PatchForms.FrontDoorLocked, SkyrimRelease.SkyrimSE) { EditorID = SettingEditorId, Data = 0 });

        PlayerQuest.Add(
            patch,
            PatchForms.FrontDoorQuest,
            QuestEditorId,
            Script("DCF_FrontDoorPlayerAlias"),
            Script(
                "DCF_FrontDoor",
                Object("FrontDoorLocked", PatchForms.FrontDoorLocked),
                Object("FrontDoor", Forms.CastleFrontDoor),
                Object("FirstChain", Forms.FrontDoorFirstChain),
                Object("SecondChain", Forms.FrontDoorSecondChain),
                Object("CastleMarker", Forms.CastleTransportMarker)));

        // On its own quest: without SkyUI its scripts do not load, and nothing else must depend on them.
        PlayerQuest.Add(
            patch,
            PatchForms.MenuQuest,
            MenuEditorId,
            Script(SkyUiPlayerScript),
            Script(
                MenuScript,
                Object("FrontDoorLocked", PatchForms.FrontDoorLocked),
                Object("FrontDoorQuest", PatchForms.FrontDoorQuest)));
    }
}
