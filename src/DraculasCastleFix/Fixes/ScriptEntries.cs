using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Plugins.Records;
using Mutagen.Bethesda.Skyrim;

namespace DraculasCastleFix.Fixes;

/// <summary>Scripts to attach to a record. Script and property names must match the sources in <c>src/Papyrus</c>.</summary>
internal static class ScriptEntries
{
    public static ScriptEntry Script(string name, params ScriptProperty[] properties) => new()
    {
        Name = name,
        Flags = ScriptEntry.Flag.Local,
        Properties = [.. properties],
    };

    public static ScriptObjectProperty Object(string name, FormKey target) => new()
    {
        Name = name,
        Flags = ScriptProperty.Flag.Edited,
        Object = new FormLink<ISkyrimMajorRecordGetter>(target),
    };

    public static ScriptObjectListProperty ObjectList(string name, params FormKey[] targets) => new()
    {
        Name = name,
        Flags = ScriptProperty.Flag.Edited,
        Objects = [.. targets.Select(t => new ScriptObjectProperty { Object = new FormLink<ISkyrimMajorRecordGetter>(t) })],
    };

    public static ScriptFloatProperty Float(string name, float value) => new()
    {
        Name = name,
        Flags = ScriptProperty.Flag.Edited,
        Data = value,
    };
}
