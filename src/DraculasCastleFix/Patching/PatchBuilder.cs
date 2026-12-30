using DraculasCastleFix.Fixes;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Plugins.Records;
using Mutagen.Bethesda.Plugins.Masters;
using Mutagen.Bethesda.Plugins.Binary.Parameters;
using Mutagen.Bethesda.Skyrim;

namespace DraculasCastleFix.Patching;

/// <summary>What sets a generated plugin apart: its file, its header description and the masters it is useless without.</summary>
internal sealed record PatchIdentity(ModKey Key, string Description, IReadOnlyList<ModKey> RequiredMasters);

/// <summary>Creates an ESL patch plugin and runs an ordered list of fixes on it.</summary>
internal static class PatchBuilder
{
    public static readonly ModKey PatchKey = new("DraculasCastleFix", ModType.Plugin);

    /// <summary>The main plugin: DraculasCastle.esp is always a master, the patch is useless without it.</summary>
    public static readonly PatchIdentity Main = new(
        PatchKey,
        "Bug fixes for Dracula's Castle (DraculasCastle.esp). Load after it.",
        [ModKey.FromFileName(Workspace.OriginalPluginName)]);

    public static SkyrimMod Build(PatchIdentity identity, LoadedMasters masters, IReadOnlyList<IFix> fixes, float headerVersion)
    {
        var patch = new SkyrimMod(identity.Key, SkyrimRelease.SkyrimSE, headerVersion);
        patch.ModHeader.Flags |= SkyrimModHeader.HeaderFlag.Small;
        patch.ModHeader.Description = identity.Description;

        var context = new PatchContext(masters.LinkCache, masters.Original, patch) { WithoutCastle = masters.WithoutCastle };
        foreach (var fix in fixes)
        {
            Log.Step($"Correctif {fix.Id} : {fix.Title}");
            fix.Apply(context);
        }

        // Besides the required masters, exactly the plugins the records come from or link to, in load order.
        var required = MasterSet.Required(patch.EnumerateMajorRecords(), patch.ModKey, identity.RequiredMasters);
        patch.ModHeader.MasterReferences.Clear();
        foreach (var key in masters.ModKeys.Where(required.Contains))
        {
            patch.ModHeader.MasterReferences.Add(new MasterReference { Master = key });
        }

        var unknown = required.Except(masters.ModKeys).ToList();
        if (unknown.Count > 0)
        {
            throw new PatcherException($"Records liés à des plugins hors du load order de {identity.Key.FileName} : {string.Join(", ", unknown.Select(k => k.FileName))}.");
        }

        return patch;
    }

    /// <summary>Writes to <paramref name="stagingDirectory"/> (Mutagen needs the real file name), then moves over <paramref name="path"/>.</summary>
    public static void Write(SkyrimMod patch, SafeFs fs, string path, string stagingDirectory)
    {
        var target = fs.Check(path);
        Directory.CreateDirectory(Path.GetDirectoryName(target)!);
        fs.CreateDirectory(stagingDirectory);
        var staging = Path.Combine(fs.Check(stagingDirectory), Path.GetFileName(target));
        try
        {
            patch.WriteToBinary(
                staging,
                new BinaryWriteParameters
                {
                    MastersListContent = MastersListContentOption.NoCheck,
                    MastersListOrdering = MastersListOrderingOption.NoCheck,
                    NextFormID = NextFormIDOption.Iterate,
                });
            File.Move(staging, target, overwrite: true);
        }
        finally
        {
            fs.DeleteFile(staging);
        }
    }
}
