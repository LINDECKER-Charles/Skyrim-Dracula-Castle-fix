using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Skyrim;

namespace DraculasCastleFix.Fixes;

/// <summary>
/// The author's test cell aaaHO20CastleModel keeps persistent, enabled copies of the friendly guards and two spiders.
/// They are second references of the same bases (console targeting lands on them), and once the guards' own script
/// runs (<see cref="GuardScriptsFix"/>) the copies could teleport to the castle gate. They become initially disabled;
/// the maintenance quest disables them on existing saves.
/// </summary>
internal sealed class TestCellDuplicatesFix : IFix
{
    public static readonly FormKey[] Duplicates = [Forms.TestGiant1, Forms.TestGiant2, Forms.TestSpider1, Forms.TestSpider2];

    public string Id => "test-cell-duplicates";

    public string Title => "Copies des gardes et araignées oubliées dans la cellule de test de l'auteur";

    public IReadOnlyList<ExpectedChange> Expected { get; } = [.. Duplicates.Select(d => new ExpectedChange(d, "MajorRecordFlagsRaw", "SkyrimMajorRecordFlags"))];

    public void Apply(PatchContext context)
    {
        foreach (var key in Duplicates)
        {
            var resolved = context.LinkCache.ResolveContext<IPlacedNpc, IPlacedNpcGetter>(key);
            var cell = resolved.Parent?.Record as ICellGetter;
            Overrides.Require(cell?.EditorID == Forms.TestCellEditorId, Id, $"{key} devait être dans {Forms.TestCellEditorId}");
            Overrides.Require(resolved.Record.EnableParent is null, Id, $"{key} devait être sans parent d'activation");
            var actor = resolved.GetOrAddAsOverride(context.Patch);
            actor.MajorFlags |= PlacedNpc.MajorFlag.InitiallyDisabled;
        }
    }
}
