using Mutagen.Bethesda.Plugins;

namespace DraculasCastleFix.Fixes;

/// <summary>FormKeys the fixes touch, named after their EditorID. Sources: work/audit/*.md.</summary>
internal static class Forms
{
    private static readonly ModKey Dracula = new("DraculasCastle", ModType.Plugin);
    private static readonly ModKey Skyrim = new("Skyrim", ModType.Master);
    private static readonly ModKey DragonbornMaster = new("Dragonborn", ModType.Master);

    public static FormKey D(uint id) => new(Dracula, id);

    public static FormKey Dragonborn(uint id) => new(DragonbornMaster, id);

    private static FormKey S(uint id) => new(Skyrim, id);

    // Skyrim.esm
    public static readonly FormKey PlayerRef = S(0x000014);
    public static readonly FormKey PlayerFaction = S(0x000DB1);
    public static readonly FormKey CurrentFollowerFaction = S(0x05C84E);
    public static readonly FormKey PlayerFollowerFaction = S(0x084D1B);
    public static readonly FormKey PlayerPotentialAnimalFaction = S(0x09A7B2);
    public static readonly FormKey NoMusic = S(0x01BA72);
    public static readonly FormKey CollisionMarker = S(0x000021);
    public static readonly FormKey DefaultBlankTrigger = S(0x000F55);
    public static readonly FormKey TamrielPersistentCell = S(0x000D74);
    public static readonly FormKey CombatMusic = S(0x03418E);
    public static readonly FormKey XMarker = S(0x00003B);
    public static readonly FormKey ShrineOfNocturnal = S(0x10E8B0);
    public static readonly FormKey WallLeanMarker = S(0x052FF5);

    // DraculasCastle.esp: markers and music
    public static readonly FormKey CountDeathMarker = D(0x299D46);
    public static readonly FormKey CastleEntranceMusic = D(0x0DD15E);
    public static readonly FormKey CastleUndergroundMusic = D(0x3CAF89);
    public static readonly FormKey CastleOrganRef = D(0x407C1C);

    // Great hall: the shrine of Nocturnal on its altar
    public static readonly FormKey CastleShrineRef = D(0x2393DE);

    // Entrance hall: the two wall lean markers the residents use
    public static readonly FormKey EntranceWallLeanMarkerEast = D(0x407C2A);
    public static readonly FormKey EntranceWallLeanMarkerWest = D(0x407C2B);

    // Front door in Solitude: the first chain unlocks it once, the second replaces it and toggles the lock
    public static readonly FormKey CastleFrontDoor = D(0x0CDDA8);
    public static readonly FormKey FrontDoorFirstChain = D(0x187595);
    public static readonly FormKey FrontDoorSecondChain = D(0x0A89CE);
    public static readonly FormKey CastleTransportMarker = D(0x4FE88B);

    // Hostile actors left without enable parent inside the player home (hostility.md B1)
    public static readonly FormKey Tower5Skeleton = D(0x271D54);
    public static readonly FormKey Tower5Mummy = D(0x271D5C);
    public static readonly FormKey Tower3Mummy = D(0x06B9E6);
    public static readonly FormKey SpiderCaveGuardGiant1 = D(0x18858A);
    public static readonly FormKey SpiderCaveGuardGiant2 = D(0x18858B);

    // Holding cell of the actors that wait for their scene
    public const string HoldingCellEditorId = "aaaSpookHolding";
    public static readonly FormKey FinalBossRef = D(0x1F2DED);

    // Residents, familiars, guards
    public static readonly FormKey CastleWorkerFaction = D(0x299D44);
    public static readonly FormKey Norman = D(0x299D41);
    public static readonly FormKey ScourgeBase = D(0x2B85C2);
    public static readonly FormKey PazuzuBase = D(0x005D7C);
    public static readonly FormKey FriendlyGiantBase1 = D(0x299D45);
    public static readonly FormKey FriendlyGiantBase2 = D(0x21B76D);
    public static readonly FormKey ScourgeRef = D(0x2B85C3);
    public static readonly FormKey PazuzuRef = D(0x00AF9E);
    public static readonly FormKey FriendlyGiantRef1 = D(0x299D48);
    public static readonly FormKey FriendlyGiantRef2 = D(0x299D47);
    public static readonly FormKey BoneGuardSummon = D(0x065BBB);

    // Leo Belmont and his quest, "A Horrible Night to Have a Curse"
    public static readonly FormKey LeoQuest = D(0x118555);
    public static readonly FormKey LeoRef = D(0x29A72F);

    // Dialogue: "Stay here for a bit." for the castle guards
    public static readonly FormKey GuardWaitInfo = D(0x1A1B17);
    public static readonly FormKey HostileGiantRace = D(0x24E567);
    public static readonly FormKey FriendlyGiantRace = D(0x1B0E76);

    // Stray copies in the unreachable test cell aaaHO20CastleModel (hostility.md B8)
    public const string TestCellEditorId = "aaaHO20CastleModel";
    public static readonly FormKey TestGiant1 = D(0x48B729);
    public static readonly FormKey TestGiant2 = D(0x48B702);
    public static readonly FormKey TestSpider1 = D(0x48B726);
    public static readonly FormKey TestSpider2 = D(0x48B6BE);

    // Bridge of the castle entrance (Tamriel)
    public static readonly FormKey CastleBridgeRef = D(0x1C4436);
    public static readonly FormKey CastleArrivalMarker = D(0x23A0DA);
}
