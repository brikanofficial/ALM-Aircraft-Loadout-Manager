using System;
using System.IO;
using System.Linq;
using Alm.Core;
using Xunit;

namespace Alm.Tests
{
    /// FORMAT.md 3zzb: one launcher (M299) for the missiles of several game stations.
    public class SharedLauncherTests
    {
        const string L = "alm_m299-hellfire-launcher";
        static Sheet Gen(string name)
        {
            string d = Environment.GetEnvironmentVariable("ALM2_STATIONS"); if (string.IsNullOrEmpty(d)) return null;
            string p = Path.Combine(d, name + ".json"); return File.Exists(p) ? Sheet.Parse(File.ReadAllText(p)) : null;
        }

        [Fact]
        public void The_launcher_is_written_and_weighed_once()
        {
            var sh = Gen("usn_sh-60b_y2k"); if (sh == null || sh.Find("W1S1").FindFamily("agm-114").Entry(1).Companion == null) return;
            var e = new Editor(sh) { Mirror = false }; e.StartEmpty(); double empty = e.Weigh().StoresKg;
            var f = sh.Find("W1S1").FindFamily("agm-114"); double one = Picking.UnitMass(sh, sh.Find("W1S1"), f, "alm_agm-114k");
            string pick = Picking.Code("agm-114", "alm_agm-114k", 1);
            Assert.True(e.Pick("W1S1", pick).Ok); Assert.Equal(empty + one + 66, e.Weigh().StoresKg, 3);
            foreach (var id in new[] { "W1S2", "W1S3", "W1S4" }) Assert.True(e.Pick(id, pick).Ok);
            Assert.Equal(empty + 4 * one + 66, e.Weigh().StoresKg, 3);
            var p = Plan.Build(sh, e.ToDef("x"), Rules.NoYear); Assert.Empty(p.Errors);
            var sec = p.Sections.First(s => s.Key.StartsWith("WeaponSystem1", StringComparison.Ordinal)).Value;
            Assert.Equal(L, sec["Station13"]); Assert.Contains("pyl_agm114", p.Hide); Assert.DoesNotContain("pyl", p.Hide);
            foreach (var id in new[] { "W1S1", "W1S2", "W1S3", "W1S4" }) Assert.True(e.Pick(id, "empty").Ok);
            Assert.Equal(empty, e.Weigh().StoresKg, 3);
        }

        [Fact]
        public void A_stock_loadout_keeps_its_drawn_launcher_until_one_missile_changes()
        {
            var sh = Gen("usn_sh-60b_y2k"); if (sh == null || sh.Find("W1S1").FindFamily("agm-114").Entry(1).Companion == null) return;
            var e = new Editor(sh) { Mirror = false }; e.LoadPreset(sh.FindPreset("Strike"));
            var p = Plan.Build(sh, e.ToDef("x"), Rules.NoYear); Assert.DoesNotContain("pyl_agm114", p.Hide); Assert.DoesNotContain(p.Sections.Values, s => s.ContainsKey("Station13"));
            Assert.Empty(e.SideClears(x => x.Pick("W1S1", Picking.Code("agm-114", "alm_agm-114k", 1))));      // the other three stay loaded: the choice is not drawn blocked
            Assert.True(e.Pick("W1S1", Picking.Code("agm-114", "alm_agm-114k", 1)).Ok);          // now all four hang on ALM's launcher
            foreach (var id in new[] { "W1S1", "W1S2", "W1S3", "W1S4" }) Assert.True(Picking.IsCode(e.Pick(sh.Find(id))), id);
            p = Plan.Build(sh, e.ToDef("x"), Rules.NoYear); Assert.Empty(p.Errors); Assert.Contains("pyl_agm114", p.Hide);
            Assert.Contains(p.Sections.Values, s => s.TryGetValue("Station13", out var v) && v == L);
        }

        [Fact]
        public void Each_side_of_the_MH60S_has_its_own()
        {
            var sh = Gen("usn_mh-60s"); if (sh == null || sh.Find("W1S5").FindFamily("agm-114").Entry(1).Companion == null) return;
            var e = new Editor(sh) { Mirror = false }; e.StartEmpty(); string pick = Picking.Code("agm-114", "alm_agm-114k", 1);
            Assert.True(e.Pick("W1S5", pick).Ok); var p = Plan.Build(sh, e.ToDef("x"), Rules.NoYear);
            Assert.Contains(p.Sections.Values, s => s.ContainsKey("Station13")); Assert.DoesNotContain(p.Sections.Values, s => s.ContainsKey("Station14"));
            Assert.True(e.Pick("W1S9", pick).Ok); p = Plan.Build(sh, e.ToDef("x"), Rules.NoYear); Assert.Empty(p.Errors);
            Assert.Contains(p.Sections.Values, s => s.ContainsKey("Station13") && s.ContainsKey("Station14"));
        }
    }
}
