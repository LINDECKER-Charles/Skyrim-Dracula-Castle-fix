using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Skyrim;

namespace DraculasCastleFix.Fixes;

/// <summary>
/// Residents are only "Friend" with each other and neutral to the player's followers (Norman is not even in
/// PlayerFaction): a stray hit starts a brawl the whole castle joins. The mod's own resident faction becomes Ally of
/// the player and of followers, and Norman joins PlayerFaction like the 17 other residents. Vanilla factions
/// (PlayerFaction, CurrentFollowerFaction) are left untouched: USSEP and every follower mod depend on them.
/// </summary>
internal sealed class ResidentAlliesFix : IFix
{
    public string Id => "resident-allies";

    public string Title => "Résidents neutres envers les followers : bagarres générales sur un coup perdu";

    public IReadOnlyList<ExpectedChange> Expected { get; } =
    [
        new(Forms.CastleWorkerFaction, "Relations"),
        new(Forms.Norman, "Factions"),
    ];

    public void Apply(PatchContext context)
    {
        var faction = Overrides.Faction(context, Forms.CastleWorkerFaction);
        SetAlly(faction, Forms.CastleWorkerFaction);
        SetAlly(faction, Forms.PlayerFaction);
        SetAlly(faction, Forms.PlayerFollowerFaction);
        SetAlly(faction, Forms.CurrentFollowerFaction);

        var norman = Overrides.Npc(context, Forms.Norman);
        Overrides.Require(norman.Factions.All(f => f.Faction.FormKey != Forms.PlayerFaction), Id, "Norman devait être hors de PlayerFaction");
        norman.Factions.Add(new RankPlacement { Faction = new FormLink<IFactionGetter>(Forms.PlayerFaction), Rank = 0 });
    }

    private static void SetAlly(Faction faction, FormKey target)
    {
        var relation = faction.Relations.FirstOrDefault(r => r.Target.FormKey == target);
        if (relation is null)
        {
            relation = new Relation { Target = new FormLink<IRelatableGetter>(target) };
            faction.Relations.Add(relation);
        }

        relation.Reaction = CombatReaction.Ally;
    }
}
