using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Plugins.Records;

namespace DraculasCastleFix.Patching;

/// <summary>The masters a patch needs: those it is useless without, plus every plugin its records originate from or link to.</summary>
internal static class MasterSet
{
    public static HashSet<ModKey> Required(IEnumerable<IMajorRecordGetter> records, ModKey patch, IEnumerable<ModKey> always) =>
        records
            .SelectMany(r => r.EnumerateFormLinks().Select(l => l.FormKey.ModKey).Append(r.FormKey.ModKey))
            .Where(k => k != patch && !k.IsNull)
            .Concat(always)
            .ToHashSet();
}
