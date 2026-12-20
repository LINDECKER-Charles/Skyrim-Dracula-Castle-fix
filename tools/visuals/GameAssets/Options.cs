namespace GameAssets;

/// <summary>Command-line options shared by every command; positional arguments are archive path patterns.</summary>
internal sealed record Options(string? Game, string? Out, string? Plugin, string? Patch, IReadOnlyList<string> Patterns)
{
    public static Options Parse(IEnumerable<string> args)
    {
        string? game = null, output = null, plugin = null, patch = null;
        var patterns = new List<string>();
        using var it = args.GetEnumerator();
        while (it.MoveNext())
        {
            switch (it.Current)
            {
                case "--game":
                    game = Next(it, "--game");
                    break;
                case "--out":
                    output = Next(it, "--out");
                    break;
                case "--plugin":
                    plugin = Next(it, "--plugin");
                    break;
                case "--patch":
                    patch = Next(it, "--patch");
                    break;
                default:
                    patterns.Add(it.Current);
                    break;
            }
        }
        return new Options(game, output, plugin, patch, patterns);
    }

    public string RequireOut(string command) => Out ?? throw new UsageException($"{command} needs --out DIR");

    private static string Next(IEnumerator<string> it, string name) =>
        it.MoveNext() ? it.Current : throw new UsageException($"{name} needs a value");
}

internal sealed class UsageException(string message) : Exception(message);
