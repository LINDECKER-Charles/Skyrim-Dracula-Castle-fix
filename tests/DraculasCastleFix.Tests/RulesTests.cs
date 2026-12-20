using DraculasCastleFix.Game;
using DraculasCastleFix.Patching;

namespace DraculasCastleFix.Tests;

public class RulesTests
{
    [Theory]
    [InlineData("1.5.97.0", 1.70f)]
    [InlineData("1.6.640.0", 1.70f)]
    [InlineData("1.6.1129.0", 1.70f)]
    [InlineData("1.6.1130.0", 1.71f)]
    [InlineData("1.7.104.0", 1.71f)]
    public void Header_version_follows_runtime(string exe, float expected) =>
        Assert.Equal(expected, GameInstallation.HeaderVersionFor(Version.Parse(exe)));

    [Theory]
    [InlineData(0x7FFu, false)]
    [InlineData(0x800u, true)]
    [InlineData(0xFFFu, true)]
    [InlineData(0x1000u, false)]
    public void Esl_range(uint id, bool expected) => Assert.Equal(expected, EslRange.Contains(id));

    [Fact]
    public void SafeFs_refuses_paths_outside_the_repo_and_prefix_lookalikes()
    {
        using var temp = new TempDirectory();
        var repo = temp.Dir("repo");
        var fs = new SafeFs(repo);

        Assert.True(fs.IsAllowed(Path.Combine(repo, "dist", "a.esp")));
        Assert.False(fs.IsAllowed(Path.Combine(temp.Path, "repo-evil", "a.esp")));
        Assert.False(fs.IsAllowed(Path.Combine(repo, "..", "other", "a.esp")));
        Assert.Throws<PatcherException>(() => fs.WriteAllText(Path.Combine(temp.Path, "outside.txt"), "x"));
        Assert.False(File.Exists(Path.Combine(temp.Path, "outside.txt")));

        var mods = temp.Dir("mods", "New Mod");
        Assert.True(fs.With(mods).IsAllowed(Path.Combine(mods, "a.esp")));
        Assert.False(fs.With(mods).IsAllowed(Path.Combine(temp.Path, "mods", "Dracula's Castle", "a.esp")));
    }
}
