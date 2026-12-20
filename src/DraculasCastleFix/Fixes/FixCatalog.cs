namespace DraculasCastleFix.Fixes;

/// <summary>
/// Ordered list of the fixes applied by <c>build</c>. To add a fix: implement <see cref="IFix"/> in this folder and
/// append an instance below; later fixes see the overrides made by earlier ones on <see cref="PatchContext.Patch"/>.
/// </summary>
internal static class FixCatalog
{
    public static IReadOnlyList<IFix> All { get; } = [];
}
