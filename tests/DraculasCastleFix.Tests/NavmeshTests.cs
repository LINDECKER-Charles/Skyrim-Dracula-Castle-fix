using DraculasCastleFix.Navmesh;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Skyrim;
using Noggog;

namespace DraculasCastleFix.Tests;

/// <summary>The edits of the optional plugins on a square of four triangles around its centre, 400 units wide.</summary>
public class NavmeshTests
{
    private static readonly FormKey Other = FormKey.Factory("000ABC:Other.esm");

    /// <summary>South, east, north and west triangles (0 to 3), all counter-clockwise, sharing vertex 4.</summary>
    private static NavigationMeshData Square(bool clockwise = false)
    {
        var data = new NavigationMeshData();
        data.Vertices.SetTo([new(0, 0, 0), new(400, 0, 0), new(400, 400, 0), new(0, 400, 0), new(200, 200, 0)]);
        for (short t = 0; t < 4; t++)
        {
            var next = (short)((t + 1) % 4);
            var previous = (short)((t + 3) % 4);
            data.Triangles.Add(clockwise
                ? new NavmeshTriangle { Vertices = new P3Int16(next, t, 4), EdgeLink_0_1 = -1, EdgeLink_1_2 = previous, EdgeLink_2_0 = next }
                : new NavmeshTriangle { Vertices = new P3Int16(t, next, 4), EdgeLink_0_1 = -1, EdgeLink_1_2 = next, EdgeLink_2_0 = previous });
        }

        NavmeshGrid.Rebuild(data, 2);
        return data;
    }

    [Theory]
    [InlineData(false)]
    [InlineData(true)]
    public void Cutting_a_segment_links_the_side_one_comes_from_and_closes_the_other(bool clockwise)
    {
        var data = Square(clockwise);

        var edge = NavmeshEditor.CutSegment(data, new P3Float(150, 60, 5), new P3Float(260, 80, 5), approach: new P3Float(200, 10, 0), Other, targetTriangle: 7);

        Assert.Equal(8, data.Triangles.Count);
        AssertSound(data);
        var linked = data.Triangles[edge.Triangle];
        Assert.True(NavmeshEditor.IsExternal(linked, edge.Edge));
        var link = data.EdgeLinks[NavmeshEditor.Edge(linked, edge.Edge)];
        Assert.Equal((Other, (short)7), (link.Mesh.FormKey, link.TriangleIndex));

        // Of the two triangles along the segment, the linked one is on the side of the approach, the other has a border.
        short[] segment = [5, 6];
        var along = data.Triangles.Where(t => segment.All(v => Vertices(t).Contains(v))).ToList();
        Assert.Equal(2, along.Count);
        Assert.True(data.Vertices[Vertices(linked).Single(v => !segment.Contains(v))].Y < 60);
        var closed = along.Single(t => t != linked);
        Assert.Equal(-1, Enumerable.Range(0, 3).Where(e => segment.All(v => new[] { NavmeshEditor.Ends(closed, e).From, NavmeshEditor.Ends(closed, e).To }.Contains(v))).Select(e => NavmeshEditor.Edge(closed, e)).Single());
    }

    [Fact]
    public void Cutting_keeps_the_whole_surface()
    {
        var data = Square();

        NavmeshEditor.CutSegment(data, new P3Float(150, 60, 0), new P3Float(260, 80, 0), new P3Float(200, 10, 0), Other, 0);

        Assert.Equal(400 * 400, data.Triangles.Sum(t => Area(data, t)), precision: 1);
        Assert.All(data.Triangles, t => Assert.True(Area(data, t) > 0));
    }

    [Fact]
    public void A_segment_across_two_triangles_is_refused()
    {
        Assert.Throws<PatcherException>(() =>
            NavmeshEditor.CutSegment(Square(), new P3Float(200, 60, 0), new P3Float(200, 340, 0), new P3Float(0, 0, 0), Other, 0));
    }

    [Fact]
    public void Keeping_triangles_renumbers_them_and_reports_what_they_lost()
    {
        var data = Square();
        NavmeshEditor.LinkBorder(data, new TriangleEdge(3, 0), Other, 9);
        data.DoorTriangles.Add(new DoorTriangle { TriangleBeforeDoor = 3 });

        var opened = NavmeshEditor.Keep(data, [3, 0], gridDivisor: 1);

        Assert.Equal([new TriangleEdge(0, 2), new TriangleEdge(1, 1)], opened);
        Assert.Equal(4, data.Vertices.Count);
        Assert.Equal(0, Assert.Single(data.DoorTriangles).TriangleBeforeDoor);
        Assert.Equal((short)9, Assert.Single(data.EdgeLinks).TriangleIndex);
        AssertSound(data);
    }

    [Fact]
    public void A_retired_navmesh_is_out_of_reach_and_linked_to_nothing()
    {
        var data = Square();
        NavmeshEditor.LinkBorder(data, new TriangleEdge(0, 0), Other, 9);

        NavmeshEditor.Retire(data);

        Assert.Single(data.Triangles);
        Assert.All(data.Vertices, v => Assert.Equal(-30000, v.Z));
        Assert.Empty(data.EdgeLinks);
        AssertSound(data);
    }

    [Fact]
    public void A_terrain_survives_a_round_trip_and_gives_the_height_between_its_vertices()
    {
        var map = new LandscapeVertexHeightMap();
        TerrainHeights.Compose((x, y) => -1700 + x - (2 * y)).WriteTo(map);
        var heights = TerrainHeights.Read(new Landscape(Other, SkyrimRelease.SkyrimSE) { VertexHeightMap = map });

        Assert.Equal(-1700 + 32 - 64, heights[32, 32]);
        Assert.Equal((-1700 + 1.5f - 5) * 8, heights.At(new P2Float(192, 320)), precision: 2);
    }

    [Fact]
    public void A_cliff_a_terrain_record_cannot_hold_is_refused()
    {
        Assert.Throws<PatcherException>(() => TerrainHeights.Compose((x, _) => x == 5 ? 200 : 0).WriteTo(new LandscapeVertexHeightMap()));
    }

    /// <summary>Every shared edge is known from both sides, every link exists, and the grid finds every triangle.</summary>
    private static void AssertSound(NavigationMeshData data)
    {
        for (var t = 0; t < data.Triangles.Count; t++)
        {
            for (var e = 0; e < 3; e++)
            {
                var neighbour = NavmeshEditor.Edge(data.Triangles[t], e);
                if (NavmeshEditor.IsExternal(data.Triangles[t], e))
                {
                    Assert.InRange(neighbour, 0, data.EdgeLinks.Count - 1);
                }
                else if (neighbour >= 0)
                {
                    var (from, to) = NavmeshEditor.Ends(data.Triangles[t], e);
                    var facing = data.Triangles[neighbour];
                    Assert.Contains(Enumerable.Range(0, 3), f => NavmeshEditor.Ends(facing, f) == (to, from) && NavmeshEditor.Edge(facing, f) == t);
                }
            }
        }

        Assert.Equal(Enumerable.Range(0, data.Triangles.Count), NavmeshGrid.Read(data).SelectMany(c => c).Distinct().Order().Select(t => (int)t));
    }

    private static short[] Vertices(NavmeshTriangle t) => [t.Vertices.X, t.Vertices.Y, t.Vertices.Z];

    private static double Area(NavigationMeshData data, NavmeshTriangle t)
    {
        var (a, b, c) = (data.Vertices[t.Vertices.X], data.Vertices[t.Vertices.Y], data.Vertices[t.Vertices.Z]);
        return (((b.X - a.X) * (c.Y - a.Y)) - ((b.Y - a.Y) * (c.X - a.X))) / 2;
    }
}
