using DraculasCastleFix.Compatibility;
using DraculasCastleFix.Navmesh;
using DraculasCastleFix.Patching;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Skyrim;
using Noggog;

namespace DraculasCastleFix.Verification;

/// <summary>
/// Links between the navmeshes around the castle, as the game sees them with an optional plugin loaded last. Each link
/// must lead to an existing triangle that links back along the same edge. The game and Enhanced Solitude have a few
/// faulty links of their own: only those that do not exist without the castle are reported.
/// </summary>
internal static class NavmeshLinkVerifier
{
    /// <summary>Two linked edges further apart than this do not meet. The game leaves gaps of more than 100 units.</summary>
    private const float LongestGap = 200f;

    private static readonly P2Int SouthWest = new(-21, 16);
    private static readonly P2Int NorthEast = new(-9, 28);

    public static IReadOnlyList<string> Verify(ISkyrimModGetter patch, LoadedMasters masters)
    {
        var withoutCastle = Faults(masters.Mods.SkipLast(1)).ToHashSet();
        return [.. Faults(masters.Mods.Append(patch)).Distinct().Where(f => !withoutCastle.Contains(f)).Select(f => $"navmesh {f.From} -> {f.To} : {f.Reason}.")];
    }

    private static IEnumerable<Fault> Faults(IEnumerable<ISkyrimModGetter> loadOrder)
    {
        var winners = new Dictionary<FormKey, INavigationMeshGetter>();
        foreach (var navmesh in loadOrder.SelectMany(NavmeshesOfSite))
        {
            winners[navmesh.FormKey] = navmesh;
        }

        return winners.Values.Where(n => n.Data is not null && !n.IsDeleted).SelectMany(n => Faults(n, winners));
    }

    private static IEnumerable<INavigationMeshGetter> NavmeshesOfSite(ISkyrimModGetter mod) =>
        mod.Worldspaces.Where(w => w.FormKey == CastleSite.Tamriel)
            .SelectMany(w => w.SubCells).SelectMany(b => b.Items).SelectMany(b => b.Items)
            .Where(c => c.Grid is { } grid && grid.Point.X >= SouthWest.X && grid.Point.X <= NorthEast.X && grid.Point.Y >= SouthWest.Y && grid.Point.Y <= NorthEast.Y)
            .SelectMany(c => c.NavigationMeshes);

    private static IEnumerable<Fault> Faults(INavigationMeshGetter navmesh, Dictionary<FormKey, INavigationMeshGetter> winners)
    {
        var data = navmesh.Data!;
        for (short t = 0; t < data.Triangles.Count; t++)
        {
            for (var e = 0; e < 3; e++)
            {
                if (NavmeshEditor.IsExternal(data.Triangles[t], e) && Reason(navmesh, t, e, winners) is { } fault)
                {
                    yield return fault;
                }
            }
        }
    }

    private static Fault? Reason(INavigationMeshGetter navmesh, short triangle, int edge, Dictionary<FormKey, INavigationMeshGetter> winners)
    {
        var data = navmesh.Data!;
        var index = NavmeshEditor.Edge(data.Triangles[triangle], edge);
        if (index < 0 || index >= data.EdgeLinks.Count)
        {
            return new Fault(navmesh.FormKey, navmesh.FormKey, "lien hors de la table");
        }

        var link = data.EdgeLinks[index];
        if (!winners.TryGetValue(link.Mesh.FormKey, out var target))
        {
            return null; // Outside the site.
        }

        if (target.IsDeleted || target.Data is null)
        {
            return new Fault(navmesh.FormKey, target.FormKey, "navmesh supprimé");
        }

        if (link.TriangleIndex < 0 || link.TriangleIndex >= target.Data.Triangles.Count)
        {
            return new Fault(navmesh.FormKey, target.FormKey, "triangle inexistant");
        }

        var facing = target.Data.Triangles[link.TriangleIndex];
        var back = Enumerable.Range(0, 3).Where(e => LeadsTo(target.Data, facing, e, navmesh.FormKey, triangle)).ToList();
        if (back.Count == 0)
        {
            return new Fault(navmesh.FormKey, target.FormKey, "lien sans retour");
        }

        return back.Min(e => Gap(data, data.Triangles[triangle], edge, target.Data, facing, e)) > LongestGap
            ? new Fault(navmesh.FormKey, target.FormKey, "arêtes éloignées")
            : null;
    }

    private static bool LeadsTo(INavigationMeshDataGetter data, INavmeshTriangleGetter triangle, int edge, FormKey navmesh, short target)
    {
        var index = NavmeshEditor.Edge(triangle, edge);
        return NavmeshEditor.IsExternal(triangle, edge) && index >= 0 && index < data.EdgeLinks.Count
            && data.EdgeLinks[index].Mesh.FormKey == navmesh && data.EdgeLinks[index].TriangleIndex == target;
    }

    /// <summary>Distance between two edges walked in opposite directions.</summary>
    private static float Gap(INavigationMeshDataGetter a, INavmeshTriangleGetter ta, int ea, INavigationMeshDataGetter b, INavmeshTriangleGetter tb, int eb)
    {
        var (fromA, toA) = NavmeshEditor.Ends(ta, ea);
        var (fromB, toB) = NavmeshEditor.Ends(tb, eb);
        return Math.Max(a.Vertices[fromA].Distance(b.Vertices[toB]), a.Vertices[toA].Distance(b.Vertices[fromB]));
    }

    private readonly record struct Fault(FormKey From, FormKey To, string Reason);
}
