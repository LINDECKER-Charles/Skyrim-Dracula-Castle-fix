using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Skyrim;

namespace DraculasCastleFix.Fixes;

/// <summary>
/// The two friendly castle guards take their scripts from their template EncGiant01, which has none: their own
/// HO20_PetHomeScript ("go home when dismissed") never runs, so a dismissed guard stays wherever it was left. Clearing
/// the Script template flag lets their own script run (the fixed one, see src/Papyrus). The stray copies of the same
/// bases in the test cell are disabled by <see cref="TestCellDuplicatesFix"/> and the maintenance quest.
/// </summary>
internal sealed class GuardScriptsFix : IFix
{
    private static readonly FormKey[] Bases = [Forms.FriendlyGiantBase1, Forms.FriendlyGiantBase2];

    public string Id => "guard-scripts";

    public string Title => "Gardes du château : script de retour au poste ignoré (hérité d'un template sans script)";

    public IReadOnlyList<ExpectedChange> Expected { get; } = [.. Bases.Select(b => new ExpectedChange(b, "Configuration"))];

    public void Apply(PatchContext context)
    {
        foreach (var key in Bases)
        {
            var npc = Overrides.Npc(context, key);
            Overrides.Require(npc.Configuration.TemplateFlags.HasFlag(NpcConfiguration.TemplateFlag.Script), Id, $"{key} devait hériter ses scripts du template");
            Overrides.Require(npc.VirtualMachineAdapter?.Scripts.Any(s => s.Name == "HO20_PetHomeScript") == true, Id, $"{key} devait porter HO20_PetHomeScript");
            npc.Configuration.TemplateFlags &= ~NpcConfiguration.TemplateFlag.Script;
        }
    }
}
