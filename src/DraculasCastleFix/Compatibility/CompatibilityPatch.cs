using DraculasCastleFix.Fixes;
using DraculasCastleFix.Patching;
using Mutagen.Bethesda.Plugins;

namespace DraculasCastleFix.Compatibility;

/// <summary>An optional ESL plugin for players who also use another mod: an option of the installer, never installed with the rest.</summary>
/// <param name="Name">Name of the other mod, and of the folder of the plugin in the archive.</param>
/// <param name="Option">Name of the option in the installer: says which one to choose with both mods.</param>
/// <param name="Key">The plugin.</param>
/// <param name="Other">Plugin of the other mod, a master of this one.</param>
/// <param name="Summary">What the option does, shown by the installer.</param>
internal sealed record CompatibilityPatch(string Name, string Option, ModKey Key, ModKey Other, string Summary, IReadOnlyList<IFix> Fixes)
{
    /// <summary>Plugin of a mod whose own optional plugin already does the work of this one.</summary>
    public ModKey? CoveredBy { get; init; }

    /// <summary>Working copy of the plugin of the other mod.</summary>
    public string InputPath(Workspace workspace) => Path.Combine(workspace.CompatibilityInputsDirectory, Other.FileName);

    /// <summary>The generated plugin.</summary>
    public string OutputPath(Workspace workspace) => Path.Combine(workspace.CompatibilityDirectory, Name, Key.FileName);

    public PatchIdentity Identity => new(
        Key,
        $"Makes Dracula's Castle and {Name} work together. Load after both.",
        [Other, ModKey.FromFileName(Workspace.OriginalPluginName)]);

    /// <summary>EditorID of every new record, by FormKey.</summary>
    public IReadOnlyDictionary<FormKey, string> NewRecords => Fixes.OfType<CastleNavcutFix>().SelectMany(f => f.NewRecords).ToDictionary();
}

/// <summary>The optional plugins, in the order of the installer.</summary>
internal static class CompatibilityCatalog
{
    private const string SameSite =
        "Once the castle has moved to Transylvania, the shore of Solitude is walkable again where it stood; while it is there, nobody walks into it.";

    private static readonly ModKey Docks = new("Enhanced Solitude Docks", ModType.Plugin);

    public static readonly CompatibilityPatch EnhancedSolitude = Create(
        "Enhanced Solitude",
        "Enhanced Solitude (without the Docks)",
        "DraculasCastleFix_EnhancedSolitude",
        new ModKey("Enhanced Solitude SSE", ModType.Plugin),
        $"Only with Enhanced Solitude SSE (2.8b or 3.1), and without the Docks, whose option does this too: the game does not start if that mod is missing. Repairs the paths of the NPCs where both mods change them. {SameSite}",
        _ => []) with { CoveredBy = Docks };

    public static readonly CompatibilityPatch EnhancedSolitudeDocks = Create(
        "Enhanced Solitude Docks",
        "Enhanced Solitude Docks (with or without Enhanced Solitude)",
        "DraculasCastleFix_EnhancedSolitudeDocks",
        Docks,
        $"Only with Enhanced Solitude Docks, alone or with Enhanced Solitude SSE: the game does not start if that mod is missing. The farm and the shanty town on the site of the castle are away while it stands there, and come back when it moves. {SameSite}",
        docks => [new DocksTerrainFix(), new DocksObjectsFix(docks), new GuardFactionFix()]);

    public static IReadOnlyList<CompatibilityPatch> All { get; } = [EnhancedSolitude, EnhancedSolitudeDocks];

    /// <param name="specific">Fixes of this mod only; they come first, the navmesh follows the terrain they leave.</param>
    private static CompatibilityPatch Create(string name, string option, string plugin, ModKey other, string summary, Func<ModKey, IReadOnlyList<IFix>> specific)
    {
        var key = new ModKey(plugin, ModType.Plugin);
        return new CompatibilityPatch(
            name,
            option,
            key,
            other,
            summary,
            [.. specific(other), new ShoreNavmeshFix(), new CastleNavcutFix(key), new CellRecordsFix()]);
    }
}
