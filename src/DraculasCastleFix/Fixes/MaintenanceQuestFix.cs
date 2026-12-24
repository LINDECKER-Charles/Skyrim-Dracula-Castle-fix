using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Plugins.Records;
using Mutagen.Bethesda.Skyrim;

namespace DraculasCastleFix.Fixes;

/// <summary>
/// Repairs state that existing saves already carry, on every game load: the castle music the old organ script pushed
/// into every dungeon (and its global silence), familiars left as player teammates or recruitable by frameworks, and
/// the persistent test-cell copies of the guards. New quest DCF_MaintenanceQuest (start game enabled), alias 0 forced to the player, alias
/// script DCF_MaintenancePlayerAlias (src/Papyrus). Property names must match that script.
/// </summary>
internal sealed class MaintenanceQuestFix : IFix
{
    public const string QuestEditorId = "DCF_MaintenanceQuest";
    public const string AliasScript = "DCF_MaintenancePlayerAlias";

    public string Id => "maintenance-quest";

    public string Title => "Réparation des sauvegardes existantes à chaque chargement";

    private const int PersistentFlag = (int)PlacedObject.DefaultMajorFlag.Persistent;

    /// <summary>References the alias script reads while their cell may be unloaded: they must be persistent.</summary>
    private static readonly FormKey[] PersistentTargets =
        [Forms.ScourgeRef, Forms.PazuzuRef, Forms.FriendlyGiantRef1, Forms.FriendlyGiantRef2, Forms.TestGiant1, Forms.TestGiant2];

    /// <summary>The organ is a temporary reference: the property that reads its state needs it persistent.</summary>
    public IReadOnlyList<ExpectedChange> Expected { get; } =
        [new(Forms.CastleOrganRef, "MajorRecordFlagsRaw", "SkyrimMajorRecordFlags")];

    public void Apply(PatchContext context)
    {
        Overrides.Require(context.LinkCache.TryResolve<IMusicTypeGetter>(Forms.CastleEntranceMusic, out _), Id, "le type de musique HO20_CastleEntrance devait exister");
        foreach (var key in PersistentTargets)
        {
            var target = context.LinkCache.Resolve<IPlacedNpcGetter>(key);
            Overrides.Require((target.MajorRecordFlagsRaw & PersistentFlag) != 0, Id, $"{key} devait être persistante");
        }

        MakeOrganPersistent(context);

        var quest = new Quest(PatchForms.MaintenanceQuest, SkyrimRelease.SkyrimSE) { EditorID = QuestEditorId };
        context.Patch.Quests.Add(quest);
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

    /// <summary>Moves the organ, unchanged but for its Persistent flag, to the persistent group of its interior cell.</summary>
    private void MakeOrganPersistent(PatchContext context)
    {
        var organ = context.LinkCache.ResolveContext<IPlacedObject, IPlacedObjectGetter>(Forms.CastleOrganRef);
        var cell = organ.Parent?.Record as ICellGetter;
        Overrides.Require(cell is not null && cell.Flags.HasFlag(Cell.Flag.IsInteriorCell), Id, "l'orgue 407C1C devait être dans une cellule intérieure");
        Overrides.Require((organ.Record.MajorRecordFlagsRaw & PersistentFlag) == 0, Id, "l'orgue 407C1C devait être temporaire");

        var cellOverride = context.LinkCache.ResolveContext<ICell, ICellGetter>(cell!.FormKey).GetOrAddAsOverride(context.Patch);
        var persistentOrgan = organ.Record.DeepCopy();
        persistentOrgan.MajorRecordFlagsRaw |= PersistentFlag;
        cellOverride.Temporary.RemoveAll(r => r.FormKey == Forms.CastleOrganRef);
        cellOverride.Persistent.Add(persistentOrgan);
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
            ObjectList("TestCellDuplicates", Forms.TestGiant1, Forms.TestGiant2),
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
