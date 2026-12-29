using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Runtime.CompilerServices;
using System.Text;
using System.Text.RegularExpressions;
using Alm.Core;
using Xunit;
using Xunit.Abstractions;

namespace Alm.Tests
{
    /// Generated sheets of particular aircraft. The AH-1Z (usmc_ah-1z, US Naval Aviation) offers the LAU-68 and the APKWS II pod
    /// on its four universal wing stations from loading-chart research (research/charts, rows flagged pod_family); its Hellfires
    /// hang on the M299 launchers the mod's AGM-179 loadouts use (chart row `on_group_of`). A weapon research withdraws is not offered, a saved
    /// custom loadout leaves it out (logged) and the stock presets still load it (the AH-1Z's TOW until the mod dropped it). The Tu-4 / Tu-4KS (sov_tu4, sov_tu4ks, Warsaw Pact Air Power) offer their stock
    /// bay groups, the researched bay layouts on their cassettes (KD4-248, KD3-547 + SD3-248) and the KS-1 pylons. Sheet tests
    /// use ALM2_STATIONS and return without it. In the "Installed stores" collection (CloseUp.Items reads the static
    /// Rules.Installed).
    [Collection("Installed stores")]
    public class AircraftSheetTests
    {
        readonly ITestOutputHelper _o;
        public AircraftSheetTests(ITestOutputHelper o) { _o = o; }

        const string French = "usa_agm-114k", Usna = "alm_agm-114k";
        static string Dir => TestEnv.Get(TestEnv.Stations);
        static string Here([CallerFilePath] string f = "") => Path.GetDirectoryName(f) ?? ".";
        static readonly Lazy<StoreNames> AlmTable = new Lazy<StoreNames>(() => StoreNames.Load(Path.Combine(Here(), "..", "data", StoreNames.FileName)));
        static StoreNames Alm => AlmTable.Value;

        static IEnumerable<string[]> Tsv(string name) =>
            File.ReadAllLines(Path.Combine(Here(), "data", name), Encoding.UTF8).Where(l => l.Length > 0 && !l.StartsWith("#", StringComparison.Ordinal)).Select(l => l.Split('\t'));
        static readonly Lazy<Dictionary<string, GameName>> GameTable = new Lazy<Dictionary<string, GameName>>(() =>
        {
            var d = new Dictionary<string, GameName>(StringComparer.OrdinalIgnoreCase);
            foreach (var a in Tsv("game_names.tsv")) if (a.Length >= 2 && a[0].Length > 0) d[a[0]] = GameName.Parse(a[1]);
            d["sov_tu4ks_ks1"] = GameName.Parse(KsGame);                                           // Warsaw Pact Air Power's own entry
            return d;
        });
        static GameName Game(string store) => GameTable.Value.TryGetValue(store ?? "", out var g) ? g : null;
        static readonly Lazy<Dictionary<string, string>> OriginTable = new Lazy<Dictionary<string, string>>(() =>
        {
            var d = new Dictionary<string, string>(StringComparer.OrdinalIgnoreCase);
            foreach (var a in Tsv("store_origins.tsv")) if (a.Length >= 2) d[a[0]] = a[1] == "base" ? "" : a[1];
            return d;
        });
        static string Origin(string store) => OriginTable.Value.TryGetValue(store ?? "", out var o) ? o : null;
        /// language_en/sov_tu4_ammunition_names.ini of Warsaw Pact Air Power (Workshop 3844882150): what the game shows for the KS-1
        const string KsGame = "KS-1 Komet,KS-1,Anti-ship missile";

        static Editor Ed(Sheet sh, int year = Rules.NoYear) => new Editor(sh) { Year = year, EnforceNations = false, Mirror = false, StoreOrigin = Origin, StoreGameNames = Game, Names = Alm };

        Sheet Load(string ac)
        {
            string p = Path.Combine(Dir, ac + ".json");
            if (Dir.Length == 0 || !File.Exists(p)) { _o.WriteLine(ac + ": no sheet (ALM2_STATIONS " + (Dir.Length == 0 ? "not set" : Dir) + ")"); return null; }
            return Sheet.Parse(File.ReadAllText(p));
        }

        static int[] Offered(Station st, string fam) => st.FindFamily(fam)?.OfferedCounts.ToArray() ?? new int[0];

        // ------------------------------------------------------------------ AH-1Z

        [Fact]
        public void AH_1Z_universal_stations_offer_Hellfire_rocket_pods_LAU_68_and_APKWS_and_the_tips_AIM_9()
        {
            var sh = Load("usmc_ah-1z"); if (sh == null) return;
            Assert.Equal(new[] { "W1S1", "W1S2", "W1S3", "W1S4", "W1S6", "W1S7" }, sh.Stations.Select(s => s.Id).OrderBy(x => x, StringComparer.Ordinal).ToArray());
            foreach (var id in new[] { "W1S1", "W1S2", "W1S3", "W1S4" })
            {
                var st = sh.Find(id);
                Assert.Equal(new[] { 1, 2, 3, 4 }, Offered(st, "agm-114"));                  // M299: 4 rails
                Assert.Equal(new[] { 1 }, Offered(st, "usn_lau-3a"));
                Assert.Equal(new[] { 1 }, Offered(st, "usn_lau-68~2011"));                    // added from the chart (Bell pilot guide), from 2011
                Assert.Equal(new[] { 1 }, Offered(st, "usn_lau-3a_apkws"));                   // added from the chart (Bell / Wikipedia), from 2012
                bool outer = id == "W1S1" || id == "W1S2";
                Assert.Equal(outer, st.FindFamily("usn_lau-10a") != null);                    // stock CAS: Zuni outboard only
                Assert.Null(st.FindFamily("bgm-71"));                                         // the mod dropped the TOW (seen 2026-12-23)
                Assert.Equal(new[] { 4 }, Offered(st, "agm-179"));                            // JAGM: as the premade loadouts carry it
                // the added pods hang where the stock pod hangs outboard (its rail sub-model), on the station point inboard
                var e68 = st.FindFamily("usn_lau-68~2011").Entry(1);
                Assert.Equal(outer ? "LAU-3" : "", e68.SourceGroup);                          // 2026-12-28: ALM's LAU-68 has its own place, so the group is hung in memory
            }
            foreach (var id in new[] { "W1S6", "W1S7" })
            {
                var st = sh.Find(id);
                Assert.Equal(new[] { "agm-122", "aim-9" }, st.Families.Select(f => f.Family).OrderBy(x => x, StringComparer.Ordinal).ToArray());
                Assert.Contains("usn_aim-9m", st.FindFamily("aim-9").Versions);
                Assert.Contains("usn_aim-9x", st.FindFamily("aim-9").Versions);
            }
            Assert.True(sh.MaxTakeoffKg > 8300 && sh.MaxTakeoffKg < 8400);                       // NAVAIR 18,500 lb
        }

        [Fact]
        public void AH_1Z_added_pods_are_offered_from_their_research_years()
        {
            var sh = Load("usmc_ah-1z"); if (sh == null) return;
            var st = sh.Find("W1S3");
            bool Avail(int year, string store) => CloseUp.Items(Ed(sh, year), st, Game).Where(i => string.Equals(i.Store, store, StringComparison.OrdinalIgnoreCase)).Any(i => i.Available);
            Assert.False(Avail(2010, "alm_lau-68d-a")); Assert.True(Avail(2011, "alm_lau-68d-a")); Assert.False(Avail(2011, "usn_lau-68"));   // 2026-12-28: ALM's LAU-68D/A stands in
            Assert.False(Avail(2011, "usn_lau-3a_apkws")); Assert.True(Avail(2012, "usn_lau-3a_apkws"));
            Assert.True(Avail(2011, "alm_lau-61c-a")); Assert.False(Avail(2011, "usn_lau-3a"));   // 2026-12-27: ALM's LAU-61C/A stands in for the stock 19-tube pod
        }

        [Fact]
        public void AH_1Z_offers_the_US_Naval_Aviation_AGM_114K_only()
        {
            var sh = Load("usmc_ah-1z"); if (sh == null) return;
            foreach (var id in new[] { "W1S1", "W1S2", "W1S3", "W1S4" })
            {
                var st = sh.Find(id);
                var e = Ed(sh, 2015);
                Assert.Equal(Usna, e.PreferredOver(st, French));
                Assert.True(e.HidesVersion(st, French)); Assert.False(e.HidesVersion(st, Usna));
                var items = CloseUp.Items(e, st, Game).Select(i => i.Store).ToList();
                Assert.Contains(Usna, items, StringComparer.OrdinalIgnoreCase);
                Assert.DoesNotContain(French, items, StringComparer.OrdinalIgnoreCase);
            }
        }

        [Fact]
        public void AH_1Z_inboard_Hellfire_rack_reads_M299_and_the_AH_1W_keeps_M272()
        {
            Assert.Equal("M299", CloseUp.RackName("AGM114B", "usmc_ah-1z", Alm));
            Assert.Equal("M299", CloseUp.RackName("AGM114", "usmc_ah-1z", Alm));
            Assert.Equal("M272", CloseUp.RackName("AGM114", "usmc_ah-1w", Alm));
            Assert.Empty(Alm.Problems);
        }

        // ------------------------------------------------------------------ Tu-4 / Tu-4KS

        [Fact]
        public void Tu_4_bays_offer_the_stock_groups_counts()
        {
            var sh = Load("sov_tu4"); if (sh == null) return;
            foreach (var id in new[] { "W1S1", "W1S2" })
            {
                var st = sh.Find(id);
                Assert.True(st.IsBay);
                Assert.Equal(Enumerable.Range(1, 24).ToArray(), Offered(st, "fab-250"));    // the standard racks' 24 per bay (the stock groups: 12)
                Assert.Equal(Enumerable.Range(1, 8).ToArray(), Offered(st, "fab-500"));     // stock 8 / 8 (standard racks take 12+)
                Assert.Equal(new[] { 1, 2, 3, 4 }, Offered(st, "fab-1500"));                // KD4-248: 4 per bay (the stock groups: 2)
                Assert.Equal(new[] { "wp_fab-500_m54", "wp_fab-500" }, st.FindFamily("fab-500").Versions.ToArray());
            }
            Assert.Equal(66000, sh.MaxTakeoffKg);
        }

        [Fact]
        public void Tu_4KS_carries_two_KS_1_and_its_aft_bay_and_the_KS_1_keeps_its_game_name()
        {
            var sh = Load("sov_tu4ks"); if (sh == null) return;
            foreach (var id in new[] { "W2S1", "W2S2" })
            {
                var st = sh.Find(id);
                Assert.Equal(new[] { "ks-1" }, st.Families.Select(f => f.Family).ToArray());
                Assert.Equal(new[] { 1 }, Offered(st, "ks-1"));
            }
            Assert.Equal(Enumerable.Range(1, 6).ToArray(), Offered(sh.Find("W1S1"), "fab-500"));
            // no ALM name entry: the game's "KS-1 Komet" (designation KS-1) shows
            Assert.DoesNotContain(Alm.Entries, x => string.Equals(x.Store, "sov_tu4ks_ks1", StringComparison.OrdinalIgnoreCase));
            var st1 = sh.Find("W2S1");
            var n = CloseUp.Named(Game("sov_tu4ks_ks1"), sh, st1.FindFamily("ks-1"), "sov_tu4ks_ks1", Alm);
            Assert.Equal("KS-1 Komet", n.Name); Assert.Equal("KS-1", n.Nickname);
            // a store without a game name (the LAU-68 pod) reads as its sheet label
            var ah = Load("usmc_ah-1z");
            if (ah != null)
            {
                var w = ah.Find("W1S3");
                Assert.Equal("LAU-68", CloseUp.Named(new GameName(), ah, w.FindFamily("usn_lau-68~2011"), "usn_lau-68", Alm).Name);
            }
        }

        static Editor EdWithoutOrigins(Sheet sh, int year = Rules.NoYear) => new Editor(sh) { Year = year, EnforceNations = false, Mirror = false, Names = Alm };

        // ------------------------------------------------------------------ a withdrawn weapon (no generated sheet has one since the AH-1Z lost its TOW)
        /// The AH-1Z with its Zuni pods marked withdrawn, as the generator writes it (family and stock options).
        Sheet Withdrawn()
        {
            var sh = Load("usmc_ah-1z"); if (sh == null) return null;
            foreach (var id in new[] { "W1S1", "W1S2" })
            {
                var st = sh.Find(id);
                st.FindFamily("usn_lau-10a").Withdrawn = "test reason";
                foreach (var o in st.Options.Where(o => o.Family == "usn_lau-10a")) o.Withdrawn = "test reason";
            }
            return sh;
        }

        [Fact]
        public void A_withdrawn_weapon_is_not_offered_but_the_stock_preset_still_loads_it()
        {
            var sh = Withdrawn(); if (sh == null) return;
            foreach (var id in new[] { "W1S1", "W1S2" })
            {
                var st = sh.Find(id); var e = EdWithoutOrigins(sh, 2015);
                Assert.True(e.HidesFamily(st, st.FindFamily("usn_lau-10a")));
                Assert.DoesNotContain(CloseUp.Items(e, st, s => null), i => i.Store == "usn_lau-10a");
            }
            var ed = EdWithoutOrigins(sh, 2015);
            ed.LoadPreset(sh.FindPreset("CAS"));
            Assert.Equal("1.1:usn_lau-10a|LAU-3", ed.Resolved(sh.Find("W1S1")).Stock.Id);              // the mod's stock loadout is left as it is
        }

        [Fact]
        public void A_saved_custom_loadout_with_a_withdrawn_weapon_leaves_it_out_and_keeps_the_rest()
        {
            var sh = Withdrawn(); if (sh == null) return;
            var ed = EdWithoutOrigins(sh, 2015);
            ed.LoadPreset(sh.FindPreset("CAS"));
            var def = ed.ToDef("old custom");
            Assert.Contains(def.Picks.Values, v => v.Contains("usn_lau-10a"));
            var e2 = EdWithoutOrigins(sh, 2015);
            e2.LoadDef(def);                                                                // no exception
            Assert.Equal(2, e2.DroppedPicks.Count);
            Assert.All(e2.DroppedPicks, d => Assert.Contains("test reason", d));
            Assert.False(e2.Resolved(sh.Find("W1S1")).Carries);
            Assert.True(e2.Resolved(sh.Find("W1S3")).Carries);                              // the inboard pods stay
            var plan = Plan.Build(sh, def, 2015);                                           // the game side writes it without the weapon
            Assert.Equal(2, plan.Dropped.Count);
            Assert.Empty(plan.Errors);
            Assert.DoesNotContain(plan.Sections.Values.SelectMany(d => d.Values), v => v.Contains("usn_lau-10a"));
        }

        // ------------------------------------------------------------------ F-8: single rail and twin rail (FORMAT.md 3s)
        [Theory]
        [InlineData("usn_f-8c")] [InlineData("usn_f-8e")] [InlineData("usn_f-8j")] [InlineData("ph_f-8h")] [InlineData("fr_f-8efn")]
        public void F_8_an_inner_Sidewinder_moves_to_the_twin_rail_and_keeps_the_outer_one(string ac)
        {
            var sh = Load(ac); if (sh == null) return;
            foreach (var (inner, outer) in new[] { ("W1S1", "W1S5"), ("W1S2", "W1S6") })
                foreach (bool outerFirst in new[] { false, true })
                {
                    var e = EdWithoutOrigins(sh);
                    Station i = sh.Find(inner), o = sh.Find(outer);
                    string iv = i.FindFamily("aim-9").Default, ov = o.FindFamily("aim-9").Default;
                    if (outerFirst) Assert.True(e.PickStore(outer, "aim-9", ov).Ok);
                    var r1 = e.PickStore(inner, "aim-9", iv); Assert.True(r1.Ok); Assert.Empty(r1.Cleared);
                    Assert.Equal(outerFirst, e.Resolved(i).OnAdapter);
                    if (!outerFirst)
                    {
                        var r2 = e.PickStore(outer, "aim-9", ov); Assert.True(r2.Ok); Assert.Empty(r2.Cleared);
                        Assert.Contains("twin rail", r2.Message);
                    }
                    Assert.True(e.Resolved(i).OnAdapter); Assert.True(e.Resolved(i).Carries); Assert.True(e.Resolved(o).Carries);
                    var plan = Plan.Build(sh, e.ToDef(), Rules.NoYear);
                    Assert.Empty(plan.Errors);
                    int n = inner == "W1S1" ? 1 : 2;
                    var d = plan.Sections["WeaponSystem1" + plan.Name];
                    Assert.False(d.TryGetValue("Station" + n, out var one) && one.Length > 0 && one != "empty");
                    Assert.StartsWith(iv, d["Station" + (n + 2)]);
                    Assert.Contains(n == 1 ? "lau-9_i_l" : "lau-9_i_r", plan.Hide);
                    Assert.DoesNotContain(n == 1 ? "lau-9_o_r" : "lau-9_o_l", plan.Hide);
                    var back = e.Pick(outer, "empty"); Assert.True(back.Ok);
                    Assert.False(e.Resolved(i).OnAdapter); Assert.True(e.Resolved(i).Carries);
                    Assert.Contains("single rail", back.Message);
                }
        }

        [Fact]
        public void F_8_a_premade_pair_of_inner_Sidewinders_stays_when_the_outer_ones_are_added()
        {
            var sh = Load("usn_f-8c"); if (sh == null) return;
            var e = EdWithoutOrigins(sh);
            e.LoadPreset(sh.FindPreset("AirToAir"));                                        // the two single rails
            Assert.StartsWith("1.1:", e.Picks["W1S1"]); Assert.StartsWith("1.2:", e.Picks["W1S2"]);   // the preset is left as it is
            Assert.Empty(e.PickBlockers(x => x.PickStore("W1S6", "aim-9", "usn_aim-9b")));   // not drawn as blocked
            var r = e.PickStore("W1S6", "aim-9", "usn_aim-9b");
            Assert.True(r.Ok); Assert.Empty(r.Cleared); Assert.Contains("twin rail", r.Message);
            Assert.True(e.Resolved(sh.Find("W1S2")).OnAdapter); Assert.StartsWith("1.1:", e.Picks["W1S1"]);
        }

        [Fact]
        public void The_F_84_offers_ALMs_HVAR_in_place_of_the_mods()
        {
            var sh = Load("gre_f-84"); if (sh == null) return;
            foreach (var id in new[] { "W1S3", "W1S4", "W1S5", "W1S6", "W1S7", "W1S8" })
            {
                var st = sh.Find(id);
                Assert.Equal(new[] { 1, 2 }, Offered(st, "gre_hvar"));
                var items = CloseUp.Items(Ed(sh, 1960), st, Game).Select(i => i.Store).ToList();
                Assert.Contains("alm_hvar_m34", items); Assert.DoesNotContain("gre_hvar", items);
            }
        }

        // ------------------------------------------------------------------ Tu-4 / Tu-4KS: researched bay layouts
        [Fact]
        public void Tu_4_and_Tu_4KS_bays_offer_the_researched_layouts_on_their_cassettes()
        {
            var sh = Load("sov_tu4"); if (sh == null) return;
            foreach (var id in new[] { "W1S1", "W1S2" })
            {
                var st = sh.Find(id);
                Assert.Equal(Enumerable.Range(1, 24).ToArray(), Offered(st, "fab-250"));
                Assert.Equal(new[] { 1, 2, 3, 4 }, Offered(st, "fab-1500"));
                Assert.Equal(new[] { 1, 2 }, Offered(st, "fab-3000"));
                Assert.Equal("KD4-248", st.FindFamily("fab-3000").Entry(2).RackLabel);
                Assert.Equal("KD3-547 + SD3-248", st.FindFamily("fab-250").Entry(24).RackLabel);
                Assert.True(st.FindFamily("fab-250").Entry(24).InMemory);
            }
            var ks = Load("sov_tu4ks"); if (ks == null) return;
            var b = ks.Find("W1S1");
            // 2.0.5: with the stores' first-service years of the research these families need no "~1953" id any more
            Assert.Equal(new[] { 1, 2 }, Offered(b, b.FamilyFor("fab-3000~1953", "wp_fab-3000_m54").Family));
            Assert.Equal(Enumerable.Range(1, 24).ToArray(), Offered(b, b.Families.First(f => f.Family.StartsWith("fab-250", StringComparison.Ordinal)).Family));
            Assert.Equal(Enumerable.Range(1, 6).ToArray(), Offered(b, "fab-500"));
        }
    }
}
