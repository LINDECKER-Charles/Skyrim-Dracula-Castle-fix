namespace DraculasCastleFix.Fixes;

/// <summary>
/// Ordered list of the fixes applied by <c>build</c>. To add a fix: implement <see cref="IFix"/> in this folder and
/// append an instance below; later fixes see the overrides made by earlier ones on <see cref="PatchContext.Patch"/>.
/// Several fixes may override the same record: <c>verify</c> allows the union of their expected fields.
/// </summary>
internal static class FixCatalog
{
    public static IReadOnlyList<IFix> All { get; } =
    [
        new OrphanHostilesFix(),
        new LingeringEnemiesFix(),
        new ResidentAlliesFix(),
        new BoneGuardSummonFix(),
        new FamiliarRecruitFix(),
        new GuardScriptsFix(),
        new GuardWaitDialogueFix(),
        new TestCellDuplicatesFix(),
        new CastleMusicFix(),
        new WalkwayMusicFix(),
        new MaintenanceQuestFix(),
        new FrontDoorFix(),
        new BridgeUndersideFix(),
        new NocturnalReplacerFix(),
        new WallLeanFix(),
        new LeoJournalFix(),
    ];
}
