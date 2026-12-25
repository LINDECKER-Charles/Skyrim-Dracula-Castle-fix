using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Skyrim;

namespace DraculasCastleFix.Fixes;

/// <summary>
/// The engine plays the queued music type with the lowest priority value, the first queued on a tie. The castle music
/// (50) gives way to the combat music (MUSCombat, MUSCombatBoss: 2), so most of the castle is played without it. Both
/// castle types go to 1. They also get the flag and the attenuation of the combat music: the engine then starts them at
/// once, instead of waiting for the current type to finish. Under the castle that type is MUSExploreTundra, and one of its
/// palette tracks only "finishes" when its whole duration (120 or 210 seconds) is over: rooms entered from outside were
/// silent until then. The organ's silence was _NONE (5), which no longer wins over them: DCF_OrganSilence, a copy
/// of _NONE at priority 0, replaces it (HO20_CastleOrganScript). No vanilla music type is changed.
/// </summary>
internal sealed class CastleMusicFix : IFix
{
    public const string OrganSilenceEditorId = "DCF_OrganSilence";

    private const ushort OriginalPriority = 50;
    private const ushort CastlePriority = 1;
    private const ushort SilencePriority = 0;

    /// <summary>Attenuation, in decibels, of the type the castle music interrupts: silence, as for the combat music.</summary>
    private const float InterruptedAttenuation = 100;

    private static readonly FormKey[] CastleMusic = [Forms.CastleEntranceMusic, Forms.CastleUndergroundMusic];

    public string Id => "castle-music";

    public string Title => "Musique du château coupée par la musique de combat";

    public IReadOnlyList<ExpectedChange> Expected { get; } = [.. CastleMusic.Select(m => new ExpectedChange(m, "Data", "Flags"))];

    public void Apply(PatchContext context)
    {
        var combat = context.LinkCache.Resolve<IMusicTypeGetter>(Forms.CombatMusic);
        Overrides.Require(combat.Data?.Priority > CastlePriority, Id, "MUSCombat devait être moins prioritaire que 1");

        foreach (var key in CastleMusic)
        {
            var music = context.Patch.MusicTypes.GetOrAddAsOverride(context.LinkCache.Resolve<IMusicTypeGetter>(key));
            Overrides.Require(music.Data?.Priority == OriginalPriority, Id, $"{key} devait être de priorité {OriginalPriority}");
            music.Data!.Priority = CastlePriority;
            music.Data.DuckingDecibel = InterruptedAttenuation;
            music.Flags |= MusicType.Flag.DucksCurrentTrack;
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
