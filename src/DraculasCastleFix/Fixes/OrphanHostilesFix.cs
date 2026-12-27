using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Skyrim;

namespace DraculasCastleFix.Fixes;

/// <summary>
/// Five hostile actors inside the castle have no enable parent, so the Count's death never disables them and the
/// player home keeps respawning enemies (two of them are hostile giants named "Castle Guard"). They get the same
/// parent as their 85 siblings: HO20_CountDeathMarker, opposite state. The spider cave's spiders are kept: the
/// author describes them as a post-quest resource to fight and harvest.
/// </summary>
internal sealed class OrphanHostilesFix : IFix
{
    public static IReadOnlyList<FormKey> Orphans { get; } =
    [
        Forms.Tower5Skeleton,
        Forms.Tower5Mummy,
        Forms.Tower3Mummy,
        Forms.SpiderCaveGuardGiant1,
        Forms.SpiderCaveGuardGiant2,
    ];

    public string Id => "orphan-hostiles";

    public string Title => "Ennemis sans parent d'activation restés dans le château après la mort du Comte";

    public IReadOnlyList<ExpectedChange> Expected { get; } = [.. Orphans.Select(o => new ExpectedChange(o, "EnableParent"))];

    public void Apply(PatchContext context)
    {
        foreach (var key in Orphans)
        {
            Overrides.Require(context.LinkCache.Resolve<IPlacedNpcGetter>(key).EnableParent is null, Id, $"{key} devait être sans parent d'activation");
            var actor = Overrides.PlacedNpc(context, key);
            actor.EnableParent = new EnableParent
            {
                Reference = new FormLink<IPlacedGetter>(Forms.CountDeathMarker),
                Flags = EnableParent.Flag.SetEnableStateToOppositeOfParent,
            };
        }
    }
}
