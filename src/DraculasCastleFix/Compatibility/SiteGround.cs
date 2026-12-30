using DraculasCastleFix.Fixes;
using DraculasCastleFix.Navmesh;
using Mutagen.Bethesda.Plugins.Cache;
using Mutagen.Bethesda.Skyrim;
using Noggog;

namespace DraculasCastleFix.Compatibility;

/// <summary>How far the ground of the castle site is, in the game with the patch, from what it is without the castle.</summary>
internal sealed class SiteGround
{
    private readonly Dictionary<P2Int, (TerrainHeights Before, TerrainHeights After)> _cells = [];

    public SiteGround(PatchContext context)
    {
        var patched = context.Patch.EnumerateMajorRecords<ILandscapeGetter>().ToDictionary(l => l.FormKey);
        foreach (var (cell, land) in CastleSite.Lands)
        {
            _cells[cell] = (
                TerrainHeights.Read(context.WithoutCastle.Resolve<ILandscapeGetter>(land)),
                TerrainHeights.Read(patched.GetValueOrDefault(land) ?? context.LinkCache.Resolve<ILandscapeGetter>(land)));
        }
    }

    /// <summary>Height to add to a navmesh vertex so that it keeps its distance to the ground.</summary>
    public float Shift(P3Float vertex)
    {
        var cell = new P2Int((int)MathF.Floor(vertex.X / TerrainHeights.CellSize), (int)MathF.Floor(vertex.Y / TerrainHeights.CellSize));
        if (!_cells.TryGetValue(cell, out var heights))
        {
            return 0;
        }

        var local = new P2Float(vertex.X - (cell.X * TerrainHeights.CellSize), vertex.Y - (cell.Y * TerrainHeights.CellSize));
        return heights.After.At(local) - heights.Before.At(local);
    }
}
