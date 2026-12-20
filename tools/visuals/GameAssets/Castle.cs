using System.Reflection;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Plugins.Records;
using Mutagen.Bethesda.Skyrim;

namespace GameAssets;

/// <summary>
/// Data of DraculasCastle.esp for the images, read twice: over its masters ("before"), and with DraculasCastleFix.esp
/// loaded after it ("patched"). Writes cells.json, dialogue.json, factions.json, quests.json and messages.json. Only
/// data: names, texts, positions, bounds, flags, links, script names. Stops if a documented fact of docs/FIXES.md does not hold.
/// </summary>
internal static class Castle
{
    private static readonly ModKey Skyrim = ModKey.FromNameAndExtension("Skyrim.esm");
    private static readonly FormKey PlayerFaction = new(Skyrim, 0x000DB1);

    public static int Export(string data, string originalPlugin, string patchPath, string output)
    {
        using var before = LoadOrder.Open(data, originalPlugin);
        using var after = LoadOrder.Open(data, originalPlugin, patchPath);
        var mod = before.Mods[^1];
        var patch = after.Mods[^1];
        var d = new FormKeys(mod.ModKey);
        Directory.CreateDirectory(output);

        var patchedRefs = Records.Cells(patch).SelectMany(Records.Placed)
            .ToDictionary(p => p.Placed.FormKey, p => p);
        var cells = Records.Cells(mod)
            .Where(c => c.FormKey.ModKey == mod.ModKey && c.Flags.HasFlag(Cell.Flag.IsInteriorCell))
            .OrderBy(c => c.FormKey.ToString(), StringComparer.Ordinal)
            .Select(c => ExportCell(before, c, patchedRefs))
            .ToList();
        var countDeath = CountDeathChildren(before, mod, d.CountDeathMarker);
        Json.Write(output, "cells.json", new
        {
            plugin = mod.ModKey.FileName.String,
            patch = patch.ModKey.FileName.String,
            countDeathMarker = countDeath,
            cells,
        });

        var patchedInfos = patch.DialogTopics.SelectMany(t => t.Responses).ToDictionary(i => i.FormKey);
        var topics = mod.DialogTopics.Where(t => t.FormKey.ModKey == mod.ModKey)
            .OrderBy(t => t.FormKey.ToString(), StringComparer.Ordinal)
            .Select(t => ExportTopic(before, after, t, patchedInfos))
            .ToList();
        Json.Write(output, "dialogue.json", new { topics });

        var npcKeys = ActorBases(before, NpcBases(cells).Append(d.BoneGuardSummon).Concat(patch.Npcs.Select(n => n.FormKey)))
            .OrderBy(k => k.ToString(), StringComparer.Ordinal).ToList();
        var npcs = npcKeys.Select(k => ExportNpc(before, after, patch, k)).OfType<NpcOut>().ToList();
        var memberships = new[] { d.CastleWorkerFaction, d.CastleFaction }
            .Concat(npcs.SelectMany(n => n.Factions.Concat(n.Patched?.Factions ?? [])).Select(f => FormKey.Factory(f.Faction.FormKey)))
            .Distinct().ToList();
        // The targets of their relations too (PlayerFollowerFaction...), one level deep: what a relation points to.
        var targets = memberships.Select(k => ExportFaction(before, after, patch, k)).OfType<FactionOut>()
            .SelectMany(f => f.Relations.Concat(f.PatchedRelations ?? [])).Select(r => r.Target).OfType<FormRef>()
            .Select(r => FormKey.Factory(r.FormKey));
        var factions = memberships.Concat(targets).Distinct().OrderBy(k => k.ToString(), StringComparer.Ordinal)
            .Select(k => ExportFaction(before, after, patch, k)).OfType<FactionOut>().ToList();
        Json.Write(output, "factions.json", new { factions, npcs });

        var quests = mod.Quests.Where(q => q.FormKey.ModKey == mod.ModKey)
            .Concat(patch.Quests.Where(q => q.FormKey.ModKey == patch.ModKey))
            .OrderBy(q => q.FormKey.ToString(), StringComparer.Ordinal)
            .Select(q => ExportQuest(q.FormKey.ModKey == patch.ModKey ? after : before, q))
            .ToList();
        Json.Write(output, "quests.json", new { quests });

        var messages = mod.Messages.Where(m => m.FormKey.ModKey == mod.ModKey)
            .OrderBy(m => m.FormKey.ToString(), StringComparer.Ordinal)
            .Select(m => new MessageOut(m.FormKey.ToString(), m.EditorID, m.Name?.String, m.Description?.String,
                m.MenuButtons.Select(b => b.Text?.String ?? "").ToList(), before.Ref(m.Quest)))
            .ToList();
        Json.Write(output, "messages.json", new { messages });

        var summary = Check(d, patch, cells, topics, npcs, countDeath);
        Console.WriteLine($"castle: {cells.Count} interior cells, {cells.Sum(c => c.Refs.Count)} references, {topics.Count} topics, "
            + $"{topics.Sum(t => t.Infos.Count)} infos, {npcs.Count} NPC bases, {factions.Count} factions, {quests.Count} quests, {messages.Count} messages -> {output}");
        Console.WriteLine(summary);
        return 0;
    }

    // ------------------------------------------------------------------ cells
    private static CellOut ExportCell(LoadOrder order, ICellGetter cell,
        Dictionary<FormKey, (IPlacedGetter Placed, bool InPersistentGroup)> patched)
    {
        var refs = Records.Placed(cell)
            .Where(p => p.Placed is IPlacedObjectGetter or IPlacedNpcGetter)
            .Select(p => ExportRef(order, p.Placed, p.InPersistentGroup,
                patched.TryGetValue(p.Placed.FormKey, out var over) ? State(order, over.Placed, over.InPersistentGroup) : null))
            .OrderBy(r => r.FormKey, StringComparer.Ordinal)
            .ToList();
        return new CellOut(cell.FormKey.ToString(), cell.EditorID, cell.Name?.String, cell.Flags.ToString(),
            order.Ref(cell.Location), order.Ref(cell.Owner), order.Ref(cell.Music), refs);
    }

    private static RefState State(LoadOrder order, IPlacedGetter placed, bool inPersistentGroup) => new(
        (placed.MajorRecordFlagsRaw & Records.InitiallyDisabled) != 0,
        inPersistentGroup || (placed.MajorRecordFlagsRaw & Records.Persistent) != 0,
        Parent(order, placed));

    private static EnableParent? Parent(LoadOrder order, IPlacedGetter placed)
    {
        var parent = placed switch
        {
            IPlacedObjectGetter o => o.EnableParent,
            IPlacedNpcGetter n => n.EnableParent,
            _ => null,
        };
        return parent is null ? null : new EnableParent(order.Ref(parent.Reference.FormKey),
            parent.Flags.HasFlag(Mutagen.Bethesda.Skyrim.EnableParent.Flag.SetEnableStateToOppositeOfParent));
    }

    private static RefOut ExportRef(LoadOrder order, IPlacedGetter placed, bool inPersistentGroup, RefState? patched)
    {
        var (record, baseKey, placement, scale) = placed switch
        {
            IPlacedObjectGetter o => ("REFR", o.Base.FormKey, o.Placement, o.Scale),
            IPlacedNpcGetter n => ("ACHR", n.Base.FormKey, n.Placement, n.Scale),
            _ => throw new ArgumentException(placed.GetType().Name),
        };
        order.Cache.TryResolve<ISkyrimMajorRecordGetter>(baseKey, out var baseRecord);
        var bounds = (baseRecord as IObjectBoundedGetter)?.ObjectBounds is { } b
            ? new BoundsOut([b.First.X, b.First.Y, b.First.Z], [b.Second.X, b.Second.Y, b.Second.Z])
            : null;
        var state = State(order, placed, inPersistentGroup);
        return new RefOut(placed.FormKey.ToString(), placed.EditorID, record, order.Ref(baseKey),
            placement is null ? null : Records.Vector(placement.Position),
            placement is null ? null : Records.Vector(placement.Rotation),
            Records.Round(scale ?? 1f), bounds, state.InitiallyDisabled, state.Persistent, state.EnableParent,
            placed.VirtualMachineAdapter?.Scripts.Select(s => s.Name).ToList() ?? [],
            record == "ACHR" ? Actor(order, baseRecord) : null, patched);
    }

    private static ActorOut? Actor(LoadOrder order, IMajorRecordGetter? baseRecord) => baseRecord switch
    {
        INpcGetter npc => new ActorOut(npc.AIData.Aggression.ToString(), Factions(order, npc), order.Ref(npc.Template),
            npc.Configuration.TemplateFlags.ToString(), null),
        ILeveledNpcGetter lvl => new ActorOut(null, [], null, null,
            (lvl.Entries ?? []).Select(e => e.Data?.Reference.FormKey).OfType<FormKey>().Distinct()
                .Select(order.Ref).OfType<FormRef>().ToList()),
        _ => null,
    };

    private static List<FactionRank> Factions(LoadOrder order, INpcGetter npc) =>
        npc.Factions.Select(f => new FactionRank(order.Ref(f.Faction)!, f.Rank)).ToList();

    private static IEnumerable<FormKey> NpcBases(List<CellOut> cells) =>
        cells.SelectMany(c => c.Refs).Where(r => r.Record == "ACHR" && r.Base is not null).Select(r => FormKey.Factory(r.Base!.FormKey));

    /// <summary>The actor bases and everything they take data from: NPC templates and leveled-list entries, followed
    /// to the end, so that an image can tell what a templated actor really is.</summary>
    private static HashSet<FormKey> ActorBases(LoadOrder order, IEnumerable<FormKey> seeds)
    {
        var seen = new HashSet<FormKey>();
        var queue = new Queue<FormKey>(seeds);
        while (queue.TryDequeue(out var key))
        {
            if (key.IsNull || !seen.Add(key))
            {
                continue;
            }
            if (order.Cache.TryResolve<INpcGetter>(key, out var npc))
            {
                queue.Enqueue(npc.Template.FormKey);
            }
            else if (order.Cache.TryResolve<ILeveledNpcGetter>(key, out var lvl))
            {
                foreach (var entry in lvl.Entries ?? [])
                {
                    queue.Enqueue(entry.Data?.Reference.FormKey ?? FormKey.Null);
                }
            }
        }
        return seen;
    }

    /// <summary>References of the whole plugin (interiors, overridden cells, worldspaces) whose enable parent is the
    /// Count's-death marker.</summary>
    private static CountDeathOut CountDeathChildren(LoadOrder order, ISkyrimModGetter mod, FormKey marker)
    {
        var worldCells = mod.Worldspaces.SelectMany(w => (w.TopCell is { } top ? new[] { top } : [])
            .Concat(w.SubCells.SelectMany(b => b.Items).SelectMany(s => s.Items)));
        var children = Records.Cells(mod).Concat(worldCells).SelectMany(Records.Placed)
            .Select(p => (p.Placed, Parent: Parent(order, p.Placed)))
            .Where(p => p.Parent?.Reference?.FormKey == marker.ToString())
            .ToList();
        return new CountDeathOut(order.Ref(marker),
            children.Count(c => c.Placed is IPlacedNpcGetter && c.Parent!.Opposite),
            children.Count(c => c.Placed is IPlacedObjectGetter && c.Parent!.Opposite),
            children.Count(c => !c.Parent!.Opposite));
    }

    // ------------------------------------------------------------------ dialogue
    private static TopicOut ExportTopic(LoadOrder before, LoadOrder after, IDialogTopicGetter topic,
        Dictionary<FormKey, IDialogResponsesGetter> patched) => new(
        topic.FormKey.ToString(), topic.EditorID, before.Ref(topic.Quest), before.Ref(topic.Branch),
        topic.Category.ToString(), topic.Subtype.ToString(), topic.Name?.String, Math.Round(topic.Priority, 3),
        topic.Responses.Select(i => new InfoOut(
            i.FormKey.ToString(), i.EditorID, i.Flags?.Flags.ToString() ?? "0", i.Prompt?.String,
            i.Responses.Select(r => new LineOut(r.ResponseNumber, r.Text.String, r.Emotion.ToString(), (int)r.EmotionValue)).ToList(),
            Conditions(before, i.Conditions),
            i.VirtualMachineAdapter?.ScriptFragments?.FileName ?? (i.VirtualMachineAdapter?.Scripts is { Count: > 0 } s ? s[0].Name : null),
            before.Ref(i.ResponseData),
            patched.TryGetValue(i.FormKey, out var p) ? Conditions(after, p.Conditions) : null)).ToList());

    private static readonly HashSet<string> CommonConditionMembers =
        typeof(IConditionDataGetter).GetProperties().Select(p => p.Name).ToHashSet(StringComparer.Ordinal);

    private static List<ConditionOut> Conditions(LoadOrder order, IReadOnlyList<IConditionGetter> conditions) =>
        conditions.Select(c => new ConditionOut(
            c.Data.Function.ToString(), c.Data.RunOnType.ToString(), order.Ref(c.Data.Reference),
            Parameters(order, c.Data), c.CompareOperator.ToString(),
            c switch
            {
                IConditionFloatGetter f => Math.Round(f.ComparisonValue, 4),
                IConditionGlobalGetter g => order.Ref(g.ComparisonValue),
                _ => null,
            },
            c.Flags.ToString())).ToList();

    /// <summary>The function's own parameters (unused slots left out), links resolved to their record.</summary>
    private static SortedDictionary<string, object?> Parameters(LoadOrder order, IConditionDataGetter data)
    {
        var result = new SortedDictionary<string, object?>(StringComparer.Ordinal);
        foreach (var p in data.GetType().GetProperties(BindingFlags.Public | BindingFlags.Instance))
        {
            if (CommonConditionMembers.Contains(p.Name) || p.Name.Contains("Unused", StringComparison.Ordinal)
                || p.GetIndexParameters().Length > 0)
            {
                continue;
            }
            result[char.ToLowerInvariant(p.Name[0]) + p.Name[1..]] = Value(order, p.GetValue(data));
        }
        return result;
    }

    private static object? Value(LoadOrder order, object? value)
    {
        switch (value)
        {
            case null:
                return null;
            case IFormLinkGetter link:
                return order.Ref(link);
            case Enum e:
                return e.ToString();
            case string or bool or byte or sbyte or short or ushort or int or uint or long or ulong:
                return value;
            case float f:
                return Math.Round(f, 4);
        }
        // IFormLinkOrIndex: a record, or an alias index when the condition uses aliases.
        var type = value.GetType();
        if (type.GetProperty("Link")?.GetValue(value) is IFormLinkGetter l && !l.IsNull)
        {
            return order.Ref(l);
        }
        if (type.GetProperty("Index")?.GetValue(value) is uint or int)
        {
            return new { aliasIndex = type.GetProperty("Index")!.GetValue(value) };
        }
        return value.ToString();
    }

    // ------------------------------------------------------------------ factions and NPCs
    private static NpcOut? ExportNpc(LoadOrder before, LoadOrder after, ISkyrimModGetter patch, FormKey key)
    {
        if (before.Cache.TryResolve<ILeveledNpcGetter>(key, out var lvl))
        {
            return new NpcOut(key.ToString(), lvl.EditorID, null, "LeveledNpc", null, null, null, null, null, [],
                (lvl.Entries ?? []).Select(e => before.Ref(e.Data?.Reference.FormKey ?? FormKey.Null)).OfType<FormRef>()
                    .DistinctBy(r => r.FormKey).ToList(), null);
        }
        if (!before.Cache.TryResolve<INpcGetter>(key, out var npc))
        {
            return null;
        }
        NpcState? patched = null;
        if (patch.Npcs.Any(n => n.FormKey == key) && after.Cache.TryResolve<INpcGetter>(key, out var p))
        {
            patched = new NpcState(Factions(after, p), p.AIData.Aggression.ToString(), p.Configuration.TemplateFlags.ToString());
        }
        return new NpcOut(key.ToString(), npc.EditorID, npc.Name?.String, "Npc", before.Ref(npc.Race),
            npc.AIData.Aggression.ToString(), npc.AIData.Confidence.ToString(), before.Ref(npc.Template),
            npc.Configuration.TemplateFlags.ToString(), Factions(before, npc), null, patched);
    }

    private static FactionOut? ExportFaction(LoadOrder before, LoadOrder after, ISkyrimModGetter patch, FormKey key)
    {
        if (!before.Cache.TryResolve<IFactionGetter>(key, out var faction))
        {
            return null;
        }
        List<RelationOut> Relations(LoadOrder order, IFactionGetter f) =>
            f.Relations.Select(r => new RelationOut(order.Ref(r.Target), r.Reaction.ToString(), r.Modifier)).ToList();
        var patched = patch.Factions.Any(f => f.FormKey == key) && after.Cache.TryResolve<IFactionGetter>(key, out var p)
            ? Relations(after, p) : null;
        return new FactionOut(key.ToString(), faction.EditorID, faction.Name?.String, faction.Flags.ToString(),
            Relations(before, faction), patched);
    }

    // ------------------------------------------------------------------ quests
    private static QuestOut ExportQuest(LoadOrder order, IQuestGetter quest)
    {
        var adapter = quest.VirtualMachineAdapter;
        return new QuestOut(quest.FormKey.ToString(), quest.EditorID, quest.Name?.String, quest.FormKey.ModKey.FileName.String,
            quest.Flags.ToString(), quest.Priority, quest.Type.ToString(),
            adapter?.Scripts.Select(s => s.Name).ToList() ?? [],
            Conditions(order, quest.DialogConditions),
            quest.Stages.Select(s => new StageOut(s.Index, s.Flags.ToString(),
                s.LogEntries.Select(e => e.Entry?.String).OfType<string>().ToList())).ToList(),
            quest.Objectives.Select(o => new ObjectiveOut(o.Index, o.DisplayText?.String)).ToList(),
            quest.Aliases.Select(a => new AliasOut(
                a.ID, a.Name, a.Type.ToString(), a.Flags?.ToString(), order.Ref(a.ForcedReference), order.Ref(a.UniqueActor),
                a.Factions.Select(f => order.Ref(f)).OfType<FormRef>().ToList(),
                adapter?.Aliases.Where(x => x.Property.Alias == a.ID).SelectMany(x => x.Scripts).Select(s => s.Name).ToList() ?? [],
                Conditions(order, a.Conditions))).ToList());
    }

    // ------------------------------------------------------------------ checks
    /// <summary>Facts of docs/FIXES.md the images will show: if one fails, the data is not what the images describe.</summary>
    private static string Check(FormKeys d, ISkyrimModGetter patch, List<CellOut> cells, List<TopicOut> topics, List<NpcOut> npcs,
        CountDeathOut countDeath)
    {
        var failures = new List<string>();
        void Expect(bool ok, string what)
        {
            if (!ok)
            {
                failures.Add(what);
            }
        }

        var info = topics.SelectMany(t => t.Infos).SingleOrDefault(i => i.FormKey == d.GuardWaitInfo.ToString());
        string? RaceTested(IEnumerable<ConditionOut>? cs) => cs?.Where(c => c.Function == "GetIsRace")
            .Select(c => (c.Parameters.GetValueOrDefault("race") as FormRef)?.FormKey).SingleOrDefault();
        Expect(RaceTested(info?.Conditions) == d.HostileGiantRace.ToString(), "INFO 1A1B17 tests the hostile giant race 24E567");
        Expect(RaceTested(info?.PatchedConditions) == d.FriendlyGiantRace.ToString(), "patched INFO 1A1B17 tests the friendly race 1B0E76");

        var refs = cells.SelectMany(c => c.Refs).ToList();
        var marker = d.CountDeathMarker.ToString();
        var parentedBefore = refs.Where(r => r.EnableParent?.Reference?.FormKey == marker).ToList();
        var gained = refs.Where(r => r.EnableParent?.Reference?.FormKey != marker
            && r.Patched?.EnableParent?.Reference?.FormKey == marker).Select(r => r.FormKey).Order(StringComparer.Ordinal).ToList();
        Expect(gained.SequenceEqual(d.Orphans.Select(k => k.ToString()).Order(StringComparer.Ordinal)),
            $"the patch gives the Count's-death enable parent to the 5 orphans (got {string.Join(", ", gained)})");
        var hostileActors = parentedBefore.Count(r => r.Record == "ACHR" && r.EnableParent!.Opposite);
        Expect(countDeath.Actors == 85, $"85 actors disappear with the Count (opposite enable parent 299D46), got {countDeath.Actors}");

        var organ = refs.SingleOrDefault(r => r.FormKey == d.OrganRef.ToString());
        Expect(organ is { Persistent: false, Patched.Persistent: true }, "organ 407C1C is temporary before the patch, persistent after");

        var newRecords = patch.EnumerateMajorRecords().Where(r => r.FormKey.ModKey == patch.ModKey).ToList();
        var overrides = patch.EnumerateMajorRecords().Count(r => r.FormKey.ModKey != patch.ModKey);
        Expect(newRecords.Count == 1 && newRecords[0].EditorID == "DCF_MaintenanceQuest", "the patch adds one record, DCF_MaintenanceQuest");

        // The 18 residents: HO20_CastleWorker01 (Norman) .. 18. Familiars and guards share their faction, not their role.
        var residents = npcs.Where(n => n.EditorId?.StartsWith("HO20_CastleWorker", StringComparison.Ordinal) == true
            && n.Factions.Any(f => f.Faction.FormKey == d.CastleWorkerFaction.ToString())).ToList();
        int InPlayerFaction(Func<NpcOut, IEnumerable<FactionRank>> factions) =>
            residents.Count(n => factions(n).Any(f => f.Faction.FormKey == PlayerFaction.ToString()));
        var residentsBefore = InPlayerFaction(n => n.Factions);
        var residentsAfter = InPlayerFaction(n => n.Patched?.Factions ?? n.Factions);
        Expect(residents.Count == 18 && residentsBefore == 17 && residentsAfter == 18,
            $"18 residents, 17 in PlayerFaction before, 18 after (got {residents.Count}, {residentsBefore}, {residentsAfter})");

        if (failures.Count > 0)
        {
            throw new ExportCheckException("castle: the data contradicts docs/FIXES.md:\n  - " + string.Join("\n  - ", failures));
        }
        return $"checks: INFO 1A1B17 race {d.HostileGiantRace} -> {d.FriendlyGiantRace}; HO20_CountDeathMarker parents "
            + $"{countDeath.Actors} actors in the plugin ({hostileActors} in its interior cells), +{gained.Count} with the patch; "
            + "organ made persistent; "
            + $"patch: {overrides} overrides + 1 new record; residents in PlayerFaction {residentsBefore} -> {residentsAfter}";
    }

    private sealed class FormKeys(ModKey dracula)
    {
        private FormKey D(uint id) => new(dracula, id);

        public FormKey CastleWorkerFaction => D(0x299D44);
        public FormKey CastleFaction => D(0x125227);
        public FormKey BoneGuardSummon => D(0x065BBB);
        public FormKey GuardWaitInfo => D(0x1A1B17);
        public FormKey HostileGiantRace => D(0x24E567);
        public FormKey FriendlyGiantRace => D(0x1B0E76);
        public FormKey CountDeathMarker => D(0x299D46);
        public FormKey OrganRef => D(0x407C1C);
        public IEnumerable<FormKey> Orphans => [D(0x271D54), D(0x271D5C), D(0x06B9E6), D(0x18858A), D(0x18858B)];
    }

    // ------------------------------------------------------------------ JSON shapes
    private sealed record CellOut(string FormKey, string? EditorId, string? Name, string Flags, FormRef? Location, FormRef? Owner,
        FormRef? Music, List<RefOut> Refs);

    private sealed record RefOut(string FormKey, string? EditorId, string Record, FormRef? Base, double[]? Position,
        double[]? Rotation, double Scale, BoundsOut? Bounds, bool InitiallyDisabled, bool Persistent, EnableParent? EnableParent,
        List<string> Scripts, ActorOut? Actor, RefState? Patched);

    private sealed record RefState(bool InitiallyDisabled, bool Persistent, EnableParent? EnableParent);

    private sealed record BoundsOut(int[] Min, int[] Max);

    private sealed record ActorOut(string? Aggression, List<FactionRank> Factions, FormRef? Template, string? TemplateFlags,
        List<FormRef>? Leveled);

    private sealed record FactionRank(FormRef Faction, int Rank);

    private sealed record TopicOut(string FormKey, string? EditorId, FormRef? Quest, FormRef? Branch, string Category,
        string Subtype, string? Text, double Priority, List<InfoOut> Infos);

    private sealed record InfoOut(string FormKey, string? EditorId, string Flags, string? Prompt, List<LineOut> Responses,
        List<ConditionOut> Conditions, string? Script, FormRef? SharedInfo, List<ConditionOut>? PatchedConditions);

    private sealed record LineOut(int Number, string? Text, string Emotion, int EmotionValue);

    private sealed record ConditionOut(string Function, string RunOn, FormRef? Reference,
        SortedDictionary<string, object?> Parameters, string Operator, object? Value, string Flags);

    private sealed record NpcOut(string FormKey, string? EditorId, string? Name, string Type, FormRef? Race, string? Aggression,
        string? Confidence, FormRef? Template, string? TemplateFlags, List<FactionRank> Factions, List<FormRef>? Entries,
        NpcState? Patched);

    private sealed record CountDeathOut(FormRef? Marker, int Actors, int Objects, int SameState);

    private sealed record NpcState(List<FactionRank> Factions, string Aggression, string TemplateFlags);

    private sealed record FactionOut(string FormKey, string? EditorId, string? Name, string Flags, List<RelationOut> Relations,
        List<RelationOut>? PatchedRelations);

    private sealed record RelationOut(FormRef? Target, string Reaction, int Modifier);

    private sealed record QuestOut(string FormKey, string? EditorId, string? Name, string Plugin, string Flags, int Priority,
        string Type, List<string> Scripts, List<ConditionOut> DialogueConditions, List<StageOut> Stages,
        List<ObjectiveOut> Objectives, List<AliasOut> Aliases);

    private sealed record StageOut(int Index, string Flags, List<string> LogEntries);

    private sealed record ObjectiveOut(int Index, string? Text);

    private sealed record MessageOut(string FormKey, string? EditorId, string? Title, string? Text, List<string> Buttons,
        FormRef? Quest);

    private sealed record AliasOut(uint Id, string? Name, string Type, string? Flags, FormRef? ForcedReference,
        FormRef? UniqueActor, List<FormRef> Factions, List<string> Scripts, List<ConditionOut> Conditions);
}
