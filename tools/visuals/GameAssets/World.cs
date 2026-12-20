using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Skyrim;

namespace GameAssets;

/// <summary>
/// Tamriel worldspace: landscape heights (VHGT) and per-cell water levels of Skyrim.esm, and the named map markers of the
/// load order up to DraculasCastle.esp (each with its type, the plugin that defines it and the last one that edits it).
/// Writes heights.f32 (float32 little-endian, rows north to south, columns west to east, <see cref="Samples"/> per cell)
/// and world.json describing it.
/// </summary>
internal static class World
{
    public const int CellUnits = 4096;
    private const int Samples = 32;
    private static readonly ModKey SkyrimEsm = ModKey.FromNameAndExtension("Skyrim.esm");
    private static readonly FormKey Tamriel = new(SkyrimEsm, 0x00003C);
    private static readonly FormKey MapMarkerBase = new(SkyrimEsm, 0x000010);

    public static int Export(string data, string originalPlugin, string output)
    {
        using var order = LoadOrder.Open(data, originalPlugin);
        var skyrim = order.Mods.First(m => m.ModKey == SkyrimEsm);
        var world = skyrim.Worldspaces.First(w => w.FormKey == Tamriel);
        var cells = world.SubCells.SelectMany(b => b.Items).SelectMany(s => s.Items).Where(c => c.Grid is not null).ToList();

        var heights = new Dictionary<(int X, int Y), float[,]>();
        var water = new SortedDictionary<string, float>(StringComparer.Ordinal);
        foreach (var cell in cells)
        {
            var p = cell.Grid!.Point;
            if (cell.Landscape?.VertexHeightMap is { } vhgt)
            {
                heights[(p.X, p.Y)] = Decode(vhgt);
            }
            if (cell.WaterHeight is { } h && Math.Abs(h) < 1e9f)
            {
                water[$"{p.X},{p.Y}"] = h;
            }
        }
        CheckSeams(heights);

        int minX = heights.Keys.Min(k => k.X), maxX = heights.Keys.Max(k => k.X);
        int minY = heights.Keys.Min(k => k.Y), maxY = heights.Keys.Max(k => k.Y);
        int w = (maxX - minX + 1) * Samples, hgt = (maxY - minY + 1) * Samples;
        var defaults = world.LandDefaults;
        var grid = new float[w * hgt];
        Array.Fill(grid, defaults?.DefaultLandHeight ?? -2048f);
        foreach (var ((cx, cy), cell) in heights)
        {
            for (var y = 0; y < Samples; y++)
            {
                var row = (maxY - cy) * Samples + (Samples - 1 - y);
                for (var x = 0; x < Samples; x++)
                {
                    grid[row * w + (cx - minX) * Samples + x] = cell[x, y];
                }
            }
        }

        Directory.CreateDirectory(output);
        var bytes = new byte[grid.Length * sizeof(float)];
        Buffer.BlockCopy(grid, 0, bytes, 0, bytes.Length);
        Output.Write(Path.Combine(output, "heights.f32"), bytes);

        var markers = MapMarkers(order);
        var map = world.MapData;
        var json = new
        {
            worldspace = world.EditorID,
            cellUnits = CellUnits,
            samplesPerCell = Samples,
            cellMin = new { x = minX, y = minY },
            cellMax = new { x = maxX, y = maxY },
            width = w,
            height = hgt,
            defaultLandHeight = defaults?.DefaultLandHeight,
            defaultWaterHeight = defaults?.DefaultWaterHeight,
            worldMap = map is null ? null : new
            {
                northwestCell = new { x = map.NorthwestCellCoords.X, y = map.NorthwestCellCoords.Y },
                southeastCell = new { x = map.SoutheastCellCoords.X, y = map.SoutheastCellCoords.Y },
                usableDimensions = new { x = map.UsableDimensions.X, y = map.UsableDimensions.Y },
            },
            loadOrder = order.Mods.Select(m => m.ModKey.FileName.String).ToList(),
            cellWaterHeights = water,
            mapMarkers = markers,
        };
        Json.Write(output, "world.json", json);
        var own = markers.Where(m => m.Plugin != SkyrimEsm.FileName.String && m.Plugin != "Update.esm").ToList();
        Console.WriteLine($"{world.EditorID}: {heights.Count} landscapes, cells x {minX}..{maxX} y {minY}..{maxY}, "
            + $"{water.Count} water levels, {markers.Count} map markers -> {output}");
        foreach (var m in own.Where(m => m.Plugin == Path.GetFileName(originalPlugin)))
        {
            Console.WriteLine($"  {m.Plugin} map marker {m.FormKey} '{m.Name}' {m.Type} at ({m.X}, {m.Y}) in {m.Worldspace}");
        }
        return 0;
    }

    // VHGT: an offset, then 33x33 signed deltas; the first delta of a row continues the previous row's first height.
    // Heights are in units of 8 game units. Index [x, y], y = 0 on the south edge.
    private static float[,] Decode(ILandscapeVertexHeightMapGetter vhgt)
    {
        var map = vhgt.HeightMap;
        var result = new float[33, 33];
        var rowStart = vhgt.Offset;
        for (var y = 0; y < 33; y++)
        {
            rowStart += unchecked((sbyte)map[0, y]);
            var h = rowStart;
            result[0, y] = h * 8;
            for (var x = 1; x < 33; x++)
            {
                h += unchecked((sbyte)map[x, y]);
                result[x, y] = h * 8;
            }
        }
        return result;
    }

    // Neighbouring cells share their edge vertices: a decoding or orientation error shows up as seams.
    private static void CheckSeams(Dictionary<(int X, int Y), float[,]> heights)
    {
        int pairs = 0, bad = 0;
        foreach (var ((x, y), cell) in heights)
        {
            if (heights.TryGetValue((x + 1, y), out var east))
            {
                pairs++;
                bad += Enumerable.Range(0, 33).Any(i => Math.Abs(cell[32, i] - east[0, i]) > 0.01f) ? 1 : 0;
            }
            if (heights.TryGetValue((x, y + 1), out var north))
            {
                pairs++;
                bad += Enumerable.Range(0, 33).Any(i => Math.Abs(cell[i, 32] - north[i, 0]) > 0.01f) ? 1 : 0;
            }
        }
        Console.WriteLine($"seam check: {pairs - bad}/{pairs} neighbouring edges match");
        if (bad * 100 > pairs)
        {
            throw new ExportCheckException($"{bad} of {pairs} cell edges do not match: VHGT decoding is wrong");
        }
    }

    /// <summary>
    /// Named map markers of Tamriel and of the worldspaces sharing its coordinates (walled cities), merged over the load
    /// order by FormKey: the last plugin placing or editing a marker gives its data.
    /// </summary>
    private static List<Marker> MapMarkers(LoadOrder order)
    {
        var worldspaces = order.Mods.SelectMany(m => m.Worldspaces)
            .Where(w => w.FormKey == Tamriel || w.Parent?.Worldspace.FormKey == Tamriel)
            .Select(w => w.FormKey).ToHashSet();
        var byKey = new SortedDictionary<string, Marker>(StringComparer.Ordinal);
        foreach (var mod in order.Mods)
        {
            foreach (var world in mod.Worldspaces.Where(w => worldspaces.Contains(w.FormKey)))
            {
                var editorId = order.Ref(world.FormKey)?.EditorId ?? world.EditorID ?? "";
                var cells = world.SubCells.SelectMany(b => b.Items).SelectMany(s => s.Items);
                var refs = (world.TopCell?.Persistent ?? []).Concat(cells.SelectMany(c => c.Persistent.Concat(c.Temporary)));
                foreach (var r in refs.OfType<IPlacedObjectGetter>())
                {
                    if (r.Base.FormKey != MapMarkerBase || r.MapMarker?.Name?.String is not { Length: > 0 } name || r.Placement is null)
                    {
                        continue;
                    }
                    var parent = r.EnableParent;
                    byKey[r.FormKey.ToString()] = new Marker(
                        r.FormKey.ToString(),
                        r.FormKey.ModKey.FileName.String,
                        mod.ModKey.FileName.String,
                        editorId,
                        name,
                        r.MapMarker.Type.ToString(),
                        r.MapMarker.Flags.ToString(),
                        Records.Round(r.Placement.Position.X),
                        Records.Round(r.Placement.Position.Y),
                        Records.Round(r.Placement.Position.Z),
                        (r.MajorRecordFlagsRaw & Records.InitiallyDisabled) != 0,
                        parent is null ? null : new EnableParent(order.Ref(parent.Reference.FormKey),
                            parent.Flags.HasFlag(Mutagen.Bethesda.Skyrim.EnableParent.Flag.SetEnableStateToOppositeOfParent)));
                }
            }
        }
        return [.. byKey.Values];
    }

    private sealed record Marker(string FormKey, string Plugin, string LastEditedBy, string Worldspace, string Name, string Type,
        string Flags, double X, double Y, double Z, bool InitiallyDisabled, EnableParent? EnableParent);
}

internal sealed record EnableParent(FormRef? Reference, bool Opposite);
