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

    void Apply(PatchContext context);
}
