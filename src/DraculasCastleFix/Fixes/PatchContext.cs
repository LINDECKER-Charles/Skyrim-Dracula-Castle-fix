using Mutagen.Bethesda.Plugins.Cache;
using Mutagen.Bethesda.Skyrim;

namespace DraculasCastleFix.Fixes;

/// <summary>What a fix can read and write.</summary>
/// <param name="LinkCache">Read-only view of the masters of DraculasCastle.esp plus DraculasCastle.esp itself (winner last).</param>
/// <param name="Original">DraculasCastle.esp.</param>
/// <param name="Patch">The patch being built: override records here (<c>GetOrAddAsOverride</c>) or add new ones.</param>
internal sealed record PatchContext(
    ILinkCache<ISkyrimMod, ISkyrimModGetter> LinkCache,
    ISkyrimModGetter Original,
    SkyrimMod Patch)
{
    /// <summary>The same load order without DraculasCastle.esp: what a place looks like where the castle never stood.</summary>
    public ILinkCache<ISkyrimMod, ISkyrimModGetter> WithoutCastle { get; init; } = LinkCache;
}
