using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Plugins.Cache;
using Mutagen.Bethesda.Skyrim;

namespace DraculasCastleFix.Fixes;

/// <summary>
/// Every enemy placed by DraculasCastle.esp that has no place in a finished castle, and why the other actors stay.
/// <see cref="Unsorted"/> proves that no actor was forgotten.
/// </summary>
internal static class CastleEnemies
{
    /// <summary>Inside the castle: 66 that the author switches off with the Count's death, 5 he forgot.</summary>
    public static IReadOnlyList<FormKey> Interior { get; } =
    [
        // Witches killed on the terrace, kept in a holding cell until then
        .. Ids(0x1F2DE9, 0x1F2DEA, 0x1F2DEB, 0x1F2DEC),

        // Great hall
        .. Ids(0x2391A1, 0x239416, 0x299D4C, 0x299D4B, 0x299D4D, 0x23951F, 0x252BDA, 0x299D49, 0x0574C4, 0x252BD9),
        .. Ids(0x2B8514, 0x2B8515, 0x2B8507, 0x0944B2, 0x0944B3, 0x2E62E2, 0x2F061B, 0x0944B4, 0x2F061D, 0x2B8506, 0x2B8513, 0x2F061C),
        .. Ids(0x2F061A, 0x2B8500, 0x2B8508, 0x2B8501, 0x453B70, 0x453B6F, 0x2955B4),
        .. Ids(0x2B8510, 0x2B8512, 0x2B850F, 0x2B850E, 0x2B8511, 0x2B850D),

        // Armoury, gallery
        .. Ids(0x299D51, 0x299D50, 0x0944C1, 0x299D58, 0x299D59),

        // Towers
        .. Ids(0x2B8518, 0x06B9F1, 0x2B851A, 0x2B8519, 0x2B851B, 0x2B8516, 0x2B8517),
        .. Ids(0x2B851D, 0x2EB446, 0x2EB447),
        .. Ids(0x2B85B8, 0x2B8563, 0x2B85B9, 0x2B8573, 0x2B8524, 0x2B858F),
        .. Ids(0x27BFB6, 0x27BFB7, 0x27BFB8, 0x27BFC2, 0x27BFC3, 0x27BFC4),

        // Without enable parent in the original
        .. OrphanHostilesFix.Orphans,
    ];

    /// <summary>Entrance, bridges and terrace of the castle near Solitude: these also leave when the castle moves.</summary>
    public static IReadOnlyList<FormKey> Solitude { get; } =
    [
        .. Ids(0x262A71, 0x262A72, 0x2B85B3, 0x2B85B4, 0x2B85B1, 0x2D257E),
        .. Ids(0x2B85B2, 0x2D257C, 0x2D2575, 0x2D2576, 0x2D257B, 0x2B85AF, 0x2D257A, 0x2B85AD, 0x2D2579, 0x2D2578, 0x05C634, 0x2D2577, 0x05C633),
    ];

    /// <summary>Around the castle in Transylvania, without enable parent in the original.</summary>
    public static IReadOnlyList<FormKey> Transylvania { get; } =
    [
        // Skeletons
        .. Ids(0x4F96E3, 0x4F96E4, 0x4F96E5, 0x4F96E6, 0x4F96E7, 0x4F96E8, 0x4F96E9, 0x4F96EA),
        .. Ids(0x4F96EB, 0x4F96EC, 0x4F96ED, 0x4F96EE, 0x4F96EF, 0x4F96F0, 0x4F96F1, 0x4F96F2),

        // Fallen warriors, enemies of the bridges
        .. Ids(0x53C1F3, 0x53C1F4, 0x53C1F5, 0x53C1F6, 0x53C1F7, 0x53C1F8),
        .. Ids(0x53C1F9, 0x53C1FA, 0x53C1FF, 0x53C200, 0x53C201, 0x53C202, 0x53C203, 0x53C204, 0x53C205, 0x53C206, 0x53C207, 0x53C208, 0x53C209),

        // Werewolves
        .. Ids(0x57E346, 0x57E347, 0x57E348, 0x57E349, 0x57E353),

        // Slaughterfish
        .. Ids(0x53C1FB, 0x53C1FC, 0x53C1FD, 0x53C1FE, 0x57E35A, 0x57E35B, 0x57E35C, 0x57E35D, 0x57E35E, 0x57E35F, 0x57E360, 0x57E361, 0x57E362),
    ];

    public static IEnumerable<FormKey> All => [.. Interior, .. Solitude, .. Transylvania];

    /// <summary>Bases of the actors that stay, besides the allies of the player, with the reason.</summary>
    public static IReadOnlyDictionary<FormKey, string> KeptBases { get; } = new Dictionary<FormKey, string>
    {
        [Forms.D(0x18D6A5)] = "spider cave: the author keeps it as a place to fight and harvest after the quest",
        [Forms.Dragonborn(0x01447A)] = "spider cave",
        [Forms.Dragonborn(0x01926C)] = "spider cave",
        [Forms.D(0x140403)] = "Leo Belmont",
        [Forms.D(0x125225)] = "the Count: his death ends the quest",
        [Forms.D(0x2CCA7C)] = "last form of the Count, in a holding cell until the final fight",
        [Forms.D(0x206555)] = "mannequin",
        [Forms.D(0x319401)] = "actor of a planter, in a holding cell",
        [Forms.D(0x40CD46)] = "vampire cattle, harmless",
    };

    /// <summary>Actors of the original that are neither listed here as an enemy, nor kept for a known reason.</summary>
    public static IReadOnlyList<IPlacedNpcGetter> Unsorted(ISkyrimModGetter original, ILinkCache linkCache)
    {
        var enemies = All.ToHashSet();
        return [.. original.EnumerateMajorRecords<IPlacedNpcGetter>()
            .Where(a => !enemies.Contains(a.FormKey) && !KeptBases.ContainsKey(a.Base.FormKey) && !IsAlly(a, linkCache))];
    }

    private static bool IsAlly(IPlacedNpcGetter actor, ILinkCache linkCache) =>
        linkCache.TryResolve<INpcGetter>(actor.Base.FormKey, out var npc)
        && npc.Factions.Any(f => f.Faction.FormKey == Forms.PlayerFaction || f.Faction.FormKey == Forms.CastleWorkerFaction);

    private static IEnumerable<FormKey> Ids(params uint[] ids) => ids.Select(Forms.D);
}
