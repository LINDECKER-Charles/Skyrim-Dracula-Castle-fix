using DraculasCastleFix.Fixes;
using DraculasCastleFix.Navmesh;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Plugins.Cache;
using Mutagen.Bethesda.Skyrim;
using Noggog;

namespace DraculasCastleFix.Compatibility;

/// <summary>
/// The castle and the Docks both reshape the shore, and the last one loaded undoes the other: the farm and the shanty
/// town of the Docks float or sink. A terrain cannot follow the castle when it moves, so it takes both shapes: the
/// Docks', and the castle's where the Docks keep the ground of the game (foot of the bridge stairs, front of the
/// castle). They change no vertex in common.
/// </summary>
internal sealed class DocksTerrainFix : IFix
{
    /// <summary>The castle keeps the ground of the game there.</summary>
    private static readonly FormKey ShantyTown = CastleSite.Lands[new P2Int(-15, 22)];

    /// <summary>Changed by both.</summary>
    private static readonly FormKey Farm = CastleSite.Lands[new P2Int(-15, 21)];

    public string Id => "docks-terrain";

    public string Title => "Terrain des Docks et du château réunis";

    public IReadOnlyList<ExpectedChange> Expected { get; } =
    [
        new(ShantyTown, nameof(ILandscapeGetter.VertexHeightMap), nameof(ILandscapeGetter.VertexNormals), nameof(ILandscapeGetter.Layers)),
        new(Farm, nameof(ILandscapeGetter.VertexHeightMap), nameof(ILandscapeGetter.VertexNormals), nameof(ILandscapeGetter.Layers)),
    ];

    public void Apply(PatchContext context)
    {
        Overrides.Require(ChangedByCastle(context, ShantyTown).Count == 0, Id, "le château ne devait pas modifier les hauteurs de la cellule -15,22");
        Override(context, ShantyTown);

        var castle = context.LinkCache.Resolve<ILandscapeGetter>(Farm);
        var castleHeights = TerrainHeights.Read(castle);
        var land = Override(context, Farm);
        var docksHeights = TerrainHeights.Read(land);
        var gameHeights = TerrainHeights.Read(OfGame(context, Farm));
        var changed = ChangedByCastle(context, Farm);
        Overrides.Require(changed.Count > 0, Id, "le château devait modifier les hauteurs de la cellule -15,21");
        Overrides.Require(
            changed.All(v => docksHeights[v.X, v.Y] == gameHeights[v.X, v.Y]),
            Id,
            "le château et les Docks ne devaient modifier aucun sommet en commun");

        TerrainHeights.Compose((x, y) => changed.Contains(new P2Int(x, y)) ? castleHeights[x, y] : docksHeights[x, y]).WriteTo(land.VertexHeightMap!);

        // The slope of a vertex depends on its neighbours: theirs come from the castle too.
        foreach (var vertex in changed.SelectMany(Neighbourhood).Distinct())
        {
            land.VertexNormals![vertex.X, vertex.Y] = castle.VertexNormals![vertex.X, vertex.Y];
        }
    }

    private static HashSet<P2Int> ChangedByCastle(PatchContext context, FormKey key)
    {
        var castle = TerrainHeights.Read(context.LinkCache.Resolve<ILandscapeGetter>(key));
        var game = TerrainHeights.Read(OfGame(context, key));
        return [.. Vertices().Where(v => castle[v.X, v.Y] != game[v.X, v.Y])];
    }

    /// <summary>The LAND before both mods: the last one among the masters of DraculasCastle.esp.</summary>
    private static ILandscapeGetter OfGame(PatchContext context, FormKey key)
    {
        var masters = context.Original.ModHeader.MasterReferences.Select(m => m.Master).ToHashSet();
        return context.WithoutCastle.ResolveAllContexts<ILandscape, ILandscapeGetter>(key).First(c => masters.Contains(c.ModKey)).Record;
    }

    private static ILandscape Override(PatchContext context, FormKey key) =>
        CastleSite.WithoutCastle<ILandscape, ILandscapeGetter>(context, key);

    private static IEnumerable<P2Int> Neighbourhood(P2Int vertex) =>
        Vertices().Where(v => Math.Abs(v.X - vertex.X) <= 1 && Math.Abs(v.Y - vertex.Y) <= 1);

    private static IEnumerable<P2Int> Vertices() =>
        Enumerable.Range(0, TerrainHeights.Side).SelectMany(y => Enumerable.Range(0, TerrainHeights.Side).Select(x => new P2Int(x, y)));
}
