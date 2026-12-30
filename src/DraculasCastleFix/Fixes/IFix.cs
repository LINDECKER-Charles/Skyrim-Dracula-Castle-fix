using Mutagen.Bethesda.Plugins;

namespace DraculasCastleFix.Fixes;

/// <summary>
/// One bug fix of the patch. Implementations are registered, in application order, in <see cref="FixCatalog"/>.
/// <see cref="Apply"/> overrides (or adds) records on <see cref="PatchContext.Patch"/>; it must be deterministic and
/// must not leave an override identical to its master (<c>verify</c> rejects those).
/// </summary>
internal interface IFix
{
    /// <summary>Stable short identifier, used in logs and reports (e.g. <c>follower-dismiss</c>).</summary>
    string Id { get; }

    /// <summary>One-line human description of the bug fixed.</summary>
    string Title { get; }

    /// <summary>
    /// Every record this fix overrides, with the top-level fields it may change: <c>verify</c> rejects an override
    /// that changes anything else, and an expected override that changes nothing.
    /// </summary>
    IReadOnlyList<ExpectedChange> Expected { get; }

    /// <summary>For a fix whose records follow from a rule on the masters; the others declare them in <see cref="Expected"/>.</summary>
    IReadOnlyList<ExpectedChange> ExpectedFrom(PatchContext context) => Expected;

    void Apply(PatchContext context);
}

/// <summary>A record a fix overrides and the top-level fields (Mutagen property names) it is allowed to change.</summary>
internal sealed record ExpectedChange(FormKey Record, params string[] Fields);
