using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Skyrim;

namespace DraculasCastleFix.Fixes;

/// <summary>
/// Enemies of a finished castle. Those inside have an enable parent that the Count's death switches, but the game turns
/// some of them back on when their cell resets. Those of Transylvania have none, and never leave. The latter get
/// DCF_TransylvaniaEnemiesMarker as parent, which <c>DCF_Transylvania</c> switches off; and every enemy carries
/// <c>DCF_CastleEnemy</c>, which sends it away if it shows up when it should be gone.
/// </summary>
internal sealed class LingeringEnemiesFix : IFix
{
    public const string TransylvaniaMarkerEditorId = "DCF_TransylvaniaEnemiesMarker";
    public const string ExileMarkerEditorId = "DCF_EnemyExileMarker";
    public const string SettingEditorId = "DCF_TransylvaniaEnemiesStay";
    public const string EnemyScript = "DCF_CastleEnemy";

    private const int Persistent = (int)PlacedObject.DefaultMajorFlag.Persistent;

    public string Id => "lingering-enemies";

    public string Title => "Ennemis encore présents dans un château terminé";

    public IReadOnlyList<ExpectedChange> Expected { get; } =
    [
        .. CastleEnemies.All.Select(e => new ExpectedChange(e, "VirtualMachineAdapter")),
        .. CastleEnemies.Transylvania.Select(e => new ExpectedChange(e, "EnableParent")),
    ];

    public void Apply(PatchContext context)
    {
        CheckSorting(context);
        AddRecords(context);

        foreach (var key in CastleEnemies.Interior)
        {
            Watch(context, key, ("GoneWhenEnabled", Forms.CountDeathMarker));
        }

        // Dracula's Castle - Transylvania Start gives these another parent. Whichever plugin loads last, they are gone.
        foreach (var key in CastleEnemies.Solitude)
        {
            Watch(context, key, ("GoneWhenEnabled", Forms.CountDeathMarker), ("GoneWhenDisabled", Forms.CastleTransportMarker));
        }

        foreach (var key in CastleEnemies.Transylvania)
        {
            var enemy = Watch(context, key, ("GoneWhenDisabled", PatchForms.TransylvaniaEnemiesMarker));
            enemy.EnableParent = new EnableParent { Reference = new FormLink<IPlacedGetter>(PatchForms.TransylvaniaEnemiesMarker) };
        }
    }

    private void CheckSorting(PatchContext context)
    {
        var unsorted = CastleEnemies.Unsorted(context.Original, context.LinkCache);
        Overrides.Require(unsorted.Count == 0, Id, $"tout acteur devait être classé, manquent {string.Join(", ", unsorted.Select(a => $"{a.FormKey} (base {a.Base.FormKey})"))}");

        var orphans = OrphanHostilesFix.Orphans.ToHashSet();
        foreach (var key in CastleEnemies.Interior.Concat(CastleEnemies.Solitude).Where(k => !orphans.Contains(k)))
        {
            var parent = context.LinkCache.Resolve<IPlacedNpcGetter>(key).EnableParent;
            Overrides.Require(
                parent?.Reference.FormKey == Forms.CountDeathMarker && parent.Flags.HasFlag(EnableParent.Flag.SetEnableStateToOppositeOfParent),
                Id,
                $"{key} devait disparaître à la mort du Comte");
        }

        foreach (var key in CastleEnemies.Transylvania)
        {
            Overrides.Require(context.LinkCache.Resolve<IPlacedNpcGetter>(key).EnableParent is null, Id, $"{key} devait être sans parent d'activation");
        }
    }

    private void AddRecords(PatchContext context)
    {
        context.Patch.Globals.Add(new GlobalShort(PatchForms.TransylvaniaEnemiesStay, SkyrimRelease.SkyrimSE) { EditorID = SettingEditorId, Data = 0 });

        // The author's own holding cell, without door: he keeps the last form of the Count there.
        var boss = context.LinkCache.ResolveContext<IPlacedNpc, IPlacedNpcGetter>(Forms.FinalBossRef);
        var cell = boss.Parent?.Record as ICellGetter;
        Overrides.Require(cell?.EditorID == Forms.HoldingCellEditorId && cell.Flags.HasFlag(Cell.Flag.IsInteriorCell), Id, $"1F2DED devait être dans {Forms.HoldingCellEditorId}");
        var holding = context.LinkCache.ResolveContext<ICell, ICellGetter>(cell!.FormKey).GetOrAddAsOverride(context.Patch);
        holding.Persistent.Add(Marker(PatchForms.TransylvaniaEnemiesMarker, TransylvaniaMarkerEditorId, boss.Record.Placement!));
        holding.Persistent.Add(Marker(PatchForms.EnemyExileMarker, ExileMarkerEditorId, boss.Record.Placement!));
    }

    private static PlacedObject Marker(FormKey key, string editorId, IPlacementGetter at) => new(key, SkyrimRelease.SkyrimSE)
    {
        EditorID = editorId,
        MajorRecordFlagsRaw = Persistent,
        Base = new FormLinkNullable<IPlaceableObjectGetter>(Forms.XMarker),
        Placement = new Placement { Position = at.Position },
    };

    private static IPlacedNpc Watch(PatchContext context, FormKey key, params (string Property, FormKey Marker)[] markers)
    {
        var enemy = Overrides.PlacedNpc(context, key);
        enemy.VirtualMachineAdapter ??= new VirtualMachineAdapter();
        enemy.VirtualMachineAdapter.Scripts.Add(ScriptEntries.Script(
            EnemyScript,
            [.. markers.Select(m => ScriptEntries.Object(m.Property, m.Marker)), ScriptEntries.Object("Exile", PatchForms.EnemyExileMarker)]));
        return enemy;
    }
}
