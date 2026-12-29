#nullable disable
namespace Alm.Core
{
    public sealed class PickResult
    {
        public bool Ok; public string Message = "";
        public List<string> Changed = new List<string>();
        /// stations emptied because the new pick overlaps them (named in the status line)
        public List<string> Cleared = new List<string>();
        /// Stations whose one store moved to the pylon's other rail or adapter with this pick (NormalizeCarriage): still loaded, no clear
        public readonly List<string> Turned = new List<string>();
        /// The stations the pick aims at - the station itself and the mirror station that took the mirrored pick (their
        /// store is replaced, not cleared as a side effect; SideClears leaves them out)
        public List<string> Targets = new List<string>();
        public static PickResult Refuse(string why) => new PickResult { Ok = false, Message = why };
    }

    /// How loud a fuel note is - below 80% a plain note, below 60% yellow, below 40% red.
    public enum FuelLevel { None, Note, Yellow, Red }

    /// What a fuel button did (Ok = the fuel was set; Message for the status line, colored by Level).
    public sealed class FuelChange { public bool Ok; public int Pct; public string Message = ""; public FuelLevel Level; }

    /// The loadout being edited for one aircraft type: picks, left/right links, buoy slots, fuel. No game types.
    public sealed partial class Editor
    {
        public readonly Sheet Sheet;
        public int Year = Rules.NoYear;
        public string Nation = "";
        public bool EnforceNations = true;
        /// 2.0.5, the settings page's "Unrestricted mission date": ALM's own year rules are off - a weapon's first and last
        /// service year, a station's fitted-from year, the per-nation years, a sonobuoy's years. What the game itself swaps or
        /// leaves out by year (a DateBased_ table) still follows the mission year: Year stays the real one.
        public bool Unrestricted;
        /// the year ALM's own rules are asked with
        public int RuleYear => Unrestricted ? Rules.NoYear : Year;
        string StockYearReason(Option op) => Unrestricted && op != null && op.DateBased.Length == 0 ? null : Rules.YearReason(op, Year);
        /// Config ShowOtherNationWeapons, default false: false = stores that stock loads only for another nation's squadrons
        /// (the "<nation> only" check against Nation, only while EnforceNations) are not listed at all - bay and buoy Add lists, the
        /// close-up's types / versions, the merged count options; true = listed grayed with "<nation> only".
        public bool ShowOtherNations;
        /// false (default): a limit whose research confidence is low only warns
        public bool BlockOnLowConfidence;
        public string BasePreset = "";
        public int FuelPct = 100;
        public int MaxBuoyTypes;
        public readonly Dictionary<string, string> Picks = new Dictionary<string, string>(StringComparer.Ordinal);
        /// "Mirror left and right" (one switch for the aircraft): a pick goes to the mirror station too
        public bool Mirror = true;
        public readonly List<BuoySlot> Buoys = new List<BuoySlot>();

        // ---------------------------------------------------------------- mod duplicates (ModDuplicates)

        /// The store origin lookup ("" = base game, a mod's name, null = unknown), the game's names and ALM's names this editor
        /// judges mod duplicates with (ModDuplicates); copied from the game side's statics when the editor is made (tests set their own).
        public Func<string, string> StoreOrigin = ModDuplicates.Origin;
        public Func<string, GameName> StoreGameNames = ModDuplicates.GameNames;
        /// config.ini HideModDuplicates (ModDuplicates.Enabled): false = every store is offered; also the switch
        /// for the [Prefer] lines of ALM's names file (PreferredOver)
        public bool HideModDuplicates = ModDuplicates.Enabled;
        /// ALM's names (null = StoreNames.Active), its [Prefer] lines too
        public StoreNames Names;

        readonly Dictionary<string, List<DupPair>> _dups = new Dictionary<string, List<DupPair>>(StringComparer.Ordinal);

        /// The mod-duplicate pairs of a station (ModDuplicates.Pairs), cached per station, nation and switches.
        public List<DupPair> DupPairs(Station st)
        {
            if (st == null) return new List<DupPair>();
            string k = st.Id + "|" + Nation + "|" + EnforceNations + "|" + Unrestricted + "|" + ShowOtherNations + "|" + HideModDuplicates + "|" + (StoreOrigin != null);
            if (!_dups.TryGetValue(k, out var l)) _dups[k] = l = ModDuplicates.Pairs(this, st);
            return l;
        }

        /// The version is a mod's copy of a weapon the base game offers on this station: it is not offered for picking (close-up
        /// lists, a family's default version, the bay Add list); a loaded one still shows. So is a store a [Prefer] line of ALM's
        /// names file ranks below another store this station offers now (PreferredOver; no store origin needed).
        public bool HidesVersion(Station st, string version) =>
            OtherNationsVersion(st, version) || HidesVersion(st, version, 0) || (Names ?? StoreNames.Active).NotOffered(version, Sheet?.Aircraft, st?.Id);   // [NotOffered]: on no station, or not on this one

        /// The version is one the reference research gives other nations alone, on every family of this station that has it: not
        /// listed while ShowOtherNations is off, as HidesFamily leaves out a family stock loads for other nations only.
        bool OtherNationsVersion(Station st, string version)
        {
            if (ShowOtherNations || !EnforceNations || st == null || string.IsNullOrEmpty(version) || string.IsNullOrEmpty(Nation)) return false;
            bool any = false;
            foreach (var f in st.Families)
            {
                if (!HasVersion(f, version)) continue;
                if (!Picking.OtherNationsOnly(f, version, Nation)) return false;
                any = true;
            }
            return any;
        }

        bool HidesVersion(Station st, string version, int depth) =>
            HideModDuplicates && st != null && !string.IsNullOrEmpty(version)
            && (StoreOrigin != null && DupPairs(st).Exists(p => p.Hidden && string.Equals(p.Mod, version, StringComparison.OrdinalIgnoreCase))
                || PreferredOver(st, version, depth) != null || GivesWay(st, version));

        /// 2026-12-24 (AIM-120A/B on the Block III Super Hornets): a preferred store the store check takes off every count of this station
        /// gives way to a store it is preferred to that does fit here: that one is offered, the preferred one is not listed.
        bool GivesWay(Station st, string version)
        {
            if (Fits(st, version)) return false;
            var names = Names ?? StoreNames.Active;
            return st.Families.Any(f => f.Versions.Exists(v => names.Prefers(version, v) && Fits(st, v) && Rules.InstalledReason(v, Sheet) == null));
        }

        /// An offered count of the station takes the store (no counts on the sheet: yes).
        static bool Fits(Station st, string store) =>
            st.Families.Any(f => HasVersion(f, store) && (!f.Counts.Exists(c => c.Offered) || f.Counts.Exists(c => c.Offered && !c.DoesNotFit(store))));

        /// The store [Prefer] lines rank above `version` ("version = preferred"; through other lines too: a = b, b = c
        /// ranks c above a) that hides it on this station - one the close-up lists here and does not hide itself, that can be picked now
        /// whenever `version` can (a nation's squadrons, the year, the running game) - or null: `version` is offered (a
        /// station without the preferred store keeps it; so does one where only `version` is in service yet). HideModDuplicates=false: null.
        public string PreferredOver(Station st, string version) => PreferredOver(st, version, 0);

        string PreferredOver(Station st, string version, int depth)
        {
            if (!HideModDuplicates || st == null || string.IsNullOrEmpty(version) || depth > 16) return null;   // depth: [Prefer] has no cycles (StoreNames.Parse)
            var names = Names ?? StoreNames.Active;
            if (names.PreferredTo(version).Count == 0) return null;
            bool mine = PickableNow(st, version);
            foreach (var p in names.RankedAbove(version))
                if (Lists(st, p) && !HidesVersion(st, p, depth + 1) && (!mine || PickableNow(st, p))) return p;
            return null;
        }

        /// The close-up lists the store on this station (as CloseUp.Items): a version of a family not hidden for another nation
        /// (HidesFamily), in the running game.
        bool Lists(Station st, string store) =>
            Rules.InstalledReason(store, Sheet) == null && st.Families.Any(f => !HidesFamily(st, f) && HasVersion(f, store));

        /// The store can be picked on this station now: a version of a family stock does not load only for another nation's
        /// squadrons, in service in the editor's year and in the running game (Picking.VersionReason).
        bool PickableNow(Station st, string store) =>
            st.Families.Any(f => HasVersion(f, store) && !(EnforceNations && (Picking.NationReason(st, f, Nation) ?? Picking.VersionNationReason(f, store, Nation, RuleYear)) != null) && Picking.VersionReason(Sheet, f, store, RuleYear) == null);

        static bool HasVersion(StationFamily f, string store) =>
            f.Versions.Count > 0 ? f.Versions.Exists(v => string.Equals(v, store, StringComparison.OrdinalIgnoreCase)) : string.Equals(f.Default, store, StringComparison.OrdinalIgnoreCase);

        /// Every version of the family is hidden on this station (HidesVersion).
        public bool HidesAllVersions(Station st, StationFamily f) =>
            f != null && f.Versions.Count > 0 && f.Versions.All(v => HidesVersion(st, v));

        /// Picking.DefaultVersion without the versions hidden on this station.
        /// Nor a version this nation's squadrons do not load (yet) - Picking.VersionNationReason. When nothing the nation loads is
        /// in service in the year, the default is still one of its own versions (shown with its year), never another nation's.
        public string DefaultVersion(Station st, StationFamily f)
        {
            string d = Picking.DefaultVersion(Sheet, f, RuleYear, v => HidesVersion(st, v) || EnforceNations && Picking.VersionNationReason(f, v, Nation, RuleYear) != null);
            if (!EnforceNations || f == null || !Picking.OtherNationsOnly(f, d, Nation)) return d;
            return f.Versions.FirstOrDefault(v => !Picking.OtherNationsOnly(f, v, Nation) && !HidesVersion(st, v))
                ?? f.Versions.FirstOrDefault(v => !Picking.OtherNationsOnly(f, v, Nation)) ?? d;
        }

        public Editor(Sheet sheet)
        {
            Sheet = sheet;
            VtolType = string.Equals((sheet.UnitType ?? "").Trim(), "VTOL", StringComparison.OrdinalIgnoreCase);
            MaxBuoyTypes = sheet.Buoys.Stations.Count;
            foreach (var st in sheet.PylonStations) Picks[st.Id] = "empty";
        }

        public bool PooledBuoys => Sheet.Buoys.HasPool;

        /// Left station of the pair a station belongs to (the pair's key), or null.
        public Station PairLeft(Station st)
        {
            if (st == null || st.Pair.Length == 0 || st.IsBay) return null;
            var other = Sheet.Find(st.Pair);
            if (other == null || other.IsBay || !Picks.ContainsKey(other.Id)) return null;
            if (st.Side == "L") return st;
            if (other.Side == "L") return other;
            return string.CompareOrdinal(st.Id, other.Id) < 0 ? st : other;
        }

        public bool IsLinked(Station st) => Mirror && PairLeft(st) != null;

        /// The stock option a station carries (null for a family / version / count pick).
        public string Pick(Station st) => st != null && Picks.TryGetValue(st.Id, out var id) ? id : "empty";

        /// What a station carries, resolved for the mission year and nation.
        public Resolved Resolved(Station st, string pick = null) => Picking.Resolve(Sheet, st, pick ?? Pick(st), Year, Nation, EnforceNations, Unrestricted);

        /// The family is not listed at all here - stock loads it only for other nations' squadrons (Picking.NationReason, the
        /// "<nation> only" text) while ShowOtherNations is off. Year-gated families are never hidden (they show grayed "from 1993").
        public bool HidesFamily(Station st, StationFamily f) => (f != null && f.Withdrawn.Length > 0)    // research-backed withdrawal
            || !ShowOtherNations && EnforceNations && st != null && f != null && Picking.NationReason(st, f, Nation) != null;

        /// The same for a stock option (sheets without families, rocket pod choices).
        public bool HidesOption(Option op) => (op != null && op.Withdrawn.Length > 0)
            || !ShowOtherNations && EnforceNations && op != null && !op.IsEmpty && Rules.NationReason(op, Nation) != null;

        /// Why this option cannot be picked on this station with the given picks, or null.
        public string Unavailable(Station st, Option op, Dictionary<string, string> picks = null)
        {
            if (op == null || op.IsEmpty) return null;
            picks = picks ?? Picks;
            string r = StockYearReason(op) ?? Rules.InstalledReason(op, Year, Sheet);
            if (r != null) return r;
            if (EnforceNations) { r = Rules.NationReason(op, Nation); if (r != null) return r; }
            return null;   // overlaps do not gray a pick, the pick clears them (Pick)
        }

        /// Picks a stock option id or a pick code ("@family|version|count"). With Mirror on, the mirror station takes the
        /// mirrored pick (when it can). Picks of other stations that overlap the new store(s) are emptied (Cleared).
        /// Nothing changes when the pick is refused (year, nation, count not offered).
        public PickResult Pick(string stationId, string pick)
        {
            var st = Sheet.Find(stationId);
            pick = string.IsNullOrEmpty(pick) ? "empty" : pick;
            if (st == null || !Picks.ContainsKey(st.Id)) return PickResult.Refuse("Unknown station.");
            var r = Resolved(st, pick);
            if (!r.IsEmpty && r.Why != null) return PickResult.Refuse(st.Name + ": " + r.Why + ".");
            if (r.IsEmpty && r.Why != null) return PickResult.Refuse(st.Name + ": " + r.Why + ".");
            var next = new Dictionary<string, string>(Picks, StringComparer.Ordinal) { [st.Id] = pick };
            var res = new PickResult { Ok = true };
            Station pair = null;
            if (IsLinked(st))
            {
                pair = Sheet.Find(st.Pair);
                string mp = Picking.MirrorPick(Sheet, pair, pick, Year);
                var mr = mp == null ? null : Resolved(pair, mp);
                if (mp != null && (mr.IsEmpty || mr.Why == null)) next[pair.Id] = mp;
                else { res.Message = pair.Name + " cannot carry this: loaded on " + st.Name + " only."; pair = null; }
            }
            res.Targets.Add(st.Id);
            if (pair != null) res.Targets.Add(pair.Id);
            // A merged square (F-14 "L2/3") - a store on one of its stations empties the others
            foreach (var who in pair == null ? new[] { st } : new[] { st, pair })
                if (next[who.Id] != "empty")
                    foreach (var other in Sheet.Layout.MergeSet(who.Id))
                        if (other != who.Id && next.ContainsKey(other) && next[other] != "empty") { next[other] = "empty"; res.Cleared.Add(other); }
            // One store moves to the standoff adapter while the pylon's rail stations are loaded (and back) - before the
            // clears, so a loaded rail never clears the store on its pylon and the store never clears the rail
            var turned = NormalizeCarriage(next);
            Resolved Current(Station s) => Resolved(s, next.TryGetValue(s.Id, out var p) ? p : "empty");
            foreach (var who in pair == null ? new[] { st } : new[] { st, pair })
                foreach (var id in Picking.Clears(Sheet, who, Current(who), Current))
                    if (id != st.Id && (pair == null || id != pair.Id) && next.ContainsKey(id) && next[id] != "empty") { next[id] = "empty"; res.Cleared.Add(id); }
            // With Mirror on the two sides stay mirror images - a station one side's pick clears takes its mirror station
            // along when that carries the mirror of the cleared store. The sheets exempt a pair only where stock carries it (F/A-18D CAS:
            // the R2 BRU-55 beside the R1 Sparrow is stock, the same pair on the left is not), so without this a mirrored R2 x2 would be
            // "blocked by Left 1" only and clear L1 alone.
            if (pair != null) MirrorClears(st, pair, next, res);
            if (res.Cleared.Count > 0) turned.AddRange(NormalizeCarriage(next));
            var moved = new List<string>();
            foreach (var kv in next)
                if (Picks[kv.Key] != kv.Value && Picks[kv.Key] != "empty" && kv.Value != "empty" && (Picking.Plain(Picks[kv.Key]) == Picking.Plain(kv.Value) || turned.Contains(kv.Key))
                    && !res.Targets.Contains(kv.Key)) moved.Add(kv.Key);
            foreach (var kv in next) if (Picks[kv.Key] != kv.Value) res.Changed.Add(kv.Key);
            res.Turned.AddRange(turned.Where(id => next[id] != "empty" && !res.Turned.Contains(id)).Distinct());
            foreach (var id in res.Changed) Picks[id] = next[id];
            if (res.Cleared.Count > 0)
                res.Message = (res.Message.Length > 0 ? res.Message + " " : "") + "Cleared " + string.Join(", ", res.Cleared.Select(id => Sheet.Find(id)?.Name ?? id)) + " (overlap).";
            foreach (var id in moved)
            {
                var ms = Sheet.Find(id); var mr = ms == null ? null : Resolved(ms);
                if (mr == null || !mr.Carries || !mr.OnAdapter && mr.Entry?.Adapter == null) continue;     // joined a shared launcher: nothing moved
                res.Message = (res.Message.Length > 0 ? res.Message + " " : "") + ms.Name + ": " + Picking.ShortLabel(Sheet, mr)
                    + ((mr.OnAdapter ? mr.Entry : mr.Entry?.Adapter)?.Option.Length > 0   // FORMAT.md 3s: a stock option of its own (F-8)
                        ? (mr.OnAdapter ? " moved to the twin rail (its other rail is loaded)." : " back on the single rail.")
                        : mr.OnAdapter ? " moved to the adapter (rails loaded)." : " back on the pylon.");
            }
            return res;
        }

        /// Adds to `next` / res.Cleared the mirror station of every cleared station when it still carries the mirror of the
        /// cleared station's store (the picks before the click), so a mirrored pick clears symmetrically. The two target stations and
        /// stations without a mirror are left alone.
        void MirrorClears(Station st, Station pair, Dictionary<string, string> next, PickResult res)
        {
            foreach (var id in res.Cleared.ToList())
            {
                var x = Sheet.Find(id);
                var xm = x == null || x.Pair.Length == 0 ? null : Sheet.Find(x.Pair);
                if (xm == null || xm.Id == st.Id || xm.Id == pair.Id || res.Cleared.Contains(xm.Id)) continue;
                if (!next.TryGetValue(xm.Id, out var now) || now == "empty" || !Picks.TryGetValue(x.Id, out var was) || was == "empty") continue;
                string mp = Picking.MirrorPick(Sheet, xm, was, Year);
                if (mp == null || Picking.Plain(mp) != Picking.Plain(now)) continue;
                next[xm.Id] = "empty"; res.Cleared.Add(xm.Id);
            }
        }

        /// A count-1 pick whose entry has an adapter alternative hangs on the adapter exactly while one of the
        /// entry's `when` stations (the pylon's Sidewinder rails) carries a store, else directly on the pylon - the pick code's "|a"
        /// flag follows the other picks. Returns the stations whose pick changed.
        public List<string> NormalizeCarriage(Dictionary<string, string> picks)
        {
            var changed = JoinLaunchers(picks);
            foreach (var id in picks.Keys.ToList())
            {
                string p = picks[id];
                if (!Picking.TryParse(p, out string fam, out string ver, out int n, out bool ad) && !SingleRail(id, p, out fam, out ver, out n)) continue;
                var e = Sheet.Find(id)?.FamilyFor(fam, ver)?.Entry(n);
                bool want = e?.Adapter?.When != null && e.Adapter.When.Exists(w => picks.TryGetValue(w, out var q) && q != "empty");
                if (want == ad) continue;
                picks[id] = Picking.Code(fam, ver, n, want);
                if (!changed.Contains(id)) changed.Add(id);
            }
            return changed;
        }

        /// FORMAT.md 3zzb: once one store hangs on a shared launcher of ALM's, the stock picks beside it (a stock loadout's, on the drawn launcher)
        /// become the family picks they equal, so all of them hang on the same one.
        /// Returns those stations: still loaded with the same store, so neither a clear nor a block (PickResult.Turned).
        List<string> JoinLaunchers(Dictionary<string, string> picks)
        {
            var joined = new List<string>();
            var on = new List<Companion>();
            foreach (var kv in picks)
                if (Picking.TryParse(kv.Value, out string fam, out string ver, out int n, out _) && Sheet.Find(kv.Key)?.FamilyFor(fam, ver)?.Entry(n)?.Companion is Companion c && c.Shared) on.Add(c);
            if (on.Count == 0) return joined;
            foreach (var id in picks.Keys.ToList())
                if (AsFamilyPick(id, picks[id], e => e?.Companion?.Shared == true && on.Exists(e.Companion.Same), out string fam, out string ver, out int n)) { picks[id] = Picking.Code(fam, ver, n); joined.Add(id); }
            return joined;
        }

        /// FORMAT.md 3s: the adapter alternative is a stock option of its own - the pylon's twin rail (F-8).
        static bool TwinRail(CountEntry e) => e?.Adapter != null && e.Adapter.Option.Length > 0;

        /// A stock option (a preset's pick) on the single rail of a pylon that has a twin rail too: the family pick it equals, so it moves as well.
        bool SingleRail(string id, string pick, out string family, out string version, out int count) => AsFamilyPick(id, pick, TwinRail, out family, out version, out count);

        /// The family pick a stock option of one store equals, when its count entry is one `takes` accepts.
        bool AsFamilyPick(string id, string pick, Func<CountEntry, bool> takes, out string family, out string version, out int count)
        {
            family = version = ""; count = 0;
            var st = Sheet.Find(id); var op = st?.Find(pick); var f = op == null || op.Family.Length == 0 ? null : st.FindFamily(op.Family);
            var e = f?.Entry(1);
            if (e == null || !takes(e) || op.System != e.System || op.Station != e.Station) return false;
            var v = Rules.Resolve(op, Year); if (v == null) return false;
            string own = f.Versions.Find(x => string.Equals(x, v.Store, StringComparison.OrdinalIgnoreCase)) ?? f.Versions.Find(x => string.Equals(x, v.Round, StringComparison.OrdinalIgnoreCase));
            if (own == null) return false;
            family = f.Family; version = own; count = 1;
            return true;
        }

        /// One count up / down on the station's count table (bomb families on racks: 1 = pylon / adapter, 2-3 = TER, 4-6 =
        /// MER as the sheet offers them). The same family and version; Mirror, clears and the carriage follow as with any pick.
        public PickResult StepCount(string stationId, int by)
        {
            var st = Sheet.Find(stationId); var cur = st == null ? null : Resolved(st);
            if (cur == null || cur.Fam == null || !cur.Carries) return PickResult.Refuse("Choose a store first.");
            var opts = CountOptions(st, cur.Fam, cur.Version);
            int i = opts.FindIndex(o => o.Count == cur.Count);
            int j = i < 0 ? (by > 0 ? opts.FindIndex(o => o.Count > cur.Count) : opts.FindLastIndex(o => o.Count < cur.Count)) : i + Math.Sign(by);
            if (j < 0 || j >= opts.Count || (i >= 0 && j == i))
                return PickResult.Refuse(st.Name + ": " + (by > 0 ? "×" + cur.Count + " is the most this station takes." : "×" + cur.Count + " is the fewest; Empty removes it."));
            if (opts[j].Why != null) return PickResult.Refuse(st.Name + ": ×" + opts[j].Count + " " + opts[j].Why + ".");   // a year-gated count
            return SetCount(stationId, opts[j].Count);
        }

        /// The counts the close-up stepper steps through for the station's current pick, and the carriage of each
        /// ("pylon", "TER" ...): empty when the station carries nothing or its family has a single count. Merged over the
        /// families that carry the same weapon here (CountOptions), year-gated counts included (CountOptions says why).
        public List<(int Count, string Carriage)> CountSteps(Station st)
        {
            var cur = st == null ? null : Resolved(st);
            if (cur == null || cur.Fam == null || !cur.Carries) return new List<(int, string)>();
            var r = CountOptions(st, cur.Fam, cur.Version).Select(o => (o.Count, o.Count == cur.Count ? cur.Carriage : o.Carriage)).ToList();
            return r.Count > 1 ? r : new List<(int, string)>();
        }

        /// One count a station offers for a weapon, merged over the families that carry that weapon here: the family
        /// whose count entry places it, its carriage, the first mission year of that family's version, and why it cannot be loaded now
        /// (null = it can; "from 1993" for a count only a clearance-dated family offers).
        /// RackLabel = the rack that count hangs on (the entry's rack_label: "RPK-10", "MER-5E", "TER" ...), so the stepper can
        /// name the rack of the count a button goes to (not the current pick's rack).
        public sealed class CountOption { public int Count, Year; public StationFamily Fam; public string Carriage = "", Why; public string RackLabel = ""; }

        /// The families on this station that carry the same weapon as f in `version`: f itself and every other family whose
        /// versions include it - a clearance-dated alias ("mk-82~1993" beside "mk-82") or a chart family beside a stock one. Families hidden
        /// for another nation (HidesFamily) are left out, except f itself.
        public List<StationFamily> SameWeapon(Station st, StationFamily f, string version)
        {
            var r = new List<StationFamily>();
            if (st == null || f == null) return r;
            r.Add(f);
            if (string.IsNullOrEmpty(version)) return r;
            foreach (var g in st.Families)
                if (g != f && !HidesFamily(st, g) && g.Versions.Exists(v => string.Equals(v, version, StringComparison.OrdinalIgnoreCase))) r.Add(g);
            return r;
        }

        /// Every count the station offers for the weapon (f in `version`) over SameWeapon, ascending; per count the family that
        /// allows it now, then a family without "~" (the stock / undated one keeps its arrangement), then f itself, then the one whose
        /// version comes first (its year is the one shown).
        public List<CountOption> CountOptions(Station st, StationFamily f, string version)
        {
            var r = new List<CountOption>();
            foreach (var g in SameWeapon(st, f, version))
                foreach (int n in g.OfferedCounts)
                {
                    var e = g.Entry(n);
                    var res = Resolved(st, Picking.Code(g.Family, version, n));
                    var c = new CountOption { Count = n, Fam = g, Why = res.Why, Year = Picking.VersionYear(Sheet, g, version),
                                              Carriage = e == null ? "" : Picking.CarriageOf(e.Carriage, e.Rack, st.IsBay), RackLabel = e?.RackLabel ?? "" };
                    int i = r.FindIndex(x => x.Count == n);
                    if (i < 0) r.Add(c);
                    else if (Better(c, r[i], f)) r[i] = c;
                }
            return r.OrderBy(x => x.Count).ToList();
        }

        static bool Better(CountOption a, CountOption b, StationFamily own)
        {
            if ((a.Why == null) != (b.Why == null)) return a.Why == null;
            bool aa = a.Fam.Family.IndexOf('~') > 0, ba = b.Fam.Family.IndexOf('~') > 0;
            if (aa != ba) return !aa;
            if ((a.Fam == own) != (b.Fam == own)) return a.Fam == own;
            return a.Year < b.Year;
        }

        /// The count a new pick of f in `version` gets on this station: the highest count CountOptions allows now (year,
        /// nation, the pylon's weight limit) whose pick clears no loaded station - Mirror included, so a neighbor that would block it
        /// (crossed out) rules it out; none such: the lowest allowed count (the pick is then crossed out). 0 = nothing allowed.
        public int BestCount(Station st, StationFamily f, string version) => BestCountOption(st, f, version)?.Count ?? 0;

        public CountOption BestCountOption(Station st, StationFamily f, string version)
        {
            var ok = CountOptions(st, f, version).Where(o => o.Why == null).ToList();
            if (ok.Count == 0) return null;
            if (ok.Count == 1) return ok[0];
            for (int i = ok.Count - 1; i >= 0; i--)
            {
                string code = CodeFor(st, ok[i].Fam, version, ok[i].Count), sid = st.Id;
                if (PickBlockers(e => e.Pick(sid, code)).Count == 0) return ok[i];
            }
            return ok[0];
        }

        /// The family's first stock option when it has one (stock arrangement, stock parts), else its default version at the
        /// smallest count offered.
        public PickResult SetFamily(string stationId, string family)
        {
            var st = Sheet.Find(stationId);
            if (st == null) return PickResult.Refuse("Unknown station.");
            if (string.IsNullOrEmpty(family)) return Pick(stationId, "empty");
            var f = st.FindFamily(family);
            if (f == null) return PickResult.Refuse(st.Name + " does not carry that.");
            var cur = Resolved(st);
            if (cur.Fam == f) return new PickResult { Ok = true };
            // A family with a count table starts at the highest count that is
            // allowed and blocked by no neighbor (BestCount); the stock arrangement itself when stock places exactly that count
            // (CodeFor). The count stepper steps down from there.
            string dv = DefaultVersion(st, f);     // not a hidden mod duplicate
            if (f.OfferedCounts.Any())
            {
                var best = BestCountOption(st, f, dv);
                if (best != null)
                {
                    var r1 = Pick(stationId, CodeFor(st, best.Fam, dv, best.Count));
                    if (r1.Ok || f.Options.Count == 0) return r1;
                }
            }
            var opt = BestStockOption(st, f);
            if (opt != null) return Pick(stationId, opt.Id);
            int n = f.OfferedCounts.DefaultIfEmpty(0).First();
            if (n == 0) return PickResult.Refuse(st.Name + ": nothing of that kind can be loaded.");
            return Pick(stationId, Picking.Code(f.Family, dv, n));
        }

        /// Of the family's stock options allowed now, the one with the most stores whose pick clears no loaded station; all
        /// of them blocked: the first allowed in stock order; null = none allowed.
        Option BestStockOption(Station st, StationFamily f)
        {
            var ok = f.Options.Select(st.Find).Where(op => op != null && Unavailable(st, op) == null).ToList();
            if (ok.Count <= 1) return ok.FirstOrDefault();
            string sid = st.Id;
            foreach (var op in ok.OrderByDescending(o => Math.Max(1, o.FamilyCount > 0 ? o.FamilyCount : o.Count)))
            {
                string id = op.Id;
                if (PickBlockers(e => e.Pick(sid, id)).Count == 0) return op;
            }
            return ok[0];
        }

        /// Another version of the family on the same arrangement and count.
        public PickResult SetVersion(string stationId, string version)
        {
            var st = Sheet.Find(stationId); var cur = st == null ? null : Resolved(st);
            if (cur == null || cur.Fam == null) return PickResult.Refuse("Choose a store first.");
            if (string.Equals(cur.Version, version, StringComparison.OrdinalIgnoreCase)) return new PickResult { Ok = true };
            return Pick(stationId, CodeFor(st, cur.Fam, version, cur.Count));
        }

        /// Another count of the same family and version (the count table's arrangement for it).
        public PickResult SetCount(string stationId, int count)
        {
            var st = Sheet.Find(stationId); var cur = st == null ? null : Resolved(st);
            if (cur == null || cur.Fam == null) return PickResult.Refuse("Choose a store first.");
            if (count == cur.Count) return new PickResult { Ok = true };
            // The count may come from another family carrying the same weapon here (a clearance-dated alias)
            var o = CountOptions(st, cur.Fam, cur.Version).Find(x => x.Count == count);
            if (o == null) return PickResult.Refuse(st.Name + ": x" + count + " is not offered.");
            return Pick(stationId, CodeFor(st, o.Fam, cur.Version, count));
        }

        /// A pick code, or the stock option itself when stock places exactly this version and count (verbatim stock).
        string CodeFor(Station st, StationFamily f, string version, int count)
        {
            var e = f.Entry(count);
            if (e != null && e.Option.Length > 0 && !TwinRail(e) && e.Companion?.Shared != true)      // a twin rail's pick stays a code: it moves with the other rail; so does one on a shared launcher
            {
                var op = st.Find(e.Option);
                var v = op == null ? null : Rules.Resolve(op, Year);
                string unit = v == null ? "" : v.Round.Length > 0 ? v.Round : v.Store;
                if (string.Equals(unit, version, StringComparison.OrdinalIgnoreCase) && Unavailable(st, op) == null) return op.Id;
            }
            return Picking.Code(f.Family, version, count);
        }


        /// Stock loadouts on offer for the unit's nation and year: per name the nation's own variant when stock has one
        /// (the game uses [WeaponSystem<k><Loadout>_<Nation>] when it exists), the general one otherwise.
        public List<StockPreset> VisiblePresets() => Offered(Sheet, Nation, Year);

        /// VisiblePresets for any nation and year.
        public static List<StockPreset> Offered(Sheet sheet, string nation, int year)
        {
            var r = new List<StockPreset>(); var names = new List<string>();
            nation = nation ?? "";
            foreach (var p in sheet.Presets) if (!names.Contains(p.Name)) names.Add(p.Name);
            foreach (var n in names)
            {
                StockPreset own = null, general = null;
                foreach (var p in sheet.Presets)
                {
                    if (p.Name != n) continue;
                    if (p.Nation.Length == 0) general = general ?? p;
                    else if (nation.Length > 0 && string.Equals(p.Nation, nation, StringComparison.OrdinalIgnoreCase)) own = own ?? p;
                }
                var pick = own ?? general;
                if (pick != null && (year == Rules.NoYear || pick.Date <= year)) r.Add(pick);
            }
            return r;
        }

        /// The stock loadout name ALM's preset lists always leave out.
        public const string DefaultPresetName = "Default";

        public static bool IsDefaultName(string name) => string.Equals((name ?? "").Trim(), DefaultPresetName, StringComparison.OrdinalIgnoreCase);

        /// The stock loadouts of ALM's preset lists - the loadout list and, through OfferedInternal, the bomb-bay / sonobuoy
        /// preset row - are VisiblePresets without every loadout named "Default" (a copy of another loadout or one of its own: the
        /// premade loadouts already read as Anti-Air, Strike, Anti-ship ...), and without one the game shows as "Default" (shownName: the
        /// game's loadout name of a stock name; null = the stock name). VisiblePresets itself (EffectiveBase, the game's own loadouts:
        /// AI and mission spawns, squadron stock loadouts, saves) and the preset keys are unchanged.
        public List<StockPreset> MenuPresets(Func<string, string> shownName = null) =>
            VisiblePresets().Where(p => !IsDefaultName(p.Name) && !IsDefaultName(shownName?.Invoke(p.Name))).ToList();

        /// The stock loadout whose loadout-wide keys the custom loadout inherits: the one editing started from,
        /// or the aircraft's first available stock loadout when it started from nothing.
        public StockPreset EffectiveBase()
        {
            var p = Sheet.FindPreset(BasePreset);
            if (p != null) return p;
            var v = VisiblePresets();
            return v.Count > 0 ? v[0] : (Sheet.Presets.Count > 0 ? Sheet.Presets[0] : null);
        }

        /// How the host deck launches this aircraft with the loadout being edited (set by the game side before weighing;
        /// Unknown = not resolved: the short takeoff limit applies)
        public LaunchMode Launch = LaunchMode.Unknown;
        /// The takeoff limit in force: the vertical takeoff limit when the aircraft launches vertically because of the "VTOL
        /// launch" box, otherwise the limit for Launch (FORMAT revision 6, section 1a)
        public TakeoffLimit Limit => TakeoffLimit.For(Sheet, Launch, LaunchesVertically);

    }
}
