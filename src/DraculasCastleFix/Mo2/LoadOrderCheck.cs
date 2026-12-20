namespace DraculasCastleFix.Mo2;

/// <summary>Result of one load-order rule: whether it holds, and the message shown either way.</summary>
internal sealed record OrderFinding(bool Ok, string Message);

/// <summary>
/// Read-only checks of the MO2 profile for the patch: the fix's mod folder must win the file conflicts with the
/// original mod (its recompiled scripts replace the original ones), and its plugin must load after its master.
/// Nothing is written: the patcher never edits modlist.txt or plugins.txt.
/// </summary>
internal static class LoadOrderCheck
{
    public static IReadOnlyList<OrderFinding> Check(Mo2Profile profile, string originalMod, string fixMod, string originalPlugin, string fixPlugin) =>
        [CheckMods(profile.Mods, originalMod, fixMod), CheckPlugins(profile.Plugins, originalPlugin, fixPlugin)];

    /// <summary>modlist.txt lists the highest priority first: the fix must come before the original mod.</summary>
    public static OrderFinding CheckMods(IReadOnlyList<ModListEntry> mods, string originalMod, string fixMod)
    {
        var fix = IndexOf(mods, m => m.Name, fixMod);
        var original = IndexOf(mods, m => m.Name, originalMod);
        if (fix < 0)
        {
            return new(false, $"mod « {fixMod} » absent du profil : installer puis activer le dossier déposé par deploy");
        }

        if (mods[fix].Kind != ModListEntryKind.Enabled)
        {
            return new(false, $"mod « {fixMod} » présent mais désactivé");
        }

        return original >= 0 && fix > original
            ? new(false, $"mod « {fixMod} » sous « {originalMod} » en priorité : le placer APRÈS lui dans le volet gauche de MO2 (ses scripts doivent gagner le conflit)")
            : new(true, $"mod « {fixMod} » activé, prioritaire sur « {originalMod} »");
    }

    public static OrderFinding CheckPlugins(IReadOnlyList<PluginListEntry> plugins, string originalPlugin, string fixPlugin)
    {
        var fix = IndexOf(plugins, p => p.FileName, fixPlugin);
        var original = IndexOf(plugins, p => p.FileName, originalPlugin);
        if (fix < 0 || !plugins[fix].IsActive)
        {
            return new(false, $"{fixPlugin} absent ou inactif dans plugins.txt");
        }

        return original >= 0 && fix < original
            ? new(false, $"{fixPlugin} chargé avant {originalPlugin} : le placer après lui")
            : new(true, $"{fixPlugin} actif, chargé après {originalPlugin}");
    }

    private static int IndexOf<T>(IReadOnlyList<T> items, Func<T, string> name, string wanted)
    {
        for (var i = 0; i < items.Count; i++)
        {
            if (string.Equals(name(items[i]), wanted, StringComparison.OrdinalIgnoreCase))
            {
                return i;
            }
        }

        return -1;
    }
}
