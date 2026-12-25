using Mutagen.Bethesda.Skyrim;

namespace DraculasCastleFix.Fixes;

/// <summary>
/// The walkways between the towers are in cells of Tamriel, shared with other mods: they play the music of the region.
/// DCF_MaintenancePlayerAlias adds DCF_WalkwayMusic while the player is on them. It is a copy of the patched castle
/// music, and not that type itself: MusicType.Remove() cannot tell a scripted entry from the entry of a castle cell.
/// </summary>
internal sealed class WalkwayMusicFix : IFix
{
    public const string MusicEditorId = "DCF_WalkwayMusic";

    public string Id => "walkway-music";

    public string Title => "Musique de Bordeciel sur les passages extérieurs entre les tours";

    public IReadOnlyList<ExpectedChange> Expected { get; } = [];

    public void Apply(PatchContext context)
    {
        var castle = context.Patch.MusicTypes.FirstOrDefault(m => m.FormKey == Forms.CastleEntranceMusic);
        Overrides.Require(castle is not null, Id, "castle-music devait passer avant");

        var walkway = castle!.Duplicate(PatchForms.WalkwayMusic);
        walkway.EditorID = MusicEditorId;
        context.Patch.MusicTypes.Add(walkway);
    }
}
