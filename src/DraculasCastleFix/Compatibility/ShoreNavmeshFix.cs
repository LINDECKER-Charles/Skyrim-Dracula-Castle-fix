using DraculasCastleFix.Fixes;
using DraculasCastleFix.Navmesh;
using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Plugins.Cache;
using Mutagen.Bethesda.Skyrim;
using Noggog;

namespace DraculasCastleFix.Compatibility;

/// <summary>
/// DraculasCastle.esp replaces the navmesh of the shore, with links to its own ones. The navmeshes of a mod that edits
/// the same place then point to triangles that no longer exist, and the hole of the castle stays once it has moved.
/// The shore gets back the navmeshes it has without the castle. The bridge keeps its own one, linked to the shore at
/// the foot of its stairs; <see cref="CastleNavcutFix"/> closes the ground under the castle while it stands there.
/// </summary>
internal sealed class ShoreNavmeshFix : IFix
{
    private const string Data = nameof(INavigationMeshGetter.Data);

    /// <summary>Flag of the navmeshes that carry their own triangles in the info map.</summary>
    private const int Island = 0x20;

    /// <summary>Same constant in every navmesh of the game.</summary>
    private const int InfoVersion = unchecked((int)0xA5E9A03C);

    /// <summary>
    /// Triangles of <see cref="CastleSite.BridgeNavmesh"/> from the front door to the foot of the stairs. Number 33 takes
    /// the place of number 10, a ground triangle: the landing links to numbers 0, 13 and 15, which must not move.
    /// </summary>
    private static readonly int[] BridgeTriangles = [.. Enumerable.Range(0, 10), 33, .. Enumerable.Range(11, 22)];

    public string Id => "shore-navmesh";

    public string Title => "Navmesh du rivage rendu à son état sans le château";

    public IReadOnlyList<ExpectedChange> Expected { get; } =
    [
        .. CastleSite.SharedNavmeshes.Concat(CastleSite.GroundNavmeshes).Append(CastleSite.BridgeNavmesh).Select(k => new ExpectedChange(k, Data)),
        new(CastleSite.ShoreNavmesh, nameof(INavigationMeshGetter.MajorRecordFlagsRaw), nameof(INavigationMeshGetter.SkyrimMajorRecordFlags)),
        new(CastleSite.NavmeshInfoMap, nameof(INavigationMeshInfoMapGetter.MapInfos), nameof(INavigationMeshInfoMapGetter.PreferredPathing)),
    ];

    public void Apply(PatchContext context)
    {
        RequireKnownSite(context);
        var infos = new NavmeshInfos(context);
        foreach (var key in CastleSite.SharedNavmeshes)
        {
            CastleSite.WithoutCastle<INavigationMesh, INavigationMeshGetter>(context, key);
            infos.AddWithoutCastle(key);
        }

        foreach (var key in CastleSite.GroundNavmeshes)
        {
            var navmesh = OverrideOfCastle(context, key);
            NavmeshEditor.Retire(navmesh.Data!);
            infos.AddRetired(navmesh);
        }

        LinkBridge(context, infos);
    }

    private void LinkBridge(PatchContext context, NavmeshInfos infos)
    {
        var shore = context.Patch.EnumerateMajorRecords<INavigationMesh>().Single(n => n.FormKey == CastleSite.ShoreNavmesh);
        var ground = new SiteGround(context);
        for (var v = 0; v < shore.Data!.Vertices.Count; v++)
        {
            var vertex = shore.Data.Vertices[v];
            shore.Data.Vertices[v] = new P3Float(vertex.X, vertex.Y, vertex.Z + ground.Shift(vertex));
        }

        var bridge = OverrideOfCastle(context, CastleSite.BridgeNavmesh);
        var opened = NavmeshEditor.Keep(bridge.Data!, BridgeTriangles, gridDivisor: 2);
        Overrides.Require(opened.Count == 1, Id, $"le navmesh du pont devait rejoindre le sol par une seule arête, pas {opened.Count}");

        var foot = bridge.Data!.Triangles[opened[0].Triangle];
        var (from, to) = NavmeshEditor.Ends(foot, opened[0].Edge);
        var (start, end) = (bridge.Data.Vertices[from], bridge.Data.Vertices[to]);
        short[] corners = [foot.Vertices.X, foot.Vertices.Y, foot.Vertices.Z];
        var up = bridge.Data.Vertices[corners.Single(c => c != from && c != to)];
        var approach = start + end - up;

        var edge = NavmeshEditor.CutSegment(shore.Data, start, end, approach, bridge.FormKey, (short)opened[0].Triangle);
        NavmeshEditor.LinkBorder(bridge.Data, opened[0], shore.FormKey, (short)edge.Triangle);
        infos.Link(shore, bridge);
    }

    /// <summary>The lists of this class describe version 2b of the castle: nothing of its ground may be missing from them.</summary>
    private void RequireKnownSite(PatchContext context)
    {
        var tamriel = context.Original.Worldspaces.Single(w => w.FormKey == CastleSite.Tamriel);
        var navmeshes = tamriel.SubCells.SelectMany(b => b.Items).SelectMany(b => b.Items).SelectMany(c => c.NavigationMeshes).ToList();
        var own = navmeshes.Where(n => n.FormKey.ModKey == context.Original.ModKey && n.Data!.Vertices.All(v => v.Z < GroundCeiling)).Select(n => n.FormKey);
        var known = CastleSite.GroundNavmeshes.Append(CastleSite.BridgeNavmesh).Append(CastleSite.LandingNavmesh);
        Overrides.Require(own.ToHashSet().SetEquals(known), Id, "les navmeshes au sol du château ne sont pas ceux attendus");
        var shared = navmeshes.Where(n => n.FormKey.ModKey != context.Original.ModKey).Select(n => n.FormKey);
        Overrides.Require(shared.ToHashSet().SetEquals(CastleSite.SharedNavmeshes), Id, "les navmeshes du jeu modifiés par le château ne sont pas ceux attendus");
    }

    /// <summary>Between the bridge and the lowest balcony of the castle.</summary>
    private const float GroundCeiling = -13000f;

    private static INavigationMesh OverrideOfCastle(PatchContext context, FormKey key) =>
        context.LinkCache.ResolveContext<INavigationMesh, INavigationMeshGetter>(key).GetOrAddAsOverride(context.Patch);

    /// <summary>
    /// The navmesh info map of the patch. Like the ones of every plugin, it lists only the navmeshes the plugin changes;
    /// the game reads the others in the plugins before it.
    /// </summary>
    private sealed class NavmeshInfos
    {
        private readonly PatchContext _context;
        private readonly NavigationMeshInfoMap _map;

        public NavmeshInfos(PatchContext context)
        {
            _context = context;
            var before = context.WithoutCastle.Resolve<INavigationMeshInfoMapGetter>(CastleSite.NavmeshInfoMap);
            _map = before.DeepCopy(new NavigationMeshInfoMap.TranslationMask(true) { MapInfos = false });
            context.Patch.NavigationMeshInfoMaps.Add(_map);
        }

        public void AddWithoutCastle(FormKey navmesh) => _map.MapInfos.Add(Find(_context.WithoutCastle, navmesh).DeepCopy());

        public void AddRetired(INavigationMeshGetter navmesh)
        {
            var info = Find(_context.LinkCache, navmesh.FormKey).DeepCopy();
            Clear(info);
            info.PreferredMergesFlag = 0;
            SetIsland(info, navmesh.Data!);
            _map.MapInfos.Add(info);
        }

        /// <summary>Records the link of the bridge to the shore, and the new shape of both.</summary>
        public void Link(INavigationMeshGetter shore, INavigationMeshGetter bridge)
        {
            var shoreInfo = _map.MapInfos.Single(i => i.NavigationMesh.FormKey == shore.FormKey);
            shoreInfo.MergedTo.Add(bridge.FormKey.ToLinkGetter<INavigationMeshGetter>());
            shoreInfo.Point = Center(shore.Data!);
            if (shoreInfo.Island is not null)
            {
                SetIsland(shoreInfo, shore.Data!);
            }

            var bridgeInfo = Find(_context.LinkCache, bridge.FormKey).DeepCopy();
            var doors = bridgeInfo.LinkedDoors.ToList();
            Clear(bridgeInfo);
            bridgeInfo.LinkedDoors.SetTo(doors);
            bridgeInfo.MergedTo.Add(CastleSite.LandingNavmesh.ToLinkGetter<INavigationMeshGetter>());
            bridgeInfo.MergedTo.Add(shore.FormKey.ToLinkGetter<INavigationMeshGetter>());
            SetIsland(bridgeInfo, bridge.Data!);
            _map.MapInfos.Add(bridgeInfo);
        }

        private static INavigationMapInfoGetter Find(ILinkCache cache, FormKey navmesh) =>
            cache.ResolveAll<INavigationMeshInfoMapGetter>(CastleSite.NavmeshInfoMap)
                .Select(map => map.MapInfos.FirstOrDefault(i => i.NavigationMesh.FormKey == navmesh))
                .FirstOrDefault(info => info is not null)
            ?? throw new PatcherException($"Navmesh {navmesh} absent des tables NAVI.");

        private static void Clear(NavigationMapInfo info)
        {
            info.MergedTo.Clear();
            info.PreferredMerges.Clear();
            info.LinkedDoors.Clear();
        }

        private static void SetIsland(NavigationMapInfo info, INavigationMeshDataGetter data)
        {
            info.Unknown = Island;
            info.Unknown2 = InfoVersion;
            info.Point = Center(data);
            info.Island = new IslandData { Min = data.Min, Max = data.Max };
            info.Island.Triangles.SetTo(data.Triangles.Select(t => t.Vertices));
            info.Island.Vertices.SetTo(data.Vertices);
        }

        private static P3Float Center(INavigationMeshDataGetter data) =>
            new(data.Vertices.Average(v => v.X), data.Vertices.Average(v => v.Y), data.Vertices.Average(v => v.Z));
    }
}
