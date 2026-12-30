using DraculasCastleFix.Fixes;
using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Plugins.Cache;
using Mutagen.Bethesda.Plugins.Records;
using Mutagen.Bethesda.Skyrim;
using Noggog;

namespace DraculasCastleFix.Compatibility;

/// <summary>
/// The castle at Solitude: the records DraculasCastle.esp changes there and the ground it stands on. The castle follows
/// its marker (4FE88B) when it moves to Transylvania; LAND and navmesh records are static and stay as they are.
/// </summary>
internal static class CastleSite
{
    public static readonly FormKey Tamriel = Forms.S(0x00003C);
    public static readonly FormKey NavmeshInfoMap = Forms.S(0x012FB4);

    /// <summary>The shore the castle stands on. DraculasCastle.esp deletes this navmesh and lays its own ones instead.</summary>
    public static readonly FormKey ShoreNavmesh = Forms.S(0x0C48BA);

    /// <summary>Navmesh of the entrance bridge, down to the foot of its stairs, and of the ground around the castle.</summary>
    public static readonly FormKey BridgeNavmesh = Forms.D(0x258718);

    /// <summary>Rest of the landing at the top of the stairs, in the next cell.</summary>
    public static readonly FormKey LandingNavmesh = Forms.D(0x2A90E2);

    /// <summary>LAND records of the site by cell of Tamriel; DraculasCastle.esp overrides them all.</summary>
    public static IReadOnlyDictionary<P2Int, FormKey> Lands { get; } = new Dictionary<P2Int, FormKey>
    {
        [new P2Int(-15, 22)] = Forms.S(0x00A2DC),
        [new P2Int(-16, 22)] = Forms.S(0x00A2DD),
        [new P2Int(-15, 21)] = Forms.S(0x00A2FD),
        [new P2Int(-16, 21)] = Forms.S(0x00A2FE),
        [new P2Int(-15, 20)] = Forms.S(0x00A31E),
        [new P2Int(-16, 20)] = Forms.S(0x00A31F),
    };

    /// <summary>Navmeshes of the game that DraculasCastle.esp overrides around Solitude.</summary>
    public static IReadOnlyList<FormKey> SharedNavmeshes { get; } =
    [
        .. new uint[]
        {
            0x0C48BA, 0x0E8991, 0x10C683, 0x0EF76D, 0x0EF76E, 0x0EF771, 0x0EF775, 0x105CD1, 0x10589E,
            0x0F0964, 0x0F0965, 0x0F0966, 0x0F0967, 0x0F0968, 0x0F096F, 0x0F0970, 0x058838, 0x06E8ED,
        }.Select(Forms.S),
    ];

    /// <summary>Navmeshes DraculasCastle.esp lays on the ground in place of <see cref="ShoreNavmesh"/>, besides the bridge.</summary>
    public static IReadOnlyList<FormKey> GroundNavmeshes { get; } =
    [
        .. new uint[]
        {
            0x5CB57F, 0x5C63A7, 0x1D37A3, 0x1DDC63, 0x206558, 0x0BA745, 0x0BA746, 0x0BA747,
            0x0A6177, 0x0A6178, 0x0A6179, 0x0A617A, 0x0F764C, 0x0F764D, 0x0F764E, 0x0F764F,
            0x0F7652, 0x0F7653, 0x0F7654, 0x0F7655, 0x0F7656, 0x0F7658, 0x0F7659, 0x0F765A,
            0x0F765C, 0x0F7661, 0x0F7662, 0x0F7663, 0x0F7664,
        }.Select(Forms.D),
    ];

    /// <summary>Walls of the main building, then the parts of the two eastern towers that stand out of them.</summary>
    public static IReadOnlyList<SiteRectangle> Footprint { get; } =
    [
        new(-10297f, -5497f, 103410f, 108906f),
        new(-6505f, -4806f, 107175f, 108884f),
        new(-6434f, -4736f, 103397f, 105106f),
    ];

    /// <summary>
    /// A cell in the patch, to put records in. Its own fields come from DraculasCastle.esp, like in the main patch: it
    /// keeps the water that Update.esm gives these cells and that Dawnguard.esm removes from two of them.
    /// </summary>
    public static ICell Cell(PatchContext context, FormKey cell) =>
        context.LinkCache.ResolveContext<ICell, ICellGetter>(cell).GetOrAddAsOverride(context.Patch);

    /// <summary>The cell of a record, in the patch.</summary>
    public static ICell CellOf<TSetter, TGetter>(PatchContext context, IModContext<ISkyrimMod, ISkyrimModGetter, TSetter, TGetter> record)
        where TSetter : TGetter
        where TGetter : IMajorRecordQueryableGetter =>
        record.TryGetParent<ICellGetter>(out var cell)
            ? Cell(context, cell.FormKey)
            : throw new PatcherException($"Cellule introuvable pour {record.Record}.");

    /// <summary>A record of the site as it is without the castle, in the patch.</summary>
    public static TSetter WithoutCastle<TSetter, TGetter>(PatchContext context, FormKey key)
        where TSetter : class, IMajorRecordQueryable, TGetter
        where TGetter : class, IMajorRecordQueryableGetter
    {
        var record = context.WithoutCastle.ResolveContext<TSetter, TGetter>(key);
        CellOf(context, record);
        return record.GetOrAddAsOverride(context.Patch);
    }
}

/// <summary>
/// A rectangle along the walls of the castle: <c>U</c> runs across the building from the front door to the back, in the
/// direction of the bridge, <c>V</c> along its front.
/// </summary>
internal readonly record struct SiteRectangle(float FromU, float ToU, float FromV, float ToV)
{
    /// <summary>Heading of the walls: the angle from the X axis of the world to the U axis, in radians.</summary>
    private const float Heading = 0.5015927f;

    private static readonly float Cos = MathF.Cos(Heading);
    private static readonly float Sin = MathF.Sin(Heading);

    /// <summary>Z rotation of an object whose local X axis is U. Rotations are clockwise.</summary>
    public static float Rotation => (2 * MathF.PI) - Heading;

    public float Width => ToU - FromU;

    public float Depth => ToV - FromV;

    public P2Float Center => ToWorld((FromU + ToU) / 2, (FromV + ToV) / 2);

    /// <summary>Whether a rectangle given by its corners in world coordinates overlaps this one (separating axes).</summary>
    public bool Overlaps(IReadOnlyList<P2Float> corners)
    {
        P2Float[] own = [ToWorld(FromU, FromV), ToWorld(ToU, FromV), ToWorld(ToU, ToV), ToWorld(FromU, ToV)];
        P2Float[] axes = [new(Cos, Sin), new(-Sin, Cos), Direction(corners[0], corners[1]), Direction(corners[1], corners[2])];
        return axes.All(axis =>
        {
            float Along(P2Float p) => (p.X * axis.X) + (p.Y * axis.Y);
            return own.Min(Along) < corners.Max(Along) && corners.Min(Along) < own.Max(Along);
        });
    }

    /// <summary>Splits the rectangle into equal parts no longer than <paramref name="side"/>.</summary>
    public IEnumerable<SiteRectangle> Tiles(float side)
    {
        var columns = (int)MathF.Ceiling(Width / side);
        var rows = (int)MathF.Ceiling(Depth / side);
        for (var row = 0; row < rows; row++)
        {
            for (var column = 0; column < columns; column++)
            {
                yield return new SiteRectangle(
                    FromU + (Width * column / columns),
                    FromU + (Width * (column + 1) / columns),
                    FromV + (Depth * row / rows),
                    FromV + (Depth * (row + 1) / rows));
            }
        }
    }

    private static P2Float ToWorld(float u, float v) => new((u * Cos) - (v * Sin), (u * Sin) + (v * Cos));

    private static P2Float Direction(P2Float from, P2Float to) => from == to ? new P2Float(1, 0) : new P2Float(to.X - from.X, to.Y - from.Y);
}
