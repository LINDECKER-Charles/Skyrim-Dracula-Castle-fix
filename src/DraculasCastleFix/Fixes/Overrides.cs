using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Plugins.Records;
using Mutagen.Bethesda.Skyrim;

namespace DraculasCastleFix.Fixes;

/// <summary>
/// Override helpers. Placed references and dialogue responses go through record contexts, so their parent CELL /
/// WRLD / DIAL is carried and each reference stays in its original persistent or temporary group.
/// </summary>
internal static class Overrides
{
    public static IPlacedNpc PlacedNpc(PatchContext context, FormKey key) =>
        context.LinkCache.ResolveContext<IPlacedNpc, IPlacedNpcGetter>(key).GetOrAddAsOverride(context.Patch);

    public static IDialogResponses DialogResponses(PatchContext context, FormKey key) =>
        context.LinkCache.ResolveContext<IDialogResponses, IDialogResponsesGetter>(key).GetOrAddAsOverride(context.Patch);

    public static Npc Npc(PatchContext context, FormKey key) =>
        context.Patch.Npcs.GetOrAddAsOverride(context.LinkCache.Resolve<INpcGetter>(key));

    public static Faction Faction(PatchContext context, FormKey key) =>
        context.Patch.Factions.GetOrAddAsOverride(context.LinkCache.Resolve<IFactionGetter>(key));

    /// <summary>Fails the build when the data no longer matches what the audit established (other mod version).</summary>
    public static void Require(bool condition, string fix, string expectation)
    {
        if (!condition)
        {
            throw new PatcherException($"Correctif {fix} : {expectation}. DraculasCastle.esp n'est pas la version 2b auditée ?");
        }
    }
}
