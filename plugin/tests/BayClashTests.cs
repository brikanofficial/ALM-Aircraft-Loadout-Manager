using Alm.Core;
using Xunit;

namespace Alm.Tests
{
    /// Clashes between internal-bay positions (FORMAT 4 conflict rows / 3c clears between two bay stations). The matcher
    /// never places two stores that pass through each other, the "+" of the internal stores window clears what a new store needs (as a
    /// pick on the wings does) or is refused when no free position takes it, and the hover preview (SideClears) names exactly the
    /// positions the click empties. Sheets without bay relations match as if no store could clash.
    public class BayClashTests
    {
        static BayPosition P(string id, params (string Family, int[] Counts)[] acc)
        {
            var p = new BayPosition { Station = id, Short = id };
            foreach (var a in acc) p.Accepts.Add(new BayAccept { Family = a.Family, Counts = a.Counts.ToList() });
            return p;
        }
        static IList<int> C(BayPosition p, BayLine l) => p.Find(l.Family)?.Counts ?? new List<int>();
        static List<BayLine> L(params (string F, int N)[] l) => l.Select(x => new BayLine { Family = x.F, Version = x.F, Count = x.N }).ToList();

        [Fact] public void Matcher_never_puts_two_clashing_seats_together()
        {
            var pos = new List<BayPosition> { P("A", ("m", new[] { 1 }), ("b", new[] { 1 })), P("B", ("m", new[] { 1 }), ("b", new[] { 1 })), P("C", ("b", new[] { 1 })) };
            // a missile on A passes through a bomb on B (either way round)
            Func<BayPosition, BayLine, int, BayPosition, BayLine, int, bool> clash = (pa, la, ca, pb, lb, cb) =>
                (pa.Station == "A" && la.Family == "m" && pb.Station == "B" && lb.Family == "b") || (pb.Station == "A" && lb.Family == "m" && pa.Station == "B" && la.Family == "b");
            for (int run = 0; run < 2; run++)
            {
                var s = BayMatch.Allocate(pos, L(("m", 1), ("b", 2)), C, 40000, clash, run == 0 ? null : (p, l) => p.Station == "A" && l.Family == "m");
                Assert.NotNull(s);
                Assert.Equal(3, s.Count);
                Assert.False(s.Exists(x => x.Station == "A" && x.Line == 0) && s.Exists(x => x.Station == "B" && x.Line == 1));
            }
            Assert.NotNull(BayMatch.Allocate(pos, L(("m", 2), ("b", 1)), C, 40000, clash));  // missiles on A and B, the bomb on C
            Func<BayPosition, BayLine, int, BayPosition, BayLine, int, bool> all = (pa, la, ca, pb, lb, cb) => la.Family != lb.Family;
            Assert.Null(BayMatch.Allocate(pos, L(("m", 1), ("b", 2)), C, 40000, all));          // every missile / bomb pair clashes
            Assert.NotNull(BayMatch.Allocate(pos, L(("m", 1), ("b", 2)), C));                    // without clashes it fits
        }

        [Fact] public void Matcher_with_clashes_finds_what_fits_and_prefers_the_current_seats()
        {
            var pos = new List<BayPosition> { P("A", ("m", new[] { 1 }), ("b", new[] { 1 })), P("B", ("m", new[] { 1 }), ("b", new[] { 1 })), P("C", ("b", new[] { 1 })) };
            Func<BayPosition, BayLine, int, BayPosition, BayLine, int, bool> clash = (pa, la, ca, pb, lb, cb) =>
                (pa.Station == "C" || pb.Station == "C") && la.Family != lb.Family;            // C's bomb clashes with any missile
            var s = BayMatch.Allocate(pos, L(("m", 1), ("b", 1)), C, 40000, clash, (p, l) => p.Station == "B" && l.Family == "b");
            Assert.NotNull(s);
            Assert.Contains(s, x => x.Station == "B" && x.Line == 1);                              // the preferred seat is kept
            Assert.Contains(s, x => x.Station == "A" && x.Line == 0);
            Assert.Equal(0, BayMatch.FitsMore(pos, L(("m", 1), ("b", 1)), 1, C, clash));          // a second bomb only fits on C: clashes
            Assert.Equal(1, BayMatch.FitsMore(pos, L(("m", 1), ("b", 1)), 1, C));                 // (it would without the clash)
            Assert.Equal(-1, BayMatch.NextTotal(pos, L(("m", 2), ("b", 0)), 1, +1, C, clash));   // missiles on A and B: C's bomb clashes
            Assert.Equal(2, BayMatch.NextTotal(pos, L(("m", 0), ("b", 1)), 1, +1, C, clash));
        }

        static Sheet Gen(string name)
        {
            string dir = Environment.GetEnvironmentVariable(TestEnv.Stations);
            string f = string.IsNullOrEmpty(dir) ? "" : Path.Combine(dir, name + ".json");
            return File.Exists(f) ? Sheet.Parse(File.ReadAllText(f)) : null;
        }

        static IEnumerable<Sheet> Sheets()
        {
            string dir = Environment.GetEnvironmentVariable(TestEnv.Stations);
            if (string.IsNullOrEmpty(dir) || !Directory.Exists(dir)) yield break;
            foreach (var f in Directory.GetFiles(dir, "*.json").OrderBy(x => x, StringComparer.Ordinal))
            {
                var s = Sheet.Parse(File.ReadAllText(f));
                if (s.Usable && s.Revision >= 10 && s.Layout.HasBay) yield return s;
            }
        }

        static List<string> Clashing(Editor e)
        {
            var loaded = e.Layout.Bay.Select(p => e.Sheet.Find(p.Station)).Where(st => st != null && e.Resolved(st).Carries).ToList();
            var r = new List<string>();
            for (int i = 0; i < loaded.Count; i++)
                for (int j = i + 1; j < loaded.Count; j++)
                    if (e.PicksClash(loaded[i], e.Pick(loaded[i]), loaded[j], e.Pick(loaded[j]))) r.Add(loaded[i].Short + "/" + loaded[j].Short);
            return r;
        }

        [Fact] public void Generated_j35_stock_bay_loads_stay_exact()
        {
            var s = Gen("plan_j-35");
            if (s == null) return;
            var e = new Editor(s) { Year = 2030, EnforceNations = false };
            if (!e.BayHasClashes) return;                                                           // sheets without bay clash rows
            foreach (var p in s.Presets.Where(x => x.Picks.Count > 0))
            {
                e.LoadPreset(p);
                Assert.Empty(Clashing(e));
                Assert.DoesNotContain(e.Notes(), n => n.Contains("pass through"));
                foreach (var kv in p.Picks) Assert.Equal(kv.Value, e.Picks[kv.Key]);
            }
            // the internal stores window's presets: the bay part lands exactly where stock puts it
            foreach (var ip in s.Layout.BayPresets)
            {
                e.Clear();
                var r = e.LoadBayPreset(ip);
                Assert.True(r.Ok, r.Message);
                foreach (var pos in s.Layout.Bay)
                    Assert.Equal(ip.Picks.TryGetValue(pos.Station, out var want) ? want : "empty", e.Picks[pos.Station]);
                Assert.Empty(Clashing(e));
            }
        }

        [Fact] public void Generated_j35_plus_clears_the_bombs_a_missile_passes_through()
        {
            var s = Gen("plan_j-35");
            if (s == null) return;
            var e = new Editor(s) { Year = 2030, EnforceNations = false };
            if (!e.BayHasClashes) return;
            Station By(string sh) => s.Stations.First(x => x.Short == sh);
            e.LoadPreset(s.Presets.First(p => p.Name == "Strike"));
            var lines = e.BayLines();
            Assert.Equal(7, lines.Sum(l => l.Count));                                               // PL-10, 2 PL-15, 4 LS-6 250
            string v = e.Resolved(By("B9")).Version;                                                 // the stock PL-15 version
            int pl15 = lines.Where(l => l.Family == "pl-15").Sum(l => l.Count);
            // B7 is the only free position that takes a PL-15; it passes through the LS-6 250 on B3 and B10 (1.11 / 1.12)
            var preview = e.SideClears(x => x.BayAdd("pl-15", v)).OrderBy(x => x, StringComparer.Ordinal).ToList();
            var dry = e.BayAddDry("pl-15", v);
            Assert.True(dry.Ok);
            Assert.Equal(7, e.BayUnits());                                                             // the dry runs changed nothing
            var res = e.BayAdd("pl-15", v);
            Assert.True(res.Ok, res.Message);
            Assert.Equal(new[] { By("B10").Id, By("B3").Id }.OrderBy(x => x, StringComparer.Ordinal), preview);
            Assert.Equal(preview, res.Cleared.OrderBy(x => x, StringComparer.Ordinal).ToList());
            Assert.Equal(preview, dry.Clears.OrderBy(x => x, StringComparer.Ordinal).ToList());
            Assert.Contains("Cleared", res.Message);
            Assert.Equal(pl15 + 1, e.BayLines().Where(l => l.Family == "pl-15").Sum(l => l.Count));
            Assert.True(e.Resolved(By("B7")).Carries);
            Assert.Empty(Clashing(e));
            Assert.False(e.Resolved(By("B3")).Carries); Assert.False(e.Resolved(By("B10")).Carries);
            // the free B1 now cannot take its LS-6 250 without clearing the PL-10 on B5 (the row with the PL-15 on B9 is not
            // enforced): shown blocked
            var blocked = e.BayBlockedBy(s.Layout.FindBay(By("B1").Id));
            bool b9 = s.Conflicts.Any(c => c.Blocks && new[] { c.A, c.B }.Contains(By("B1").Id) && new[] { c.A, c.B }.Contains(By("B9").Id)
                                           && new[] { c.AOption, c.BOption }.Contains("1.2:plaaf_pl-15_s"));
            var want = b9 ? new[] { By("B5").Id, By("B9").Id } : new[] { By("B5").Id };
            Assert.Equal(want.OrderBy(x => x, StringComparer.Ordinal), blocked.OrderBy(x => x, StringComparer.Ordinal));
            // a pick through the generic pick path clears the same way (conflict rows)
            var r2 = e.Pick(By("B3").Id, "1.11:plaaf_ls-6_250");
            Assert.True(r2.Ok);
            Assert.Contains(By("B7").Id, r2.Cleared);
            Assert.Empty(Clashing(e));
        }

        [Fact] public void Generated_bay_edits_never_leave_a_clash_and_previews_match()
        {
            int sheets = 0, adds = 0, withClears = 0; var bad = new List<string>();
            foreach (var s in Sheets())
            {
                var e0 = new Editor(s) { Year = 2030, EnforceNations = false };
                if (!e0.BayHasClashes) continue;
                sheets++;
                var starts = new List<StockPreset> { null };
                starts.AddRange(s.Presets.Where(p => p.Picks.Keys.Any(k => s.Layout.FindBay(k) != null)));
                foreach (var p in starts)
                {
                    var fams = s.Layout.Bay.SelectMany(b => b.Accepts.Select(a => a.Family)).Distinct().ToList();
                    foreach (var fam in fams)
                    {
                        var e = new Editor(s) { Year = 2030, EnforceNations = false };
                        if (p != null) e.LoadPreset(p);
                        var sf = s.Layout.Bay.Select(b => s.Find(b.Station)?.FindFamily(fam)).First(x => x != null);
                        string v = Picking.DefaultVersion(s, sf, e.Year);
                        for (int step = 0; step < 6; step++)
                        {
                            var before = new Dictionary<string, string>(e.Picks);
                            var preview = e.SideClears(x => x.BayAdd(fam, v)).OrderBy(x => x, StringComparer.Ordinal).ToList();
                            bool same = before.All(kv => e.Picks[kv.Key] == kv.Value);
                            var res = e.BayAdd(fam, v);
                            adds++;
                            var lost = before.Where(kv => kv.Value != "empty" && e.Picks[kv.Key] != kv.Value && !res.Targets.Contains(kv.Key)).Select(kv => kv.Key).OrderBy(x => x, StringComparer.Ordinal).ToList();
                            var cl = Clashing(e);
                            if (!same || !preview.SequenceEqual(lost) || cl.Count > 0 || (res.Ok && !preview.SequenceEqual(res.Cleared.Distinct().OrderBy(x => x, StringComparer.Ordinal))))
                                bad.Add(s.Aircraft + " " + (p?.Key ?? "empty") + " +" + fam + " step " + step + ": preview [" + string.Join(",", preview) + "] lost [" + string.Join(",", lost) + "] clash [" + string.Join(",", cl) + "]" + (same ? "" : " (dry run changed the editor)"));
                            if (preview.Count > 0) withClears++;
                            if (!res.Ok) break;
                        }
                    }
                }
            }
            Assert.True(bad.Count == 0, string.Join("\n", bad.Take(20)));
            if (sheets > 0) Assert.True(withClears > 0, "no add cleared anything (" + adds + " adds on " + sheets + " sheets)");
        }

        /// Every stock preset of a sheet with bay relations loads without a clash, and the internal stores window's bay presets land
        /// exactly where stock puts them - except presets that break the column rule (stock_breaks: CP-140 ASWHunter, CP-107
        /// ASWLongRange), which load with the columns filled together.
        [Fact] public void Generated_stock_bay_presets_stay_exact_on_sheets_with_bay_relations()
        {
            int presets = 0, exact = 0; var bad = new List<string>();
            foreach (var s in Sheets())
            {
                var e = new Editor(s) { Year = 2030, EnforceNations = false };
                if (!e.BayHasClashes) continue;
                foreach (var p in s.Presets.Where(x => x.Picks.Count > 0))
                {
                    e.LoadPreset(p);
                    if (Clashing(e).Count > 0) bad.Add(s.Aircraft + " " + p.Key + ": stock clashes " + string.Join(",", Clashing(e)));
                }
                foreach (var ip in s.Layout.BayPresets)
                {
                    bool breaks = s.Layout.Columns.Any(c =>
                    {
                        var fams = c.Stations.Where(ip.Picks.ContainsKey).Select(id => e.Resolved(s.Find(id), ip.Picks[id]).Fam?.Family).Distinct().ToList();
                        if (fams.Count == 0) return false;
                        if (fams.Count > 1) return true;
                        return c.Stations.Count(id => s.Find(id)?.FindFamily(fams[0]) != null) != c.Stations.Count(ip.Picks.ContainsKey);
                    });
                    e.Clear();
                    var r = e.LoadBayPreset(ip);
                    presets++;
                    // where stock puts it: the same game station, store and count on every position (the pick text may name another
                    // stock option of the family that loads the same store there - the count table's entry)
                    bool same = s.Layout.Bay.All(pos =>
                    {
                        var st = s.Find(pos.Station);
                        var a = e.Resolved(st, ip.Picks.TryGetValue(pos.Station, out var w) ? w : "empty"); var b = e.Resolved(st);
                        return a.Carries == b.Carries && (!a.Carries || (a.System == b.System && a.GameStation == b.GameStation && a.Count == b.Count
                                                                         && string.Equals(a.Version, b.Version, StringComparison.OrdinalIgnoreCase)));
                    });
                    if (same) exact++;
                    if (!r.Ok || (!same && !breaks) || Clashing(e).Count > 0)
                        bad.Add(s.Aircraft + " bay preset " + ip.Name + ": ok " + r.Ok + " exact " + same + " breaks " + breaks + " clash " + string.Join(",", Clashing(e)));
                }
            }
            Assert.True(bad.Count == 0, string.Join("\n", bad.Take(20)));
        }

        [Fact] public void Sheets_without_bay_relations_have_no_bay_clashes()
        {
            var s = Gen("usn_p-3c");
            if (s == null) return;
            var e = new Editor(s) { Year = 1985 };
            Assert.False(e.BayHasClashes);
            Assert.Empty(e.BayBlockedBy(s.Layout.Bay[0]));
        }
    }

    [CollectionDefinition("Installed stores", DisableParallelization = true)]
    public class InstalledCollection { }

    /// Options whose store the running game does not have are not offered (Rules.Installed, set by the game side).
    [Collection("Installed stores")]
    public class InstalledTests
    {
        [Fact] public void A_store_missing_from_the_game_is_not_offered()
        {
            string dir = Environment.GetEnvironmentVariable(TestEnv.Stations);
            string f = string.IsNullOrEmpty(dir) ? "" : Path.Combine(dir, "usn_f-14a.json");
            if (!File.Exists(f)) return;
            var s = Sheet.Parse(File.ReadAllText(f));
            var st = s.Stations.First(x => x.Families.Any(ff => ff.Family == "aim-54"));
            var fam = st.FindFamily("aim-54");
            Assert.True(fam.Versions.Count >= 2);
            string gone = fam.Versions[fam.Versions.Count - 1];
            try
            {
                Rules.Installed = store => !string.Equals(store, gone, StringComparison.OrdinalIgnoreCase);
                var e = new Editor(s) { Year = 2000 };
                Assert.Equal("not installed", Picking.VersionReason(s, fam, gone, e.Year));
                Assert.NotEqual(gone, Picking.DefaultVersion(s, fam, e.Year));
                Assert.DoesNotContain(CloseUp.Items(e, st, null), i => i.Store == gone);
                var r = e.Resolved(st, Picking.Code(fam.Family, gone, fam.OfferedCounts.First()));
                Assert.Equal("not installed", r.Why);
                Assert.False(e.PickStore(st.Id, fam.Family, gone).Ok);
                var op = st.Options.FirstOrDefault(o => !o.IsEmpty && o.Variants.Exists(v => string.Equals(v.Store, gone, StringComparison.OrdinalIgnoreCase)) && o.DateBased.Length == 0);
                if (op != null) Assert.Equal("not installed", e.Unavailable(st, op));
            }
            finally { Rules.Installed = null; }
            Assert.Null(Picking.VersionReason(s, fam, gone, Rules.NoYear));
        }
    }
}
