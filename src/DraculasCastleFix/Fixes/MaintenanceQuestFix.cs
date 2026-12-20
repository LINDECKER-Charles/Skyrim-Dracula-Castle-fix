using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Plugins.Records;
using Mutagen.Bethesda.Skyrim;

namespace DraculasCastleFix.Fixes;

/// <summary>
/// Repairs state that existing saves already carry, on every game load: the castle music the old organ script pushed
/// into every dungeon (and its global silence), familiars left as player teammates or recruitable by frameworks, and
/// the test-cell copies. New quest DCF_MaintenanceQuest (start game enabled), alias 0 forced to the player, alias
/// script DCF_MaintenancePlayerAlias (src/Papyrus). Property names must match that script.
/// </summary>
internal sealed class MaintenanceQuestFix : IFix
{
    public const string QuestEditorId = "DCF_MaintenanceQuest";
    public const string AliasScript = "DCF_MaintenancePlayerAlias";

    public string Id => "maintenance-quest";

    public string Title => "Réparation des sauvegardes existantes à chaque chargement";

    public IReadOnlyList<ExpectedChange> Expected { get; } = [];

    public void Apply(PatchContext context)
    {
        Overrides.Require(context.LinkCache.TryResolve<IPlacedObjectGetter>(Forms.CastleOrganRef, out _), Id, "l'orgue 407C1C devait exister");
        Overrides.Require(context.LinkCache.TryResolve<IMusicTypeGetter>(Forms.CastleEntranceMusic, out _), Id, "le type de musique HO20_CastleEntrance devait exister");

        var quest = context.Patch.Quests.AddNew(QuestEditorId);
        quest.Flags = Quest.Flag.StartGameEnabled;
        quest.Priority = 0;
        quest.Type = Quest.TypeEnum.Misc;
        quest.Aliases.Add(new QuestAlias
        {
            ID = 0,
            Name = "Player",
            Type = QuestAlias.TypeEnum.Reference,
            ForcedReference = new FormLinkNullable<IPlacedGetter>(Forms.PlayerRef),
        });
        quest.NextAliasID = 1;

        quest.VirtualMachineAdapter = new QuestAdapter
        {
            Aliases =
            [
                new QuestFragmentAlias
                {
                    Property = new ScriptObjectProperty { Object = quest.ToLink(), Alias = 0, Name = string.Empty },
                    Scripts = [AliasScriptEntry()],
                },
            ],
        };
    }

    private static ScriptEntry AliasScriptEntry() => new()
    {
        Name = AliasScript,
        Flags = ScriptEntry.Flag.Local,
        Properties =
        [
            Object("CastleMusic", Forms.CastleEntranceMusic),
            Object("NoMusic", Forms.NoMusic),
            Object("CastleOrgan", Forms.CastleOrganRef),
            ObjectList("Familiars", Forms.ScourgeRef, Forms.PazuzuRef, Forms.FriendlyGiantRef1, Forms.FriendlyGiantRef2),
            ObjectList("TestCellDuplicates", TestCellDuplicatesFix.Duplicates),
            Object("PlayerPotentialAnimalFaction", Forms.PlayerPotentialAnimalFaction),
            Object("CurrentFollowerFaction", Forms.CurrentFollowerFaction),
        ],
    };

    private static ScriptObjectProperty Object(string name, FormKey target) => new()
    {
        Name = name,
        Flags = ScriptProperty.Flag.Edited,
        Object = new FormLink<ISkyrimMajorRecordGetter>(target),
    };

    private static ScriptObjectListProperty ObjectList(string name, params FormKey[] targets) => new()
    {
        Name = name,
        Flags = ScriptProperty.Flag.Edited,
        Objects = [.. targets.Select(t => new ScriptObjectProperty { Object = new FormLink<ISkyrimMajorRecordGetter>(t) })],
    };
}
