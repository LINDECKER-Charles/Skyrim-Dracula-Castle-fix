using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Skyrim;

namespace DraculasCastleFix.Fixes;

/// <summary>
/// "Stay here for a bit." for the castle guards tests the race of the hostile guard (HO20_HulkingDraugrGiantRace)
/// instead of the friendly one, so the line never shows, and "Let's go" (which needs a waiting guard) never does
/// either. The condition now tests HO20_HulkingDraugrGiantFriendlyRace, like the sibling lines.
/// </summary>
internal sealed class GuardWaitDialogueFix : IFix
{
    public string Id => "guard-wait-dialogue";

    public string Title => "Gardes du château : « Stay here for a bit » conditionné sur la race de l'ennemi";

    public IReadOnlyList<ExpectedChange> Expected { get; } = [new(Forms.GuardWaitInfo, "Conditions")];

    public void Apply(PatchContext context)
    {
        var info = Overrides.DialogResponses(context, Forms.GuardWaitInfo);
        var raceTests = info.Conditions
            .Select(c => c.Data)
            .OfType<GetIsRaceConditionData>()
            .Where(d => d.Race.Link.FormKey == Forms.HostileGiantRace)
            .ToList();
        Overrides.Require(raceTests.Count == 1, Id, "INFO 1A1B17 devait tester GetIsRace HO20_HulkingDraugrGiantRace une fois");
        raceTests[0].Race.Link.SetTo(Forms.FriendlyGiantRace);
    }
}
