using Mutagen.Bethesda.Skyrim;
using Noggog;

namespace DraculasCastleFix.Navmesh;

/// <summary>
/// Heights of the 33 x 33 vertices of a LAND, in the unit of the record (8 game units). The record stores an offset, then
/// for each row the step from the start of the previous row and the steps along the row.
/// </summary>
internal sealed class TerrainHeights
{
    public const int Side = 33;
    public const float CellSize = 4096f;
    private const float Unit = 8f;
    private const float Spacing = CellSize / (Side - 1);

    private readonly float[,] _heights = new float[Side, Side];

    private TerrainHeights()
    {
    }

    /// <summary>Height of a vertex, by column (west to east) and row (south to north).</summary>
    public float this[int column, int row] => _heights[column, row];

    public static TerrainHeights Read(ILandscapeGetter land)
    {
        var map = land.VertexHeightMap ?? throw new PatcherException($"LAND {land.FormKey} sans hauteurs.");
        var heights = new TerrainHeights();
        var rowStart = map.Offset;
        for (var row = 0; row < Side; row++)
        {
            rowStart += map.HeightMap[0, row];
            var height = rowStart;
            heights._heights[0, row] = height;
            for (var column = 1; column < Side; column++)
            {
                height += map.HeightMap[column, row];
                heights._heights[column, row] = height;
            }
        }

        return heights;
    }

    public static TerrainHeights Compose(Func<int, int, float> height)
    {
        var heights = new TerrainHeights();
        for (var row = 0; row < Side; row++)
        {
            for (var column = 0; column < Side; column++)
            {
                heights._heights[column, row] = height(column, row);
            }
        }

        return heights;
    }

    public void WriteTo(LandscapeVertexHeightMap map)
    {
        map.Offset = _heights[0, 0];
        for (var row = 0; row < Side; row++)
        {
            map.HeightMap[0, row] = Step(row == 0 ? 0 : _heights[0, row] - _heights[0, row - 1]);
            for (var column = 1; column < Side; column++)
            {
                map.HeightMap[column, row] = Step(_heights[column, row] - _heights[column - 1, row]);
            }
        }
    }

    /// <summary>Altitude in game units of a point given from the south-west corner of the cell.</summary>
    public float At(P2Float local)
    {
        var column = Math.Clamp((int)(local.X / Spacing), 0, Side - 2);
        var row = Math.Clamp((int)(local.Y / Spacing), 0, Side - 2);
        var (x, y) = ((local.X / Spacing) - column, (local.Y / Spacing) - row);
        var south = float.Lerp(_heights[column, row], _heights[column + 1, row], x);
        var north = float.Lerp(_heights[column, row + 1], _heights[column + 1, row + 1], x);
        return float.Lerp(south, north, y) * Unit;
    }

    private static sbyte Step(float difference) =>
        difference is >= sbyte.MinValue and <= sbyte.MaxValue && difference == MathF.Round(difference)
            ? (sbyte)difference
            : throw new PatcherException($"Dénivelé de terrain impossible à enregistrer : {difference}.");
}
