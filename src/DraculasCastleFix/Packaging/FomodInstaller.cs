using System.Text;
using System.Xml;
using System.Xml.Linq;
using DraculasCastleFix.Compatibility;
using Mutagen.Bethesda.Plugins;

namespace DraculasCastleFix.Packaging;

/// <summary>
/// FOMOD installer of the release archive (MO2, Vortex): the banner of the mod, the optional plugins of
/// <see cref="CompatibilityCatalog"/>, and a "Thanks" option, ticked and impossible to untick (<c>SelectAll</c> group,
/// <c>Required</c> plugin). The files of the mod are installed by <c>requiredInstallFiles</c>, listed from the archive
/// itself, exactly as without the installer; the <c>fomod/</c> folder is never installed.
/// </summary>
internal static class FomodInstaller
{
    public const string InfoPath = "fomod/info.xml";
    public const string ModuleConfigPath = "fomod/ModuleConfig.xml";
    public const string BannerPath = "fomod/images/banner.jpg";

    private const string ModName = Workspace.ModName;
    private const string Author = "HexAnti";
    private const string Website = "https://www.nexusmods.com/skyrimspecialedition/mods/204680";
    private const string Summary = "Bug fixes for Dracula's Castle, which it requires.";
    private const string ThanksOption = "Thanks";
    private const string CompatibilityStep = "Compatibility patches";

    /// <summary>Folder of the optional plugins in the archive. Outside of <c>requiredInstallFiles</c>: only a ticked option installs one.</summary>
    private const string CompatibilityFolder = "compatibility";
    private const string SchemaLocation = "http://qconsulting.ca/fo3/ModConfig5.0.xsd";

    private static readonly XNamespace Xsi = "http://www.w3.org/2001/XMLSchema-instance";

    /// <summary>Entries that follow the mod files in the archive.</summary>
    /// <param name="modFiles">Paths of the mod files in the archive, separated by <c>/</c>.</param>
    /// <param name="banner">JPEG shown by the installer.</param>
    public static IReadOnlyList<(string Path, byte[] Content)> Entries(string version, IEnumerable<string> modFiles, byte[] banner) =>
    [
        (InfoPath, Serialize(Info(version))),
        (ModuleConfigPath, Serialize(ModuleConfig(version, modFiles))),
        (BannerPath, banner),
    ];

    /// <summary>Path of an optional plugin in the archive.</summary>
    public static string CompatibilityPath(CompatibilityPatch patch) => $"{CompatibilityFolder}/{patch.Name}/{patch.Key.FileName}";

    public static XElement Info(string version) =>
        new(
            "fomod",
            new XElement("Name", ModName),
            new XElement("Author", Author),
            new XElement("Version", version),
            new XElement("Website", Website),
            new XElement("Description", Summary));

    public static XElement ModuleConfig(string version, IEnumerable<string> modFiles) =>
        new(
            "config",
            new XAttribute(XNamespace.Xmlns + "xsi", Xsi.NamespaceName),
            new XAttribute(Xsi + "noNamespaceSchemaLocation", SchemaLocation),
            new XElement("moduleName", ModName),
            new XElement("moduleImage", new XAttribute("path", BannerPath)),
            new XElement("requiredInstallFiles", InstalledItems(modFiles)),
            new XElement(
                "installSteps",
                new XAttribute("order", "Explicit"),
                new XElement(
                    "installStep",
                    new XAttribute("name", ThanksOption),
                    new XElement("optionalFileGroups", new XAttribute("order", "Explicit"), ThanksGroup(version))),
                CompatibilityInstallStep()));

    /// <summary>
    /// Always shown: a player who installs the other mod later, or has not enabled it yet, still sees the options. At most
    /// one of them, since they change the same records.
    /// </summary>
    private static XElement CompatibilityInstallStep() =>
        new(
            "installStep",
            new XAttribute("name", CompatibilityStep),
            new XElement(
                "optionalFileGroups",
                new XAttribute("order", "Explicit"),
                new XElement(
                    "group",
                    new XAttribute("name", CompatibilityStep),
                    new XAttribute("type", "SelectAtMostOne"),
                    new XElement("plugins", new XAttribute("order", "Explicit"), CompatibilityCatalog.All.Select(CompatibilityOption)))));

    /// <summary>
    /// Selected when the other mod is active. Otherwise left to the player, with the warning of the mod manager: the game
    /// does not start without that master.
    /// </summary>
    private static XElement CompatibilityOption(CompatibilityPatch patch) =>
        new(
            "plugin",
            new XAttribute("name", patch.Option),
            new XElement("description", patch.Summary),
            new XElement("image", new XAttribute("path", BannerPath)),
            new XElement("files", new XElement("file", new XAttribute("source", CompatibilityPath(patch)), new XAttribute("destination", patch.Key.FileName))),
            new XElement(
                "typeDescriptor",
                new XElement(
                    "dependencyType",
                    new XElement("defaultType", new XAttribute("name", "CouldBeUsable")),
                    new XElement(
                        "patterns",
                        patch.CoveredBy is { } covering ? Pattern(covering, "NotUsable") : null,
                        Pattern(patch.Other, "Recommended")))));

    /// <summary>The first pattern that applies gives the type of the option.</summary>
    private static XElement Pattern(ModKey activePlugin, string type) =>
        new("pattern", new XElement("dependencies", Active(activePlugin)), new XElement("type", new XAttribute("name", type)));

    private static XElement Active(ModKey plugin) =>
        new("fileDependency", new XAttribute("file", plugin.FileName), new XAttribute("state", "Active"));

    private static XElement ThanksGroup(string version) =>
        new(
            "group",
            new XAttribute("name", ThanksOption),
            new XAttribute("type", "SelectAll"),
            new XElement(
                "plugins",
                new XAttribute("order", "Explicit"),
                new XElement(
                    "plugin",
                    new XAttribute("name", ThanksOption),
                    new XElement("description", $"Thank you for installing {ModName} {version}. Dracula's Castle is the work of ayrasci; this patch only repairs it, and requires it."),
                    new XElement("image", new XAttribute("path", BannerPath)),
                    new XElement("typeDescriptor", new XElement("type", new XAttribute("name", "Required"))))));

    /// <summary>One <c>file</c> per file at the root of the archive, one <c>folder</c> per top-level folder.</summary>
    private static IEnumerable<XElement> InstalledItems(IEnumerable<string> modFiles) =>
        modFiles
            .Select(path => path.Split('/'))
            .Select(segments => (Name: segments[0], IsFolder: segments.Length > 1))
            .Distinct()
            .Select(item => new XElement(
                item.IsFolder ? "folder" : "file",
                new XAttribute("source", item.Name),
                new XAttribute("destination", item.Name)));

    private static byte[] Serialize(XElement root)
    {
        var settings = new XmlWriterSettings
        {
            Encoding = new UTF8Encoding(encoderShouldEmitUTF8Identifier: false),
            Indent = true,
            NewLineChars = "\r\n",
        };
        using var buffer = new MemoryStream();
        using (var writer = XmlWriter.Create(buffer, settings))
        {
            root.Save(writer);
        }

        return buffer.ToArray();
    }
}
