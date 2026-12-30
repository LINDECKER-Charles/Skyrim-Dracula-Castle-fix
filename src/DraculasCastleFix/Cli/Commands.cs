using System.Diagnostics;
using Mutagen.Bethesda.Plugins.Binary.Parameters;
using Mutagen.Bethesda.Skyrim;
using DraculasCastleFix.Compatibility;
using DraculasCastleFix.Deployment;
using DraculasCastleFix.Fixes;
using DraculasCastleFix.Mo2;
using DraculasCastleFix.Packaging;
using DraculasCastleFix.Papyrus;
using DraculasCastleFix.Patching;
using DraculasCastleFix.Setup;
using DraculasCastleFix.Verification;
using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;

namespace DraculasCastleFix.Cli;

internal sealed record CliArguments(string? Mo2Ini, string? Profile);

/// <summary>One method per CLI verb; <see cref="Run"/> turns expected failures into a message and exit code 1.</summary>
internal sealed class Commands(Workspace workspace, CliArguments arguments)
{
    public static int Run(CliArguments arguments, Func<Commands, int> verb)
    {
        try
        {
            return verb(new Commands(Workspace.Locate(), arguments));
        }
        catch (PatcherException ex)
        {
            Log.Error(ex.Message);
            return 1;
        }
    }

    public int Env()
    {
        var env = Resolve();
        Log.Step("Environnement");
        Log.Info($"MO2            : {env.Instance.IniPath}");
        Log.Info($"Instance       : base {env.Instance.BaseDirectory}, mods {env.Instance.ModsDirectory}");
        Log.Info($"Profil         : {env.Profile.Name}");
        Log.Info($"Jeu            : {env.Game.GamePath} (SkyrimSE.exe {env.Game.ExeVersion})");
        Log.Info($"Dracula mod    : {env.Dracula.Name} (version {env.Dracula.Version ?? "?"}) -> {env.Dracula.Directory}");
        Report(env.Dracula.IsEnabled, $"mod « {env.Dracula.Name} » activé dans modlist.txt");
        Report(env.PluginActive, $"{Workspace.OriginalPluginName} actif dans plugins.txt");
        Report(Directory.Exists(env.Dracula.ScriptSourcesDirectory), "sources Papyrus du mod (scripts/source)");
        Report(env.PapyrusCompilerPath is not null, $"PapyrusCompiler.exe : {env.PapyrusCompilerPath ?? "absent"}");
        Report(env.ScriptsZipPath is not null, $"Scripts.zip : {env.ScriptsZipPath ?? "absent"}");
        ReportLoadOrder(env);
        return 0;
    }

    public int Stage()
    {
        var env = Resolve();
        Log.Step("Staging dans work/");
        Log.Ok(StagingMessage(WorkspaceStager.StagePlugin(workspace, env), Relative(workspace.OriginalPluginPath)));
        Log.Ok(StagingMessage(WorkspaceStager.StageVanillaSources(workspace, env), Relative(workspace.VanillaSourcesDirectory)));
        foreach (var patch in CompatibilityCatalog.All)
        {
            Report(WorkspaceStager.StageCompatibility(workspace, env, patch), $"{patch.Other.FileName} dans {Relative(workspace.CompatibilityInputsDirectory)}");
        }

        return 0;
    }

    public int Build()
    {
        var env = Resolve();
        WorkspaceStager.StagePlugin(workspace, env);
        if (ScriptCompiler.SourceFiles(workspace).Count > 0)
        {
            WorkspaceStager.StageVanillaSources(workspace, env);
        }

        var header = HeaderVersion.Value;
        using var masters = LoadedMasters.Open(workspace, env);
        var patch = PatchBuilder.Build(PatchBuilder.Main, masters, FixCatalog.All, header);

        Log.Step("Écriture du plugin");
        PatchBuilder.Write(patch, workspace.Fs, workspace.PatchPath, workspace.BuildDirectory);
        Log.Ok($"{Relative(workspace.PatchPath)} (ESL, en-tête {header:0.00}, {FixCatalog.All.Count} correctif(s))");

        Log.Step("Scripts Papyrus");
        var compiled = ScriptCompiler.Build(workspace, env);
        Log.Ok(compiled.Count == 0 ? "aucun script dans src/Papyrus" : $"{compiled.Count} script(s) compilé(s) : {string.Join(", ", compiled)}");

        BuildCompatibility(env);
        return VerifyAll(env, masters);
    }

    /// <summary>Regenerates and checks the optional plugins alone: neither the main plugin nor the scripts.</summary>
    public int Compatibility()
    {
        var env = Resolve();
        WorkspaceStager.StagePlugin(workspace, env);
        BuildCompatibility(env);
        return CompatibilityCatalog.All.Max(patch => VerifyCompatibility(env, patch));
    }

    /// <summary>An optional plugin whose other mod is not on this machine keeps its committed version.</summary>
    private void BuildCompatibility(ResolvedEnvironment env)
    {
        foreach (var compatibility in CompatibilityCatalog.All)
        {
            Log.Step($"Plugin optionnel {compatibility.Name}");
            if (!WorkspaceStager.StageCompatibility(workspace, env, compatibility))
            {
                Log.Warn($"{compatibility.Other.FileName} absent de MO2 et de {Relative(workspace.CompatibilityInputsDirectory)} : {compatibility.Key.FileName} n'est pas régénéré.");
                continue;
            }

            using var masters = LoadedMasters.Open(workspace, env, compatibility.InputPath(workspace));
            var patch = PatchBuilder.Build(compatibility.Identity, masters, compatibility.Fixes, HeaderVersion.Value);
            var path = compatibility.OutputPath(workspace);
            PatchBuilder.Write(patch, workspace.Fs, path, workspace.BuildDirectory);
            Log.Ok(Relative(path));
        }
    }

    public int Verify()
    {
        var env = Resolve();
        if (!File.Exists(workspace.PatchPath))
        {
            throw new PatcherException($"{Relative(workspace.PatchPath)} absent : lancer d'abord la commande build.");
        }

        using var masters = LoadedMasters.Open(workspace, env);
        return VerifyAll(env, masters);
    }

    public int Deploy()
    {
        var env = Resolve();
        if (VerifyBuilt(env, null) != 0)
        {
            throw new PatcherException("Vérification en échec : dépôt annulé, rien n'est écrit.");
        }

        Log.Step("Dépôt dans MO2");
        var result = Mo2Deployer.Deploy(workspace, env.Instance.ModsDirectory, env.Dracula.Directory);
        Log.Ok(result.Outcome switch
        {
            DeploymentOutcome.Created => $"Dossier de mod créé : {result.ModDirectory} ({string.Join(", ", result.WrittenFiles)})",
            DeploymentOutcome.Updated => $"{result.ModDirectory} : {string.Join(", ", result.WrittenFiles)} remplacé(s)",
            DeploymentOutcome.Unchanged => $"{result.ModDirectory} déjà à jour : rien n'est écrit",
            _ => throw new UnreachableException(),
        });
        Log.Info($"À faire dans MO2 (le patcher n'écrit ni modlist.txt ni plugins.txt) : activer « {Workspace.ModName} » et charger {Workspace.PatchFileName} après {Workspace.OriginalPluginName}.");
        return 0;
    }

    /// <summary>Prints the version and nothing else: CI captures the output.</summary>
    public static int Version()
    {
        Console.WriteLine(PatchVersion.Current);
        return 0;
    }

    /// <summary>Archives the committed dist/ folder. Needs no MO2 and no game.</summary>
    public int Package()
    {
        Log.Step("Archive de release");
        var (archive, sha256) = ReleasePackager.Package(workspace, PatchVersion.Current);
        Log.Ok($"{Relative(archive)} (SHA-256 {sha256.ToLowerInvariant()})");
        Log.Ok($"{Relative(Path.Combine(workspace.ArtifactsDirectory, ReleasePackager.ChecksumsFileName))}");
        return 0;
    }

    private int VerifyAll(ResolvedEnvironment env, LoadedMasters masters) =>
        Math.Max(VerifyBuilt(env, masters), CompatibilityCatalog.All.Max(patch => VerifyCompatibility(env, patch)));

    private int VerifyCompatibility(ResolvedEnvironment env, CompatibilityPatch compatibility)
    {
        Log.Step($"Vérification du plugin optionnel {compatibility.Name}");
        if (!WorkspaceStager.StageCompatibility(workspace, env, compatibility))
        {
            Log.Warn($"{compatibility.Other.FileName} absent de cette machine : {compatibility.Key.FileName} n'est pas vérifié.");
            return 0;
        }

        using var masters = LoadedMasters.Open(workspace, env, compatibility.InputPath(workspace));
        using var patch = SkyrimMod.CreateFromBinaryOverlay(new ModPath(compatibility.OutputPath(workspace)), SkyrimRelease.SkyrimSE);
        var context = new PatchContext(masters.LinkCache, masters.Original, new SkyrimMod(compatibility.Key, SkyrimRelease.SkyrimSE)) { WithoutCastle = masters.WithoutCastle };
        var report = PatchVerifier.VerifyPlugin(
            patch,
            masters.ModKeys,
            masters.LinkCache,
            compatibility.Identity.RequiredMasters,
            HeaderVersion.Value,
            [.. compatibility.Fixes.SelectMany(f => f.ExpectedFrom(context))],
            compatibility.NewRecords);
        var problems = report.Problems.Concat(NavmeshLinkVerifier.Verify(patch, masters)).ToList();
        foreach (var problem in problems)
        {
            Log.Error(problem);
        }

        if (problems.Count > 0)
        {
            return 1;
        }

        Log.Ok($"{report.RecordCount} record(s) : {report.OverrideCount} override(s), {report.NewRecordCount} nouveau(x) ; masters, ESL, ITM, champs déclarés, liens de navmesh : conformes");
        return 0;
    }

    private int VerifyBuilt(ResolvedEnvironment env, LoadedMasters? opened)
    {
        Log.Step("Vérification");
        using var owned = opened is null ? LoadedMasters.Open(workspace, env) : null;
        var masters = opened ?? owned!;
        using var patch = SkyrimMod.CreateFromBinaryOverlay(new ModPath(workspace.PatchPath), SkyrimRelease.SkyrimSE);
        var report = PatchVerifier.VerifyPlugin(patch, masters.ModKeys, masters.LinkCache, PatchBuilder.Main.RequiredMasters, HeaderVersion.Value, [.. FixCatalog.All.SelectMany(f => f.Expected)], PatchForms.All);
        var problems = report.Problems.Concat(ScriptVerifier.Verify(workspace)).ToList();
        foreach (var problem in problems)
        {
            Log.Error(problem);
        }

        if (problems.Count > 0)
        {
            return 1;
        }

        Log.Ok($"{report.RecordCount} record(s) : {report.OverrideCount} override(s), {report.NewRecordCount} nouveau(x) ; masters, ESL, en-tête, ITM, champs déclarés, scripts : conformes");
        ReportLoadOrder(env);
        return 0;
    }

    /// <summary>Informational only: the profile is the user's to arrange, before and after deploy.</summary>
    private static void ReportLoadOrder(ResolvedEnvironment env)
    {
        Log.Step($"Ordre de chargement (profil {env.Profile.Name}, lecture seule)");
        foreach (var finding in LoadOrderCheck.Check(env.Profile, env.Dracula.Name, Workspace.ModName, Workspace.OriginalPluginName, Workspace.PatchFileName))
        {
            Report(finding.Ok, finding.Message);
        }
    }

    private ResolvedEnvironment Resolve() => EnvironmentResolver.Resolve(arguments.Mo2Ini, arguments.Profile);

    private string Relative(string path) => Path.GetRelativePath(workspace.RepoRoot, path);

    private static string StagingMessage(bool changed, string what) => changed ? $"{what} mis à jour" : $"{what} déjà à jour";

    private static void Report(bool ok, string message)
    {
        if (ok)
        {
            Log.Ok(message);
        }
        else
        {
            Log.Warn(message);
        }
    }
}
