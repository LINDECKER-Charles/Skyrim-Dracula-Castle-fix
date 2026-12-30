using Mutagen.Bethesda.Skyrim;
using Noggog;

namespace DraculasCastleFix.Navmesh;

/// <summary>
/// Search grid of a navmesh (end of NVNM): for each cell, row by row from the south-west, a count then the indices of
/// the triangles that reach it. The grids of the game hold every triangle that crosses a cell and sometimes one that
/// only comes close; here a triangle that touches the border of a cell is in that cell.
/// </summary>
internal static class NavmeshGrid
{
    /// <summary>Recomputes bounds, cell size and grid from the vertices and triangles, with the given number of cells per side.</summary>
    public static void Rebuild(NavigationMeshData data, uint divisor)
    {
        data.Min = new P3Float(data.Vertices.Min(v => v.X), data.Vertices.Min(v => v.Y), data.Vertices.Min(v => v.Z));
        data.Max = new P3Float(data.Vertices.Max(v => v.X), data.Vertices.Max(v => v.Y), data.Vertices.Max(v => v.Z));
        data.NavmeshGridDivisor = divisor;
        data.MaxDistanceX = (data.Max.X - data.Min.X) / divisor;
        data.MaxDistanceY = (data.Max.Y - data.Min.Y) / divisor;

        using var buffer = new MemoryStream();
        using var writer = new BinaryWriter(buffer);
        for (var row = 0; row < divisor; row++)
        {
            for (var column = 0; column < divisor; column++)
            {
                var west = data.Min.X + (column * data.MaxDistanceX);
                var south = data.Min.Y + (row * data.MaxDistanceY);
                var inside = Enumerable.Range(0, data.Triangles.Count)
                    .Where(t => Reaches(Corners(data, t), west, west + data.MaxDistanceX, south, south + data.MaxDistanceY))
                    .ToList();
                writer.Write(inside.Count);
                inside.ForEach(t => writer.Write((short)t));
            }
        }

        writer.Flush();
        data.NavmeshGrid = buffer.ToArray();
    }

    /// <summary>Triangle indices per cell, as stored.</summary>
    public static IReadOnlyList<IReadOnlyList<short>> Read(INavigationMeshDataGetter data)
    {
        using var reader = new BinaryReader(new MemoryStream(data.NavmeshGrid.ToArray()));
        return [.. Enumerable.Range(0, (int)(data.NavmeshGridDivisor * data.NavmeshGridDivisor))
            .Select(_ => (IReadOnlyList<short>)[.. Enumerable.Range(0, reader.ReadInt32()).Select(_ => reader.ReadInt16())])];
    }

    private static P2Float[] Corners(NavigationMeshData data, int triangle)
    {
        var v = data.Triangles[triangle].Vertices;
        return [Flat(data.Vertices[v.X]), Flat(data.Vertices[v.Y]), Flat(data.Vertices[v.Z])];
    }

    private static P2Float Flat(P3Float p) => new(p.X, p.Y);

    /// <summary>Separating axes of a triangle and an axis-aligned rectangle; touching counts.</summary>
    private static bool Reaches(P2Float[] triangle, float west, float east, float south, float north)
    {
        P2Float[] cell = [new(west, south), new(east, south), new(east, north), new(west, north)];
        var edges = Enumerable.Range(0, 3).Select(i => (From: triangle[i], To: triangle[(i + 1) % 3]));
        return edges.Select(e => new P2Float(e.From.Y - e.To.Y, e.To.X - e.From.X))
            .Append(new P2Float(1, 0))
            .Append(new P2Float(0, 1))
            .All(axis => Overlap(triangle, cell, axis));
    }

    private static bool Overlap(P2Float[] a, P2Float[] b, P2Float axis)
    {
        float Along(P2Float p) => (p.X * axis.X) + (p.Y * axis.Y);
        return a.Min(Along) <= b.Max(Along) && b.Min(Along) <= a.Max(Along);
    }
}
