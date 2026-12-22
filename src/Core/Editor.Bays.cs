#nullable disable
namespace Alm.Core
{
    public sealed partial class Editor
    {
        // ---------------------------------------------------------------- compact row

        /// The pick a station's family entry would get by default (its first available stock option, else the default version at
        /// the smallest offered count); null when the family has nothing available.
        public string DefaultPick(Station st, StationFamily f)
        {
            foreach (var id in f.Options) { var op = st.Find(id); if (op != null && Unavailable(st, op) == null) return id; }
            int n = f.OfferedCounts.DefaultIfEmpty(0).First();
            return n == 0 ? null : Picking.Code(f.Family, DefaultVersion(st, f), n);
        }

        /// Loaded stations that every store this (empty) station offers would clear: it is blocked by them (hatched square).
        public List<string> BlockedBy(Station st)
        {
            var r = new List<string>();
            if (st == null || Resolved(st).Carries) return r;
            var picks = st.Families.Count > 0 ? st.Families.Select(f => DefaultPick(st, f)).Where(p => p != null).ToList()
                                              : st.Options.Where(o => !o.IsEmpty && Unavailable(st, o) == null).Select(o => o.Id).ToList();
            if (picks.Count == 0) return r;
            List<string> common = null;
            bool linked = IsLinked(st);
            string sid = st.Id;
            foreach (var pick in picks)
            {
                // With Mirror on a pick here also loads the mirror station, so its blockers are what the click would clear
                // (both sides: Editor.Pick clears symmetrically) - a dry run of the click, exactly as the close-up's cross-outs
                var ids = Picking.Clears(Sheet, st, Resolved(st, pick), s => Resolved(s)).Where(id => Resolved(Sheet.Find(id)).Carries).ToList();
                if (linked)
                {
                    // the dry run only when this side or the mirror side clears anything at all (the row draws every empty square)
                    var pair = Sheet.Find(st.Pair);
                    string mp = Picking.MirrorPick(Sheet, pair, pick, Year);
                    bool pairClears = mp != null && mp != "empty" && Picking.Clears(Sheet, pair, Resolved(pair, mp), s => Resolved(s)).Any(id => id != st.Id && Resolved(Sheet.Find(id)).Carries);
                    if (ids.Count > 0 || pairClears) ids = PickBlockers(e => e.Pick(sid, pick));
                }
                common = common == null ? ids : common.Intersect(ids).ToList();
                if (common.Count == 0) return r;
            }
            return common ?? r;
        }

        // ---------------------------------------------------------------- internal stores

        public SheetLayout Layout => Sheet.Layout;

        /// Positions the matcher manages: empty or carrying a family (a pick without family on an old sheet stays as it is).
        bool Managed(BayPosition p) { var st = Sheet.Find(p.Station); if (st == null || !Picks.ContainsKey(st.Id)) return false; var r = Resolved(st); return r.IsEmpty || r.Fam != null; }

        /// Positions in the order the matcher tries them: the ones stock loads most first (a partial load lands where stock puts
        /// it), then map order.
        public List<BayPosition> BayOrder()
        {
            var uses = new Dictionary<string, int>(StringComparer.Ordinal);
            foreach (var p in Sheet.Presets) foreach (var kv in p.Picks) if (kv.Value != "empty") uses[kv.Key] = (uses.TryGetValue(kv.Key, out int u) ? u : 0) + 1;
            return Layout.Bay.Select((p, i) => (p, i)).Where(x => Managed(x.p))
                .OrderByDescending(x => uses.TryGetValue(x.p.Station, out int n) ? n : 0).ThenBy(x => x.i).Select(x => x.p).ToList();
        }

        /// The pick that puts `count` of family f in `version` on a station: the count table's arrangement (verbatim stock when
        /// stock places exactly that), else a stock option of the family with that count and version; null = not possible.
        public string BayPick(Station st, StationFamily f, string version, int count)
        {
            if (st == null || f == null || count < 1) return null;
            if (f.Entry(count) != null) return CodeFor(st, f, version, count);
            foreach (var id in f.Options)
            {
                var op = st.Find(id); var v = op == null ? null : Rules.Resolve(op, Year);
                if (v == null) continue;
                string unit = v.Round.Length > 0 ? v.Round : v.Store;
                if (string.Equals(unit, version, StringComparison.OrdinalIgnoreCase) && Math.Max(1, op.FamilyCount > 0 ? op.FamilyCount : op.Count) == count) return op.Id;
            }
            return null;
        }

        /// counts(position, line) for the matcher: the counts the position offers for the line's family whose pick is allowed
        /// here (version taken by the station, year, nation). Memoized for one editing step.
        public Func<BayPosition, BayLine, IList<int>> BayCountsFn()
        {
            var memo = new Dictionary<string, IList<int>>(StringComparer.OrdinalIgnoreCase);
            return (p, l) =>
            {
                string key = p.Station + "|" + l.Family + "|" + l.Version;
                if (memo.TryGetValue(key, out var c)) return c;
                var r = new List<int>();
                var st = Sheet.Find(p.Station); var f = st?.FindFamily(l.Family); var a = p.Find(l.Family);
                if (st != null && f != null && a != null)
                    foreach (int n in a.Counts)
                    {
                        string pick = BayPick(st, f, l.Version, n);
                        if (pick != null && Resolved(st, pick).Why == null) r.Add(n);
                    }
                return memo[key] = r;
            };
        }

        /// The loaded internal stores as lines (family + version + units), in position order.
        public List<BayLine> BayLines()
        {
            var lines = new List<BayLine>();
            foreach (var p in Layout.Bay)
            {
                var st = Sheet.Find(p.Station); var r = st == null ? null : Resolved(st);
                if (r == null || !r.Carries || r.Fam == null) continue;
                var l = lines.Find(x => x.Family == r.Fam.Family && string.Equals(x.Version, r.Version, StringComparison.OrdinalIgnoreCase));
                if (l == null) lines.Add(l = new BayLine { Family = r.Fam.Family, Version = r.Version });
                l.Count += Math.Max(1, r.Count);
            }
            return lines;
        }

        /// One place of the matcher: a stack column (its levels load together, one store type) or a single
        /// position. V is what the matcher sees (a column gets a stand-in position "col:<id>").
        public sealed class BaySeatPlace { public BayPosition V; public List<BayPosition> Levels = new List<BayPosition>(); }

        /// The matcher's places in stock-usage order: each stack column once (its managed levels), every other position alone.
        public List<BaySeatPlace> BayPlaces()
        {
            var order = BayOrder();
            var managed = new HashSet<string>(order.Select(p => p.Station), StringComparer.Ordinal);
            var r = new List<BaySeatPlace>(); var done = new HashSet<string>(StringComparer.Ordinal);
            foreach (var p in order)
            {
                if (done.Contains(p.Station)) continue;
                var col = p.Column.Length > 0 ? Layout.FindColumn(p.Column) : null;
                var levels = col == null ? new List<BayPosition> { p }
                    : col.Stations.Where(managed.Contains).Select(Layout.FindBay).Where(x => x != null).ToList();
                if (levels.Count == 0) levels.Add(p);
                foreach (var l in levels) done.Add(l.Station);
                r.Add(new BaySeatPlace { V = levels.Count == 1 ? levels[0] : new BayPosition { Station = "col:" + col.Id, Short = string.Join("/", levels.Select(l => l.Short)) }, Levels = levels });
            }
            return r;
        }

        /// counts(place, line): a single position offers its own counts; a column offers, for the levels that take the line (all
        /// of them when every level does: pairs), the counts every such level offers times the number of those levels.
        Func<BayPosition, BayLine, IList<int>> PlaceCountsFn(List<BaySeatPlace> places, Func<BayPosition, BayLine, IList<int>> real)
        {
            var by = places.ToDictionary(p => p.V.Station, StringComparer.Ordinal);
            return (v, l) =>
            {
                if (!by.TryGetValue(v.Station, out var place)) return real(v, l);
                if (place.Levels.Count == 1) return real(place.Levels[0], l);
                var takes = place.Levels.Where(x => real(x, l).Count > 0).ToList();
                if (takes.Count == 0) return new List<int>();
                IEnumerable<int> common = real(takes[0], l);
                foreach (var x in takes.Skip(1)) common = common.Intersect(real(x, l));
                // Levels whose stores pass through each other cannot load together (the column rule loads them together)
                if (BayHasClashes) common = common.Where(c => !LevelsClash(takes, l, c)).ToList();
                return common.Select(c => c * takes.Count).Distinct().OrderBy(c => c).ToList();
            };
        }

        bool LevelsClash(List<BayPosition> levels, BayLine l, int each)
        {
            var picks = levels.Select(x => { var st = Sheet.Find(x.Station); return (St: st, Pick: BayPick(st, st?.FindFamily(l.Family), l.Version, each)); }).Where(x => x.Pick != null).ToList();
            for (int i = 0; i < picks.Count; i++)
                for (int j = i + 1; j < picks.Count; j++)
                    if (PicksClash(picks[i].St, picks[i].Pick, picks[j].St, picks[j].Pick)) return true;
            return false;
        }

        // ---------------------------------------------------------------- bay clashes

        bool? _bayClashes;

        /// The sheet has blocking relations between internal-stores positions (enforced conflict rows or count-entry clears between
        /// two of them, FORMAT 4 / 3c): only then do the matcher and the "+" of the internal stores window look at clashes (sheets
        /// without any use the plain matcher).
        public bool BayHasClashes
        {
            get
            {
                if (_bayClashes == null)
                {
                    var ids = new HashSet<string>(Layout.Bay.Select(p => p.Station), StringComparer.Ordinal);
                    bool any = Sheet.Conflicts.Any(c => c.Blocks && ids.Contains(c.A) && ids.Contains(c.B));
                    foreach (var p in Layout.Bay)
                    {
                        if (any) break;
                        var st = Sheet.Find(p.Station);
                        if (st != null && st.Families.Any(f => f.Counts.Any(e => e.Offered && e.Clears.Any(c => ids.Contains(c.Station))))) any = true;
                    }
                    _bayClashes = any;
                }
                return _bayClashes.Value;
            }
        }

        /// Do two picks of two stations block each other (an enforced conflict or a clears entry, either direction - the relation
        /// Editor.Pick clears by)?
        public bool PicksClash(Station a, string pa, Station b, string pb)
        {
            if (a == null || b == null || a == b || string.IsNullOrEmpty(pa) || string.IsNullOrEmpty(pb) || pa == "empty" || pb == "empty") return false;
            var ra = Resolved(a, pa); var rb = Resolved(b, pb);
            if (ra.IsEmpty || rb.IsEmpty) return false;
            return Picking.Clears(Sheet, a, ra, s => s == b ? rb : Resolved(s, "empty")).Contains(b.Id);
        }

        /// clash(place a, line, count, place b, line, count) for the matcher: any level pick of one place blocks one of the other.
        /// null when the sheet has no bay relations (plain matcher).
        Func<BayPosition, BayLine, int, BayPosition, BayLine, int, bool> PlaceClashFn(List<BaySeatPlace> places, Func<BayPosition, BayLine, IList<int>> real)
        {
            if (!BayHasClashes) return null;
            var by = places.ToDictionary(p => p.V.Station, StringComparer.Ordinal);
            var memo = new Dictionary<string, bool>(StringComparer.Ordinal);
            List<(Station St, string Pick)> LevelPicks(BayPosition v, BayLine l, int c)
            {
                var takers = by.TryGetValue(v.Station, out var place) ? Takers(place, l, real) : new List<BayPosition> { v };
                int each = c / Math.Max(1, takers.Count);
                var r = new List<(Station, string)>();
                foreach (var t in takers)
                {
                    var st = Sheet.Find(t.Station); var pk = BayPick(st, st?.FindFamily(l.Family), l.Version, each);
                    if (pk != null) r.Add((st, pk));
                }
                return r;
            }
            return (va, la, ca, vb, lb, cb) =>
            {
                string key = va.Station + "|" + la.Family + "|" + la.Version + "|" + ca + "#" + vb.Station + "|" + lb.Family + "|" + lb.Version + "|" + cb;
                if (memo.TryGetValue(key, out bool hit)) return hit;
                hit = false;
                var xs = LevelPicks(va, la, ca); var ys = LevelPicks(vb, lb, cb);
                foreach (var x in xs) { foreach (var y in ys) if (PicksClash(x.St, x.Pick, y.St, y.Pick)) { hit = true; break; } if (hit) break; }
                return memo[key] = hit;
            };
        }

        /// prefer(place, line): a level of the place carries that family and version in `picks` (the current picks: a re-deal keeps
        /// loaded stores in place; a stock preset's picks: its bay part lands where stock puts it). Only with bay relations.
        Func<BayPosition, BayLine, bool> PreferFn(List<BaySeatPlace> places, IDictionary<string, string> picks)
        {
            if (!BayHasClashes || picks == null) return null;
            var held = new Dictionary<string, HashSet<string>>(StringComparer.Ordinal);
            foreach (var place in places)
            {
                var set = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
                foreach (var lv in place.Levels)
                {
                    var st = Sheet.Find(lv.Station);
                    if (st == null || !picks.TryGetValue(st.Id, out var pk)) continue;
                    var r = Resolved(st, pk);
                    if (r.Carries && r.Fam != null) set.Add(r.Fam.Family + "|" + r.Version);
                }
                held[place.V.Station] = set;
            }
            return (v, l) => held.TryGetValue(v.Station, out var s) && s.Contains(l.Family + "|" + l.Version);
        }

        /// What each place carries now: line (family, version, units), keyed by the place's matcher id.
        Dictionary<string, BayLine> PlacesNow(List<BaySeatPlace> places)
        {
            var now = new Dictionary<string, BayLine>(StringComparer.Ordinal);
            foreach (var pl in places)
            {
                BayLine held = null;
                foreach (var lv in pl.Levels)
                {
                    var r = Resolved(Sheet.Find(lv.Station));
                    if (!r.Carries || r.Fam == null) continue;
                    if (held == null) held = new BayLine { Family = r.Fam.Family, Version = r.Version };
                    held.Count += Math.Max(1, r.Count);
                }
                if (held != null) now[pl.V.Station] = held;
            }
            return now;
        }

        /// Adds one unit of a family / version to the internal stores - the "+" of the internal stores window (Add list and a loaded
        /// line). It goes where it fits (the loaded stores stay where they are when they can; a re-deal never loses one); when it fits
        /// only by clashing (stores that pass through each other), it takes the free position whose clashing loaded stores
        /// are fewest and clears them - as a pick on the wings clears what it overlaps (Cleared, "clears ..." in the hover preview).
        /// Refused when no free position takes it at all.
        public PickResult BayAdd(string family, string version)
        {
            var lines = BayLines();
            int idx = lines.FindIndex(l => l.Family == family && string.Equals(l.Version, version, StringComparison.OrdinalIgnoreCase));
            var trial = lines.Select(l => l.Clone()).ToList();
            if (idx < 0) { trial.Add(new BayLine { Family = family, Version = version, Count = 0 }); idx = trial.Count - 1; }
            int next = BayNextTotal(trial, idx, +1);
            if (next > 0)
            {
                trial[idx].Count = next;
                return SetBayLines(trial);
            }
            if (!BayHasClashes) return PickResult.Refuse("No room for that.");
            var places = BayPlaces(); var real = BayCountsFn(); var fn = PlaceCountsFn(places, real); var clash = PlaceClashFn(places, real);
            var line = trial[idx];
            var now = PlacesNow(places);
            BaySeatPlace bestPlace = null; int bestCount = 0, bestLost = int.MaxValue; List<BaySeatPlace> bestClear = null;
            foreach (var pl in places)
            {
                if (now.ContainsKey(pl.V.Station)) continue;          // a free position only: clearing never takes a loaded store's room
                var cs = fn(pl.V, line);
                if (cs == null || cs.Count == 0) continue;
                int c = cs.Min();
                var clear = places.Where(o => o != pl && now.ContainsKey(o.V.Station) && clash(pl.V, line, c, o.V, now[o.V.Station], now[o.V.Station].Count)).ToList();
                int lost = clear.Sum(o => now[o.V.Station].Count);
                if (lost < bestLost) { bestPlace = pl; bestCount = c; bestLost = lost; bestClear = clear; }
            }
            if (bestPlace == null) return PickResult.Refuse("No room for that.");
            var res = new PickResult { Ok = true };
            foreach (var o in bestClear)
                foreach (var lv in o.Levels)
                    if (Picks.TryGetValue(lv.Station, out var was) && was != "empty") { Picks[lv.Station] = "empty"; res.Changed.Add(lv.Station); res.Cleared.Add(lv.Station); }
            var takers = Takers(bestPlace, line, real);
            foreach (var lv in takers)
            {
                var st = Sheet.Find(lv.Station);
                string pick = BayPick(st, st.FindFamily(line.Family), line.Version, bestCount / Math.Max(1, takers.Count)) ?? "empty";
                if (Picks[st.Id] != pick) { Picks[st.Id] = pick; res.Changed.Add(st.Id); }
            }
            foreach (var p in Layout.Bay) if (Picks.TryGetValue(p.Station, out var v) && v != "empty") res.Targets.Add(p.Station);
            if (res.Cleared.Count > 0) res.Message = "Cleared " + string.Join(", ", res.Cleared.Select(id => Sheet.Find(id)?.Short ?? id)) + " (overlap).";
            return res;
        }

        /// A dry run of BayAdd on a copy: (would it load, the loaded positions it would clear).
        public (bool Ok, List<string> Clears) BayAddDry(string family, string version)
        {
            var copy = Copy();
            var r = copy.BayAdd(family, version);
            return (r.Ok, r.Ok ? SideClears(e => e.BayAdd(family, version)) : new List<string>());
        }

        /// Loaded internal-stores positions that every store a FREE position takes would clear (its map cell is drawn blocked).
        public List<string> BayBlockedBy(BayPosition p)
        {
            var r = new List<string>();
            var st = p == null ? null : Sheet.Find(p.Station);
            if (st == null || !BayHasClashes || Resolved(st).Carries) return r;
            List<string> common = null;
            foreach (var a in p.Accepts)
            {
                var f = st.FindFamily(a.Family);
                if (f == null) continue;
                string v = DefaultVersion(st, f);
                int n = a.Counts.Count > 0 ? a.Counts.Min() : 1;
                string pick = BayPick(st, f, v, n);
                if (pick == null || Resolved(st, pick).Why != null) continue;
                var ids = Picking.Clears(Sheet, st, Resolved(st, pick), s => Resolved(s)).Where(id => Layout.FindBay(id) != null && Resolved(Sheet.Find(id)).Carries).ToList();
                common = common == null ? ids : common.Intersect(ids).ToList();
                if (common.Count == 0) return r;
            }
            return common ?? r;
        }

        /// The levels of a place that take a line (the ones a column fills together).
        static List<BayPosition> Takers(BaySeatPlace place, BayLine l, Func<BayPosition, BayLine, IList<int>> real) =>
            place.Levels.Count == 1 ? place.Levels : place.Levels.Where(x => real(x, l).Count > 0).ToList();

        /// Allocates the lines to the places (mixed loads: each position its own station, a stack column holds one store type
        /// on every level that takes it) and writes the picks. Nothing changes when they do not fit.
        public PickResult SetBayLines(IList<BayLine> lines) => SetBayLines(lines, null);

        /// On a sheet with bay relations the allocation never puts two stores that pass through each other together, and
        /// it keeps loaded stores where they are when it can (preferPicks: where a stock preset puts them, for LoadBayPreset).
        PickResult SetBayLines(IList<BayLine> lines, IDictionary<string, string> preferPicks)
        {
            var want = lines.Where(l => l != null && l.Count > 0).Select(l => l.Clone()).ToList();
            var places = BayPlaces();
            var real = BayCountsFn();
            var clash = PlaceClashFn(places, real);
            var before = BayLines();
            var seats = BayMatch.Allocate(places.Select(p => p.V).ToList(), want, PlaceCountsFn(places, real), 40000, clash, PreferFn(places, preferPicks ?? Picks));
            if (seats == null) return PickResult.Refuse(clash == null ? "That does not fit the bay (one store type per column, its levels load together)."
                                                                       : "That does not fit the bay (one store type per column, its levels load together; stores that pass through each other cannot both be loaded).");
            var res = new PickResult { Ok = true };
            foreach (var place in places)
            {
                var seat = seats.Find(s => s.Station == place.V.Station);
                var takers = seat == null ? new List<BayPosition>() : Takers(place, want[seat.Line], real);
                foreach (var p in place.Levels)
                {
                    var st = Sheet.Find(p.Station);
                    string pick = "empty";
                    if (seat != null && takers.Contains(p))
                    {
                        var line = want[seat.Line];
                        pick = BayPick(st, st.FindFamily(line.Family), line.Version, seat.Count / Math.Max(1, takers.Count)) ?? "empty";
                    }
                    if (Picks[st.Id] != pick) { Picks[st.Id] = pick; res.Changed.Add(st.Id); }
                }
            }
            // Hover preview: the positions loaded afterward are what the edit aims at; when no unit was given up, a
            // position it emptied only moved its store (a re-deal), so it is no clear either
            foreach (var p in Layout.Bay) if (Picks.TryGetValue(p.Station, out var v) && v != "empty") res.Targets.Add(p.Station);
            bool lost = before.Any(b => b.Count > want.Where(w => w.Family == b.Family && string.Equals(w.Version, b.Version, StringComparison.OrdinalIgnoreCase)).Sum(w => w.Count));
            if (!lost) foreach (var id in res.Changed) if (!res.Targets.Contains(id)) res.Targets.Add(id);
            return res;
        }

        public int BayFitsMore(IList<BayLine> lines, int index)
        {
            var places = BayPlaces(); var real = BayCountsFn();
            return BayMatch.FitsMore(places.Select(p => p.V).ToList(), lines, index, PlaceCountsFn(places, real), PlaceClashFn(places, real));
        }

        public int BayNextTotal(IList<BayLine> lines, int index, int dir)
        {
            var places = BayPlaces(); var real = BayCountsFn();
            return BayMatch.NextTotal(places.Select(p => p.V).ToList(), lines, index, dir, PlaceCountsFn(places, real), PlaceClashFn(places, real));
        }

        public int BayCapacity => Layout.Bay.Sum(p => p.MaxUnits);

        // ---------------------------------------------------------------- bay slots

        /// Slots a load takes at a position: the position has MaxUnits slots (the most stores of any family it takes), a store of a family
        /// it takes at most `max` of fills MaxUnits / max of them - so one MK 44 (one per position) fills a position that takes two Mk-81,
        /// two Mk-81 fill it too, one Mk-81 half of it. Rounded up, never more than the position has.
        public static int SlotsOf(BayPosition p, string family, int count)
        {
            if (p == null || count <= 0) return 0;
            int cap = p.MaxUnits;
            var a = family == null ? null : p.Find(family);
            int max = a == null || a.Max < 1 ? cap : a.Max;
            return Math.Max(1, Math.Min(cap, (int)Math.Ceiling(count * (double)cap / max - 1e-9)));
        }

        /// The families of the internal stores' Add list: every family a bay position takes, once, with a station family to read its
        /// versions / default from, in position order. Left out: families none of whose versions the running game has and
        /// families stock loads only for another nation's squadrons (HidesFamily; an Argentine S-2E keeps the A.244/S, a US one
        /// does not list it).
        public List<(string Family, StationFamily Fam, Station St)> BayFamilies()
        {
            var r = new List<(string, StationFamily, Station)>();
            foreach (var p in Layout.Bay)
            {
                var st = Sheet.Find(p.Station);
                foreach (var a in p.Accepts)
                {
                    if (r.Exists(x => x.Item1 == a.Family)) continue;
                    var f = st?.FindFamily(a.Family);
                    if (f == null) continue;
                    if (f.Versions.Count > 0 && f.Versions.All(v => Rules.InstalledReason(v, Sheet) != null)) continue;
                    if (HidesFamily(st, f)) continue;
                    // A family whose every version is a hidden mod duplicate on every bay position that takes it is not listed
                    // (or ranked below another store there by [Prefer]: HidesVersion, which checks the store origin itself)
                    if (HideModDuplicates && Layout.Bay.Where(q => q.Find(a.Family) != null).Select(q => Sheet.Find(q.Station)).Where(x => x != null)
                            .All(x => HidesAllVersions(x, x.FindFamily(a.Family)))) continue;
                    r.Add((a.Family, f, st));
                }
            }
            return r;
        }

        /// Slots of one store of a family at a position (SlotsOf for one).
        public static int SlotsPerStore(BayPosition p, string family) => SlotsOf(p, family, 1);

        /// Slots the position's load takes now (a stock pick without a family fills the position).
        public int BaySlotsAt(BayPosition p)
        {
            var st = p == null ? null : Sheet.Find(p.Station);
            var r = st == null ? null : Resolved(st);
            if (r == null || !r.Carries) return 0;
            return r.Fam == null ? p.MaxUnits : SlotsOf(p, r.Fam.Family, Math.Max(1, r.Count));
        }

        /// Bay slots in use - what the editor header, the tab label and the row's Bay square count ("4 of 4 slots"), not stores.
        public int BaySlotsUsed => Layout.Bay.Sum(BaySlotsAt);

        /// Weight of the internal stores (stores and the fuel they hold).
        public double BayKg
        {
            get
            {
                double kg = 0;
                foreach (var p in Layout.Bay) { var r = Resolved(Sheet.Find(p.Station)); if (r.Carries) kg += r.MassKg + r.FuelKg; }
                return kg;
            }
        }

        /// The stock presets' bay / buoy parts on offer for the unit's own nation and year: an entry is kept
        /// when one of its loadouts is offered (the nation's own variant, else the nation-less one - other nations' variants never);
        /// its name is rebuilt from the loadouts kept, without any nation suffix.
        public List<InternalPreset> OfferedInternal(List<InternalPreset> list, Func<string, string> shownName = null)
        {
            // The loadouts of ALM's list (MenuPresets) - a Default drops out of the merged names ("Default / ASW" ->
            // "ASW"), an entry of the Default alone drops out
            var keys = new HashSet<string>(MenuPresets(shownName).Select(p => p.Key), StringComparer.Ordinal);
            var r = new List<InternalPreset>();
            foreach (var p in list)
            {
                var kept = p.Loadouts.Where(keys.Contains).ToList();
                if (kept.Count == 0) continue;
                var names = kept.Select(k => { int i = k.IndexOf('@'); return i < 0 ? k : k.Substring(0, i); }).Distinct().ToList();
                r.Add(new InternalPreset
                {
                    Name = string.Join(" / ", names.Take(3)) + (names.Count > 3 ? " +" + (names.Count - 3) : ""),
                    Names = names, Loadouts = kept, Picks = p.Picks,
                });
            }
            return r;
        }

    }
}
