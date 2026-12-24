using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Plugins.Records;
using Mutagen.Bethesda.Skyrim;
using Noggog;

namespace DraculasCastleFix.Fixes;

/// <summary>
/// Followers walk under the bridge of the castle entrance and stay there. The navmesh 5CB57F goes under the deck, where
/// 10 to 125 units are free over most of its length and an actor needs about 128. Two boxes, enabled and disabled with
/// the bridge: a navmesh cut over the low part, and a trigger (DCF_BridgeRescue) that brings back a follower who still
/// ends up there. The one passage that is high enough, on the castle side, stays open: it is the only way out of the
/// ground south of the bridge.
/// </summary>
/// <remarks>
/// Both references are persistent, so they live in the persistent cell of Tamriel. In the exterior cell 0092FD, the
/// patch would carry that cell record and undo the water of the mods that change it.
/// </remarks>
internal sealed class BridgeUndersideFix : IFix
{
    public const string NavcutEditorId = "DCF_BridgeNavcut";
    public const string TriggerEditorId = "DCF_BridgeRescueTrigger";
    public const string TriggerScript = "DCF_BridgeRescue";

    /// <summary>L_NAVCUT: the box cuts the navmesh at runtime and collides with nothing.</summary>
    private const uint NavcutLayer = 49;

    // Heights: under the lowest deck surface (-13610), over the highest ground below the bridge (-13697).
    private const float Top = -13690f;
    private const float Bottom = -13920f;

    /// <summary>Between the box and the lowest deck surface: the player is on the bridge level above it.</summary>
    private const float BridgeLevel = -13650f;

    // Extents along and across the deck, from the origin of the bridge; the castle is on the positive side.
    private static readonly Footprint LowPart = new(From: -930f, To: 250f, HalfWidth: 210f);
    private static readonly Footprint WholeUnderside = new(From: -930f, To: 650f, HalfWidth: 260f);

    public string Id => "bridge-underside";

    public string Title => "Compagnons coincés sous le pont de l'entrée";

    public IReadOnlyList<ExpectedChange> Expected { get; } = [];

    public void Apply(PatchContext context)
    {
        var bridge = context.LinkCache.Resolve<IPlacedObjectGetter>(Forms.CastleBridgeRef);
        var placement = bridge.Placement;
        Overrides.Require(
            placement is not null && Math.Abs(placement.Position.Z + 13589.334f) < 1f && Math.Abs(placement.Rotation.Z - 1.0912741f) < 0.001f,
            Id,
            "le pont 1C4436 devait être à sa position d'origine");
        Overrides.Require(bridge.EnableParent?.Reference.FormKey == Forms.CastleTransportMarker, Id, "le pont 1C4436 devait dépendre de 4FE88B");

        var persistentCell = context.LinkCache.ResolveContext<ICell, ICellGetter>(Forms.TamrielPersistentCell).GetOrAddAsOverride(context.Patch);
        persistentCell.Persistent.Add(Box(PatchForms.BridgeNavcut, NavcutEditorId, Forms.CollisionMarker, placement!, LowPart, r => r.CollisionLayer = NavcutLayer));
        persistentCell.Persistent.Add(Box(PatchForms.BridgeRescueTrigger, TriggerEditorId, Forms.DefaultBlankTrigger, placement!, WholeUnderside, r => r.VirtualMachineAdapter = RescueScript()));
    }

    private static PlacedObject Box(FormKey key, string editorId, FormKey baseObject, IPlacementGetter bridge, Footprint footprint, Action<PlacedObject> configure)
    {
        var box = new PlacedObject(key, SkyrimRelease.SkyrimSE)
        {
            EditorID = editorId,
            MajorRecordFlagsRaw = (int)PlacedObject.DefaultMajorFlag.Persistent,
            Base = new FormLinkNullable<IPlaceableObjectGetter>(baseObject),
            Placement = new Placement
            {
                Position = footprint.Center(bridge, (Top + Bottom) / 2),
                Rotation = new P3Float(0, 0, bridge.Rotation.Z),
            },
            Primitive = new PlacedPrimitive
            {
                Bounds = new P3Float(footprint.HalfWidth * 2, footprint.To - footprint.From, Top - Bottom),
                Color = System.Drawing.Color.FromArgb(0, 255, 0, 0),
                Unknown = 0.15f,
                Type = PlacedPrimitive.TypeEnum.Box,
            },
            EnableParent = new EnableParent { Reference = new FormLink<IPlacedGetter>(Forms.CastleTransportMarker) },
        };
        configure(box);
        return box;
    }

    private static VirtualMachineAdapter RescueScript() => new()
    {
        Scripts =
        [
            new ScriptEntry
            {
                Name = TriggerScript,
                Flags = ScriptEntry.Flag.Local,
                Properties =
                [
                    new ScriptObjectProperty { Name = "BridgeEnd", Flags = ScriptProperty.Flag.Edited, Object = new FormLink<ISkyrimMajorRecordGetter>(Forms.CastleArrivalMarker) },
                    new ScriptFloatProperty { Name = "BridgeLevel", Flags = ScriptProperty.Flag.Edited, Data = BridgeLevel },
                ],
            },
        ],
    };

    /// <summary>A rectangle under the deck; the deck runs along the local Y axis of the bridge.</summary>
    private readonly record struct Footprint(float From, float To, float HalfWidth)
    {
        public P3Float Center(IPlacementGetter bridge, float z)
        {
            var along = (From + To) / 2;
            var angle = bridge.Rotation.Z;
            return new P3Float(bridge.Position.X + (along * MathF.Sin(angle)), bridge.Position.Y + (along * MathF.Cos(angle)), z);
        }
    }
}
