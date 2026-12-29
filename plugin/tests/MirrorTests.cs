using Alm.Core;
using Xunit;

namespace Alm.Tests
{
    /// Mirror-aware rows, blocking found from both sides, stock loadouts never blocked.
    /// Runs over the generated sheets when ALM2_STATIONS is set (revision 10 and later; older sheets are skipped).
    public class Mirror
    {
        static IEnumerable<Sheet> Sheets()
        {
            string dir = Environment.GetEnvironmentVariable(TestEnv.Stations);
            if (string.IsNullOrEmpty(dir) || !Directory.Exists(dir)) yield break;
            foreach (var f in Directory.GetFiles(dir, "*.json").OrderBy(x => x, StringComparer.Ordinal))
            {
                var s = Sheet.Parse(File.ReadAllText(f));
                if (s.Usable && s.Revision >= 10) yield return s;
            }
        }

        static Sheet Gen(string name) => Sheets().FirstOrDefault(s => s.Aircraft == name);

        [Fact] public void Generated_rows_mirror_their_pairs()
        {
            var bad = new List<string>(); int n = 0;
            foreach (var s in Sheets())
                foreach (var x in s.Stations)
                {
                    var p = s.Find(x.Pair);
                    if (p == null) continue;
                    n++;
                    bool ok = p.Pair == x.Id && (x.SlotOf.Length == 0 ? p.SlotOf.Length == 0 : p.SlotOf.Length > 0 && s.Find(x.SlotOf)?.Pair == p.SlotOf);
                    if (!ok) bad.Add(s.Aircraft + " " + x.Short + "/" + p.Short);
                }
            Assert.True(bad.Count == 0, string.Join("; ", bad.Take(10)));
            Assert.True(n == 0 || n > 1000);
        }

        [Fact] public void Generated_fa18e_tanks_and_aim120_slots_are_mirrored()
        {
            var s = Gen("usn_fa-18e");
            if (s == null) return;
            Station By(string sh) => s.Stations.First(x => x.Short == sh);
            // the inboard tanks (game stations 27 / 28) sit on the same row station on both sides, with the AIM-120 slots
            // (L2 = 10, L4 = 8 / R2 = 9, R4 = 7) beside them, although the mod puts station 10 8 cm further out than station 9
            Assert.Contains((1, 27), By("L3").Members);
            Assert.Contains((1, 28), By("R3").Members);
            Assert.Equal(By("R2").Id, By("L2").Pair);
            Assert.Equal(By("L3").Id, By("L2").SlotOf);
            Assert.Equal(By("R3").Id, By("R2").SlotOf);
            Assert.Equal(By("L3").Id, By("L4").SlotOf);
            Assert.Equal(By("R3").Id, By("R4").SlotOf);
        }

        static Resolved Empty(Editor e, Station st) => e.Resolved(st, "empty");

        /// The load a clear names is one the advanced store check took out (the whole entry, or its default version).
        static bool StoreCheckTookOut(Sheet s, Station b, ClearRef c)
        {
            if (c.Option.Length > 0) return false;
            var f = b.FindFamily(c.Family);
            if (f == null) return false;
            string v = Picking.DefaultVersion(s, f, Rules.NoYear);
            return f.Counts.Exists(x => x.Count == c.Count && (x.CheckedOut || x.DoesNotFit(v)));
        }

        static Resolved Target(Sheet s, Editor e, Station b, ClearRef c)
        {
            if (c.Option.Length > 0) return e.Resolved(b, c.Option);
            var f = b.FindFamily(c.Family);
            return f == null ? null : e.Resolved(b, Picking.Code(c.Family, Picking.DefaultVersion(s, f, Rules.NoYear), c.Count));
        }

        [Fact] public void Generated_blocking_is_found_from_both_sides()
        {
            var bad = new List<string>(); int n = 0;
            foreach (var s in Sheets())
            {
                var e = new Editor(s);
                void Check(Station a, Resolved ra, Station b, Resolved rb, string what)
                {
                    if (ra == null || rb == null || ra.IsEmpty || rb.IsEmpty) { bad.Add(s.Aircraft + " " + what + " (unresolved)"); return; }
                    n++;
                    bool ab = Picking.Clears(s, a, ra, x => x == b ? rb : Empty(e, x)).Contains(b.Id);
                    bool ba = Picking.Clears(s, b, rb, x => x == a ? ra : Empty(e, x)).Contains(a.Id);
                    if (!ab || !ba) bad.Add(s.Aircraft + " " + what + (ab ? "" : " a->b missing") + (ba ? "" : " b->a missing"));
                }
                foreach (var c in s.Conflicts)
                {
                    if (!c.Blocks) continue;
                    Station a = s.Find(c.A), b = s.Find(c.B);
                    if (a == null || b == null) { bad.Add(s.Aircraft + " conflict " + c.A + "/" + c.B + " (no station)"); continue; }
                    Check(a, e.Resolved(a, c.AOption), b, e.Resolved(b, c.BOption), "conflict " + c.A + ":" + c.AOption + " / " + c.B + ":" + c.BOption);
                }
                foreach (var a in s.Stations)
                    foreach (var f in a.Families)
                        foreach (var ce in f.Counts)
                        {
                            if (ce.Clears.Count == 0 || !ce.Offered) continue;
                            var ra = e.Resolved(a, Picking.Code(f.Family, Picking.DefaultVersion(s, f, Rules.NoYear), ce.Count));
                            if (ra.Entry != ce) continue;   // another entry of the same count answers for this one
                            foreach (var c in ce.Clears)
                            {
                                var b = s.Find(c.Station);
                                if (b == null) { bad.Add(s.Aircraft + " clear " + a.Id + " -> " + c.Station + " (no station)"); continue; }
                                if (StoreCheckTookOut(s, b, c)) continue;   // 2026-12-21: a clear towards a load the store check took out is moot
                                Check(a, ra, b, Target(s, e, b, c), "clear " + a.Id + ":" + f.Family + "x" + ce.Count + " -> " + c.Station + ":" + (c.Option.Length > 0 ? c.Option : c.Family + "x" + c.Count));
                            }
                        }
            }
            Assert.True(bad.Count == 0, bad.Count + ": " + string.Join("; ", bad.Take(12)));
            Assert.True(n == 0 || n > 1000, n.ToString());
        }

        [Fact] public void Generated_stock_presets_are_never_blocked()
        {
            var bad = new List<string>(); int n = 0;
            foreach (var s in Sheets())
                foreach (var p in s.Presets)
                {
                    var e = new Editor(s);
                    e.LoadPreset(p);
                    foreach (var st in s.Stations)
                    {
                        var r = e.Resolved(st);
                        if (r.IsEmpty) continue;
                        n++;
                        var hit = Picking.Clears(s, st, r, x => e.Resolved(x));
                        if (hit.Count > 0) bad.Add(s.Aircraft + " " + p.Key + ": " + st.Id + " clears " + string.Join(",", hit));
                        // the same store picked again through the family list (a count entry, as the editor does after a change)
                        if (r.Fam == null || r.Count < 1 || !r.Carries) continue;
                        var next = new Dictionary<string, string>(e.Picks); next[st.Id] = Picking.Code(r.Fam.Family, r.Version, r.Count);
                        e.NormalizeCarriage(next);                              // as Pick does: one store moves to the adapter / twin rail
                        var again = e.Resolved(st, next[st.Id]);
                        if (again.Entry == null) continue;
                        n++;
                        hit = Picking.Clears(s, st, again, x => e.Resolved(x));
                        if (hit.Count > 0) bad.Add(s.Aircraft + " " + p.Key + ": " + st.Id + " as " + r.Fam.Family + "x" + r.Count + " clears " + string.Join(",", hit));
                    }
                }
            Assert.True(bad.Count == 0, bad.Count + ": " + string.Join("; ", bad.Take(12)));
            Assert.True(n == 0 || n > 1000, n.ToString());
        }
    }
}
