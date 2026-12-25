using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Plugins.Records;
using Mutagen.Bethesda.Skyrim;
using Noggog;

namespace DraculasCastleFix.Fixes;

/// <summary>
/// The great hall's shrine of Nocturnal is the vanilla activator, placed and scaled (1.27) for the vanilla statue.
/// Daedric Shrines - All in One changes its model: the replacer's statue goes through the ceiling and stands off the
/// altar. A second reference of the same activator, sized for that model, takes its place when the mod is installed:
/// DCF_MaintenancePlayerAlias enables DCF_NocturnalReplacerMarker (the original reference has the opposite state).
/// Without the mod the hall does not change.
/// </summary>
internal sealed class NocturnalReplacerFix : IFix
{
    public const string MarkerEditorId = "DCF_NocturnalReplacerMarker";
    public const string ShrineEditorId = "DCF_NocturnalReplacerShrine";

    // man_nocturnal\noct.nif at this scale is as tall as the author's statue (344 units). Its round plinth (radius 79,
    // centred at -7, 83 from the origin, bottom at 6.5) sits centred on the altar (top at 28.3, centre 66.9, -2766),
    // sunk by 3 units so that its rim does not hover over the altar's sloped edge.
    private const float Scale = 0.62f;
    private static readonly P3Float Position = new(62.41f, -2714.56f, 21.47f);

    public string Id => "nocturnal-replacer";

    public string Title => "Statue de Nocturne à travers le plafond avec Daedric Shrines";

    public IReadOnlyList<ExpectedChange> Expected { get; } = [new(Forms.CastleShrineRef, "EnableParent")];

    public void Apply(PatchContext context)
    {
        var original = context.LinkCache.ResolveContext<IPlacedObject, IPlacedObjectGetter>(Forms.CastleShrineRef);
        var cell = original.Parent?.Record as ICellGetter;
        var placement = original.Record.Placement;
        Overrides.Require(cell is not null && cell.Flags.HasFlag(Cell.Flag.IsInteriorCell), Id, "le sanctuaire 2393DE devait être dans une cellule intérieure");
        Overrides.Require(original.Record.Base.FormKey == Forms.ShrineOfNocturnal, Id, "2393DE devait avoir la base ShrineOfNocturnal");
        Overrides.Require(
            placement is not null && Math.Abs(placement.Position.Z - 26.15f) < 1f && Math.Abs(original.Record.Scale.GetValueOrDefault(1f) - 1.27f) < 0.01f,
            Id,
            "2393DE devait être à sa hauteur et à son échelle d'origine");
        Overrides.Require(original.Record.EnableParent is null, Id, "2393DE devait être sans parent d'activation");

        var cellOverride = context.LinkCache.ResolveContext<ICell, ICellGetter>(cell!.FormKey).GetOrAddAsOverride(context.Patch);
        cellOverride.Persistent.Add(Marker(placement!));
        cellOverride.Temporary.Add(ReplacerShrine(original.Record));
        original.GetOrAddAsOverride(context.Patch).EnableParent = Parent(EnableParent.Flag.SetEnableStateToOppositeOfParent);
    }

    private static PlacedObject Marker(IPlacementGetter shrine) => new(PatchForms.NocturnalReplacerMarker, SkyrimRelease.SkyrimSE)
    {
        EditorID = MarkerEditorId,
        MajorRecordFlagsRaw = (int)(PlacedObject.DefaultMajorFlag.Persistent | PlacedObject.DefaultMajorFlag.InitiallyDisabled),
        Base = new FormLinkNullable<IPlaceableObjectGetter>(Forms.XMarker),
        Placement = new Placement { Position = shrine.Position },
    };

    private static PlacedObject ReplacerShrine(IPlacedObjectGetter original)
    {
        var shrine = (PlacedObject)original.Duplicate(PatchForms.NocturnalReplacerShrine);
        shrine.EditorID = ShrineEditorId;
        shrine.MajorRecordFlagsRaw |= (int)PlacedObject.DefaultMajorFlag.InitiallyDisabled;
        shrine.Placement!.Position = Position;
        shrine.Scale = Scale;
        shrine.EnableParent = Parent(default);
        return shrine;
    }

    private static EnableParent Parent(EnableParent.Flag flags) => new()
    {
        Reference = new FormLink<IPlacedGetter>(PatchForms.NocturnalReplacerMarker),
        Flags = flags,
    };
}
