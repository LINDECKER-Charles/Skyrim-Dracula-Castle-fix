using DraculasCastleFix.Fixes;
using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Plugins.Cache;
using Mutagen.Bethesda.Skyrim;

namespace DraculasCastleFix.Compatibility;

/// <summary>
/// The castle allies the guards of Solitude with each other, the Docks ally them with their own guards. The last plugin
/// loaded undoes the other alliance: the faction keeps both.
/// </summary>
internal sealed class GuardFactionFix : IFix
{
    private static readonly FormKey SolitudeGuards = Forms.S(0x02EBEE);

    public string Id => "guard-faction";

    public string Title => "Alliances de la garde de Solitude réunies";

    public IReadOnlyList<ExpectedChange> Expected { get; } = [new(SolitudeGuards, nameof(IFactionGetter.Relations))];

    public void Apply(PatchContext context)
    {
        var castle = context.LinkCache.Resolve<IFactionGetter>(SolitudeGuards).Relations;
        var faction = context.Patch.Factions.GetOrAddAsOverride(context.WithoutCastle.Resolve<IFactionGetter>(SolitudeGuards));
        var missing = castle.Where(r => faction.Relations.All(known => known.Target.FormKey != r.Target.FormKey)).ToList();
        Overrides.Require(missing.Count > 0 && faction.Relations.Count > 0, Id, "le château et les Docks devaient ajouter chacun une alliance");
        faction.Relations.AddRange(missing.Select(r => r.DeepCopy()));
    }
}
