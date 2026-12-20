using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Skyrim;

namespace DraculasCastleFix.Fixes;

/// <summary>
/// The familiars and castle guards are in PlayerPotentialAnimalFaction, which the mod never uses but follower
/// frameworks do: NFF offers its own "Hey pup, want to come along?" on Scourge, and a pet held by NFF can no longer be
/// dismissed by the castle dialogue. Removing the faction leaves the castle's "Join me" as the only way in.
/// </summary>
internal sealed class FamiliarRecruitFix : IFix
{
    private static readonly FormKey[] Bases =
    [
        Forms.ScourgeBase,
        Forms.PazuzuBase,
        Forms.FriendlyGiantBase1,
        Forms.FriendlyGiantBase2,
    ];

    public string Id => "familiar-recruit";

    public string Title => "Familiers recrutables par un framework de followers (renvoi impossible ensuite)";

    public IReadOnlyList<ExpectedChange> Expected { get; } = [.. Bases.Select(b => new ExpectedChange(b, "Factions"))];

    public void Apply(PatchContext context)
    {
        foreach (var key in Bases)
        {
            var npc = Overrides.Npc(context, key);
            var removed = npc.Factions.RemoveAll(f => f.Faction.FormKey == Forms.PlayerPotentialAnimalFaction);
            Overrides.Require(removed == 1, Id, $"{key} devait être dans PlayerPotentialAnimalFaction");
        }
    }
}
