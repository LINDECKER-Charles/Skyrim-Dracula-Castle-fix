using DraculasCastleFix.Fixes;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Plugins.Cache;
using Mutagen.Bethesda.Skyrim;

namespace DraculasCastleFix.Compatibility;

/// <summary>
/// DraculasCastle.esp overrides the cell 00929A, north of the castle, without the location Enhanced Solitude and the
/// Docks give it. The navmeshes of that cell bring its record along: it keeps the location.
/// </summary>
internal sealed class CellRecordsFix : IFix
{
    private static readonly FormKey NorthCell = Forms.S(0x00929A);

    public string Id => "north-cell-location";

    public string Title => "Lieu de la cellule au nord du château";

    public IReadOnlyList<ExpectedChange> Expected { get; } = [new(NorthCell, nameof(ICellGetter.Location))];

    public void Apply(PatchContext context)
    {
        var location = context.WithoutCastle.Resolve<ICellGetter>(NorthCell).Location;
        Overrides.Require(!location.IsNull, Id, "la cellule 00929A devait avoir un lieu");
        CastleSite.Cell(context, NorthCell).Location.SetTo(location.FormKey);
    }
}
