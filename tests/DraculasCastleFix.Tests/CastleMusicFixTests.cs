using DraculasCastleFix.Fixes;
using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Plugins.Cache;
using Mutagen.Bethesda.Plugins.Records;
using Mutagen.Bethesda.Skyrim;

namespace DraculasCastleFix.Tests;

public class CastleMusicFixTests
{
    private const MusicType.Flag OriginalFlags = MusicType.Flag.AbruptTransition | MusicType.Flag.CycleTracks;

    [Fact]
    public void Organ_silence_wins_over_the_castle_music_which_wins_over_combat()
    {
        var context = Context(castlePriority: 50);

        new CastleMusicFix().Apply(context);

        var music = context.Patch.MusicTypes;
        var silence = music[PatchForms.OrganSilence];
        Assert.Equal(CastleMusicFix.OrganSilenceEditorId, silence.EditorID);
        Assert.Single(silence.Tracks!);
        Assert.All([Forms.CastleEntranceMusic, Forms.CastleUndergroundMusic], key =>
        {
            Assert.True(silence.Data!.Priority < music[key].Data!.Priority);
            Assert.True(music[key].Data!.Priority < context.LinkCache.Resolve<IMusicTypeGetter>(Forms.CombatMusic).Data!.Priority);
        });
        Assert.Equal(3, music.Count);
    }

    [Fact]
    public void Castle_music_starts_without_waiting_for_the_music_it_interrupts()
    {
        var context = Context(castlePriority: 50);

        new CastleMusicFix().Apply(context);

        Assert.All([Forms.CastleEntranceMusic, Forms.CastleUndergroundMusic], key =>
        {
            var music = context.Patch.MusicTypes[key];
            Assert.Equal(OriginalFlags | MusicType.Flag.DucksCurrentTrack, music.Flags);
            Assert.Equal(100, music.Data!.DuckingDecibel);
        });
        Assert.False(context.Patch.MusicTypes[PatchForms.OrganSilence].Flags.HasFlag(MusicType.Flag.DucksCurrentTrack));
    }

    [Fact]
    public void Walkway_music_is_a_type_of_its_own_with_the_patched_castle_settings()
    {
        var context = Context(castlePriority: 50);
        new CastleMusicFix().Apply(context);

        new WalkwayMusicFix().Apply(context);

        var castle = context.Patch.MusicTypes[Forms.CastleEntranceMusic];
        var walkway = context.Patch.MusicTypes[PatchForms.WalkwayMusic];
        Assert.Equal(WalkwayMusicFix.MusicEditorId, walkway.EditorID);
        Assert.Equal("HO20_Music", castle.EditorID);
        Assert.Equal(castle.Flags, walkway.Flags);
        Assert.Equal(castle.Data!.Priority, walkway.Data!.Priority);
        Assert.Equal(castle.Data.DuckingDecibel, walkway.Data.DuckingDecibel);
        Assert.Equal(castle.Tracks!.Select(t => t.FormKey), walkway.Tracks!.Select(t => t.FormKey));
    }

    [Fact]
    public void Walkway_music_needs_the_patched_castle_music() =>
        Assert.Throws<PatcherException>(() => new WalkwayMusicFix().Apply(Context(castlePriority: 50)));

    [Fact]
    public void Another_original_priority_fails_the_build() =>
        Assert.Throws<PatcherException>(() => new CastleMusicFix().Apply(Context(castlePriority: 49)));

    private static PatchContext Context(ushort castlePriority)
    {
        var skyrim = new SkyrimMod(Forms.NoMusic.ModKey, SkyrimRelease.SkyrimSE);
        Add(skyrim, Forms.CombatMusic, 2);
        Add(skyrim, Forms.NoMusic, 5);
        var synthetic = new Synthetic();
        Add(synthetic.Original, Forms.CastleEntranceMusic, castlePriority, OriginalFlags);
        Add(synthetic.Original, Forms.CastleUndergroundMusic, castlePriority, OriginalFlags);
        var cache = new ISkyrimModGetter[] { skyrim, synthetic.Original }.ToImmutableLinkCache<ISkyrimMod, ISkyrimModGetter>();
        return new PatchContext(cache, synthetic.Original, synthetic.Patch);
    }

    private static void Add(SkyrimMod mod, FormKey key, ushort priority, MusicType.Flag flags = 0) =>
        mod.MusicTypes.Add(new MusicType(key, SkyrimRelease.SkyrimSE)
        {
            EditorID = "HO20_Music",
            Flags = flags,
            Data = new MusicTypeData { Priority = priority },
            Tracks = [new FormLink<IMusicTrackGetter>(new FormKey(key.ModKey, 0x0137FA))],
        });
}
