using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Plugins.Records;
using DraculasCastleFix.Fixes;
using DraculasCastleFix.Verification;
using Mutagen.Bethesda.Skyrim;

namespace DraculasCastleFix.Tests;

public class VerificationTests
{
    private static VerificationReport Verify(Synthetic s, float header = 1.70f, params ExpectedChange[] expected) =>
        Verify(s, NewRecords(s), header, expected);

    private static VerificationReport Verify(Synthetic s, IReadOnlyDictionary<FormKey, string> declaredNew, float header = 1.70f, params ExpectedChange[] expected) =>
        PatchVerifier.VerifyPlugin(s.Patch, Synthetic.LoadOrder, s.Cache, [Synthetic.OriginalKey], header, expected, declaredNew);

    private static Dictionary<FormKey, string> NewRecords(Synthetic s) =>
        s.Patch.EnumerateMajorRecords().Where(r => r.FormKey.ModKey == s.Patch.ModKey).ToDictionary(r => r.FormKey, r => r.EditorID!);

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

        var report = Verify(s, expected: new ExpectedChange(s.Keyword.FormKey, "Color"));

        Assert.True(report.Passed, string.Join("; ", report.Problems));
    }

    [Fact]
    public void Override_changing_an_undeclared_field_is_rejected()
    {
        var s = new Synthetic();
        var keyword = s.Patch.Keywords.GetOrAddAsOverride(s.Keyword);
        keyword.Color = System.Drawing.Color.Blue;
        keyword.EditorID = "Renamed";

        var problems = Verify(s, expected: new ExpectedChange(s.Keyword.FormKey, "Color")).Problems;

        Assert.Contains(problems, p => p.Contains("non déclarés (EditorID)", StringComparison.Ordinal));
    }

    [Fact]
    public void Override_no_fix_declares_is_rejected()
    {
        var s = new Synthetic();
        s.Patch.Keywords.GetOrAddAsOverride(s.Keyword).Color = System.Drawing.Color.Blue;

        Assert.Contains(Verify(s).Problems, p => p.Contains("aucun correctif", StringComparison.Ordinal));
    }

    [Fact]
    public void Declared_override_missing_from_the_plugin_is_rejected()
    {
        var problems = Verify(new Synthetic(), expected: new ExpectedChange(new Synthetic().Keyword.FormKey, "Color")).Problems;

        Assert.Contains(problems, p => p.Contains("absent du plugin", StringComparison.Ordinal));
    }

    [Fact]
    public void Record_diff_names_the_changed_top_level_fields()
    {
        var s = new Synthetic();
        var keyword = s.Patch.Keywords.GetOrAddAsOverride(s.Keyword);
        keyword.Color = System.Drawing.Color.Blue;

        var changes = RecordDiff.Changes(s.Keyword, keyword);

        Assert.Equal(["Color"], changes.Select(c => c.Field));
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
    public void New_record_must_keep_its_declared_form_id()
    {
        var s = new Synthetic();
        var added = s.Patch.Keywords.AddNew("DCF_New").FormKey;
        var moved = new FormKey(added.ModKey, added.ID + 1);

        Assert.True(Verify(s, new Dictionary<FormKey, string> { [added] = "DCF_New" }).Passed);
        Assert.Contains(Verify(s, new Dictionary<FormKey, string>()).Problems, p => p.Contains("non déclaré sous ce FormID", StringComparison.Ordinal));
        Assert.Contains(Verify(s, new Dictionary<FormKey, string> { [added] = "DCF_Other" }).Problems, p => p.Contains("non déclaré sous ce FormID", StringComparison.Ordinal));
        Assert.Contains(Verify(s, new Dictionary<FormKey, string> { [added] = "DCF_New", [moved] = "DCF_Missing" }).Problems, p => p.Contains("déclaré mais absent", StringComparison.Ordinal));
    }

    /// <summary>Published IDs, which existing saves hold.</summary>
    [Fact]
    public void Published_records_keep_their_form_id() => Assert.Equal(0x800u, PatchForms.MaintenanceQuest.ID);

    [Fact]
    public void Header_flag_version_and_masters_are_checked()
    {
        var s = new Synthetic();
        s.Patch.ModHeader.Flags &= ~SkyrimModHeader.HeaderFlag.Small;
        s.Patch.ModHeader.MasterReferences.Clear();

        var problems = Verify(s, header: 1.71f).Problems;

        Assert.Contains(problems, p => p.Contains("ESL", StringComparison.Ordinal));
        Assert.Contains(problems, p => p.Contains("version d'en-tête", StringComparison.Ordinal));
        Assert.Contains(problems, p => p.Contains("absent des masters", StringComparison.Ordinal));
    }
}
