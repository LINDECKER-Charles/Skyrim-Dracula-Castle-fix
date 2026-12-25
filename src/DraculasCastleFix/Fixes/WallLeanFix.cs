using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Skyrim;
using Noggog;

namespace DraculasCastleFix.Fixes;

/// <summary>
/// The residents who lean against the walls of the entrance stand partly inside them. The two wall lean markers of the
/// castle (vanilla WallLeanMarker, used by whoever sandboxes nearby) are 6.5 units in front of the wall; the game places
/// its own at about 20 units, so that the back of the actor touches the wall. Both move straight away from it.
/// </summary>
internal sealed class WallLeanFix : IFix
{
    /// <summary>The face of the hearth wall is at Y -4384; the marker ends 21 units in front of it.</summary>
    private const float Y = -4363f;

    private static readonly (FormKey Reference, float X)[] Markers =
    [
        (Forms.EntranceWallLeanMarkerEast, 734.10f),
        (Forms.EntranceWallLeanMarkerWest, -612.30f),
    ];

    public string Id => "wall-lean";

    public string Title => "Résidentes encastrées dans le mur quand elles s'y adossent";

    public IReadOnlyList<ExpectedChange> Expected { get; } =
        [.. Markers.Select(m => new ExpectedChange(m.Reference, "Placement"))];

    public void Apply(PatchContext context)
    {
        foreach (var (key, x) in Markers)
        {
            var original = context.LinkCache.ResolveContext<IPlacedObject, IPlacedObjectGetter>(key);
            var placement = original.Record.Placement;
            Overrides.Require(original.Record.Base.FormKey == Forms.WallLeanMarker, Id, $"{key.ID:X6} devait avoir la base WallLeanMarker");
            Overrides.Require(
                placement is not null && Math.Abs(placement.Position.X - x) < 1f && Math.Abs(placement.Position.Y + 4377.5f) < 1f
                    && placement.Rotation.Z == 0f && original.Record.Scale is null,
                Id,
                $"{key.ID:X6} devait être à sa position d'origine");

            original.GetOrAddAsOverride(context.Patch).Placement!.Position = new P3Float(placement!.Position.X, Y, placement.Position.Z);
        }
    }
}
