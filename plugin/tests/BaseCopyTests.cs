using Alm.Core;
using Xunit;

namespace Alm.Tests
{
    /// [BaseCopy] (Brikan 2026-12-12): the names file lists base-game stores whose mod copy is broken; the plan's station values name
    /// the plugin's base-game copy instead (Game/BaseCopies.cs does the registration in the running game).
    public class BaseCopyTests
    {
        [Fact]
        public void BaseCopy_lines_are_read()
        {
            var t = StoreNames.Parse("[BaseCopy]\nfr_sneb = base ; French Helicopter Package copy turns at 30 deg/s\nFR_L3 = base\n");
            Assert.Empty(t.Problems);
            Assert.Equal(2, t.BaseCopyCount);
            Assert.True(t.WantsBaseCopy("fr_sneb"));
            Assert.True(t.WantsBaseCopy("fr_l3"));          // ids are case-insensitive
            Assert.True(t.WantsBaseCopy(" fr_sneb "));
            Assert.False(t.WantsBaseCopy("fr_f17_mod1"));
            Assert.False(t.WantsBaseCopy(""));
            Assert.Equal(0, t.Count);                       // not display-name entries
        }

        [Fact]
        public void BaseCopy_takes_only_the_value_base()
        {
            var t = StoreNames.Parse("[BaseCopy]\nfr_sneb = workshop:123\nfr_l3 = base, x\na b = base\nfr_l3 = base\nfr_l3 = base\n");
            Assert.Equal(1, t.BaseCopyCount);               // only the first plain "fr_l3 = base" counts
            Assert.True(t.WantsBaseCopy("fr_l3"));
            Assert.False(t.WantsBaseCopy("fr_sneb"));
            Assert.Equal(4, t.Problems.Count);
        }

        [Fact]
        public void Other_sections_are_unchanged_by_BaseCopy()
        {
            var t = StoreNames.Parse("[StoreNames]\nfr_sneb = SNEB 68 mm\n[BaseCopy]\nfr_sneb = base\n[Prefer]\nx_fr = x_us\n");
            Assert.Empty(t.Problems);
            Assert.Equal(1, t.Count);
            Assert.Equal(1, t.BaseCopyCount);
            Assert.Equal(1, t.PreferCount);
        }

        [Fact]
        public void Station_values_are_renamed_with_their_group_tail()
        {
            var plan = new Plan { Name = "ALM3_test" };
            plan.Sections["WeaponSystem1ALM3_test"] = new Dictionary<string, string>
            {
                ["Station1"] = "fr_sneb",
                ["Station2"] = "fr_l3|L3",
                ["Station3"] = "fr_fz-225|FZ-225",
                ["Station4"] = "usn_mk46_air",
                ["ReadyUpTime"] = "fr_sneb",                // not a station value
            };
            var map = new Dictionary<string, string> { ["fr_sneb"] = "alm3_base_fr_sneb", ["fr_l3"] = "alm3_base_fr_l3", ["fr_fz-225"] = "alm3_fr_fz-225_b_fr_sneb" };
            int n = plan.RenameStationStores(s => map.TryGetValue(s, out var to) ? to : null);
            var sec = plan.Sections["WeaponSystem1ALM3_test"];
            Assert.Equal(3, n);
            Assert.Equal("alm3_base_fr_sneb", sec["Station1"]);
            Assert.Equal("alm3_base_fr_l3|L3", sec["Station2"]);
            Assert.Equal("alm3_fr_fz-225_b_fr_sneb|FZ-225", sec["Station3"]);
            Assert.Equal("usn_mk46_air", sec["Station4"]);
            Assert.Equal("fr_sneb", sec["ReadyUpTime"]);
        }

        static string Here([System.Runtime.CompilerServices.CallerFilePath] string f = "") => Path.GetDirectoryName(f) ?? ".";

        [Fact]
        public void The_shipped_names_file_lists_the_French_Helicopter_Package_stores()
        {
            var t = StoreNames.Load(Path.Combine(Here(), "..", "data", StoreNames.FileName));   // plugin/data, shipped as ui/
            Assert.DoesNotContain(t.Problems, p => p.Contains("[BaseCopy]"));
            Assert.True(t.WantsBaseCopy("fr_sneb"));
            Assert.True(t.WantsBaseCopy("fr_l3"));
            Assert.True(t.WantsBaseCopy("fr_f17_mod1"));
        }
    }
}
