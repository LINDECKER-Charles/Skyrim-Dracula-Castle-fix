using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Skyrim;

namespace DraculasCastleFix.Fixes;

/// <summary>
/// Residents conjure "Bone Guard" (HO20_BoneGuardSummon) in fights: an aggressive actor in no faction, so neutral to
/// the player's followers and quick to trade blows with them. It joins the residents' factions (PlayerFaction and
/// HO20_CastleWorkerFaction, now allied to followers). The player can learn the same spell; for the player's own
/// summon the change is invisible. Hypothesis-level fix: see docs/FIXES.md.
/// </summary>
internal sealed class BoneGuardSummonFix : IFix
{
    public string Id => "bone-guard-summon";

    public string Title => "Garde d'os invoqué par les résidents : sans faction, neutre envers les followers";

    public IReadOnlyList<ExpectedChange> Expected { get; } = [new(Forms.BoneGuardSummon, "Factions")];

    public void Apply(PatchContext context)
    {
        var npc = Overrides.Npc(context, Forms.BoneGuardSummon);
        Overrides.Require(npc.Factions.Count == 0, Id, "HO20_BoneGuardSummon devait être sans faction");
        Overrides.Require(!npc.Configuration.TemplateFlags.HasFlag(NpcConfiguration.TemplateFlag.Factions), Id, "HO20_BoneGuardSummon ne devait pas hériter ses factions");
        npc.Factions.Add(new RankPlacement { Faction = new FormLink<IFactionGetter>(Forms.PlayerFaction), Rank = 0 });
        npc.Factions.Add(new RankPlacement { Faction = new FormLink<IFactionGetter>(Forms.CastleWorkerFaction), Rank = 0 });
    }
}
