using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Skyrim;

namespace DraculasCastleFix.Fixes;

/// <summary>
/// A quest that starts with the game, on new and existing saves alike, with the player as alias 0: a script on that
/// alias receives OnPlayerLoadGame, which a quest script does not.
/// </summary>
internal static class PlayerQuest
{
    public static Quest Add(SkyrimMod patch, FormKey key, string editorId, ScriptEntry playerScript, params ScriptEntry[] questScripts)
    {
        var quest = new Quest(key, SkyrimRelease.SkyrimSE)
        {
            EditorID = editorId,
            Flags = Quest.Flag.StartGameEnabled,
            Priority = 0,
            Type = Quest.TypeEnum.Misc,
            NextAliasID = 1,
        };
        quest.Aliases.Add(new QuestAlias
        {
            ID = 0,
            Name = "Player",
            Type = QuestAlias.TypeEnum.Reference,
            ForcedReference = new FormLinkNullable<IPlacedGetter>(Forms.PlayerRef),
        });
        quest.VirtualMachineAdapter = new QuestAdapter
        {
            Scripts = [.. questScripts],
            Aliases =
            [
                new QuestFragmentAlias
                {
                    Property = new ScriptObjectProperty { Object = quest.ToLink(), Alias = 0, Name = string.Empty },
                    Scripts = [playerScript],
                },
            ],
        };
        patch.Quests.Add(quest);
        return quest;
    }
}
