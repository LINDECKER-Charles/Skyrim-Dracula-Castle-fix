using DraculasCastleFix.Fixes;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Plugins.Records;
using Mutagen.Bethesda.Plugins.Masters;
using Mutagen.Bethesda.Plugins.Binary.Parameters;
using Mutagen.Bethesda.Skyrim;

namespace DraculasCastleFix.Patching;

/// <summary>Creates the ESL patch plugin and runs the ordered list of fixes on it.</summary>
internal static class PatchBuilder
{
    public static readonly ModKey PatchKey = new("DraculasCastleFix", ModType.Plugin);

    public const string Description = "Bug fixes for Dracula's Castle (DraculasCastle.esp). Load after it.";

    public static SkyrimMod Build(LoadedMasters masters, IReadOnlyList<IFix> fixes, float headerVersion)
    {
        var patch = new SkyrimMod(PatchKey, SkyrimRelease.SkyrimSE, headerVersion);
        patch.ModHeader.Flags |= SkyrimModHeader.HeaderFlag.Small;
        patch.ModHeader.Description = Description;

        var context = new PatchContext(masters.LinkCache, masters.Original, patch);
        foreach (var fix in fixes)
        {
            Log.Step($"Correctif {fix.Id} : {fix.Title}");
            fix.Apply(context);
        }

        // DraculasCastle.esp is always a master (the patch is useless without it); the others are exactly the
        // plugins the records come from or link to, in the load order of DraculasCastle.esp.
        var required = MasterSet.Required(patch.EnumerateMajorRecords(), patch.ModKey, masters.Original.ModKey);
        patch.ModHeader.MasterReferences.Clear();
        foreach (var key in masters.ModKeys.Where(required.Contains))
        {
            patch.ModHeader.MasterReferences.Add(new MasterReference { Master = key });
        }

        var unknown = required.Except(masters.ModKeys).ToList();
        if (unknown.Count > 0)
        {
            throw new PatcherException($"Records liés à des plugins hors des masters de {masters.Original.ModKey.FileName} : {string.Join(", ", unknown.Select(k => k.FileName))}.");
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
