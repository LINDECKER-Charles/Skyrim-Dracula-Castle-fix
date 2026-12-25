using DraculasCastleFix.Fixes;
using DraculasCastleFix.Papyrus;
using DraculasCastleFix.Patching;
using Mutagen.Bethesda.Skyrim;

namespace DraculasCastleFix.Tests;

public class FrontDoorTests
{
    private static SkyrimMod Patch()
    {
        var patch = new SkyrimMod(PatchBuilder.PatchKey, SkyrimRelease.SkyrimSE);
        FrontDoorFix.AddRecords(patch);
        return patch;
    }

    [Fact]
    public void The_door_is_unlocked_by_default()
    {
        var setting = Assert.IsType<GlobalShort>(Assert.Single(Patch().Globals));

        Assert.Equal((PatchForms.FrontDoorLocked, (short)0), (setting.FormKey, setting.Data));
    }

    [Fact]
    public void Both_quests_start_with_the_game_and_hold_the_player()
    {
        var quests = Patch().Quests.ToDictionary(q => q.FormKey);

        Assert.Equal([PatchForms.FrontDoorQuest, PatchForms.MenuQuest], quests.Keys.OrderBy(k => k.ID));
        Assert.All(quests.Values, q =>
        {
            Assert.Equal(Quest.Flag.StartGameEnabled, q.Flags);
            Assert.Equal(Forms.PlayerRef, Assert.Single(q.Aliases).ForcedReference.FormKey);
        });
    }

    /// <summary>Without SkyUI, the scripts of the menu quest do not load: the fix must not notice.</summary>
    [Fact]
    public void Only_the_menu_quest_carries_scripts_that_need_SkyUI()
    {
        var needing = Patch().Quests
            .Where(q => q.VirtualMachineAdapter!.Scripts.Concat(q.VirtualMachineAdapter.Aliases.SelectMany(a => a.Scripts))
                .Any(s => s.Name == FrontDoorFix.MenuScript || s.Name.StartsWith("SKI_", StringComparison.OrdinalIgnoreCase)));

        Assert.Equal(PatchForms.MenuQuest, Assert.Single(needing).FormKey);
    }

    [Fact]
    public void Only_the_menu_script_names_the_menu_or_SkyUI()
    {
        var naming = ScriptCompiler.SourceFiles(Workspace.Locate())
            .Where(f => File.ReadAllText(f) is var text
                && (text.Contains("SKI_", StringComparison.OrdinalIgnoreCase) || text.Contains(FrontDoorFix.MenuScript, StringComparison.OrdinalIgnoreCase)))
            .Select(Path.GetFileNameWithoutExtension);

        Assert.Equal([FrontDoorFix.MenuScript], naming);
    }
}
