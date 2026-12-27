using System.Text.RegularExpressions;
using DraculasCastleFix.Fixes;
using DraculasCastleFix.Patching;
using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Skyrim;

namespace DraculasCastleFix.Tests;

public partial class LingeringEnemiesTests
{
    private static string Source(string script) =>
        File.ReadAllText(Path.Combine(Workspace.Locate().PapyrusSourceDirectory, script + ".psc"));

    [Fact]
    public void Each_enemy_is_listed_once()
    {
        Assert.Equal((71, 19, 53), (CastleEnemies.Interior.Count, CastleEnemies.Solitude.Count, CastleEnemies.Transylvania.Count));
        Assert.Equal(143, CastleEnemies.All.Distinct().Count());
        Assert.Subset(CastleEnemies.Interior.ToHashSet(), OrphanHostilesFix.Orphans.ToHashSet());
    }

    [Fact]
    public void An_actor_that_nobody_sorted_is_reported()
    {
        var original = new SkyrimMod(Synthetic.OriginalKey, SkyrimRelease.SkyrimSE);
        var cell = new Cell(new FormKey(Synthetic.OriginalKey, 0x900), SkyrimRelease.SkyrimSE);
        original.Cells.Records.Add(new CellBlock { SubBlocks = [new CellSubBlock { Cells = [cell] }] });

        var ally = original.Npcs.AddNew("Ally");
        ally.Factions.Add(new RankPlacement { Faction = Forms.PlayerFaction.ToLink<IFactionGetter>() });
        var stranger = original.Npcs.AddNew("Stranger");
        Place(CastleEnemies.Interior[0], stranger.FormKey);
        Place(Forms.D(0x901), ally.FormKey);
        Place(Forms.D(0x902), CastleEnemies.KeptBases.Keys.First());
        Place(Forms.D(0x903), stranger.FormKey);

        var unsorted = CastleEnemies.Unsorted(original, original.ToImmutableLinkCache());

        Assert.Equal([Forms.D(0x903)], unsorted.Select(a => a.FormKey));

        void Place(FormKey key, FormKey npc) =>
            cell.Temporary.Add(new PlacedNpc(key, SkyrimRelease.SkyrimSE) { Base = npc.ToNullableLink<INpcGetter>() });
    }

    /// <summary>These scripts find the records by FormID, for the saves whose scripts get no new property.</summary>
    [Fact]
    public void The_scripts_name_the_records_of_the_plugin()
    {
        var script = Source("DCF_Transylvania");

        Assert.Contains($"GetFormFromFile(0x{PatchForms.TransylvaniaEnemiesMarker.ID:X8}, \"{PatchBuilder.PatchKey.FileName}\") as ObjectReference", script, StringComparison.Ordinal);
        Assert.Contains($"GetFormFromFile(0x{PatchForms.TransylvaniaEnemiesStay.ID:X8}, \"{PatchBuilder.PatchKey.FileName}\") as GlobalVariable", script, StringComparison.Ordinal);
        Assert.Contains($"GetFormFromFile(0x{Forms.CountDeathMarker.ID:X8}, \"{Forms.CountDeathMarker.ModKey.FileName}\") as ObjectReference", script, StringComparison.Ordinal);
    }

    /// <summary>A property that the script does not declare is dropped by the game without a word.</summary>
    [Fact]
    public void The_enemy_script_declares_the_properties_that_the_plugin_fills() =>
        Assert.Equal(["Exile", "GoneWhenDisabled", "GoneWhenEnabled"], Property().Matches(Source(LingeringEnemiesFix.EnemyScript)).Select(m => m.Groups[1].Value).Order());

    [GeneratedRegex(@"^ObjectReference Property (\w+) Auto", RegexOptions.Multiline)]
    private static partial Regex Property();
}
