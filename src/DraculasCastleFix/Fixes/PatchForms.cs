using DraculasCastleFix.Patching;
using Mutagen.Bethesda.Plugins;

namespace DraculasCastleFix.Fixes;

/// <summary>
/// The records the patch adds, with a fixed object ID. Saves refer to them by that ID: a published one never changes
/// and is never given to another record. <c>verify</c> rejects a new record that is not listed in <see cref="All"/>.
/// </summary>
internal static class PatchForms
{
    // 1.0.0
    public static readonly FormKey MaintenanceQuest = P(0x800);

    // 1.1.0
    public static readonly FormKey FrontDoorLocked = P(0x801);
    public static readonly FormKey FrontDoorQuest = P(0x802);
    public static readonly FormKey MenuQuest = P(0x803);
    public static readonly FormKey BridgeNavcut = P(0x804);
    public static readonly FormKey BridgeRescueTrigger = P(0x805);
    public static readonly FormKey NocturnalReplacerMarker = P(0x820);
    public static readonly FormKey NocturnalReplacerShrine = P(0x821);
    public static readonly FormKey OrganSilence = P(0x830);

    // 1.2.0
    public static readonly FormKey WalkwayMusic = P(0x831);
    public static readonly FormKey LeoStoryCompleted = P(0x850);
    public static readonly FormKey LeoTrackerHidden = P(0x851);
    public static readonly FormKey LeoJournalQuest = P(0x852);

    // 1.4.0
    public static readonly FormKey TransylvaniaEnemiesMarker = P(0x860);
    public static readonly FormKey EnemyExileMarker = P(0x861);
    public static readonly FormKey TransylvaniaEnemiesStay = P(0x862);

    /// <summary>EditorID of every new record.</summary>
    public static IReadOnlyDictionary<FormKey, string> All { get; } = new Dictionary<FormKey, string>
    {
        [MaintenanceQuest] = MaintenanceQuestFix.QuestEditorId,
        [FrontDoorLocked] = FrontDoorFix.SettingEditorId,
        [FrontDoorQuest] = FrontDoorFix.QuestEditorId,
        [MenuQuest] = FrontDoorFix.MenuEditorId,
        [BridgeNavcut] = BridgeUndersideFix.NavcutEditorId,
        [BridgeRescueTrigger] = BridgeUndersideFix.TriggerEditorId,
        [OrganSilence] = CastleMusicFix.OrganSilenceEditorId,
        [WalkwayMusic] = WalkwayMusicFix.MusicEditorId,
        [NocturnalReplacerMarker] = NocturnalReplacerFix.MarkerEditorId,
        [NocturnalReplacerShrine] = NocturnalReplacerFix.ShrineEditorId,
        [LeoStoryCompleted] = LeoJournalFix.StoryCompletedEditorId,
        [LeoTrackerHidden] = LeoJournalFix.TrackerHiddenEditorId,
        [LeoJournalQuest] = LeoJournalFix.QuestEditorId,
        [TransylvaniaEnemiesMarker] = LingeringEnemiesFix.TransylvaniaMarkerEditorId,
        [EnemyExileMarker] = LingeringEnemiesFix.ExileMarkerEditorId,
        [TransylvaniaEnemiesStay] = LingeringEnemiesFix.SettingEditorId,
    };

    private static FormKey P(uint id) => new(PatchBuilder.PatchKey, id);
}
