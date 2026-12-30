using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Skyrim;
using Noggog;

namespace DraculasCastleFix.Navmesh;

/// <summary>Edge <paramref name="Edge"/> of a triangle: 0 joins its vertices 0 and 1, 1 joins 1 and 2, 2 joins 2 and 0.</summary>
internal readonly record struct TriangleEdge(int Triangle, int Edge);

/// <summary>
/// Local edits of a navmesh. An edge holds either the index of the neighbouring triangle, -1 on a border, or, when its
/// flag is set, an index in the list of links to other navmeshes.
/// </summary>
internal static class NavmeshEditor
{
    private const short Border = -1;

    /// <summary>Altitude at which the retired navmeshes of the game's own plugins end up.</summary>
    private const float RetiredAltitude = -30000f;

    private static readonly NavmeshTriangle.Flag[] ExternalFlags =
        [NavmeshTriangle.Flag.EdgeLink_0_1, NavmeshTriangle.Flag.EdgeLink_1_2, NavmeshTriangle.Flag.EdgeLink_2_0];

    public static bool IsExternal(INavmeshTriangleGetter triangle, int edge) => triangle.Flags.HasFlag(ExternalFlags[edge]);

    public static short Edge(INavmeshTriangleGetter triangle, int edge) => edge switch
    {
        0 => triangle.EdgeLink_0_1,
        1 => triangle.EdgeLink_1_2,
        2 => triangle.EdgeLink_2_0,
        _ => throw new ArgumentOutOfRangeException(nameof(edge)),
    };

    /// <summary>Vertex indices at both ends of an edge, in the winding order of the triangle.</summary>
    public static (short From, short To) Ends(INavmeshTriangleGetter triangle, int edge)
    {
        short[] v = [triangle.Vertices.X, triangle.Vertices.Y, triangle.Vertices.Z];
        return (v[edge], v[(edge + 1) % 3]);
    }

    /// <summary>
    /// Keeps the listed triangles, renumbered in the order of the list, with the vertices, links and doors they use.
    /// </summary>
    /// <returns>The edges that led to a removed triangle: they are borders now.</returns>
    public static IReadOnlyList<TriangleEdge> Keep(NavigationMeshData data, IReadOnlyList<int> triangles, uint gridDivisor)
    {
        var newIndex = triangles.Select((old, index) => (old, index)).ToDictionary(t => (short)t.old, t => (short)t.index);
        var kept = triangles.Select(t => data.Triangles[t]).ToList();
        var opened = new List<TriangleEdge>();
        var links = new List<EdgeLink>();
        for (var t = 0; t < kept.Count; t++)
        {
            for (var e = 0; e < 3; e++)
            {
                var neighbour = Edge(kept[t], e);
                if (IsExternal(kept[t], e))
                {
                    links.Add(data.EdgeLinks[neighbour]);
                    SetEdge(kept[t], e, (short)(links.Count - 1));
                }
                else if (neighbour != Border)
                {
                    var survives = newIndex.TryGetValue(neighbour, out var renumbered);
                    SetEdge(kept[t], e, survives ? renumbered : Border);
                    if (!survives)
                    {
                        opened.Add(new TriangleEdge(t, e));
                    }
                }
            }
        }

        var doors = data.DoorTriangles.Where(d => newIndex.ContainsKey(d.TriangleBeforeDoor)).ToList();
        doors.ForEach(d => d.TriangleBeforeDoor = newIndex[d.TriangleBeforeDoor]);

        var usedVertices = kept.SelectMany(t => new[] { t.Vertices.X, t.Vertices.Y, t.Vertices.Z }).Distinct().Order().ToList();
        var newVertex = usedVertices.Select((old, index) => (old, index)).ToDictionary(v => v.old, v => (short)v.index);
        var vertices = usedVertices.Select(v => data.Vertices[v]).ToList();
        kept.ForEach(t => t.Vertices = new P3Int16(newVertex[t.Vertices.X], newVertex[t.Vertices.Y], newVertex[t.Vertices.Z]));

        data.Vertices.SetTo(vertices);
        data.Triangles.SetTo(kept);
        data.EdgeLinks.SetTo(links);
        data.DoorTriangles.SetTo(doors);
        NavmeshGrid.Rebuild(data, gridDivisor);
        return opened;
    }

    /// <summary>
    /// Buries a navmesh nobody must use any more: one triangle far below the ground, linked to nothing. Deleting the
    /// record instead crashes the game as soon as another plugin still links to it.
    /// </summary>
    public static void Retire(NavigationMeshData data)
    {
        var triangle = data.Triangles[0];
        P3Float Buried(short vertex) => new(data.Vertices[vertex].X, data.Vertices[vertex].Y, RetiredAltitude);
        data.Vertices.SetTo([Buried(triangle.Vertices.X), Buried(triangle.Vertices.Y), Buried(triangle.Vertices.Z)]);
        data.Triangles.SetTo([new NavmeshTriangle
        {
            Vertices = new P3Int16(0, 1, 2),
            EdgeLink_0_1 = Border,
            EdgeLink_1_2 = Border,
            EdgeLink_2_0 = Border,
            Flags = NavmeshTriangle.Flag.Found,
        }]);
        data.EdgeLinks.Clear();
        data.DoorTriangles.Clear();
        NavmeshGrid.Rebuild(data, divisor: 1);
    }

    /// <summary>The triangle whose horizontal projection holds the point, among those that hold it closest to its height.</summary>
    public static int TriangleAt(INavigationMeshDataGetter data, P3Float point)
    {
        var candidates = Enumerable.Range(0, data.Triangles.Count)
            .Where(t => Contains(data, data.Triangles[t], point))
            .OrderBy(t => Math.Abs(Corners(data, data.Triangles[t]).Average(c => c.Z) - point.Z))
            .ToList();
        return candidates.Count > 0 ? candidates[0] : throw new PatcherException($"Aucun triangle de navmesh sous le point {point}.");
    }

    /// <summary>
    /// Cuts a segment into the triangle that holds both its ends: five triangles replace it. The triangle on the side
    /// of <paramref name="approach"/> gets the segment as an edge towards another navmesh; on the other side it is a border.
    /// </summary>
    /// <returns>The edge that follows the segment, on the side of <paramref name="approach"/>.</returns>
    public static TriangleEdge CutSegment(NavigationMeshData data, P3Float start, P3Float end, P3Float approach, FormKey target, short targetTriangle)
    {
        var index = TriangleAt(data, start);
        var whole = data.Triangles[index];
        if (index != TriangleAt(data, end) || Enumerable.Range(0, 3).Any(e => IsExternal(whole, e)))
        {
            throw new PatcherException($"Le segment {start} - {end} ne tient pas dans un triangle intérieur du navmesh.");
        }

        // With the approach on the left of a -> b, the corners on that side follow counter-clockwise.
        var (a, b) = Cross(start, end, approach) > 0 ? (start, end) : (end, start);
        var ia = (short)data.Vertices.Count;
        var ib = (short)(ia + 1);
        data.Vertices.Add(a);
        data.Vertices.Add(b);

        short[] corners = [whole.Vertices.X, whole.Vertices.Y, whole.Vertices.Z];
        var counterClockwise = Cross(data.Vertices[corners[0]], data.Vertices[corners[1]], data.Vertices[corners[2]]) > 0;
        var pieces = Around(data, counterClockwise ? corners : [corners[0], corners[2], corners[1]], ia, ib)
            .Select(p => counterClockwise ? p : [p[0], p[2], p[1]])
            .ToList();
        var numbers = pieces.Select((_, i) => (short)(i == 0 ? index : data.Triangles.Count + i - 1)).ToList();
        var outer = Enumerable.Range(0, 3).ToDictionary(e => Ends(whole, e), e => Edge(whole, e));

        TriangleEdge? link = null;
        var built = new List<NavmeshTriangle>();
        for (var p = 0; p < pieces.Count; p++)
        {
            var piece = whole.DeepCopy();
            piece.Vertices = new P3Int16(pieces[p][0], pieces[p][1], pieces[p][2]);
            for (var e = 0; e < 3; e++)
            {
                var (from, to) = Ends(piece, e);
                if ((from, to) == (ia, ib) || (from, to) == (ib, ia))
                {
                    var opposite = pieces[p].First(v => v != ia && v != ib);
                    var facesApproach = Cross(a, b, data.Vertices[opposite]) > 0;
                    SetEdge(piece, e, facesApproach ? (short)data.EdgeLinks.Count : Border);
                    if (facesApproach)
                    {
                        piece.Flags |= ExternalFlags[e];
                        link = new TriangleEdge(numbers[p], e);
                    }
                }
                else if (outer.TryGetValue((from, to), out var neighbour))
                {
                    SetEdge(piece, e, neighbour);
                    Redirect(data, neighbour, (to, from), numbers[p]);
                }
                else
                {
                    SetEdge(piece, e, numbers[pieces.FindIndex(q => q != pieces[p] && q.Contains(from) && q.Contains(to))]);
                }
            }

            built.Add(piece);
        }

        data.Triangles[index] = built[0];
        data.Triangles.AddRange(built.Skip(1));
        data.EdgeLinks.Add(new EdgeLink { Mesh = new FormLink<INavigationMeshGetter>(target), TriangleIndex = targetTriangle });
        NavmeshGrid.Rebuild(data, data.NavmeshGridDivisor);
        return link ?? throw new PatcherException("Aucun morceau du triangle ne borde le segment du côté de l'arrivée.");
    }

    /// <summary>Turns a border into a link to a triangle of another navmesh.</summary>
    public static void LinkBorder(NavigationMeshData data, TriangleEdge border, FormKey target, short targetTriangle)
    {
        var triangle = data.Triangles[border.Triangle];
        if (IsExternal(triangle, border.Edge) || Edge(triangle, border.Edge) != Border)
        {
            throw new PatcherException($"L'arête {border.Edge} du triangle {border.Triangle} n'est pas un bord.");
        }

        SetEdge(triangle, border.Edge, (short)data.EdgeLinks.Count);
        triangle.Flags |= ExternalFlags[border.Edge];
        data.EdgeLinks.Add(new EdgeLink { Mesh = new FormLink<INavigationMeshGetter>(target), TriangleIndex = targetTriangle });
    }

    /// <summary>
    /// Counter-clockwise pieces of a counter-clockwise triangle around the segment a-b: a fan from b over the corners on
    /// the left of a -> b, a fan from a over the others, and the two pieces that join both sides.
    /// </summary>
    private static List<short[]> Around(NavigationMeshData data, short[] corners, short a, short b)
    {
        bool OnLeft(short c) => Cross(data.Vertices[a], data.Vertices[b], data.Vertices[c]) > 0;
        var first = Enumerable.Range(0, 3).First(i => OnLeft(corners[i]) && !OnLeft(corners[(i + 2) % 3]));
        short[] ordered = [corners[first], corners[(first + 1) % 3], corners[(first + 2) % 3]];
        var left = ordered.TakeWhile(OnLeft).ToList();
        var right = ordered.Skip(left.Count).ToList();

        // Walking counter-clockwise from b: the left corners, then a, then the right corners.
        List<short[]> pieces = [];
        pieces.AddRange(Strip(data, b, a, left));
        pieces.AddRange(Strip(data, a, b, right));
        pieces.Add([a, left[^1], right[0]]);
        pieces.Add([b, right[^1], left[0]]);
        return pieces;
    }

    /// <summary>The triangle or the two triangles between the edge from -> to and one or two corners, cut along the diagonal that gives the widest pieces.</summary>
    private static List<short[]> Strip(NavigationMeshData data, short from, short to, List<short> corners)
    {
        if (corners.Count == 1)
        {
            return [[from, corners[0], to]];
        }

        List<short[]> first = [[from, corners[0], corners[1]], [from, corners[1], to]];
        List<short[]> second = [[from, corners[0], to], [corners[0], corners[1], to]];
        double Narrowest(List<short[]> pieces) => pieces.Min(p => Cross(data.Vertices[p[0]], data.Vertices[p[1]], data.Vertices[p[2]]));
        return Narrowest(first) >= Narrowest(second) ? first : second;
    }

    private static void Redirect(NavigationMeshData data, short triangle, (short From, short To) ends, short neighbour)
    {
        if (triangle == Border)
        {
            return;
        }

        var edge = Enumerable.Range(0, 3).First(e => Ends(data.Triangles[triangle], e) == ends);
        SetEdge(data.Triangles[triangle], edge, neighbour);
    }

    private static void SetEdge(NavmeshTriangle triangle, int edge, short value)
    {
        switch (edge)
        {
            case 0:
                triangle.EdgeLink_0_1 = value;
                break;
            case 1:
                triangle.EdgeLink_1_2 = value;
                break;
            default:
                triangle.EdgeLink_2_0 = value;
                break;
        }
    }

    private static P3Float[] Corners(INavigationMeshDataGetter data, INavmeshTriangleGetter triangle) =>
        [data.Vertices[triangle.Vertices.X], data.Vertices[triangle.Vertices.Y], data.Vertices[triangle.Vertices.Z]];

    private static bool Contains(INavigationMeshDataGetter data, INavmeshTriangleGetter triangle, P3Float point)
    {
        var c = Corners(data, triangle);
        double[] sides = [Cross(c[0], c[1], point), Cross(c[1], c[2], point), Cross(c[2], c[0], point)];
        return sides.All(s => s >= 0) || sides.All(s => s <= 0);
    }

    /// <summary>Twice the horizontal area of a, b, c: positive when c is on the left of a -> b.</summary>
    private static double Cross(P3Float a, P3Float b, P3Float c) =>
        (((double)b.X - a.X) * ((double)c.Y - a.Y)) - (((double)b.Y - a.Y) * ((double)c.X - a.X));
}
