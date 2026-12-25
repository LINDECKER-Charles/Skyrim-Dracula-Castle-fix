using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Skyrim;
using static DraculasCastleFix.Fixes.ScriptEntries;

namespace DraculasCastleFix.Fixes;

/// <summary>
/// The quest of Leo never leaves the active quests: none of its stages completes it, and the last one shows the objective
/// "Track Leo". DCF_LeoJournalQuest can complete it and track Leo itself, among the miscellaneous objectives. Both
/// settings are off by default, and the quest of Leo is not overridden.
/// </summary>
internal sealed class LeoJournalFix : IFix
{
    public const string StoryCompletedEditorId = "DCF_LeoStoryCompleted";
    public const string TrackerHiddenEditorId = "DCF_LeoTrackerHidden";
    public const string QuestEditorId = "DCF_LeoJournalQuest";

    // Constants of DCF_LeoJournal.
    public const ushort StoryEnd = 65;
    public const uint LeoAliasId = 1;
    public const ushort TrackerObjective = 10;

    public string Id => "leo-journal";

    public string Title => "Quête de Leo jamais terminée dans le journal : options pour la clore et pour retirer son traqueur";

    public IReadOnlyList<ExpectedChange> Expected { get; } = [];

    public void Apply(PatchContext context)
    {
        var story = context.LinkCache.Resolve<IQuestGetter>(Forms.LeoQuest);
        Overrides.Require(
            story.Stages.Max(s => s.Index) == StoryEnd && story.Objectives.Any(o => o.Index == StoryEnd),
            Id,
            $"{Forms.LeoQuest} devait finir à l'étape {StoryEnd}, avec l'objectif du même numéro");

        var leo = context.LinkCache.Resolve<IPlacedNpcGetter>(Forms.LeoRef);
        Overrides.Require((leo.MajorRecordFlagsRaw & (int)PlacedObject.DefaultMajorFlag.Persistent) != 0, Id, $"{Forms.LeoRef} devait être persistante");
        AddRecords(context.Patch);
    }

    internal static void AddRecords(SkyrimMod patch)
    {
        patch.Globals.Add(new GlobalShort(PatchForms.LeoStoryCompleted, SkyrimRelease.SkyrimSE) { EditorID = StoryCompletedEditorId, Data = 0 });
        patch.Globals.Add(new GlobalShort(PatchForms.LeoTrackerHidden, SkyrimRelease.SkyrimSE) { EditorID = TrackerHiddenEditorId, Data = 0 });

        var quest = PlayerQuest.Add(
            patch,
            PatchForms.LeoJournalQuest,
            QuestEditorId,
            Script("DCF_LeoJournalPlayerAlias"),
            Script(
                "DCF_LeoJournal",
                Object("StoryCompleted", PatchForms.LeoStoryCompleted),
                Object("TrackerHidden", PatchForms.LeoTrackerHidden),
                Object("Story", Forms.LeoQuest),
                Object("Leo", Forms.LeoRef)));

        // Leo is disabled until the player comes near the castle, and another framework may reserve him.
        quest.Aliases.Add(new QuestAlias
        {
            ID = LeoAliasId,
            Name = "Leo",
            Type = QuestAlias.TypeEnum.Reference,
            Flags = QuestAlias.Flag.Optional | QuestAlias.Flag.AllowDead | QuestAlias.Flag.AllowDisabled | QuestAlias.Flag.AllowReserved,
            ForcedReference = new FormLinkNullable<IPlacedGetter>(Forms.LeoRef),
        });
        quest.NextAliasID = LeoAliasId + 1;
        quest.Objectives.Add(new QuestObjective
        {
            Index = TrackerObjective,
            Flags = default(QuestObjective.Flag),
            DisplayText = "Track Leo",
            Targets = [new QuestObjectiveTarget { AliasID = (int)LeoAliasId, Flags = Quest.TargetFlag.CompassMarkerIgnoresLocks }],
        });
    }
}
