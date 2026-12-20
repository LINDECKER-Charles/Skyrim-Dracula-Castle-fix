namespace DraculasCastleFix.Verification;

internal static class ScriptVerifier
{
    /// <summary>Every source in <c>src/Papyrus</c> has a .pex in the mod folder, not older than the source.</summary>
    public static IReadOnlyList<string> Verify(Workspace workspace)
    {
        var problems = new List<string>();
        foreach (var psc in Papyrus.ScriptCompiler.SourceFiles(workspace))
        {
            var pex = Papyrus.ScriptCompiler.PexPath(workspace, psc);
            if (!File.Exists(pex))
            {
                problems.Add($"{Path.GetFileName(psc)} : {Path.GetFileName(pex)} absent de dist.");
            }
            else if (File.GetLastWriteTimeUtc(pex) < File.GetLastWriteTimeUtc(psc))
            {
                problems.Add($"{Path.GetFileName(pex)} plus ancien que {Path.GetFileName(psc)} : recompiler (build).");
            }

            if (!File.Exists(Path.Combine(workspace.ScriptSourcesDirectory, Path.GetFileName(psc))))
            {
                problems.Add($"{Path.GetFileName(psc)} absent de Scripts/Source dans dist.");
            }
        }

        return problems;
    }
}
