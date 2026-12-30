using DraculasCastleFix.Fixes;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Skyrim;
using Noggog;

namespace DraculasCastleFix.Compatibility;

/// <summary>
/// Goes with <see cref="ShoreNavmeshFix"/>, which leaves the shore walkable under the castle. Navmesh cuts, enabled and
/// disabled with the castle, close the ground it stands on; one more, enabled when it is away, cuts the stairs of its
/// bridge, whose navmesh stays in the air. The houses of Hearthfire close the ground under them the same way.
/// </summary>
internal sealed class CastleNavcutFix(ModKey patch) : IFix
{
    private const string EditorIdPrefix = "DCF_SiteNavcut";

    /// <summary>L_NAVCUT: the box cuts the navmesh at runtime and collides with nothing.</summary>
    private const uint NavcutLayer = 49;

    /// <summary>Longest side of a box. The game has some longer than 3000 units.</summary>
    private const float LongestSide = 2048f;

    /// <summary>Under the lowest ground of the site, and above its highest one, below the first balcony.</summary>
    private const float Bottom = -14250f;
    private const float Top = -13300f;

    /// <summary>Under the deck of the bridge (-13589 at the door), over the ground below it (-13776).</summary>
    private const float UnderBridge = -13650f;

    /// <summary>
    /// Boxes in the order of their object IDs: saves refer to them, so a published box never moves in this list. The
    /// front of the castle starts 57 units inside its walls: the only way out of the ground between the castle, the
    /// bridge and the slope runs along them.
    /// </summary>
    private static readonly IReadOnlyList<Box> Boxes =
    [
        .. Closed(new SiteRectangle(-10240f, -5497f, 103410f, 105850f), Top),
        .. Closed(new SiteRectangle(-10240f, -5497f, 106460f, 108906f), Top),
        .. Closed(new SiteRectangle(-9700f, -5497f, 105850f, 106460f), Top),
        .. Closed(new SiteRectangle(-10240f, -9700f, 105850f, 106460f), UnderBridge),
        .. Closed(new SiteRectangle(-5497f, -4806f, 107175f, 108884f), Top),
        .. Closed(new SiteRectangle(-5497f, -4736f, 103397f, 105106f), Top),

        // Under the stairs of the bridge, in two steps that stay below them.
        .. Closed(new SiteRectangle(-12180f, -11680f, 105550f, 105680f), -13885f),
        .. Closed(new SiteRectangle(-12180f, -11680f, 105680f, 105900f), -13790f),

        // Across the stairs themselves, over the ground.
        new(new SiteRectangle(-12140f, -11700f, 105680f, 105831f), Bottom: -13800f, Top: -13540f, WithCastle: false),
    ];

    public string Id => "castle-navcut";

    public string Title => "Sol fermé aux PNJ sous le château tant qu'il est à Solitude";

    public IReadOnlyList<ExpectedChange> Expected { get; } = [];

    /// <summary>EditorID of every box, by FormKey.</summary>
    public IReadOnlyDictionary<FormKey, string> NewRecords { get; } =
        Boxes.Select((_, i) => i).ToDictionary(i => new FormKey(patch, (uint)(Patching.EslRange.Min + i)), i => $"{EditorIdPrefix}{i + 1:00}");

    public void Apply(PatchContext context)
    {
        var cell = CastleSite.Cell(context, Forms.TamrielPersistentCell);
        foreach (var (box, (key, editorId)) in Boxes.Zip(NewRecords))
        {
            cell.Persistent.Add(Navcut(key, editorId, box));
        }
    }

    private static IEnumerable<Box> Closed(SiteRectangle ground, float top) =>
        ground.Tiles(LongestSide).Select(tile => new Box(tile, Bottom, top, WithCastle: true));

    private static PlacedObject Navcut(FormKey key, string editorId, Box box)
    {
        var center = box.Ground.Center;
        return new PlacedObject(key, SkyrimRelease.SkyrimSE)
        {
            EditorID = editorId,
            MajorRecordFlagsRaw = (int)PlacedObject.DefaultMajorFlag.Persistent,
            Base = new FormLinkNullable<IPlaceableObjectGetter>(Forms.CollisionMarker),
            Placement = new Placement
            {
                Position = new P3Float(center.X, center.Y, (box.Bottom + box.Top) / 2),
                Rotation = new P3Float(0, 0, SiteRectangle.Rotation),
            },
            Primitive = new PlacedPrimitive
            {
                Bounds = new P3Float(box.Ground.Width, box.Ground.Depth, box.Top - box.Bottom),
                Color = System.Drawing.Color.FromArgb(0, 255, 0, 0),
                Unknown = 0.15f,
                Type = PlacedPrimitive.TypeEnum.Box,
            },
            CollisionLayer = NavcutLayer,
            EnableParent = new EnableParent
            {
                Reference = new FormLink<IPlacedGetter>(Forms.CastleTransportMarker),
                Flags = box.WithCastle ? default : EnableParent.Flag.SetEnableStateToOppositeOfParent,
            },
        };
    }

    private readonly record struct Box(SiteRectangle Ground, float Bottom, float Top, bool WithCastle);
}
