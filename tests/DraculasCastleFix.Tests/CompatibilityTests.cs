using DraculasCastleFix.Compatibility;
using DraculasCastleFix.Patching;
using Noggog;

namespace DraculasCastleFix.Tests;

public class CompatibilityTests
{
    /// <summary>Saves refer to the navmesh cuts by their object ID.</summary>
    [Fact]
    public void Each_optional_plugin_declares_its_records_in_the_light_range()
    {
        Assert.All(CompatibilityCatalog.All, patch =>
        {
            Assert.Equal(21, patch.NewRecords.Count);
            Assert.All(patch.NewRecords.Keys, k => Assert.True(k.ModKey == patch.Key && EslRange.Contains(k.ID)));
            Assert.Equal(patch.NewRecords.Count, patch.NewRecords.Values.Distinct().Count());
        });
    }

    /// <summary>Two plugins of the same name, or one named like the main plugin, would overwrite each other.</summary>
    [Fact]
    public void Optional_plugins_have_their_own_file_and_both_masters()
    {
        Assert.Equal(CompatibilityCatalog.All.Count + 1, CompatibilityCatalog.All.Select(p => p.Key).Append(PatchBuilder.PatchKey).Distinct().Count());
        Assert.All(CompatibilityCatalog.All, p => Assert.Equal([p.Other.FileName, "DraculasCastle.esp"], p.Identity.RequiredMasters.Select(m => m.FileName)));
    }

    [Fact]
    public void Tiles_cover_a_rectangle_without_exceeding_the_longest_side()
    {
        var area = new SiteRectangle(-100, 400, 0, 150);

        var tiles = area.Tiles(200).ToList();

        Assert.Equal(3, tiles.Count);
        Assert.All(tiles, t => Assert.True(t.Width <= 200 && t.Depth <= 200));
        Assert.Equal(area.Width * area.Depth, tiles.Sum(t => t.Width * t.Depth), precision: 1);
    }

    /// <summary>
    /// The front door of the castle (0CDDA8), the farm of the Docks (1ABDB7), then two places of Transylvania Start: its
    /// return marker is outside, one of its patrols walks where the castle stood.
    /// </summary>
    [Theory]
    [InlineData(-59697, 88338, true)]
    [InlineData(-57247, 89511, true)]
    [InlineData(-61312, 87488, false)]
    [InlineData(-57800, 87400, true)]
    public void The_footprint_is_the_one_of_the_castle(float x, float y, bool inside)
    {
        P2Float[] point = [new(x, y), new(x, y), new(x, y), new(x, y)];

        Assert.Equal(inside, CastleSite.Footprint.Any(area => area.Overlaps(point)));
    }
}
