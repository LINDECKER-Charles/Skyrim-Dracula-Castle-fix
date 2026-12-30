using DraculasCastleFix.Fixes;
using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Plugins.Cache;
using Mutagen.Bethesda.Plugins.Records;
using Mutagen.Bethesda.Skyrim;
using Noggog;

namespace DraculasCastleFix.Compatibility;

/// <summary>
/// A farm and a shanty town of the Docks stand where the castle is. Their objects and inhabitants get the marker of the
/// castle as enable parent, reversed: they are away while it is there, and come back when it moves to Transylvania.
/// </summary>
/// <remarks>
/// An object holds one enable parent. The house a quest of the Docks repairs already has its own, so it stays, against
/// the north tower.
/// </remarks>
internal sealed class DocksObjectsFix(ModKey docks) : IFix
{
    /// <summary>The Docks bury the objects they remove from the game.</summary>
    private const float Buried = -15500f;

    /// <summary>A shack the north wall of the castle cuts in two: it goes as a whole.</summary>
    private static readonly SiteRectangle CutShack = new(-8620f, -8060f, 108700f, 109240f);

    private static readonly FormKey XMarker = Forms.XMarker;
    private static readonly FormKey XMarkerHeading = Forms.S(0x000034);

    /// <summary>A sheet of mist over the whole shore: it suits the castle.</summary>
    private const uint ShoreMist = 0x009067;

    public string Id => "docks-objects";

    public string Title => "Objets et habitants des Docks absents tant que le château occupe leur place";

    public IReadOnlyList<ExpectedChange> Expected { get; } = [];

    public IReadOnlyList<ExpectedChange> ExpectedFrom(PatchContext context) =>
        [.. UnderCastle(context).Select(o => new ExpectedChange(o.Record.FormKey, nameof(IPlacedObjectGetter.EnableParent)))];

    public void Apply(PatchContext context)
    {
        var objects = UnderCastle(context);
        Overrides.Require(objects.Count > 0, Id, "des objets des Docks devaient se trouver sous le château");
        foreach (var record in objects)
        {
            var parent = new EnableParent
            {
                Reference = new FormLink<IPlacedGetter>(Forms.CastleTransportMarker),
                Flags = EnableParent.Flag.SetEnableStateToOppositeOfParent,
            };
            CastleSite.CellOf(context, record);
            switch (record.GetOrAddAsOverride(context.Patch))
            {
                case IPlacedObject placed:
                    placed.EnableParent = parent;
                    break;
                case IPlacedNpc npc:
                    npc.EnableParent = parent;
                    break;
                default:
                    throw new PatcherException($"Type de référence inattendu : {record.Record}.");
            }
        }
    }

    private List<IModContext<ISkyrimMod, ISkyrimModGetter, IPlaced, IPlacedGetter>> UnderCastle(PatchContext context)
    {
        // A disabled chest would leave its merchant with nothing to sell.
        var stock = context.WithoutCastle.PriorityOrder.WinningOverrides<IFactionGetter>().Select(f => f.MerchantContainer.FormKey).ToHashSet();
        var placed = context.WithoutCastle.PriorityOrder.OfType<ISkyrimModGetter>().First(m => m.ModKey == docks)
            .EnumerateMajorRecordContexts<IPlaced, IPlacedGetter>(context.WithoutCastle);
        return [.. placed.Where(c => c.Record.FormKey.ModKey == docks && !stock.Contains(c.Record.FormKey) && Stands(c) && OnSite(context, c.Record))];
    }

    private static bool Stands(IModContext<ISkyrimMod, ISkyrimModGetter, IPlaced, IPlacedGetter> context) =>
        !((SkyrimMajorRecord.SkyrimMajorRecordFlag)context.Record.MajorRecordFlagsRaw).HasFlag(SkyrimMajorRecord.SkyrimMajorRecordFlag.InitiallyDisabled)
        && Parts(context.Record) is { EnableParent: null, Placement.Position.Z: > Buried } parts
        && parts.Base != XMarker && parts.Base != XMarkerHeading
        && context.Record.FormKey.ID != ShoreMist
        && context.TryGetParent<IWorldspaceGetter>(out var world) && world.FormKey == CastleSite.Tamriel;

    private static bool OnSite(PatchContext context, IPlacedGetter record)
    {
        var parts = Parts(record)!;
        var bounds = context.WithoutCastle.TryResolve<ISkyrimMajorRecordGetter>(parts.Base, out var baseRecord) && baseRecord is IObjectBoundedGetter bounded
            ? bounded.ObjectBounds
            : null;
        var corners = Corners(parts.Placement!, parts.Scale, bounds);
        return CastleSite.Footprint.Append(CutShack).Any(area => area.Overlaps(corners));
    }

    private static P2Float[] Corners(IPlacementGetter placement, float scale, IObjectBoundsGetter? bounds)
    {
        var (sin, cos) = MathF.SinCos(placement.Rotation.Z);
        P2Float Corner(float x, float y) => new(
            placement.Position.X + (((x * cos) + (y * sin)) * scale),
            placement.Position.Y + (((y * cos) - (x * sin)) * scale));
        var (first, second) = bounds is null ? (default, default) : (bounds.First, bounds.Second);
        return [Corner(first.X, first.Y), Corner(second.X, first.Y), Corner(second.X, second.Y), Corner(first.X, second.Y)];
    }

    private static PlacedParts? Parts(IPlacedGetter record) => record switch
    {
        IPlacedObjectGetter o => new PlacedParts(o.Base.FormKey, o.Placement, o.Scale ?? 1, o.EnableParent),
        IPlacedNpcGetter n => new PlacedParts(n.Base.FormKey, n.Placement, n.Scale ?? 1, n.EnableParent),
        _ => null,
    };

    private sealed record PlacedParts(FormKey Base, IPlacementGetter? Placement, float Scale, IEnableParentGetter? EnableParent);
}
