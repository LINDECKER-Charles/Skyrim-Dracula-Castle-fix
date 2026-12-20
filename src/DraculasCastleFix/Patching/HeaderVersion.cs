using DraculasCastleFix.Game;

namespace DraculasCastleFix.Patching;

/// <summary>
/// HEDR version of the patch: 1.71 (extended ESL range) from SkyrimSE.exe 1.6.1130, 1.70 below. The patch's own
/// records stay in 0x800-0xFFF either way, so both are readable by the runtime that produced them.
/// </summary>
internal static class HeaderVersion
{
    public const float Classic = 1.70f;
    public const float Extended = 1.71f;

    public static float For(GameInstallation game) => GameInstallation.HeaderVersionFor(game.ExeVersion);
}
