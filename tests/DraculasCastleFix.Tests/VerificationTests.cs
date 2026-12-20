using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins.Records;
using DraculasCastleFix.Verification;
using Mutagen.Bethesda.Skyrim;

namespace DraculasCastleFix.Tests;

public class VerificationTests
{
    private static VerificationReport Verify(Synthetic s, float header = 1.71f) =>
        PatchVerifier.VerifyPlugin(s.Patch, Synthetic.LoadOrder, s.Cache, Synthetic.OriginalKey, header);

    [Fact]
    public void Empty_patch_is_valid()
    {
        var report = Verify(new Synthetic());

        Assert.True(report.Passed, string.Join("; ", report.Problems));
        Assert.Equal(0, report.RecordCount);
    }

    [Fact]
    public void Identical_override_is_reported_as_itm()
    {
        var s = new Synthetic();
        s.Patch.Keywords.GetOrAddAsOverride(s.Keyword);

        var report = Verify(s);

        Assert.Contains(report.Problems, p => p.Contains("ITM", StringComparison.Ordinal));
        Assert.Equal(1, report.OverrideCount);
    }

    [Fact]
    public void Modified_override_is_not_itm()
    {
        var s = new Synthetic();
        s.Patch.Keywords.GetOrAddAsOverride(s.Keyword).Color = System.Drawing.Color.Blue;

        var report = Verify(s);

        Assert.True(report.Passed, string.Join("; ", report.Problems));
    }

    [Fact]
    public void New_record_must_sit_in_esl_range()
    {
        var s = new Synthetic();
        s.Patch.Keywords.AddNew("DCF_New"); // allocated from 0x800
        Assert.True(Verify(s).Passed);

        var outOfRange = new Keyword(new Mutagen.Bethesda.Plugins.FormKey(s.Patch.ModKey, 0x1000), SkyrimRelease.SkyrimSE) { EditorID = "DCF_Far" };
        s.Patch.Keywords.Add(outOfRange);

        Assert.Contains(Verify(s).Problems, p => p.Contains("plage ESL", StringComparison.Ordinal));
    }

    [Fact]
    public void Header_flag_version_and_masters_are_checked()
    {
        var s = new Synthetic();
        s.Patch.ModHeader.Flags &= ~SkyrimModHeader.HeaderFlag.Small;
        s.Patch.ModHeader.MasterReferences.Clear();

        var problems = Verify(s, header: 1.70f).Problems;

        Assert.Contains(problems, p => p.Contains("ESL", StringComparison.Ordinal));
        Assert.Contains(problems, p => p.Contains("version d'en-tête", StringComparison.Ordinal));
        Assert.Contains(problems, p => p.Contains("absent des masters", StringComparison.Ordinal));
    }
}
