#nullable disable
namespace Alm.Core
{
    public sealed partial class Editor
    {
        // ---------------------------------------------------------------- close-up

        /// The count a pick of the family would load on this station: the highest allowed count no neighbor blocks
        /// (BestCount, default version); a family without a count table: its stock option with the most stores no neighbor blocks.
        public int DefaultCount(Station st, StationFamily f)
        {
            if (f.OfferedCounts.Any())
            {
                int n = BestCount(st, f, DefaultVersion(st, f));
                if (n > 0) return n;
            }
            var op = BestStockOption(st, f);
            if (op != null) return Math.Max(1, op.FamilyCount > 0 ? op.FamilyCount : op.Count);
            return f.OfferedCounts.DefaultIfEmpty(1).First();
        }

        /// Loads one version of a family on a station (close-up): the same family keeps its count and arrangement; another family
        /// starts at the highest allowed count no neighbor blocks (BestCount for exactly this version, so a version over
        /// the pylon's limit at a count starts lower), else from its stock arrangement, then takes the version. Mirror and auto-clear as
        /// with any pick.
        public PickResult PickStore(string stationId, string family, string store)
        {
            var st = Sheet.Find(stationId); var f = st?.FindFamily(family);
            if (st == null || f == null) return PickResult.Refuse("Unknown station or store.");
            var cur = Resolved(st);
            if (cur.Carries && cur.Fam == f)
            {
                // A stock option of the family - a preset's TER / MER - whose count the count table hangs on ALM's
                // own rack is picked again through the count table, so the first pick loads (and names) what choosing that count again
                // loads: the Chilean Mirage 5's Default has the base-game TER x3 on W1S3 / W1S4, the count table the RPK-10 x3
                string again = cur.Stock != null ? AlmRackRepick(st, f, store, cur) : null;
                if (again != null)
                {
                    var ra = Pick(stationId, again);
                    if (ra.Ok) return ra;
                }
                return SetVersion(stationId, store);
            }
            if (f.OfferedCounts.Any() && f.Versions.Exists(v => string.Equals(v, store, StringComparison.OrdinalIgnoreCase)))
            {
                var best = BestCountOption(st, f, store);
                if (best != null)
                {
                    var rb = Pick(stationId, CodeFor(st, best.Fam, store, best.Count));
                    if (rb.Ok) return rb;
                }
            }
            var keep = new Dictionary<string, string>(Picks, StringComparer.Ordinal);
            var r = SetFamily(stationId, family);
            if (!r.Ok || string.Equals(Resolved(st).Version, store, StringComparison.OrdinalIgnoreCase)) return r;
            var r2 = SetVersion(stationId, store);
            if (!r2.Ok)
            {
                // A refused version step undoes the family step - a refused pick changes nothing (as Pick promises)
                foreach (var kv in keep) Picks[kv.Key] = kv.Value;
                return r2;
            }
            r2.Targets.InsertRange(0, r.Targets.Where(id => !r2.Targets.Contains(id)).ToList());   // both steps aim at them
            r2.Cleared.InsertRange(0, r.Cleared); r2.Turned.InsertRange(0, r.Turned); r2.Changed.InsertRange(0, r.Changed);
            if (r.Message.Length > 0) r2.Message = (r.Message + " " + r2.Message).Trim();
            return r2;
        }

        /// The pick that loads `store` with the count table's arrangement for the count of the station's stock
        /// option (cur), when that arrangement is one of ALM's own racks (RPK-10, MBD3-U6-68, MER-5E, BRU-3A/A ...) and draws something
        /// else than the stock option (the base-game TER / MER of a preset); null = keep the stock option (the count table has no such
        /// count, it is not allowed now, or its arrangement is the stock option itself or places the same).
        public string AlmRackRepick(Station st, StationFamily f, string store, Resolved cur)
        {
            if (st == null || f == null || cur == null || cur.Stock == null || cur.Count < 1) return null;
            var o = CountOptions(st, f, store).Find(x => x.Count == cur.Count);
            if (o == null || o.Why != null || !IsAlmRack(o.Fam.Entry(cur.Count))) return null;
            string code = CodeFor(st, o.Fam, store, cur.Count);
            if (code == cur.Stock.Id) return null;
            var r = Resolved(st, code);
            return r.Why != null || !r.Carries || string.Equals(r.Value, cur.Value, StringComparison.OrdinalIgnoreCase) ? null : code;
        }

        /// A count entry on one of ALM's own containers (payload ammunition alm_rk_* racks, alm_pyl_* pylons, alm_ter_* ...).
        public static bool IsAlmRack(CountEntry e) => e != null && e.IsContainer && e.Container.StartsWith("alm_", StringComparison.OrdinalIgnoreCase);

        // ---------------------------------------------------------------- hover preview

        /// An independent copy of the editing state (picks, bay lines, buoys, switches) on the same sheet: whatever is done to the
        /// copy leaves this editor untouched.
        public Editor Copy()
        {
            var e = new Editor(Sheet)
            {
                Year = Year, Unrestricted = Unrestricted, Nation = Nation, EnforceNations = EnforceNations, ShowOtherNations = ShowOtherNations, BlockOnLowConfidence = BlockOnLowConfidence, BasePreset = BasePreset,
                FuelPct = FuelPct, MaxBuoyTypes = MaxBuoyTypes, Mirror = Mirror, Launch = Launch, VtolType = VtolType, VtolMode = VtolMode,
                VtolFuelFactor = VtolFuelFactor, DeckVerticalSpots = DeckVerticalSpots, DeckRefusal = DeckRefusal,
                StoreOrigin = StoreOrigin, StoreGameNames = StoreGameNames, HideModDuplicates = HideModDuplicates, Names = Names,
            };
            e.Picks.Clear();
            foreach (var kv in Picks) e.Picks[kv.Key] = kv.Value;
            foreach (var b in Buoys) e.Buoys.Add(b.Clone());
            return e;
        }

        /// The loaded stations a click would empty or change as a SIDE EFFECT, in sheet order: a dry run of the click's own pick
        /// path on a copy of the editor, diffed against the current picks - so blocking clears (Picking.Clears with the sheet's
        /// stock-pair exemptions), the other stations of a merged square (F-14 L2/3) and the mirror pick's own clears come out
        /// exactly as the click does them. Not counted: the stations the pick aims at (PickResult.Targets: the station, and the
        /// mirror station when it takes the mirrored pick - their store is simply replaced). A refused pick changes nothing.
        public List<string> SideClears(Func<Editor, PickResult> click) => SideClears(click, out _);

        List<string> SideClears(Func<Editor, PickResult> click, out PickResult res)
        {
            var l = new List<string>();
            res = new PickResult();
            if (click == null) return l;
            var copy = Copy();
            res = click(copy) ?? new PickResult();
            foreach (var st in Sheet.Stations)
            {
                if (!Picks.TryGetValue(st.Id, out var was) || was == "empty" || res.Targets.Contains(st.Id)) continue;
                if (!copy.Picks.TryGetValue(st.Id, out var now) || Picking.Plain(now) != Picking.Plain(was) && !res.Turned.Contains(st.Id)) l.Add(st.Id);   // pylon <-> adapter / twin rail is no clear
            }
            return l;
        }

        // ---------------------------------------------------------------- preemptive blocking

        /// The loaded stations that block a pick: the ones its click would clear as a side effect - SideClears, so exactly
        /// what the click does (blocking clears, the mirror pick's own clears while Mirror is on, bay clashes of the internal stores
        /// "+") - without the other stations of a merged square the pick aims at (F-14 "L2/3": a store on L3 replaces the square's
        /// store on L2, as on any single square). Not empty = the choice is drawn crossed out and a single click only says why; a
        /// double-click picks it all the same, clearing them through the normal pick path. A refused pick
        /// changes nothing, so it is never blocked.
        public List<string> PickBlockers(Func<Editor, PickResult> click)
        {
            var l = SideClears(click, out var res);
            if (l.Count == 0) return l;
            var own = new HashSet<string>(StringComparer.Ordinal);
            foreach (var t in res.Targets) foreach (var m in Layout.MergeSet(t)) own.Add(m);
            // The clicked station's own side first ("Blocked by Right 1 (AIM-7M), Left 1 (AIM-7M)" for R2), then sheet order
            string side = res.Targets.Count > 0 ? Sheet.Find(res.Targets[0])?.Side ?? "" : "";
            return l.Where(id => !own.Contains(id)).OrderBy(id => side.Length > 0 && Sheet.Find(id)?.Side == side ? 0 : 1).ToList();
        }

        /// The blockers as the status line names them: "Left 3 (AIM-9M)" (station name and the store loaded there), an internal-stores
        /// position by its short name ("B3 (LS-6 250)"), a rocket pod's tubes once as "rocket pod LP (FFAR)". store = the store's
        /// short name (default: the sheet's label).
        public List<string> BlockerNames(IEnumerable<string> ids, Func<Resolved, string> store = null)
        {
            var r = new List<string>();
            if (ids == null) return r;
            store = store ?? (x => Picking.ShortLabel(Sheet, x));
            foreach (var id in ids)
            {
                var st = Sheet.Find(id);
                var pod = Layout.PodOf(id);
                string who = pod != null ? "rocket pod " + pod.Short : Layout.FindBay(id) is BayPosition bp ? (bp.Short.Length > 0 ? bp.Short : st?.Short ?? id) : st?.Name ?? id;
                var res = st == null ? null : Resolved(st);
                string what = res != null && res.Carries ? store(res) ?? "" : "";
                string text = what.Length > 0 ? who + " (" + what + ")" : who;
                if (!r.Contains(text)) r.Add(text);
            }
            return r;
        }

        // ---------------------------------------------------------------- rocket pods

        /// Tubes of the pod that carry a store.
        public int PodLoaded(RocketPod pod) => pod == null ? 0 : pod.Stations.Count(id => Resolved(Sheet.Find(id)).Carries);

        /// The choice the pod carries (every tube as the choice says), or -1.
        public int PodChoiceIndex(RocketPod pod)
        {
            if (pod == null) return -1;
            for (int i = 0; i < pod.Choices.Count; i++)
                if (pod.Choices[i].Picks.All(kv => Picks.TryGetValue(kv.Key, out var v) && v == kv.Value)) return i;
            return -1;
        }

        /// Fills every tube of the pod with a choice (-1 = empties them); with Mirror on the pod of the other side takes the same
        /// rocket. Picks of other stations that overlap a tube are cleared as with any pick.
        public PickResult SetPod(RocketPod pod, int choice)
        {
            if (pod == null) return PickResult.Refuse("Unknown pod.");
            var res = new PickResult { Ok = true };
            string store = choice >= 0 && choice < pod.Choices.Count ? pod.Choices[choice].Store : null;
            bool mirror = Mirror;
            try
            {
                Mirror = false;
                Fill(pod, choice, res);
                if (mirror)
                {
                    var other = MirrorPod(pod);
                    if (other != null)
                    {
                        int oc = store == null ? -1 : other.Choices.FindIndex(c => string.Equals(c.Store, store, StringComparison.OrdinalIgnoreCase));
                        if (store == null || oc >= 0) Fill(other, oc, res);
                        else res.Message = (res.Message + " " + other.Short + " cannot carry this: loaded on " + pod.Short + " only.").Trim();
                    }
                }
            }
            finally { Mirror = mirror; }
            if (res.Cleared.Count > 0)
                res.Message = (res.Message.Length > 0 ? res.Message + " " : "") + "Cleared " + string.Join(", ", res.Cleared.Distinct().Select(id => Sheet.Find(id)?.Short ?? id)) + " (overlap).";
            return res;
        }

        void Fill(RocketPod pod, int choice, PickResult res)
        {
            foreach (var id in pod.Stations)
            {
                string pick = choice >= 0 && choice < pod.Choices.Count && pod.Choices[choice].Picks.TryGetValue(id, out var o) ? o : "empty";
                var r = Pick(id, pick);
                if (!r.Ok) { res.Ok = false; res.Message = r.Message; continue; }
                res.Changed.AddRange(r.Changed);
                res.Targets.AddRange(r.Targets);
                res.Cleared.AddRange(r.Cleared.Where(c => !pod.Stations.Contains(c)));
            }
        }

        /// The pod on the other side: the one whose main is the mirror of this pod's main, else the only pod on that side.
        public RocketPod MirrorPod(RocketPod pod)
        {
            var main = Sheet.Find(pod.Main);
            var others = Layout.Pods.Where(p => p != pod && p.Side != pod.Side && p.Side != "C" && pod.Side != "C").ToList();
            if (main != null && main.Pair.Length > 0) { var m = others.Find(p => p.Main == main.Pair); if (m != null) return m; }
            return others.Count == 1 ? others[0] : null;
        }

        /// Loads the bay part of a stock preset through the matcher, so it keeps the column rule: each of its
        /// store types in turn gets the largest total up to the stock count that still fits; Message says when that is less or
        /// placed otherwise than stock (stock presets that break the rule: P-3C Recon, CP-140 ASWHunter, CP-107 ASWLongRange).
        public PickResult LoadBayPreset(InternalPreset p)
        {
            if (p == null)
            {
                foreach (var pos in Layout.Bay) if (Picks.ContainsKey(pos.Station)) Picks[pos.Station] = "empty";
                return new PickResult { Ok = true };
            }
            var lines = new List<BayLine>();
            foreach (var kv in p.Picks)
            {
                var st = Sheet.Find(kv.Key);
                if (st == null || Layout.FindBay(st.Id) == null) continue;
                var r = Resolved(st, kv.Value);
                if (!r.Carries || r.Fam == null) continue;
                var l = lines.Find(x => x.Family == r.Fam.Family && string.Equals(x.Version, r.Version, StringComparison.OrdinalIgnoreCase));
                if (l == null) lines.Add(l = new BayLine { Family = r.Fam.Family, Version = r.Version });
                l.Count += Math.Max(1, r.Count);
            }
            foreach (var pos in Layout.Bay) if (Picks.ContainsKey(pos.Station)) Picks[pos.Station] = "empty";   // the matcher sees an empty bay
            var places = BayPlaces(); var real = BayCountsFn(); var fn = PlaceCountsFn(places, real); var v = places.Select(x => x.V).ToList();
            var clash = PlaceClashFn(places, real); var prefer = PreferFn(places, p.Picks);      // stock's own positions first
            var fit = new List<BayLine>(); bool less = false;
            foreach (var l in lines)
            {
                var trial = fit.Select(x => x.Clone()).Append(l.Clone()).ToList();
                int best = 0;
                for (int n = l.Count; n >= 1 && best == 0; n--) { trial[trial.Count - 1].Count = n; if (BayMatch.Allocate(v, trial, fn, 40000, clash, prefer) != null) best = n; }
                if (best < l.Count) less = true;
                if (best > 0) { var k = l.Clone(); k.Count = best; fit.Add(k); }
            }
            var res = SetBayLines(fit, p.Picks);
            bool moved = p.Picks.Any(kv => Layout.FindBay(kv.Key) != null && Picks.TryGetValue(kv.Key, out var now) && now == "empty");
            if (res.Ok && (less || moved)) res.Message = less ? "Loaded as far as the bay allows (one store type per column, its levels load together)."
                                                              : "Loaded with the columns filled together (stock puts some of these on one level only).";
            return res;
        }

        public void LoadBuoyPreset(InternalPreset p)
        {
            Buoys.Clear();
            if (p == null) return;
            foreach (var kv in p.Picks)
            {
                var st = Sheet.Find(kv.Key); var op = st?.Find(kv.Value); var v = Rules.Resolve(op, Year);
                if (op == null || v == null || v.Store.Length == 0 || op.Count <= 0) continue;
                string store = Sheet.Buoys.Canon(v.Store);                  // 2.0.4: a swapped straight copy loads as its producing nation's store
                var slot = Buoys.Find(b => string.Equals(b.Store, store, StringComparison.OrdinalIgnoreCase));
                if (slot != null) slot.Count += op.Count; else Buoys.Add(new BuoySlot { Store = store, Count = op.Count });
            }
        }

        /// Adds (by > 0) or removes buoys of one type in steps (4 in the pop-up), within the pool; a type with no buoys left goes
        /// away. Returns the new count, or -1 when a new type would exceed the types the aircraft can carry at once.
        public int StepBuoys(string store, int by)
        {
            var slot = Buoys.Find(b => string.Equals(b.Store, store, StringComparison.OrdinalIgnoreCase) && b.Count > 0);
            if (slot == null)
            {
                if (by <= 0) return 0;
                if (BuoyPool.Merge(Buoys).Count >= Math.Max(1, MaxBuoyTypes)) return -1;
                Buoys.RemoveAll(b => b.Store.Length == 0 || b.Count <= 0);
                Buoys.Add(slot = new BuoySlot { Store = store, Count = 0 });
            }
            int row = Buoys.IndexOf(slot);
            int n = SetBuoyCount(row, slot.Count + by);
            if (n <= 0) Buoys.Remove(slot);
            return n;
        }

        /// Task-force points of the loadout: rounds x the game's price per round (perRound(store); containers count their rounds).
        public double TaskForcePoints(Func<string, double> perRound)
        {
            double sum = 0;
            foreach (var st in Sheet.PylonStations)
            {
                var r = Resolved(st);
                if (!r.Carries) continue;
                var v = r.Stock != null ? Rules.Resolve(r.Stock, Year) : null;
                string round = r.Version;   // stock container options resolve to their round already
                int n = v != null && v.Rounds > 0 ? v.Rounds : r.Count;
                sum += n * perRound(Sheet.InstalledName(round, Rules.Has));   // the points of what loads (Plan.UseInstalled)
            }
            if (PooledBuoys) foreach (var b in Buoys) if (b.Count > 0 && b.Store.Length > 0) sum += b.Count * perRound(Sheet.InstalledName(b.Store, Rules.Has));
            return sum;
        }
    }
}
