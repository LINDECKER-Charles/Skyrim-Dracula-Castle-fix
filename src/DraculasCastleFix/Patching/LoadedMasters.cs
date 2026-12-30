using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Plugins.Cache;
using Mutagen.Bethesda.Plugins.Masters;
using Mutagen.Bethesda.Skyrim;
using DraculasCastleFix.Setup;

namespace DraculasCastleFix.Patching;

/// <summary>
/// DraculasCastle.esp (the staged copy) and its masters, opened read-only, in load order, with a link cache whose
/// winner is the last plugin. Masters are located the way MO2 serves them (overwrite, mods by priority, game Data).
/// For an optional plugin, the mod it is made for and its other masters come just before DraculasCastle.esp.
/// </summary>
internal sealed class LoadedMasters : IDisposable
{
    private readonly List<ISkyrimModGetter> _mods;

    private LoadedMasters(List<ISkyrimModGetter> mods)
    {
        _mods = mods;
        Original = mods[^1];
        LinkCache = mods.ToImmutableLinkCache<ISkyrimMod, ISkyrimModGetter>();
        WithoutCastle = mods.SkipLast(1).ToImmutableLinkCache<ISkyrimMod, ISkyrimModGetter>();
    }

    /// <summary>Masters of DraculasCastle.esp in load order, then DraculasCastle.esp.</summary>
    public IReadOnlyList<ISkyrimModGetter> Mods => _mods;

    public ISkyrimModGetter Original { get; }

    public ILinkCache<ISkyrimMod, ISkyrimModGetter> LinkCache { get; }

    /// <summary>The load order without DraculasCastle.esp.</summary>
    public ILinkCache<ISkyrimMod, ISkyrimModGetter> WithoutCastle { get; }

    public IReadOnlyList<ModKey> ModKeys => _mods.Select(m => m.ModKey).ToList();

    /// <param name="otherPluginPath">Staged copy of the mod an optional plugin is made for.</param>
    public static LoadedMasters Open(Workspace workspace, ResolvedEnvironment environment, string? otherPluginPath = null)
    {
        if (!File.Exists(workspace.OriginalPluginPath))
        {
            throw new PatcherException($"{workspace.OriginalPluginPath} absent : lancer d'abord la commande stage.");
        }

        var masters = MastersOf(workspace.OriginalPluginPath)
            .Union(otherPluginPath is null ? [] : MastersOf(otherPluginPath), StringComparer.OrdinalIgnoreCase);

        var mods = new List<ISkyrimModGetter>();
        try
        {
            foreach (var master in masters)
            {
                var providers = environment.Profile.FindProviders(environment.Instance, master);
                var provider = providers.Count > 0 ? providers[0]
                    : throw new PatcherException($"Master {master} introuvable dans MO2 ni dans Data.");
                mods.Add(SkyrimMod.CreateFromBinaryOverlay(new ModPath(provider.FullPath), SkyrimRelease.SkyrimSE));
            }

            foreach (var path in new[] { otherPluginPath, workspace.OriginalPluginPath }.OfType<string>())
            {
                mods.Add(SkyrimMod.CreateFromBinaryOverlay(new ModPath(path), SkyrimRelease.SkyrimSE));
            }
        }
        catch
        {
            foreach (var mod in mods.OfType<IDisposable>())
            {
                mod.Dispose();
            }

            throw;
        }

        return new LoadedMasters(mods);
    }

    private static IEnumerable<string> MastersOf(string pluginPath) =>
        MasterReferenceCollection
            .FromPath(new ModPath(pluginPath), GameRelease.SkyrimSE, fileSystem: null)
            .Masters.Select(m => m.Master.FileName.String);

    public void Dispose()
    {
        foreach (var mod in _mods.OfType<IDisposable>())
        {
            mod.Dispose();
        }
    }
}
