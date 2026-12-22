using Alm.Core;
using Xunit;

namespace Alm.Tests
{
    /// F-14 Phoenix pallets split per station - islands, matching, which islands show, and the
    /// pallet islands as colliders in the generated sheets.
    public class SplitTests
    {
        static Sheet Gen(string name)
        {
            string dir = Environment.GetEnvironmentVariable(TestEnv.Stations);
            string f = string.IsNullOrEmpty(dir) ? "" : Path.Combine(dir, name + ".json");
            return File.Exists(f) ? Sheet.Parse(File.ReadAllText(f)) : null;
        }

        /// A box as Unity stores it: 24 vertices (4 per face, split at the hard edges), 12 triangles.
        static void Box(List<double[]> v, List<int> t, double cx, double cy, double cz, double s)
        {
            int[][] faces = { new[] { 0, 1, 3, 2 }, new[] { 4, 6, 7, 5 }, new[] { 0, 4, 5, 1 }, new[] { 2, 3, 7, 6 }, new[] { 0, 2, 6, 4 }, new[] { 1, 5, 7, 3 } };
            foreach (var f in faces)
            {
                int b = v.Count;
                foreach (int c in f) v.Add(new[] { cx + ((c & 4) != 0 ? s : -s), cy + ((c & 2) != 0 ? s : -s), cz + ((c & 1) != 0 ? s : -s) });
                t.AddRange(new[] { b, b + 1, b + 2, b, b + 2, b + 3 });
            }
        }

        static SplitLod Lod(params (string St, double X, double Z)[] isl) => new SplitLod
        {
            Lod = 0, Mesh = "m", Islands = isl.Select(i => new SplitIsland { Station = i.St, Center = new[] { i.X, -0.011, i.Z } }).ToList(),
        };

        [Fact] public void Islands_are_found_across_seams_and_matched_by_box_center()
        {
            var v = new List<double[]>(); var t = new List<int>();
            // F-14-like: left / right forward, left / right rear (game units)
            Box(v, t, -0.0062, -0.011, 0.0499, 0.004); Box(v, t, -0.0068, -0.011, -0.0262, 0.003);
            Box(v, t, 0.0062, -0.011, 0.0499, 0.004); Box(v, t, 0.0068, -0.011, -0.0262, 0.003);
            var groups = Islands.Find(v, t, 1e-6);
            Assert.Equal(4, groups.Count);                                  // 24 split vertices per box still make one island each
            Assert.All(groups, g => Assert.Equal(12, g.Count));
            var lod = Lod(("W2S1", -0.0062, 0.0499), ("W2S2", 0.0062, 0.0499), ("W2S3", -0.0068, -0.0262), ("W2S4", 0.0068, -0.0262));
            var centers = groups.Select(g => Islands.Center(v, t, g)).ToList();
            Assert.Equal(new[] { "W2S1", "W2S3", "W2S2", "W2S4" }, Islands.Match(centers, lod));
            // another mesh (shifted 1 m) or another island count: refused, the part stays whole
            Assert.Null(Islands.Match(centers.Select(c => new[] { c[0], c[1], c[2] + 0.015 }).ToList(), lod));
            Assert.Null(Islands.Match(centers.Take(3).ToList(), lod));
            // touching boxes (shared corner positions) are ONE island
            var v2 = new List<double[]>(); var t2 = new List<int>();
            Box(v2, t2, 0, 0, 0, 1); Box(v2, t2, 2, 0, 0, 1);
            Assert.Single(Islands.Find(v2, t2, 1e-6));
        }

        static LoadoutDef Def(Sheet s, params (string Station, string Option)[] picks)
        {
            var e = new Editor(s) { Year = 1990, Mirror = false };
            e.Clear();
            foreach (var (st, op) in picks) Assert.True(e.Pick(st, op).Ok, st + " " + op);
            var d = e.ToDef();
            d.BasePreset = "AirToAirIntercept";
            return d;
        }

        [Fact] public void Generated_f14_islands_show_only_with_their_own_station()
        {
            foreach (var name in new[] { "usn_f-14a", "usn_f-14b", "iriaf_f-14a" })
            {
                var s = Gen(name);
                if (s == null || s.Revision < 10) return;
                var part = s.Parts.Single(p => p.Name == "Phoenix_Pallets");
                if (part.Split == null) return;                                  // sheets without pallet splits
                Assert.Equal(new[] { 0, 1 }, part.Split.Lods.Select(l => l.Lod));
                foreach (var lod in part.Split.Lods)
                    Assert.Equal(new[] { "W2S1:2.1", "W2S2:2.2", "W2S3:2.3", "W2S4:2.4" }, lod.Islands.Select(i => i.Station + ":" + i.Member));
                // left forward / right forward / left rear / right rear by position (game units)
                var l0 = part.Split.Find(0);
                Assert.True(l0.Islands[0].Center[0] < 0 && l0.Islands[0].Center[2] > 0 && l0.Islands[3].Center[0] > 0 && l0.Islands[3].Center[2] < 0);
                Assert.Equal(name == "iriaf_f-14a", !part.Split.Readable);                       // the IRIAF mesh is not CPU-readable:
                Assert.Equal(name == "iriaf_f-14a" ? "usn_f-14a_phoenix_pallets" : "", part.Split.DonorMesh);   // identical USN mesh
                string phoenix(string st) => s.Find(st).Options.First(o => !o.IsEmpty && (o.Id.Contains("54") || o.Id.Contains("Phoenix"))).Id;
                // rear Phoenix only -> the forward pallets are hidden; the whole part is shown by the game
                var rear = Def(s, ("W2S3", phoenix("W2S3")), ("W2S4", phoenix("W2S4")));
                var plan = Plan.Build(s, rear, 1990);
                Assert.Equal(new[] { "W2S3", "W2S4" }, plan.SplitShown["Phoenix_Pallets"].OrderBy(x => x));
                Assert.DoesNotContain("Phoenix_Pallets", plan.Hide);
                // one Phoenix on the left forward station -> only that pallet
                var one = Plan.Build(s, Def(s, ("W2S1", phoenix("W2S1"))), 1990);
                Assert.Equal(new[] { "W2S1" }, one.SplitShown["Phoenix_Pallets"]);
                // no store on any pallet station: the game hides the part, no island
                var none = Plan.Build(s, Def(s), 1990);
                Assert.Empty(none.SplitShown["Phoenix_Pallets"]);
                Assert.Contains("Phoenix_Pallets", none.Hide);
                // exactly a stock loadout: left alone (looks like stock)
                var stock = s.FindPreset("AirToAirIntercept");
                var e = new Editor(s) { Year = 1990 };
                e.LoadPreset(stock);
                Assert.Empty(Plan.Build(s, e.ToDef(), 1990).SplitShown);
            }
        }

        [Fact] public void Generated_f14_pallet_islands_block_the_sparrows_next_to_them()
        {
            var s = Gen("usn_f-14b");
            if (s == null || s.Revision < 10 || s.Parts.All(p => p.Split == null)) return;
            Station By(string sh) => s.Stations.First(x => x.Short == sh);
            string sparrow(Station st) => st.Options.First(o => o.Id.Contains("aim-7")).Id;
            var pallets = new[] { "L1", "L2", "R1", "R2" }.Select(By).ToList();   // W2S3, W2S1, W2S4, W2S2
            var expect = new Dictionary<string, string[]>
            {
                ["C1"] = new[] { "L1", "L2", "R1", "R2" },   // Center 1: all four pallets
                ["C2"] = new[] { "L1", "R1" },               // Center 2: the rear two
                ["L3"] = new[] { "L2" }, ["R3"] = new[] { "R2" },   // the shoulder Sparrows: their forward pallet
            };
            foreach (var kv in expect)
            {
                var sp = By(kv.Key);
                foreach (var pal in pallets)
                    foreach (var op in pal.Options.Where(o => !o.IsEmpty))
                    {
                        var e = new Editor(s) { Year = 2000, EnforceNations = false, Mirror = false };
                        e.Clear();
                        var r0 = e.Pick(sp.Id, sparrow(sp));
                        Assert.True(r0.Ok, kv.Key + ": " + r0.Message);
                        var r = e.Pick(pal.Id, op.Id);
                        Assert.True(r.Ok, pal.Short + " " + op.Id + ": " + r.Message);
                        bool cleared = !e.Resolved(sp).Carries;
                        Assert.True(cleared == kv.Value.Contains(pal.Short), kv.Key + " Sparrow with " + pal.Short + " " + op.Id + ": cleared " + cleared);
                        // and the other way round: the pallet's store blocks (hatches) the empty Sparrow station
                        var f = new Editor(s) { Year = 2000, EnforceNations = false, Mirror = false };
                        f.Clear();
                        var r1 = f.Pick(pal.Id, op.Id);
                        Assert.True(r1.Ok, pal.Short + " " + op.Id + ": " + r1.Message);
                        Assert.Equal(kv.Value.Contains(pal.Short), f.BlockedBy(sp).Contains(pal.Id));
                    }
            }
            // stock loadouts never mix them
            foreach (var p in s.Presets)
            {
                var e = new Editor(s) { Year = p.Date > 0 ? p.Date : 2000, EnforceNations = false };
                e.LoadPreset(p);
                foreach (var st in s.Stations) { var r = e.Resolved(st); if (r.Carries) Assert.Empty(Picking.Clears(s, st, r, x => e.Resolved(x))); }
            }
        }
    }
}
