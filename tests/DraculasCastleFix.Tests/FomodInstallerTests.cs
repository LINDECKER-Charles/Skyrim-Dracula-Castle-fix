using System.Text;
using System.Xml.Linq;
using DraculasCastleFix.Compatibility;
using DraculasCastleFix.Packaging;

namespace DraculasCastleFix.Tests;

/// <summary>The installer installs the whole mod, thanks the player, and offers the optional plugins.</summary>
public class FomodInstallerTests
{
    private static readonly string[] ModFiles =
        ["Mod.esp", "Meshes/A/B.nif", "Scripts/A.pex", "Scripts/Source/A.psc", "Seq/Mod.seq"];

    /// <summary>With an installer, a mod manager installs what the installer lists and nothing else.</summary>
    [Fact]
    public void Every_file_of_the_mod_is_installed_where_it_was()
    {
        var items = FomodInstaller.ModuleConfig("1.2.3", ModFiles).Element("requiredInstallFiles")!.Elements().ToList();

        Assert.Equal(
            [("file", "Mod.esp"), ("folder", "Meshes"), ("folder", "Scripts"), ("folder", "Seq")],
            items.Select(i => (i.Name.LocalName, i.Attribute("source")!.Value)));
        Assert.All(items, i => Assert.Equal(i.Attribute("source")!.Value, i.Attribute("destination")!.Value));
    }

    [Fact]
    public void The_first_step_thanks_the_player_and_is_always_there()
    {
        var config = FomodInstaller.ModuleConfig("1.2.3", ModFiles);

        Assert.Equal(FomodInstaller.BannerPath, config.Element("moduleImage")!.Attribute("path")!.Value);
        var step = config.Descendants("installStep").First();
        Assert.Null(step.Element("visible"));
        Assert.Equal("SelectAll", Assert.Single(step.Descendants("group")).Attribute("type")!.Value);
        var option = Assert.Single(step.Descendants("plugin"));
        Assert.StartsWith("Thank you for installing", option.Element("description")!.Value, StringComparison.Ordinal);
        Assert.Contains(" 1.2.3. ", option.Element("description")!.Value, StringComparison.Ordinal);
        Assert.Equal(FomodInstaller.BannerPath, option.Element("image")!.Attribute("path")!.Value);
        Assert.Equal("Required", Assert.Single(option.Descendants("type")).Attribute("name")!.Value);
    }

    [Fact]
    public void One_optional_plugin_at_most_is_offered_and_selected_with_the_mod_it_is_made_for()
    {
        var step = FomodInstaller.ModuleConfig("1.2.3", ModFiles).Descendants("installStep").Last();

        Assert.Null(step.Element("visible"));
        Assert.Equal("SelectAtMostOne", Assert.Single(step.Descendants("group")).Attribute("type")!.Value);
        Assert.All(step.Descendants("defaultType"), t => Assert.Equal("CouldBeUsable", t.Attribute("name")!.Value));
        Assert.All(step.Descendants("fileDependency"), d => Assert.Equal("Active", d.Attribute("state")!.Value));
        Assert.Equal(
            [
                ("Enhanced Solitude (without the Docks)", "Enhanced Solitude Docks.esp", "NotUsable"),
                ("Enhanced Solitude (without the Docks)", "Enhanced Solitude SSE.esp", "Recommended"),
                ("Enhanced Solitude Docks (with or without Enhanced Solitude)", "Enhanced Solitude Docks.esp", "Recommended"),
            ],
            step.Descendants("pattern").Select(p => (
                p.Ancestors("plugin").Single().Attribute("name")!.Value,
                p.Descendants("fileDependency").Single().Attribute("file")!.Value,
                p.Element("type")!.Attribute("name")!.Value)));
    }

    [Fact]
    public void An_optional_plugin_is_installed_next_to_the_main_one_and_never_with_it()
    {
        var config = FomodInstaller.ModuleConfig("1.2.3", ModFiles);

        Assert.Equal(
            CompatibilityCatalog.All.Select(p => (FomodInstaller.CompatibilityPath(p), p.Key.FileName.String)),
            config.Descendants("files").Elements("file").Select(f => (f.Attribute("source")!.Value, f.Attribute("destination")!.Value)));
        Assert.DoesNotContain(config.Element("requiredInstallFiles")!.Elements(), f => f.Attribute("source")!.Value.StartsWith("compatibility", StringComparison.OrdinalIgnoreCase));
    }

    [Fact]
    public void Entries_are_the_same_every_time_and_hold_readable_xml()
    {
        byte[] banner = [1, 2, 3];

        var first = FomodInstaller.Entries("1.2.3", ModFiles, banner);
        var second = FomodInstaller.Entries("1.2.3", ModFiles, banner);

        Assert.Equal([FomodInstaller.InfoPath, FomodInstaller.ModuleConfigPath, FomodInstaller.BannerPath], first.Select(e => e.Path));
        Assert.All(first.Zip(second), pair => Assert.Equal(pair.First.Content, pair.Second.Content));
        var info = XElement.Parse(Encoding.UTF8.GetString(first[0].Content));
        Assert.Equal("HexAnti", info.Element("Author")!.Value);
        Assert.Equal("1.2.3", info.Element("Version")!.Value);
        Assert.Equal("config", XElement.Parse(Encoding.UTF8.GetString(first[1].Content)).Name.LocalName);
        Assert.Same(banner, first[2].Content);
    }
}
