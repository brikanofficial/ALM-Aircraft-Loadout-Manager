using Alm.Core;
using Xunit;

namespace Alm.Tests
{
    /// Compact row grouping / ordering (FORMAT revision 7 and later), the internal-stores matcher and "fits", presets from stock.
    public class Rev7
    {
        static BayPosition P(string id, params (string Family, int[] Counts)[] acc)
        {
            var p = new BayPosition { Station = id, Short = id };
            foreach (var a in acc) p.Accepts.Add(new BayAccept { Family = a.Family, Counts = a.Counts.ToList() });
            return p;
        }
        static IList<int> C(BayPosition p, BayLine l) => p.Find(l.Family)?.Counts ?? new List<int>();
        static List<BayLine> L(params (string F, int N)[] l) => l.Select(x => new BayLine { Family = x.F, Version = x.F, Count = x.N }).ToList();

        [Fact] public void Matcher_places_mixed_units_most_constrained_first()
        {
            // CP-140-like: two big positions take torpedo / bomb / depth charge, two small ones depth charges only
            var pos = new List<BayPosition> { P("A", ("t", new[] { 1 }), ("b", new[] { 1 }), ("d", new[] { 1 })), P("B", ("t", new[] { 1 }), ("b", new[] { 1 }), ("d", new[] { 1 })),
                                              P("C", ("d", new[] { 1 })), P("D", ("d", new[] { 1 })) };
            var seats = BayMatch.Allocate(pos, L(("d", 3), ("t", 1)), C);
            Assert.NotNull(seats);
            Assert.Equal(4, seats.Count);
            Assert.Contains(seats, s => s.Line == 1 && (s.Station == "A" || s.Station == "B"));   // the torpedo on a big position
            Assert.Null(BayMatch.Allocate(pos, L(("t", 2), ("b", 1)), C));                        // 3 big-only units, 2 big positions
            Assert.Null(BayMatch.Allocate(pos, L(("d", 5)), C));
            Assert.Empty(BayMatch.Allocate(pos, L(), C));
        }

        [Fact] public void Fits_counts_what_the_matcher_can_still_place()
        {
            var pos = new List<BayPosition> { P("A", ("t", new[] { 1 }), ("d", new[] { 1 })), P("B", ("t", new[] { 1 }), ("d", new[] { 1 })), P("C", ("d", new[] { 1 })), P("D", ("d", new[] { 1 })) };
            var lines = L(("t", 1), ("d", 2));
            Assert.Equal(1, BayMatch.FitsMore(pos, lines, 0, C));        // one more torpedo (B)...
            Assert.Equal(1, BayMatch.FitsMore(pos, lines, 1, C));        // ... or one more depth charge, not both
            lines.Add(new BayLine { Family = "x", Version = "x", Count = 0 });
            Assert.Equal(0, BayMatch.FitsMore(pos, lines, 2, C));        // nothing takes x: "no room"
            var empty = L(("t", 0));
            Assert.Equal(2, BayMatch.FitsMore(pos, empty, 0, C));        // "up to 2"
        }

        [Fact] public void Multi_count_positions_hold_that_many_units_of_one_family()
        {
            // S-3A-like: two stations, each Mk 46 x2 only, Mk 82 x1-2; plus a rack taking GBU-53 x4 only
            var pos = new List<BayPosition> { P("B1", ("m46", new[] { 2 }), ("m82", new[] { 1, 2 })), P("B2", ("m46", new[] { 2 }), ("m82", new[] { 1, 2 })), P("R", ("g53", new[] { 4 })) };
            Assert.NotNull(BayMatch.Allocate(pos, L(("m82", 3)), C));                  // 2 + 1
            Assert.Null(BayMatch.Allocate(pos, L(("m82", 5)), C));
            Assert.Null(BayMatch.Allocate(pos, L(("m46", 1)), C));                     // only pairs
            var s = BayMatch.Allocate(pos, L(("m46", 2), ("m82", 2)), C);              // one station each: one store type per station
            Assert.NotNull(s); Assert.Equal(new[] { 2, 2 }, s.OrderBy(x => x.Station).Select(x => x.Count).ToArray());
            Assert.Null(BayMatch.Allocate(pos, L(("m46", 2), ("m82", 3)), C));
            var g = L(("g53", 0));
            Assert.Equal(4, BayMatch.NextTotal(pos, g, 0, +1, C));                      // + jumps to the next total that fits
            Assert.Equal(4, BayMatch.FitsMore(pos, g, 0, C));
            g[0].Count = 4;
            Assert.Equal(-1, BayMatch.NextTotal(pos, g, 0, +1, C));
            Assert.Equal(0, BayMatch.NextTotal(pos, g, 0, -1, C));                      // - from 4: nothing smaller fits, the line goes
            var m = L(("m46", 2));
            Assert.Equal(4, BayMatch.NextTotal(pos, m, 0, +1, C));
        }

        [Fact] public void Older_sheet_gets_a_derived_row_in_sheet_order()
        {
            var s = Sheet.Parse(Fx.Fighter());
            Assert.False(s.Layout.FromSheet);
            Assert.Equal(new[] { "L2", "L1", "C", "R1", "R2" }, s.Layout.Row.Select(r => r.Short).ToArray());
            Assert.All(s.Layout.Row, r => Assert.Empty(r.Slots));
            var p = Sheet.Parse(Fx.Patrol());
            Assert.Equal(new[] { "W1S3" }, p.Layout.Bay.Select(b => b.Station).ToArray());
            Assert.True(p.Layout.BuoysUnderBay);
            Assert.Contains(p.Layout.Row, r => r.Kind == "bay");
            Assert.Equal("ASW", p.Layout.BuoyPresets[0].Name);
        }

        [Fact] public void Revision_7_row_is_read_from_the_sheet()
        {
            string json = Fx.Fighter().Replace("\"format\":2,", "\"format\":2,\"revision\":7,\"layout\":{\"row\":[" +
                "{\"kind\":\"station\",\"station\":\"W1S1\",\"short\":\"L2\",\"side\":\"L\",\"slots\":[\"W1S2\"]}," +
                "{\"kind\":\"station\",\"station\":\"W1S5\",\"short\":\"C\",\"side\":\"C\",\"slots\":[]}," +
                "{\"kind\":\"station\",\"station\":\"W1S4\",\"short\":\"R2\",\"side\":\"R\",\"slots\":[\"W1S3\"]}],\"buoys_under_bay\":false," +
                "\"bay\":{\"positions\":[],\"presets\":[]},\"buoys\":{\"stations\":[],\"presets\":[]}},");
            var s = Sheet.Parse(json);
            Assert.True(s.Layout.FromSheet);
            Assert.Equal("L2[L1] C R2[R1]", Row(s));
        }

        static string Row(Sheet s) => string.Join(" ", s.Layout.Row.Select(r => r.Kind != "station" ? r.Kind
            : r.Short + (r.Slots.Count > 0 ? "[" + string.Join("|", r.Slots.Select(id => s.Find(id).Short)) + "]" : "")
                       + (r.Pods.Count > 0 ? "{" + string.Join(",", r.Pods.Select(id => s.Layout.FindPod(id).Short)) + "}" : "")));

        static Sheet Gen(string name)
        {
            string dir = Environment.GetEnvironmentVariable(TestEnv.Stations);
            string f = string.IsNullOrEmpty(dir) ? "" : Path.Combine(dir, name + ".json");
            if (!File.Exists(f)) return null;
            var s = Sheet.Parse(File.ReadAllText(f));
            return s.Revision >= 7 ? s : null;
        }

        [Fact] public void Generated_rows_of_the_reference_aircraft()
        {
            var want = new Dictionary<string, string>
            {
                ["usn_fa-18e"] = "L9 L8 L6[L7|L5] L3[L4|L2] L1 C R1 R3[R2|R4] R6[R5|R7] R8 R9",
                ["usmc_av-8b+"] = "L7 L5[L6|L4] L2[L3|L1] C2 C1 R2[R1|R3] R5[R4|R6] R7",
                ["usn_f-14a"] = "L6 L5 L4 L2/3[L1] C1[C2] R2/3[R1] R4 R5 R6",   // Left 2 + Left 3 one square (merged), the mirror too
                ["usn_a-7e"] = "L4 L3 L2 L1 R1 R2 R3 R4",
                ["usn_p-3c"] = "L4 L3 L2 L1 bay R1 R2 R3 R4",
                ["usn_a-6e"] = "L2 L1 C R1 R2",
            };
            if (Gen("fr_sa_342_gazelle") is Sheet g && g.Revision >= 8) want["fr_sa_342_gazelle"] = "L3{LP} L1 R1 R2 R3{RP}";
            // revision 11: the AV-8B+ TER positions are members of their pylons - one square per pylon
            if (Gen("usmc_av-8b+") is Sheet av && av.Revision >= 11) want["usmc_av-8b+"] = av.Find("W1S11") != null ? "L3 L2 L1 C3 C2[C1] R1 R2 R3" : "L3 L2 L1 C2 C1 R1 R2 R3";   // the 2026-12 mod update added the Litening station
            foreach (var kv in want)
            {
                var s = Gen(kv.Key);
                if (s == null) return;   // runs with ALM2_STATIONS set (revision 7)
                Assert.Equal(kv.Value, Row(s));
                Assert.Empty(s.Problems);
            }
        }

        [Fact] public void Generated_presets_from_stock_equal_the_plugins_own_derivation()
        {
            foreach (var name in new[] { "usn_p-3c", "rcaf_cp-140_late", "usn_s-3a", "usn_f-35c" })
            {
                var s = Gen(name);
                if (s == null) return;
                var mine = SheetLayout.PresetsFrom(s, new HashSet<string>(s.Layout.Bay.Select(p => p.Station)));
                bool names = s.Revision >= 8;   // revision 7 names carried a "(Nation)" suffix
                Assert.Equal(s.Layout.BayPresets.Select(p => (names ? p.Name : "") + ":" + string.Join(",", p.Loadouts) + ":" + string.Join(";", p.Picks.OrderBy(k => k.Key).Select(k => k.Key + "=" + k.Value))),
                             mine.Select(p => (names ? p.Name : "") + ":" + string.Join(",", p.Loadouts) + ":" + string.Join(";", p.Picks.OrderBy(k => k.Key).Select(k => k.Key + "=" + k.Value))));
                var buoys = SheetLayout.PresetsFrom(s, new HashSet<string>(s.Layout.BuoyStations));
                Assert.Equal(s.Layout.BuoyPresets.Count, buoys.Count);
            }
        }

        [Fact] public void Generated_cp140_mixed_bay_writes_every_position()
        {
            var s = Gen("rcaf_cp-140_late");
            if (s == null) return;
            Assert.Equal(16, s.Layout.Bay.Count);
            Assert.Equal(7, s.Layout.Bay.SelectMany(p => p.Accepts.Select(a => a.Family)).Distinct().Count());
            var e = new Editor(s) { Year = 1990 };
            string V(string fam) => Picking.DefaultVersion(s, s.Stations.SelectMany(x => x.Families).First(f => f.Family == fam), 1990);
            // the mod's depth-charge stations B2 / B3 / B14 / B15 pass through the Mk 46 on B8 / B10, B1 / B13 through a store
            // in column K1, B4 / B16 through one in K4 (exact triangle contacts, build/bay_check.json). With the four Mk 46 (K2 + K3,
            // levels together) and two Mk 82 (one column) only four depth charges fit; 8 of them (14 units) clash.
            var lines = new List<BayLine>
            {
                new BayLine { Family = "mk-46", Version = V("mk-46"), Count = 4 },
                new BayLine { Family = "mk-54:airdepthcharge", Version = V("mk-54:airdepthcharge"), Count = s.Revision >= 10 && e.BayHasClashes ? 4 : 8 },
                new BayLine { Family = "mk-82", Version = V("mk-82"), Count = 2 },
            };
            int dc = lines[1].Count, total = 6 + dc;
            var r = e.SetBayLines(lines);
            Assert.True(r.Ok, r.Message);
            var back = e.BayLines();
            Assert.Equal(total, back.Sum(l => l.Count));
            Assert.Equal(4, back.Where(l => l.Family == "mk-46").Sum(l => l.Count));
            Assert.Equal(dc, back.Where(l => l.Family == "mk-54:airdepthcharge").Sum(l => l.Count));
            Assert.DoesNotContain(e.Blockers(), b => b.StartsWith("Bay"));
            Assert.Equal(e.BayHasClashes ? 0 : 2, e.BayFitsMore(back, back.FindIndex(l => l.Family == "mk-54:airdepthcharge")));   // 16 - 14 without clashes
            Assert.Equal(0, e.BayFitsMore(back, back.FindIndex(l => l.Family == "mk-46")));                  // torpedoes: 4 positions only
            if (e.BayHasClashes)
            {
                var more = back.Select(l => l.Clone()).ToList(); more.First(l => l.Family == "mk-54:airdepthcharge").Count = 8;
                Assert.False(e.SetBayLines(more).Ok);                                                         // the mix with 8 clashes
                Assert.Equal(total, e.BayUnits());
            }
            lines[0].Count = 5;
            Assert.False(e.SetBayLines(lines).Ok);                                                            // a 5th torpedo has no place
            Assert.Equal(total, e.BayUnits());                                                                  // and nothing changed
            foreach (var p in s.Layout.Bay) Assert.Null(e.Resolved(s.Find(p.Station)).Why);
        }

        [Fact] public void Generated_p3c_bay_and_buoy_presets_load()
        {
            var s = Gen("usn_p-3c");
            if (s == null) return;
            var e = new Editor(s) { Year = 1985 };
            e.Clear();
            var pre = e.OfferedInternal(s.Layout.BayPresets);
            Assert.NotEmpty(pre);
            e.LoadBayPreset(pre[0]);
            Assert.Equal(pre[0].Picks.Count, e.BayUnits());
            var bp = e.OfferedInternal(s.Layout.BuoyPresets);
            Assert.NotEmpty(bp);
            e.LoadBuoyPreset(bp[0]);
            Assert.True(e.BuoysUsed > 0 && e.BuoysUsed <= 84);
            e.MaxBuoyTypes = 4;
            var t = s.Buoys.Types.First(x => e.BuoyReason(x) == null);
            int n0 = e.Buoys.Where(b => b.Store == t.Store).Sum(b => b.Count);
            int n1 = e.StepBuoys(t.Store, -4);
            Assert.Equal(Math.Max(0, n0 - 4), Math.Max(0, n1));
            Assert.Equal("active", s.Buoys.FindType("usn_ssq-62").Role);
        }

        /// Bay singles - smaller versions of a stock group built in memory, + and − by one.
        [Fact] public void Generated_s3a_and_f35c_bay_singles()
        {
            var s = Gen("usn_s-3a");
            if (s == null || s.Revision < 8) return;
            var e = new Editor(s) { Year = 1985 };
            e.Clear();
            string v = Picking.DefaultVersion(s, s.Stations.SelectMany(x => x.Families).First(f => f.Family == "mk-46"), 1985);
            var lines = new List<BayLine> { new BayLine { Family = "mk-46", Version = v, Count = 0 } };
            Assert.Equal(1, e.BayNextTotal(lines, 0, +1));
            Assert.Equal(4, e.BayFitsMore(lines, 0));
            lines[0].Count = 1;
            Assert.True(e.SetBayLines(lines).Ok);
            var r = s.Layout.Bay.Select(p => e.Resolved(s.Find(p.Station))).Single(x => x.Carries);
            Assert.Equal(1, r.Count); Assert.Null(r.Why);
            Assert.True(r.Group != null || r.Container != null);                          // an in-memory group of the stock group's positions
            var plan = Plan.Build(s, e.ToDef(), 1985);
            Assert.True(plan.Ok, string.Join("; ", plan.Errors));
            lines = e.BayLines(); lines[0].Count = 3;
            Assert.True(e.SetBayLines(lines).Ok);                                         // 2 + 1
            Assert.Equal(3, e.BayUnits());
            Assert.Equal(2, e.BayNextTotal(e.BayLines(), 0, -1));
            var f = Gen("usn_f-35c");
            if (f == null) return;
            var e2 = new Editor(f) { Year = 2025 };
            e2.Clear();
            var fam = f.Stations.SelectMany(x => x.Families).First(x => x.Family == "gbu-53");
            var l2 = new List<BayLine> { new BayLine { Family = "gbu-53", Version = Picking.DefaultVersion(f, fam, 2025), Count = 1 } };
            Assert.True(e2.SetBayLines(l2).Ok);
            Assert.Equal(1, e2.BayUnits());
            var p2 = Plan.Build(f, e2.ToDef(), 2025);
            Assert.True(p2.Ok, string.Join("; ", p2.Errors));
        }

        /// The Gazelle's SNEB tubes are two pods in the normal row; a pod fills its 5 tubes at once, mirror fills the
        /// other side, and the pod part shows as in the stock CAS loadout.
        [Fact] public void Generated_gazelle_rocket_pods()
        {
            var s = Gen("fr_sa_342_gazelle");
            if (s == null || s.Revision < 8) return;
            Assert.Equal("L3{LP} L1 R1 R2 R3{RP}", Row(s));
            Assert.False(s.Layout.HasBay);
            var e = new Editor(s) { Year = 1990 };
            e.Clear();
            var empty = Plan.Build(s, e.ToDef(), 1990);
            var lp = s.Layout.Pods.First(p => p.Short == "LP");
            Assert.Equal(5, lp.Stations.Count);
            Assert.Equal("SNEB pod ×5", lp.Choices[0].Name);
            var r = e.SetPod(lp, 0);
            Assert.True(r.Ok, r.Message);
            Assert.Equal(5, e.PodLoaded(lp));
            Assert.Equal(0, e.PodChoiceIndex(lp));
            var rp = e.MirrorPod(lp);
            Assert.NotNull(rp); Assert.Equal(5, e.PodLoaded(rp));                         // Mirror on: the right pod too
            var plan = Plan.Build(s, e.ToDef(), 1990);
            Assert.True(plan.Ok, string.Join("; ", plan.Errors));
            var cas = new Editor(s) { Year = 1990 }; cas.LoadPreset(s.Presets.First(p => p.Name == "CAS"));
            var casPlan = Plan.Build(s, cas.ToDef(), 1990);
            foreach (var part in casPlan.Hide.Count < empty.Hide.Count ? empty.Hide.Except(casPlan.Hide) : Enumerable.Empty<string>())
                if (part.IndexOf("FFAR", StringComparison.OrdinalIgnoreCase) >= 0) Assert.DoesNotContain(part, plan.Hide);   // shown like stock CAS
            Assert.True(e.SetPod(lp, -1).Ok);
            Assert.Equal(0, e.PodLoaded(lp)); Assert.Equal(0, e.PodLoaded(rp));
        }

        /// Presets of the unit's own nation only (nation-less + its own variants), names without a nation suffix.
        [Fact] public void Generated_p3c_presets_of_the_own_nation_only()
        {
            var s = Gen("usn_p-3c");
            if (s == null || s.Revision < 8) return;
            foreach (var nation in new[] { "", "US", "Japan" })
            {
                var e = new Editor(s) { Year = 1990, Nation = nation };
                var offered = e.OfferedInternal(s.Layout.BayPresets).Concat(e.OfferedInternal(s.Layout.BuoyPresets)).ToList();
                Assert.NotEmpty(offered);
                foreach (var p in offered)
                {
                    Assert.DoesNotContain("(", p.Name);
                    Assert.All(p.Loadouts, k => Assert.True(!k.Contains('@') || k.EndsWith("@" + nation, StringComparison.Ordinal), k));
                }
            }
        }

        [Fact] public void Generated_fa18e_side_slot_blocked_by_its_pylon()
        {
            var s = Gen("usn_fa-18e");
            if (s == null) return;
            var e = new Editor(s) { Year = 2010 };
            e.Clear();
            var l6 = s.Stations.First(x => x.Short == "L6"); var l7 = s.Stations.First(x => x.Short == "L7");
            Assert.Equal(l6.Id, l7.SlotOf);
            bool found = false;
            foreach (var f in l6.Families)
            {
                e.Clear();
                string pick = e.DefaultPick(l6, f);
                if (pick == null || !e.Pick(l6.Id, pick).Ok) continue;
                if (e.BlockedBy(l7).Contains(l6.Id)) { found = true; break; }
            }
            Assert.True(found);
        }

        [Fact] public void Generated_sheets_every_station_once_in_the_row_or_the_internal_stores()
        {
            string dir = Environment.GetEnvironmentVariable(TestEnv.Stations);
            if (string.IsNullOrEmpty(dir) || !Directory.Exists(dir)) return;
            int n = 0;
            foreach (var f in Directory.GetFiles(dir, "*.json"))
            {
                var s = Sheet.Parse(File.ReadAllText(f));
                if (!s.Usable) continue;
                n++;
                Assert.Equal(s.Revision >= 7, s.Layout.FromSheet);   // older sheets: the plugin derives the row
                var seen = new List<string>();
                foreach (var r in s.Layout.Row) { if (r.Kind == "station") seen.Add(r.Station); seen.AddRange(r.Merged.Skip(1)); seen.AddRange(r.Slots); foreach (var pid in r.Pods) seen.AddRange(s.Layout.FindPod(pid).Stations); }
                seen.AddRange(s.Layout.Bay.Select(p => p.Station));
                Assert.Equal(seen.Count, seen.Distinct().Count());
                foreach (var st in s.PylonStations) Assert.Contains(st.Id, seen);
                // strict left -> center -> right order of the main squares
                var sides = s.Layout.Row.Where(r => r.Kind == "station").Select(r => s.Find(r.Station).Side).ToList();
                Assert.Equal(sides.OrderBy(x => x == "L" ? 0 : x == "C" ? 1 : 2).ToList(), sides);
            }
            Assert.True(n > 400);
        }

        /// Every aircraft with internal stores: "up to N" of every family it takes (the pop-up's Add list) stays fast.
        [Fact] public void Generated_internal_stores_fits_for_every_family_is_fast()
        {
            string dir = Environment.GetEnvironmentVariable(TestEnv.Stations);
            if (string.IsNullOrEmpty(dir) || !Directory.Exists(dir)) return;
            var slow = new List<string>(); var report = new List<string>();
            foreach (var f in Directory.GetFiles(dir, "*.json"))
            {
                var s = Sheet.Parse(File.ReadAllText(f));
                if (!s.Usable || s.Revision < 7 || !s.Layout.HasBay) continue;
                var e = new Editor(s) { Year = 1990 };
                var p0 = e.VisiblePresets().FirstOrDefault(); if (p0 != null) e.LoadPreset(p0);
                var sw = System.Diagnostics.Stopwatch.StartNew();
                var fams = s.Layout.Bay.SelectMany(p => p.Accepts.Select(a => a.Family)).Distinct().ToList();
                var lines = e.BayLines();
                var fits = new List<string>();
                foreach (var fam in fams)
                {
                    var st = s.Layout.Bay.Select(p => s.Find(p.Station)).First(x => x.FindFamily(fam) != null);
                    var trial = lines.Select(l => l.Clone()).ToList();
                    int idx = trial.FindIndex(l => l.Family == fam);
                    if (idx < 0) { trial.Add(new BayLine { Family = fam, Version = Picking.DefaultVersion(s, st.FindFamily(fam), 1990), Count = 0 }); idx = trial.Count - 1; }
                    fits.Add(fam + "+" + e.BayFitsMore(trial, idx));
                }
                sw.Stop();
                report.Add(s.Aircraft + " " + sw.ElapsedMilliseconds + " ms " + s.Layout.Bay.Count + " pos: " + string.Join(" ", fits));
                if (sw.ElapsedMilliseconds > 1500) slow.Add(s.Aircraft + " " + sw.ElapsedMilliseconds + " ms");
            }
            try { File.WriteAllLines(Path.Combine(Path.GetTempPath(), "alm_fits_report.txt"), report); } catch { }
            Assert.Empty(slow);
        }

        /// Addendum 2: stacked (multi-level) bays - a column holds one store type, its levels load together.
        static void ColumnsHold(Sheet s, Editor e)
        {
            foreach (var c in s.Layout.Columns)
            {
                var fams = c.Stations.Select(id => e.Resolved(s.Find(id))).Where(r => r.Carries).Select(r => r.Fam.Family + "|" + r.Version).Distinct().ToList();
                Assert.True(fams.Count <= 1, c.Id + ": " + string.Join(", ", fams));
            }
        }

        [Fact] public void Generated_p3c_stack_columns_load_in_pairs()
        {
            var s = Gen("usn_p-3c");
            if (s == null || s.Revision < 9) return;
            Assert.Equal(4, s.Layout.Columns.Count);
            Assert.All(s.Layout.Columns, c => Assert.Equal(2, c.Stations.Count));
            var e = new Editor(s) { Year = 1985 };
            e.Clear();
            var fam = s.Stations.SelectMany(x => x.Families).First(f => f.Family == "mk-46");
            var bomb = s.Stations.SelectMany(x => x.Families).First(f => f.Family == "mk-82");
            var lines = new List<BayLine> { new BayLine { Family = "mk-46", Version = Picking.DefaultVersion(s, fam, 1985), Count = 0 } };
            Assert.Equal(2, e.BayNextTotal(lines, 0, +1));                     // steps by the column depth: 2, 4, 6, 8
            Assert.Equal(8, e.BayFitsMore(lines, 0));
            lines[0].Count = 3;
            Assert.False(e.SetBayLines(lines).Ok);
            lines[0].Count = 4;
            lines.Add(new BayLine { Family = "mk-82", Version = Picking.DefaultVersion(s, bomb, 1985), Count = 2 });
            Assert.True(e.SetBayLines(lines).Ok);
            Assert.Equal(6, e.BayUnits());
            ColumnsHold(s, e);
            Assert.All(s.Layout.Columns, c => Assert.True(c.Stations.All(id => e.Resolved(s.Find(id)).Carries) || c.Stations.All(id => !e.Resolved(s.Find(id)).Carries)));
            Assert.Equal(2, e.BayNextTotal(e.BayLines(), e.BayLines().FindIndex(l => l.Family == "mk-46"), -1));
            // stock Recon (4 Mk 46 on the upper level only) is loaded as two full columns
            var recon = new Editor(s) { Year = 1985, Nation = "" };
            var pre = recon.OfferedInternal(s.Layout.BayPresets).First(p => p.Names.Contains("Recon"));
            var r = recon.LoadBayPreset(pre);
            Assert.True(r.Ok); Assert.NotEqual("", r.Message);
            Assert.Equal(4, recon.BayUnits());
            ColumnsHold(s, recon);
            Assert.Equal(2, s.Layout.Columns.Count(c => c.Stations.All(id => recon.Resolved(s.Find(id)).Carries)));
        }

        [Fact] public void Generated_cp140_single_level_stores_go_alone()
        {
            var s = Gen("rcaf_cp-140_late");
            if (s == null || s.Revision < 9) return;
            var e = new Editor(s) { Year = 1990 };
            e.Clear();
            // Mk 83: upper level only. GBU-16 (game stations 11-14, "Upper ... rear offset (for GBUs)", y -0.605): lower level up to
            // revision 9 (first-fit grouping), upper level from revision 10 (nearest-fit, mirror-aware grouping)
            foreach (var family in new[] { "mk-83", "gbu-16" })
            {
                e.Clear();
                var f = s.Stations.SelectMany(x => x.Families).First(x => x.Family == family);
                var lines = new List<BayLine> { new BayLine { Family = family, Version = Picking.DefaultVersion(s, f, 1990), Count = 1 } };
                Assert.True(e.SetBayLines(lines).Ok, family);
                var pos = s.Layout.Bay.Single(p => e.Resolved(s.Find(p.Station)).Carries);
                var col = s.Layout.FindColumn(pos.Column);
                Assert.NotNull(col);
                Assert.Equal(1, col.Stations.Count(id => e.Resolved(s.Find(id)).Carries));   // the other level stays empty
                Assert.Equal(family == "mk-83" || s.Revision >= 10 ? 0 : 1, col.Stations.IndexOf(pos.Station));   // top level first
            }
        }

        [Fact] public void Generated_columns_match_the_plugins_own_detection()
        {
            string dir = Environment.GetEnvironmentVariable(TestEnv.Stations);
            if (string.IsNullOrEmpty(dir) || !Directory.Exists(dir)) return;
            int n = 0;
            foreach (var f in Directory.GetFiles(dir, "*.json"))
            {
                var s = Sheet.Parse(File.ReadAllText(f));
                if (!s.Usable || s.Revision < 9) continue;
                var mine = new SheetLayout { Bay = s.Layout.Bay.Select(p => new BayPosition { Station = p.Station, X = p.X, Y = p.Y, Z = p.Z }).ToList() };
                mine.DetectColumns();
                Assert.Equal(s.Layout.Columns.Select(c => string.Join(",", c.Stations)), mine.Columns.Select(c => string.Join(",", c.Stations)));
                n += s.Layout.Columns.Count > 0 ? 1 : 0;
            }
            Assert.True(n == 0 || n >= 17);
        }

        [Fact] public void Generated_il38_stacked_group_loads_whole()
        {
            var s = Gen("wp_il-38");
            if (s == null || s.Revision < 9) return;
            var e = new Editor(s) { Year = 1990 };
            e.Clear();
            var f = s.Stations.SelectMany(x => x.Families).First(x => x.Family == "at-2");
            var lines = new List<BayLine> { new BayLine { Family = "at-2", Version = Picking.DefaultVersion(s, f, 1990), Count = 0 } };
            Assert.Equal(4, e.BayNextTotal(lines, 0, +1));     // AT-2 x4 in two levels: no singles
        }
    }
}
