using DraculasCastleFix.Fixes;
using DraculasCastleFix.Patching;
using Mutagen.Bethesda.Skyrim;

namespace DraculasCastleFix.Tests;

public class LeoJournalTests
{
    private static SkyrimMod Patch()
    {
        var patch = new SkyrimMod(PatchBuilder.PatchKey, SkyrimRelease.SkyrimSE);
        LeoJournalFix.AddRecords(patch);
        return patch;
    }

    [Fact]
    public void The_journal_is_the_original_one_by_default()
    {
        var settings = Patch().Globals.Records.Cast<GlobalShort>().ToDictionary(g => g.FormKey, g => g.Data);

        Assert.Equal([PatchForms.LeoStoryCompleted, PatchForms.LeoTrackerHidden], settings.Keys.OrderBy(k => k.ID));
        Assert.All(settings.Values, value => Assert.Equal((short?)0, value));
    }

    [Fact]
    public void The_tracker_is_a_miscellaneous_objective_on_Leo()
    {
        var quest = Assert.Single(Patch().Quests);
        var target = Assert.Single(Assert.Single(quest.Objectives).Targets);
        var leo = Assert.Single(quest.Aliases, a => a.ID == target.AliasID);

        Assert.Equal((PatchForms.LeoJournalQuest, Quest.TypeEnum.Misc), (quest.FormKey, quest.Type));
        Assert.Equal(Forms.LeoRef, leo.ForcedReference.FormKey);
    }

    /// <summary>Leo is disabled at the start of the game: a mandatory alias would keep the quest from starting.</summary>
    [Fact]
    public void The_quest_starts_before_Leo_appears()
    {
        var quest = Assert.Single(Patch().Quests);

        Assert.Equal(Quest.Flag.StartGameEnabled, quest.Flags);
        Assert.Contains(quest.Aliases, a => a.ForcedReference.FormKey == Forms.LeoRef
            && a.Flags!.Value.HasFlag(QuestAlias.Flag.Optional | QuestAlias.Flag.AllowDisabled));
    }

    /// <summary>The menu script of a 1.1.0 save gets no new property: it finds the quest by its FormID.</summary>
    [Fact]
    public void The_menu_finds_the_journal_quest_by_its_form_id()
    {
        var menu = File.ReadAllText(Path.Combine(Workspace.Locate().PapyrusSourceDirectory, FrontDoorFix.MenuScript + ".psc"));

        Assert.Contains($"GetFormFromFile(0x{PatchForms.LeoJournalQuest.ID:X8}, \"{PatchBuilder.PatchKey.FileName}\") as DCF_LeoJournal", menu, StringComparison.Ordinal);
    }
}
