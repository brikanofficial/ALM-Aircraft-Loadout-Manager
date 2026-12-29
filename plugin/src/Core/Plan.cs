#nullable disable
using System.Globalization;

namespace Alm.Core
{
    /// What has to exist in the aircraft's in-memory ini for one custom loadout. Everything is under plugin-owned
    /// names: sections "WeaponSystem<k><ALM3_...>" and keys "<ALM3_...>..." - no stock key or section is changed.
    public sealed class Plan
    {
        public string Name = "";
        public List<string> Errors = new List<string>();
        /// Picks left out because research withdrew them (the store is never written; the caller logs them)
        public List<string> Dropped = new List<string>();
        /// whole sections to create (loadout sections of hardpoint systems)
        public Dictionary<string, Dictionary<string, string>> Sections = new Dictionary<string, Dictionary<string, string>>(StringComparer.Ordinal);
        /// plugin-named keys added to stock sections ([WeaponSystem<k>] position groups, [WeaponSystems] sensor list)
        public List<(string Section, string Key, string Value)> Keys = new List<(string, string, string)>();
        /// stock loadout sections of non-hardpoint systems to copy under the custom name
        public List<(string From, string To)> Copies = new List<(string, string)>();
        public bool Ok => Errors.Count == 0;

        /// in-memory rack containers the sections use (registered by the game side before the sections go in)
        public List<ContainerSpec> Containers = new List<ContainerSpec>();
        /// sub-models the custom loadout hides (also written as SubModelsToHide)
        public List<string> Hide = new List<string>();
        /// Split parts -> the stations whose island shows (empty: no split part, or exactly the base stock loadout)
        public Dictionary<string, HashSet<string>> SplitShown = new Dictionary<string, HashSet<string>>(StringComparer.Ordinal);

        /// The revision from which a sheet's part rules are complete (FORMAT 2 revision 4: every optional sub-model has
        /// `default` + `shown_when` / `hidden_when`). Older sheets only fall back on the base stock loadout's list.
        public const int PartRulesRevision = 4;

        /// Optional sub-models (pylons, racks, rails, adapters) the custom loadout hides. Verified in the 261130 decompile:
        /// the game only ever HIDES parts - `[WeaponSystems] <loadout>_SubModelsToHide`, `SubModelsToHide` of each hardpoint
        /// system's loadout section `[WeaponSystem<k><loadout>(_<nation>)]` (kept hidden through damage states), the base
        /// `[WeaponSystem<k>]` (every loadout) and `[Cargo_<loadout>]`; stores, containers and launchers never show or hide
        /// airframe parts. So the full list goes into one loadout section.
        ///  - picks exactly a stock loadout's (and buoys as it has them): that loadout's own list;
        ///  - revision >= 4: a part with conditions is hidden when its rule says so (shown_when holds = shown; else
        ///    hidden_when holds = hidden; else "preset" = as the base loadout; else its default) - the generator's own evaluation, which it
        ///    validates against every stock loadout; a part without a rule keeps the base loadout's choice;
        ///  - revision 3 (fallback): the base loadout's list, minus every part a rule ties to a station that now carries a
        ///    store (old `show_with`, or a `shown_when` condition that holds) - a store never hangs from a hidden pylon.
        public static List<string> HideList(Sheet sheet, LoadoutDef def, StockPreset basePreset, Dictionary<string, PartPick> loaded)
        {
            var baseHide = basePreset?.Hide ?? new List<string>();
            if (basePreset != null && Editor.SamePicks(sheet, def, basePreset) && SameBuoys(sheet, def, basePreset))
            {
                var same = new List<string>(baseHide);
                // A pod that is a part store shows only while it is picked - also in an unchanged copy of a stock loadout that
                // shows the pod beside the store on its own station (Su-27 Default: the wingtip ECM pods together with the R-73)
                if (sheet.PartStores != null)
                    foreach (var p in sheet.Parts)
                        if (p.IsPartStoreRule && p.HiddenFor(loaded, baseHide) && !same.Contains(p.Name)) same.Add(p.Name);
                // 2026-12-21 (FORMAT.md 3p): a count that hangs on a rack of ALM's choice instead of the airframe's own rack part
                // (AV-8B+: the base game TER) names that part in its parts_hide - hidden here too, or the copy would show both racks
                foreach (var kv in loaded)
                {
                    if (kv.Value?.Hide == null) continue;
                    foreach (var name in kv.Value.Hide)
                    {
                        if (same.Contains(name)) continue;
                        var p = sheet.Parts.Find(x => x.Name == name);
                        if (p != null && !NeededByOthers(sheet, p, loaded, baseHide)) same.Add(name);
                    }
                }
                return same;
            }
            var presetHide = basePreset?.Hide;   // null = no base stock loadout: a "preset" part takes its default
            var hide = new List<string>();
            var ruled = new HashSet<string>(StringComparer.Ordinal);
            foreach (var p in sheet.Parts)
            {
                ruled.Add(p.Name);
                bool hidden;
                if (sheet.Revision >= PartRulesRevision && p.HasConditions) hidden = p.HiddenFor(loaded, presetHide);
                else
                {
                    bool carries = p.ShowWith.Exists(loaded.ContainsKey) || p.ShownWhen.Exists(c => c.Holds(loaded));
                    hidden = baseHide.Contains(p.Name) && !carries;
                }
                if (hidden && !hide.Contains(p.Name)) hide.Add(p.Name);
            }
            foreach (var n in baseHide) if (!ruled.Contains(n) && !hide.Contains(n)) hide.Add(n);
            // An ALM rack replaces the carriage its parts_option's stock option shows (the model's MER / BRU-55 / launcher): those
            // parts are hidden unless another station's pick shows them on its own.
            // "On its own" = a pick that actually needs the part. Every pick that lists the part in its own hide list is
            // left out, not only this one: two ALM racks that replace the same carriage (B-52D I-beam halves W2S1 + W2S2 both hide the
            // stock MERs, and each half's parts_option is the stock MER option) do not keep it visible for each other.
            foreach (var kv in loaded)
            {
                if (kv.Value?.Hide == null) continue;
                foreach (var name in kv.Value.Hide)
                {
                    if (hide.Contains(name)) continue;
                    var p = sheet.Parts.Find(x => x.Name == name);
                    if (p == null) continue;   // not a part: e.g. "<part>:beam" (SplitRules.Shown hides that half's beam; the pick still needs the part)
                    if (!NeededByOthers(sheet, p, loaded, presetHide)) hide.Add(name);
                }
            }
            return hide;
        }

        /// Does a pick that does NOT hide `p` itself (no ALM rack of its own replacing it) show it? The picks whose
        /// PartsHide list `p` are left out of the evaluation, so ALM racks that all replace one carriage leave it hidden.
        public static bool NeededByOthers(Sheet sheet, PartRule p, Dictionary<string, PartPick> loaded, List<string> presetHide)
        {
            var needers = new Dictionary<string, PartPick>(StringComparer.Ordinal);
            foreach (var x in loaded)
                if (x.Value?.Hide == null || !x.Value.Hide.Contains(p.Name)) needers[x.Key] = x.Value;
            return sheet.Revision >= PartRulesRevision && p.HasConditions ? !p.HiddenFor(needers, presetHide) : p.ShowWith.Exists(needers.ContainsKey);
        }

        /// Pooled buoys: loaded or not, as in the stock loadout (the counts do not change which parts show).
        static bool SameBuoys(Sheet sheet, LoadoutDef def, StockPreset p)
        {
            if (!sheet.Buoys.HasPool) return true;
            bool stock = false;
            foreach (var kv in p.Picks) { var st = sheet.Find(kv.Key); if (st != null && st.IsBuoy && kv.Value != "empty") stock = true; }
            return stock == BuoyPool.Total(def.Buoys) > 0;
        }

        /// Replacement stores the running game does not have that the plan loads as the original they stand in for (UseInstalled), in
        /// plan order; the caller logs them
        public List<(string Store, string Original)> Fallbacks = new List<(string, string)>();

        /// Brikan 2026-12-13: a sheet store the running game does not have that stands in for an original it has (`substituted_from`,
        /// Sheet.InstalledName) is written as that original - in every station value (picks, companions, buoys; the '|' tail kept) and in
        /// every in-memory rack (its base, its round and the single store it falls back to; the rack is named after what it now holds).
        /// A store the game has, or with no installed original, stays. Build runs it last: Game/BaseCopies then sees the originals.
        public void UseInstalled(Sheet sheet, Func<string, bool> has)
        {
            string To(string store)
            {
                string to = sheet.InstalledName(store, has);
                if (string.Equals(to, store, StringComparison.OrdinalIgnoreCase)) return null;
                if (!Fallbacks.Exists(x => string.Equals(x.Store, store, StringComparison.OrdinalIgnoreCase))) Fallbacks.Add((store, to));
                return to;
            }
            var racks = new Dictionary<string, string>(StringComparer.Ordinal);   // in-memory rack renamed: old name -> new
            foreach (var c in Containers)
            {
                string single = c.Fallback.Split('|')[0], fb = To(single), b = To(c.Base), round = To(c.Round);
                if (fb != null) c.Fallback = fb + c.Fallback.Substring(single.Length);
                if (b == null && round == null) continue;
                string old = c.Name;
                c.Base = b ?? c.Base; c.Round = round ?? c.Round;
                c.Name = c.MakeName();
                racks[old] = c.Name;
            }
            if (racks.Count > 0) Containers = Containers.GroupBy(c => c.Name).Select(g => g.First()).ToList();   // two racks that now hold the same
            RenameStationStores(s => racks.TryGetValue(s, out var n) ? n : To(s));
        }

        /// Station values ("store" or "store|group key") of the plan's sections whose store `rename` maps to another name: the
        /// store part is replaced, the '|' tail kept (Game/BaseCopies). `rename` returns null to keep a store. -> how many changed.
        public int RenameStationStores(Func<string, string> rename)
        {
            int n = 0;
            foreach (var sec in Sections.Values)
                foreach (var k in sec.Keys.ToList())
                {
                    if (!k.StartsWith("Station", StringComparison.Ordinal)) continue;
                    string v = sec[k]; int bar = v.IndexOf('|');
                    string store = bar < 0 ? v : v.Substring(0, bar);
                    string to = store.Length == 0 ? null : rename(store);
                    if (to == null || string.Equals(to, store, StringComparison.Ordinal)) continue;
                    sec[k] = to + (bar < 0 ? "" : v.Substring(bar));
                    n++;
                }
            return n;
        }

        public static Plan Build(Sheet sheet, LoadoutDef def, int year, IList<BuoyAnchor> extraAnchors = null)
        {
            var plan = new Plan { Name = def.Name };
            string name = plan.Name;
            var basePreset = sheet.FindPreset(def.BasePreset);
            var hardpoints = new SortedSet<int>();
            foreach (var st in sheet.Stations) foreach (var m in st.Members) if (m.System > 0) hardpoints.Add(m.System);
            foreach (var st in sheet.Stations) foreach (var o in st.Options) if (o.System > 0) hardpoints.Add(o.System);
            foreach (var a in sheet.Buoys.Stations) hardpoints.Add(a.System);

            Dictionary<string, string> Sec(int system)
            {
                string s = "WeaponSystem" + system.ToString(CultureInfo.InvariantCulture) + name;
                if (!plan.Sections.TryGetValue(s, out var d)) plan.Sections[s] = d = new Dictionary<string, string>(StringComparer.Ordinal);
                hardpoints.Add(system);
                return d;
            }

            var shared = new List<Companion>();
            var loaded = new Dictionary<string, PartPick>(StringComparer.Ordinal);   // station id -> what it carries (null = pooled buoys)
            var usedStations = new HashSet<(int, int)>();
            var pickedParts = new List<Option>();   // the part stores the loadout carries
            foreach (var kv in def.Picks)
            {
                var st = sheet.Find(kv.Key);
                if (st == null) { plan.Errors.Add("Unknown station: " + kv.Key); continue; }
                if (st.IsBuoy && sheet.Buoys.HasPool) continue;   // buoys go through the pool
                var r = Picking.Resolve(sheet, st, kv.Value, year);
                string wd = r.IsEmpty ? null : Picking.WithdrawnReason(r);
                if (wd != null) { plan.Dropped.Add(kv.Key + " " + kv.Value + ": " + wd); continue; }
                if (r.IsEmpty)
                {
                    if (r.Why != null) plan.Errors.Add("Unknown option on " + kv.Key + ": " + kv.Value + " (" + r.Why + ")");
                    continue;
                }
                if (r.Entry != null && r.Why != null && r.Why.StartsWith("x", StringComparison.Ordinal)) { plan.Errors.Add(st.Name + ": " + r.Why); continue; }
                if (!r.Carries) continue;   // nothing carried in this year: the game would leave it empty too
                if (r.PartStore != null) { loaded[st.Id] = r.Part; pickedParts.Add(r.PartStore); continue; }   // loaded for the part rules, no station line
                if (!usedStations.Add((r.System, r.GameStation))) { plan.Errors.Add("Two stores on game station " + r.System + "." + r.GameStation); continue; }
                string value = r.Value;
                if (r.Group != null)
                {
                    // in-memory position group (FORMAT 3c): plugin key in the base section, like the buoy groups
                    string key = name + "_G" + r.System.ToString(CultureInfo.InvariantCulture) + "_" + r.GameStation.ToString(CultureInfo.InvariantCulture);
                    string main = "WeaponSystem" + r.System.ToString(CultureInfo.InvariantCulture);
                    plan.Keys.Add((main, key + "Positions", string.Join("|", r.Group.Positions.Select(BuoyPool.V))));
                    if (r.Group.Rotations.Count > 0) plan.Keys.Add((main, key + "Rotations", string.Join("|", r.Group.Rotations.Select(BuoyPool.V))));
                    if (r.Group.Offset.Any(x => Math.Abs(x) > 1e-9)) plan.Keys.Add((main, key + "Offset", BuoyPool.V(r.Group.Offset)));
                    value = value.Replace("{G}", key);
                }
                if (r.Container != null && !plan.Containers.Exists(c => c.Name == r.Container.Name)) plan.Containers.Add(r.Container);
                Sec(r.System)["Station" + r.GameStation.ToString(CultureInfo.InvariantCulture)] = value;
                if (r.Companion != null)   // e.g. the rack shell at the pylon point while the pods hang at its shoulders
                {
                    bool there = r.Companion.Shared && shared.Exists(r.Companion.Same);   // the launcher another of its stores already brought
                    if (r.Companion.Shared) shared.Add(r.Companion);
                    if (!usedStations.Add((r.Companion.System, r.Companion.Station)) && !there) { plan.Errors.Add("Two stores on game station " + r.Companion.System + "." + r.Companion.Station); continue; }
                    Sec(r.Companion.System)["Station" + r.Companion.Station.ToString(CultureInfo.InvariantCulture)] = r.Companion.Value;
                }
                loaded[st.Id] = r.Part;
            }

            if (sheet.Buoys.HasPool && BuoyPool.Total(def.Buoys) > 0)
            {
                var anchors = new List<BuoyAnchor>(sheet.Buoys.Stations);
                if (extraAnchors != null) anchors.AddRange(BuoyPool.FreeExtras(sheet, def.Picks, extraAnchors));
                var deal = BuoyPool.Deal(sheet.Buoys.Pool, def.Buoys, anchors);
                if (deal.Error != null) plan.Errors.Add(deal.Error);
                for (int i = 0; i < deal.Assignments.Count; i++)
                {
                    var a = deal.Assignments[i];
                    string key = name + "_B" + (i + 1).ToString(CultureInfo.InvariantCulture);
                    string main = "WeaponSystem" + a.Anchor.System.ToString(CultureInfo.InvariantCulture);
                    plan.Keys.Add((main, key + "Positions", a.Positions));
                    plan.Keys.Add((main, key + "Rotations", a.Rotations));
                    Sec(a.Anchor.System)["Station" + a.Anchor.Station.ToString(CultureInfo.InvariantCulture)] = a.Store + "|" + key;
                    usedStations.Add((a.Anchor.System, a.Anchor.Station));
                    if (a.Anchor.Id.Length > 0) loaded[a.Anchor.Id] = null;
                }
            }

            // keys of the stock loadout that act on the whole aircraft come from the loadout the player started from
            string ready = "30", cool = "30";
            if (basePreset != null)
            {
                foreach (var x in basePreset.Extras)
                {
                    if (x.Key == "ReadyUpTime") { ready = x.Value; continue; }
                    if (x.Key == "CoolDownTime") { cool = x.Value; continue; }
                    // 2.0.3: with sweep data the stores decide how far the wings sweep (WingSweep, SweepHold), not a lock the
                    // loadout started from had for stores it may no longer carry
                    if (x.Key == "LockWingSweep" && sheet.WingSweep != null) continue;
                    if (sheet.PartStores != null && x.Key == "AdditionalMass") continue;   // written once below, from the picked part stores
                    if (hardpoints.Contains(x.System)) Sec(x.System)[x.Key] = x.Value;
                }
                foreach (var o in basePreset.OtherSystems)
                    if (!hardpoints.Contains(o.System)) plan.Copies.Add((o.Section, "WeaponSystem" + o.System.ToString(CultureInfo.InvariantCulture) + name));
                if (sheet.PartStores == null && sheet.PartSensors.Count == 0 && basePreset.SensorsToRemove.Length > 0) plan.Keys.Add(("WeaponSystems", name + "_SensorsToRemove", basePreset.SensorsToRemove));
            }
            if (sheet.PartStores != null)   // the sensors of the pods that are not carried go, the mass of those that are comes
            {
                double extra = PartStores.AdditionalMass(sheet, pickedParts);
                if (extra > 0) Sec(sheet.PartStores.MassSystem)["AdditionalMass"] = extra.ToString("0.###", CultureInfo.InvariantCulture);
            }
            // every hardpoint system gets a section: without one the game reads the base section as a launcher
            foreach (int k in hardpoints.ToList()) { var d = Sec(k); d["ReadyUpTime"] = ready; d["CoolDownTime"] = cool; }

            // Pooled buoys on board: every stock buoy station counts as loaded for the part rules, as in the stock
            // loadouts the rules were derived from (all buoy-station conditions in the sheets are "any store").
            if (sheet.Buoys.HasPool && BuoyPool.Total(def.Buoys) > 0)
                foreach (var a in sheet.Buoys.Stations) if (a.Id.Length > 0) loaded[a.Id] = null;
            plan.Hide = HideList(sheet, def, basePreset, loaded);
            plan.SplitShown = SplitRules.Shown(sheet, def, basePreset, loaded);
            if (sheet.PartStores != null || sheet.PartSensors.Count > 0)   // a sensor that sits in a pod goes with its pod
            {
                string sensors = PartStores.SensorsToRemove(sheet, basePreset?.SensorsToRemove, pickedParts, plan.Hide);
                if (sensors.Length > 0) plan.Keys.Add(("WeaponSystems", name + "_SensorsToRemove", sensors));
            }
            var hide = plan.Hide;
            if (hide.Count > 0 && hardpoints.Count > 0) Sec(hardpoints.Min)["SubModelsToHide"] = string.Join(",", hide);
            plan.UseInstalled(sheet, Rules.Has);   // a replacement the running game lacks loads the original it stands in for
            return plan;
        }
    }
}
