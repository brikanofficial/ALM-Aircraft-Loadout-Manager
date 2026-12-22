using Alm.Core;
using Xunit;

namespace Alm.Tests
{
    /// Stations shown as ONE square (F-14 Left 2 + Left 3 = "L2/3"): the union of their stores, each store on its
    /// own game station, loading one empties the other, mirror L2/3 <-> R2/3, saved loadouts per game station.
    public class MergeTests
    {
        static Sheet Gen(string name)
        {
            string dir = Environment.GetEnvironmentVariable(TestEnv.Stations);
            string f = string.IsNullOrEmpty(dir) ? "" : Path.Combine(dir, name + ".json");
            return File.Exists(f) ? Sheet.Parse(File.ReadAllText(f)) : null;
        }

        static GameName N(string store) => GameName.Parse(null);

        [Fact] public void Generated_f14_merged_squares_offer_both_stations_and_keep_their_hardpoints()
        {
            foreach (var name in new[] { "usn_f-14a", "usn_f-14b", "iriaf_f-14a" })
            {
                var s = Gen(name);
                if (s == null || !s.Layout.Row.Exists(r => r.Merged.Count > 1)) return;
                Station By(string sh) => s.Stations.First(x => x.Short == sh);
                var l = s.Layout.Row.Single(r => r.Merged.Contains(By("L3").Id));
                var rr = s.Layout.Row.Single(r => r.Merged.Contains(By("R3").Id));
                Assert.Equal(("L2/3", "Left 2/3", By("L2").Id + "," + By("L3").Id), (l.Short, l.Name, string.Join(",", l.Merged)));
                Assert.Equal(("R2/3", By("R2").Id + "," + By("R3").Id), (rr.Short, string.Join(",", rr.Merged)));
                Assert.Equal(new[] { By("L1").Id }, l.Slots);
                Assert.Equal(new[] { By("L2").Id, By("L3").Id }, s.Layout.MergeSet(By("L3").Id));
                Assert.Equal(new[] { By("L4").Id }, s.Layout.MergeSet(By("L4").Id));
                // the union: Sparrow from Left 3 (system 1 station 5), Phoenix (and bombs) from Left 2 (system 2 station 1)
                var e = new Editor(s) { Year = 1990, EnforceNations = false, Mirror = false };
                e.Clear();
                var items = s.Layout.MergeSet(By("L2").Id).Select(s.Find).SelectMany(m => CloseUp.Items(e, m, N)).ToList();
                var sparrow = items.First(i => i.Fam.Family == "aim-7");
                var phoenix = items.First(i => i.Fam.Family == "aim-54");
                Assert.Equal((By("L3").Id, By("L2").Id), (sparrow.St.Id, phoenix.St.Id));
                Assert.True(e.PickStore(phoenix.St.Id, phoenix.Fam.Family, phoenix.Store).Ok);
                var rp = e.Resolved(By("L2"));
                Assert.Equal((2, 1), (rp.System, rp.GameStation));
                Assert.True(e.PickStore(sparrow.St.Id, sparrow.Fam.Family, sparrow.Store).Ok);
                var rs = e.Resolved(By("L3"));
                Assert.Equal((1, 5), (rs.System, rs.GameStation));
                Assert.False(e.Resolved(By("L2")).Carries);                      // loading one empties the other
                Assert.True(e.PickStore(phoenix.St.Id, phoenix.Fam.Family, phoenix.Store).Ok);
                Assert.False(e.Resolved(By("L3")).Carries);
                // saved loadouts stay per game station
                var d = e.ToDef();
                Assert.True(d.Picks.ContainsKey(By("L2").Id) && !d.Picks.ContainsKey(By("L3").Id));
                // mirror: L2/3 <-> R2/3 through the stations' own pairs
                var m = new Editor(s) { Year = 1990, EnforceNations = false, Mirror = true };
                m.Clear();
                Assert.True(m.PickStore(phoenix.St.Id, phoenix.Fam.Family, phoenix.Store).Ok);
                Assert.True(m.Resolved(By("R2")).Carries);
                Assert.True(m.PickStore(sparrow.St.Id, sparrow.Fam.Family, sparrow.Store).Ok);
                Assert.True(m.Resolved(By("R3")).Carries);
                Assert.False(m.Resolved(By("L2")).Carries || m.Resolved(By("R2")).Carries);
            }
        }

        [Fact] public void Merged_stations_clear_each_other_without_a_conflict_row()
        {
            var s = Gen("usn_f-14b");
            if (s == null || !s.Layout.Row.Exists(r => r.Merged.Count > 1)) return;
            Station By(string sh) => s.Stations.First(x => x.Short == sh);
            string l2 = By("L2").Id, l3 = By("L3").Id;
            s.Conflicts.RemoveAll(c => (c.A == l2 && c.B == l3) || (c.A == l3 && c.B == l2));     // only the merge rule is left
            foreach (var st in s.Stations) foreach (var f in st.Families) foreach (var ce in f.Counts) ce.Clears.RemoveAll(c => c.Station == l2 || c.Station == l3);
            var e = new Editor(s) { Year = 2000, EnforceNations = false, Mirror = false };
            e.Clear();
            var mk84 = By("L2").Options.First(o => o.Id.Contains("mk-84")).Id;
            var aim7 = By("L3").Options.First(o => o.Id.Contains("aim-7")).Id;
            Assert.True(e.Pick(l2, mk84).Ok);
            var r = e.Pick(l3, aim7);
            Assert.True(r.Ok);
            Assert.Contains(l2, r.Cleared);
            Assert.Equal("empty", e.Pick(By("L2")));
            // emptying a merged station does not touch the other
            Assert.True(e.Pick(l3, "empty").Ok);
            Assert.True(e.Pick(l2, mk84).Ok && e.Pick(l3, "empty").Ok);
            Assert.Equal(mk84, e.Pick(By("L2")));
        }
    }
}
