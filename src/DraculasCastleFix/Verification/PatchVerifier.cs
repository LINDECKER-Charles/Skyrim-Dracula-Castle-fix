using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Plugins.Cache;
using Mutagen.Bethesda.Plugins.Records;
using Mutagen.Bethesda.Skyrim;
using DraculasCastleFix.Fixes;
using DraculasCastleFix.Patching;

namespace DraculasCastleFix.Verification;

internal sealed record VerificationReport(IReadOnlyList<string> Problems, int RecordCount, int OverrideCount, int NewRecordCount)
{
    public bool Passed => Problems.Count == 0;
}

/// <summary>
/// Reads the built plugin back and checks it against its contract: masters, ESL flag, header version, origin and
/// FormID range of every record, new records declared under their fixed FormID, no ITM override, and each override changes exactly the fields its fix declares
/// (container records carried by an override, CELL / WRLD / DIAL, must keep their own fields unchanged).
/// </summary>
internal static class PatchVerifier
{
    /// <param name="loadOrder">The plugins the patch is built on, in load order, ending with DraculasCastle.esp.</param>
    /// <param name="required">Masters the patch must have even if none of its records names them.</param>
    public static VerificationReport VerifyPlugin(
        ISkyrimModGetter patch,
        IReadOnlyList<ModKey> loadOrder,
        ILinkCache<ISkyrimMod, ISkyrimModGetter> masters,
        IReadOnlyList<ModKey> required,
        float expectedHeaderVersion,
        IReadOnlyList<ExpectedChange> expected,
        IReadOnlyDictionary<FormKey, string> declaredNew)
    {
        var problems = new List<string>();

        if (patch.ModHeader.Flags.HasFlag(SkyrimModHeader.HeaderFlag.Small) is false)
        {
            problems.Add("drapeau ESL (Small) absent de l'en-tête.");
        }

        if (Math.Abs(patch.ModHeader.Stats.Version - expectedHeaderVersion) > 0.001f)
        {
            problems.Add($"version d'en-tête {patch.ModHeader.Stats.Version:0.00} au lieu de {expectedHeaderVersion:0.00}.");
        }

        var records = patch.EnumerateMajorRecords().ToList();
        var newRecords = records.Where(r => r.FormKey.ModKey == patch.ModKey).ToList();
        var overrides = records.Where(r => r.FormKey.ModKey != patch.ModKey).ToList();

        CheckMasters(patch, loadOrder, required, records, problems);

        foreach (var record in newRecords.Where(r => !EslRange.Contains(r.FormKey.ID)))
        {
            problems.Add($"{Describe(record)} : nouvel objectID hors de la plage ESL 0x{EslRange.Min:X3}-0x{EslRange.Max:X3}.");
        }

        CheckNewRecords(newRecords, declaredNew, problems);

        foreach (var record in overrides)
        {
            if (!loadOrder.Contains(record.FormKey.ModKey))
            {
                problems.Add($"{Describe(record)} : override d'un plugin étranger au load order du patch.");
            }
            else if (!masters.TryResolve(record.FormKey, record.Registration.GetterType, out _))
            {
                problems.Add($"{Describe(record)} : record introuvable dans les masters.");
            }
        }

        var leaves = overrides.Where(r => !RecordDiff.IsCarrier(r)).ToList();
        problems.AddRange(ItmDetector.Find(leaves, masters).Select(r => $"{Describe(r)} : override identique au master (ITM)."));
        var declared = expected
            .GroupBy(e => e.Record)
            .ToDictionary(g => g.Key, g => g.SelectMany(e => e.Fields).ToHashSet(StringComparer.Ordinal));
        CheckCarriers(overrides.Where(RecordDiff.IsCarrier), masters, declared, problems);
        CheckDeclaredChanges(leaves, masters, declared, problems);
        problems.AddRange(declared.Keys.Except(overrides.Select(r => r.FormKey)).Select(k => $"{k} : override déclaré mais absent du plugin."));
        return new VerificationReport(problems, records.Count, overrides.Count, newRecords.Count);
    }

    /// <summary>Saves hold the FormIDs of the new records: each keeps the ID it is declared with.</summary>
    private static void CheckNewRecords(
        List<IMajorRecordGetter> newRecords,
        IReadOnlyDictionary<FormKey, string> declared,
        List<string> problems)
    {
        problems.AddRange(newRecords
            .Where(r => !declared.TryGetValue(r.FormKey, out var editorId) || editorId != r.EditorID)
            .Select(r => $"{Describe(r)} : nouveau record non déclaré sous ce FormID et cet EditorID."));

        var added = newRecords.Select(r => r.FormKey).ToHashSet();
        problems.AddRange(declared.Where(d => !added.Contains(d.Key)).Select(d => $"{d.Value} [{d.Key}] : nouveau record déclaré mais absent du plugin."));
    }

    private static void CheckMasters(
        ISkyrimModGetter patch,
        IReadOnlyList<ModKey> loadOrder,
        IReadOnlyList<ModKey> required,
        List<IMajorRecordGetter> records,
        List<string> problems)
    {
        var declared = patch.ModHeader.MasterReferences.Select(m => m.Master).ToList();
        problems.AddRange(required.Except(declared).Select(k => $"{k.FileName} absent des masters."));

        var referenced = MasterSet.Required(records, patch.ModKey, required);

        problems.AddRange(declared.Except(referenced).Select(k => $"master {k.FileName} déclaré mais jamais référencé."));
        problems.AddRange(referenced.Except(declared).Select(k => $"master {k.FileName} référencé mais non déclaré."));
        problems.AddRange(declared.Where(k => !loadOrder.Contains(k)).Select(k => $"master {k.FileName} étranger au load order du patch."));

        var expectedOrder = loadOrder.Where(declared.Contains).ToList();
        if (!declared.Where(loadOrder.Contains).SequenceEqual(expectedOrder))
        {
            problems.Add("masters dans un ordre différent du load order.");
        }
    }

    private static void CheckCarriers(
        IEnumerable<IMajorRecordGetter> carriers,
        ILinkCache<ISkyrimMod, ISkyrimModGetter> masters,
        Dictionary<FormKey, HashSet<string>> declared,
        List<string> problems)
    {
        foreach (var carrier in carriers)
        {
            if (!masters.TryResolve(carrier.FormKey, carrier.Registration.GetterType, out var master))
            {
                continue;
            }

            var allowed = RecordDiff.CarrierFields(carrier)!;
            var intended = declared.GetValueOrDefault(carrier.FormKey) ?? [];
            var foreign = RecordDiff.Changes(master, carrier).Select(c => c.Field).Where(f => !allowed.Contains(f) && !intended.Contains(f)).ToList();
            if (foreign.Count > 0)
            {
                problems.Add($"{Describe(carrier)} : conteneur modifié hors de ses enfants ({string.Join(", ", foreign)}).");
            }
        }
    }

    private static void CheckDeclaredChanges(
        IReadOnlyList<IMajorRecordGetter> overrides,
        ILinkCache<ISkyrimMod, ISkyrimModGetter> masters,
        Dictionary<FormKey, HashSet<string>> declared,
        List<string> problems)
    {
        foreach (var record in overrides)
        {
            if (!declared.TryGetValue(record.FormKey, out var fields))
            {
                problems.Add($"{Describe(record)} : override qu'aucun correctif ne déclare.");
                continue;
            }

            if (!masters.TryResolve(record.FormKey, record.Registration.GetterType, out var master))
            {
                continue;
            }

            var undeclared = RecordDiff.Changes(master, record).Select(c => c.Field).Where(f => !fields.Contains(f)).ToList();
            if (undeclared.Count > 0)
            {
                problems.Add($"{Describe(record)} : champs modifiés non déclarés ({string.Join(", ", undeclared)}).");
            }
        }
    }

    private static string Describe(IMajorRecordGetter record) =>
        $"{record.Registration.Name} {record.FormKey}{(string.IsNullOrEmpty(record.EditorID) ? string.Empty : $" ({record.EditorID})")}";
}
