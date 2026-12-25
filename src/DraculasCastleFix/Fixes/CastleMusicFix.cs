using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Skyrim;

namespace DraculasCastleFix.Fixes;

/// <summary>
/// The engine plays the queued music type with the lowest priority value, the first queued on a tie. The castle music
/// (50) gives way to the combat music (MUSCombat, MUSCombatBoss: 2), so most of the castle is played without it. Both
/// castle types go to 1. The organ's silence was _NONE (5), which no longer wins over them: DCF_OrganSilence, a copy
/// of _NONE at priority 0, replaces it (HO20_CastleOrganScript). No vanilla music type is changed.
/// </summary>
internal sealed class CastleMusicFix : IFix
{
    public const string OrganSilenceEditorId = "DCF_OrganSilence";

    private const ushort OriginalPriority = 50;
    private const ushort CastlePriority = 1;
    private const ushort SilencePriority = 0;

    private static readonly FormKey[] CastleMusic = [Forms.CastleEntranceMusic, Forms.CastleUndergroundMusic];

    public string Id => "castle-music";

    public string Title => "Musique du château coupée par la musique de combat";

    public IReadOnlyList<ExpectedChange> Expected { get; } = [.. CastleMusic.Select(m => new ExpectedChange(m, "Data"))];

    public void Apply(PatchContext context)
    {
        var combat = context.LinkCache.Resolve<IMusicTypeGetter>(Forms.CombatMusic);
        Overrides.Require(combat.Data?.Priority > CastlePriority, Id, "MUSCombat devait être moins prioritaire que 1");

        foreach (var key in CastleMusic)
        {
            var music = context.Patch.MusicTypes.GetOrAddAsOverride(context.LinkCache.Resolve<IMusicTypeGetter>(key));
            Overrides.Require(music.Data?.Priority == OriginalPriority, Id, $"{key} devait être de priorité {OriginalPriority}");
            music.Data!.Priority = CastlePriority;
        }

        AddOrganSilence(context);
    }

    private void AddOrganSilence(PatchContext context)
    {
        var none = context.LinkCache.Resolve<IMusicTypeGetter>(Forms.NoMusic);
        Overrides.Require(none is { Flags: 0, Tracks.Count: 1, Data: not null }, Id, "_NONE devait porter une piste et aucun drapeau");

        var silence = new MusicType(PatchForms.OrganSilence, SkyrimRelease.SkyrimSE)
        {
            EditorID = OrganSilenceEditorId,
            FadeDuration = none.FadeDuration,
            Data = none.Data!.DeepCopy(),
            Tracks = [.. none.Tracks!],
        };
        silence.Data.Priority = SilencePriority;
        context.Patch.MusicTypes.Add(silence);
    }
}
