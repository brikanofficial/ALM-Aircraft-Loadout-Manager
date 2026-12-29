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
    /// What ALM leaves out. A part an ALM pick hides (CountEntry.PartsHide) stays hidden unless a pick that needs it shows it: on
    /// the B-52D both I-beam halves (W2S1 front + W2S2 rear of one pylon) use the stock MER option as parts_option, and neither
    /// half shows the stock MERs for the other. HideModDuplicates: a store that comes from a mod is not offered on a station that
    /// offers the same real weapon from the base game (same name as ALM shows it, same class, mass within 10%); a mod store that
    /// offers more counts / racks / years stays, a station with only the mod store keeps it, a loaded store always shows.
    /// [Prefer] lines in ui/store_names_alm.ini rank one store above another with the same switch (Editor.HidesVersion /
    /// PreferredOver): of the two AGM-114K Hellfire II copies two mods add - usa_agm-114k (French Helicopter Package, Workshop
    /// 3567228449) and usa_agm-114k_hh (US Naval Aviation, 3737267013) - only the US Naval Aviation one is offered, and stock
    /// presets that load the French copy still load and show it. Sheet-wide tests use ALM2_STATIONS (they return without it) and
    /// the dev setup's data in tests/data: store_origins.tsv (where each store comes from), game_names.tsv (the game's merged
    /// names), mod_duplicates.tsv (the hidden pairs, found independently by a review script), same_name_exceptions.tsv,
    /// prefer_stations.tsv and prefer_presets.tsv (the stations and stock preset picks with both AGM-114K copies, found from the
    /// sheets' JSON). ALM_REPORT = a folder for the review lists. In the "Installed stores" collection: CloseUp.Items reads the
    /// static Rules.Installed that other tests of the collection set.
    [Collection("Installed stores")]
    public class HidingTests
    {
        readonly ITestOutputHelper _o;
        public HidingTests(ITestOutputHelper o) { _o = o; }

        // ------------------------------------------------------------------ parts an ALM pick hides

        const string Empty = "{\"id\":\"empty\",\"system\":0,\"station\":0,\"value\":\"\",\"variants\":[]}";

        static string Half(string id, int st, string rack) =>
            "{\"id\":\"" + id + "\",\"order\":" + st + ",\"name\":\"" + id + "\",\"kind\":\"pylon\",\"side\":\"L\",\"pair\":\"\",\"members\":[{\"system\":2,\"station\":" + st + "}]," +
            "\"options\":[" + Empty + ",{\"id\":\"2." + st + ":usaf_m117|MER117\",\"system\":2,\"station\":" + st + ",\"value\":\"usaf_m117|MER117\",\"group\":\"MER117\",\"count\":6," +
            "\"kind\":\"weapon\",\"family\":\"m-117\",\"family_count\":6,\"rack\":\"MER\",\"variants\":[{\"from\":0,\"store\":\"usaf_m117\",\"mass_kg\":2040}]}]," +
            "\"families\":[{\"family\":\"m-117\",\"name\":\"M117\",\"type\":\"bomb\",\"stepper\":true,\"default\":\"usaf_m117\",\"cap\":6,\"versions\":[\"usaf_m117\"]," +
            "\"options\":[\"2." + st + ":usaf_m117|MER117\"],\"counts\":[" +
            "{\"count\":4,\"offered\":true,\"system\":2,\"station\":" + st + ",\"rack\":\"MER\",\"rack_label\":\"I-beam\",\"mount\":\"container\",\"group\":\"\",\"source_group\":\"\"," +
            "\"in_memory\":true,\"container\":\"" + rack + "\",\"attachments\":[1,2,3,4],\"rack_mass_kg\":200,\"source\":\"alm_rack\"," +
            "\"parts_option\":\"2." + st + ":usaf_m117|MER117\",\"parts_hide\":[\"MER_Left_1\",\"MER_Left_2\"]}]}]}";

        static string MerRule(string name) =>
            "{\"name\":\"" + name + "\",\"mode\":\"shown_when\",\"default\":\"hidden\",\"shown_when\":[" +
            "{\"station\":\"W2S1\",\"option\":\"\",\"group\":\"\",\"rack\":\"MER\",\"member\":\"\"},{\"station\":\"W2S2\",\"option\":\"\",\"group\":\"\",\"rack\":\"MER\",\"member\":\"\"}]," +
            "\"hidden_when\":[]}";

        /// A B-52D-like pylon: two sheet stations (front / rear MER) whose ALM racks are the two halves of one I-beam.
        static Sheet Pylon() => Sheet.Parse(
            "{\"format\":2,\"revision\":11,\"aircraft\":\"test_b52\",\"unit_type\":\"Aircraft\",\"max_takeoff_weight_kg\":0,\"mass\":{\"empty_kg\":0,\"max_fuel_kg\":0}," +
            "\"stations\":[" + Half("W2S1", 1, "alm_rk_b52_ibeam_f") + "," + Half("W2S2", 2, "alm_rk_b52_ibeam_a") + "]," +
            "\"families\":[{\"id\":\"m-117\",\"type\":\"bomb\",\"versions\":[{\"store\":\"usaf_m117\",\"label\":\"M117\",\"unit_mass_kg\":340}]}],\"conflicts\":[]," +
            "\"parts\":[" + MerRule("MER_Left_1") + "," + MerRule("MER_Left_2") + "],\"presets\":[]}");

        static Plan Build(Sheet s, string w2s1, string w2s2)
        {
            var def = new LoadoutDef { Aircraft = "test_b52" };
            if (w2s1 != null) def.Picks["W2S1"] = w2s1;
            if (w2s2 != null) def.Picks["W2S2"] = w2s2;
            var plan = Plan.Build(s, def, 1985);
            Assert.True(plan.Ok, string.Join("; ", plan.Errors));
            return plan;
        }

        static readonly string Alm4 = Picking.Code("m-117", "usaf_m117", 4);

        [Fact] public void Both_halves_of_the_I_beam_keep_the_stock_MERs_hidden()
        {
            var s = Pylon();
            var both = Build(s, Alm4, Alm4);
            Assert.Contains("MER_Left_1", both.Hide);                       // hidden, though each half's parts_option is the stock MER option
            Assert.Contains("MER_Left_2", both.Hide);
            Assert.StartsWith("alm3_alm_rk_b52_ibeam_f_a1234_usaf_m117", both.Sections["WeaponSystem2" + both.Name]["Station1"]);
            Assert.StartsWith("alm3_alm_rk_b52_ibeam_a_a1234_usaf_m117", both.Sections["WeaponSystem2" + both.Name]["Station2"]);
        }

        [Fact] public void One_half_alone_hides_them_and_a_stock_MER_on_the_other_half_keeps_them()
        {
            var s = Pylon();
            var one = Build(s, Alm4, null);
            Assert.Contains("MER_Left_1", one.Hide);
            var mixed = Build(s, Alm4, "2.2:usaf_m117|MER117");             // the stock MER option needs the model's MER: it stays
            Assert.DoesNotContain("MER_Left_1", mixed.Hide);
            Assert.DoesNotContain("MER_Left_2", mixed.Hide);
            var stock = Build(s, "2.1:usaf_m117|MER117", "2.2:usaf_m117|MER117");
            Assert.DoesNotContain("MER_Left_1", stock.Hide);
        }

        [Fact] public void NeededByOthers_leaves_out_every_pick_that_hides_the_part()
        {
            var s = Pylon();
            var p = s.Parts.Find(x => x.Name == "MER_Left_1");
            var e1 = s.Find("W2S1").Families[0].Counts[0]; var e2 = s.Find("W2S2").Families[0].Counts[0];
            var loaded = new Dictionary<string, PartPick>(StringComparer.Ordinal) { ["W2S1"] = PartPick.Of(e1), ["W2S2"] = PartPick.Of(e2) };
            Assert.False(Plan.NeededByOthers(s, p, loaded, null));
            loaded["W2S2"] = PartPick.Of(s.Find("W2S2").Options[1]);
            Assert.True(Plan.NeededByOthers(s, p, loaded, null));
        }

        // ------------------------------------------------------------------ parts an ALM pick hides, on the generated sheets (ALM2_STATIONS)

        static string Dir => TestEnv.Get(TestEnv.Stations);

        [Fact] public void Generated_B52D_I_beam_on_both_halves_hides_the_stock_MERs()
        {
            string f = Path.Combine(Dir, "usaf_b-52d.json");
            if (Dir.Length == 0 || !File.Exists(f)) return;
            var s = Sheet.Parse(File.ReadAllText(f));
            foreach (var (a, b, parts) in new[] { ("W2S1", "W2S2", new[] { "MER_Left_1", "MER_Left_2" }), ("W2S3", "W2S4", new[] { "MER_Right_1", "MER_Right_2" }) })
            {
                var ea = s.Find(a).Families.First(x => x.Family == "m-117").Counts.First(c => c.Count == 4 && c.Offered);
                var eb = s.Find(b).Families.First(x => x.Family == "m-117").Counts.First(c => c.Count == 4 && c.Offered);
                Assert.True(ea.PartsHide.Count > 0 && eb.PartsHide.Count > 0);
                var def = new LoadoutDef { Aircraft = "usaf_b-52d", Picks = { [a] = Picking.Code("m-117", "usaf_m117", 4), [b] = Picking.Code("m-117", "usaf_m117", 4) } };
                var plan = Plan.Build(s, def, 1972);
                Assert.True(plan.Ok, string.Join("; ", plan.Errors));
                foreach (var n in parts) Assert.Contains(n, plan.Hide);
            }
        }

        /// Every generated sheet: two offered ALM entries on different stations that both hide a part leave it hidden when they are the only picks.
        [Fact] public void Generated_sheets_two_ALM_picks_that_hide_one_part_leave_it_hidden()
        {
            if (Dir.Length == 0 || !Directory.Exists(Dir)) return;
            int pairs = 0;
            foreach (var f in Directory.GetFiles(Dir, "*.json"))
            {
                Sheet s;
                try { s = Sheet.Parse(File.ReadAllText(f)); } catch { continue; }
                if (s.Format != 2) continue;
                var ents = s.Stations.SelectMany(st => st.Families.SelectMany(fa => fa.Counts.Where(c => c.Offered && c.PartsHide.Count > 0).Select(c => (st.Id, c)))).ToList();
                for (int i = 0; i < ents.Count; i++)
                    for (int j = i + 1; j < ents.Count; j++)
                    {
                        var (sa, a) = ents[i]; var (sb, b) = ents[j];
                        if (sa == sb) continue;
                        var shared = a.PartsHide.Intersect(b.PartsHide).ToList();
                        if (shared.Count == 0) continue;
                        var loaded = new Dictionary<string, PartPick>(StringComparer.Ordinal) { [sa] = PartPick.Of(a), [sb] = PartPick.Of(b) };
                        var hide = Plan.HideList(s, new LoadoutDef { Aircraft = s.Aircraft }, null, loaded);
                        foreach (var n in shared)
                        {
                            // "<part>:beam" names no part: the beam of each picked station's half goes (SplitRules.Shown), the part stays
                            var bp = n.EndsWith(PartSplit.Beam, StringComparison.Ordinal) ? s.Parts.Find(x => x.Name + PartSplit.Beam == n && x.Split != null && x.Split.HasBeam) : null;
                            if (bp != null)
                            {
                                var shown = SplitRules.Shown(s, new LoadoutDef { Aircraft = s.Aircraft }, null, loaded).TryGetValue(bp.Name, out var set) ? set : new HashSet<string>();
                                foreach (var half in bp.Split.Lods[0].Islands.Where(h => h.Stations.Contains(sa) || h.Stations.Contains(sb)))
                                    Assert.False(shown.Contains(half.Side + PartSplit.Beam), Path.GetFileName(f) + ": " + sa + " x" + a.Count + " + " + sb + " x" + b.Count + " leave the " + half.Side + " beam of " + bp.Name + " visible");
                                continue;
                            }
                            Assert.True(hide.Contains(n), Path.GetFileName(f) + ": " + sa + " x" + a.Count + " + " + sb + " x" + b.Count + " leave " + n + " visible");
                        }
                        pairs++;
                    }
            }
            Assert.True(pairs > 0, "no sheet with two ALM picks hiding one part (B-52D expected)");
        }

        // ------------------------------------------------------------------ the dev setup's data and the fixture builders

        static bool HaveSheets => Dir.Length > 0 && Directory.Exists(Dir);
        static string Report => TestEnv.Get(TestEnv.Report);

        static string Here([CallerFilePath] string f = "") => Path.GetDirectoryName(f) ?? ".";
        static string NamesFile => Path.Combine(Here(), "..", "data", StoreNames.FileName);
        static readonly Lazy<StoreNames> AlmTable = new Lazy<StoreNames>(() => StoreNames.Load(NamesFile));
        static StoreNames Alm => AlmTable.Value;

        static IEnumerable<string[]> Tsv(string name) =>
            File.ReadAllLines(Path.Combine(Here(), "data", name), Encoding.UTF8).Where(l => l.Length > 0 && !l.StartsWith("#", StringComparison.Ordinal)).Select(l => l.Split('\t'));

        static readonly Lazy<Dictionary<string, GameName>> GameTable = new Lazy<Dictionary<string, GameName>>(() =>
        {
            var d = new Dictionary<string, GameName>(StringComparer.OrdinalIgnoreCase);
            foreach (var a in Tsv("game_names.tsv")) if (a.Length >= 2 && a[0].Length > 0) d[a[0]] = GameName.Parse(a[1]);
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

        static string Count(int sys, int stn, int n, string carriage, string rack = "", string label = "") =>
            "{\"count\":" + n + ",\"offered\":true,\"system\":" + sys + ",\"station\":" + stn + ",\"carriage\":\"" + carriage + "\",\"rack\":\"" + rack + "\",\"rack_label\":\"" + label +
            "\",\"mount\":\"group\",\"group\":\"\",\"in_memory\":" + (n > 1 ? "true" : "false") + ",\"unit_positions\":[" + string.Join(",", Enumerable.Range(0, n).Select(i => "[0," + (-0.004 * (i + 1)).ToString(System.Globalization.CultureInfo.InvariantCulture) + ",0]")) + "],\"source\":\"derived\"}";

        static string Opt(int stn, string store, string fam, double kg) =>
            "{\"id\":\"1." + stn + ":" + store + "\",\"system\":1,\"station\":" + stn + ",\"value\":\"" + store + "\",\"count\":1,\"kind\":\"weapon\",\"family\":\"" + fam + "\",\"family_count\":1,\"rack\":\"\",\"variants\":[{\"from\":0,\"store\":\"" + store + "\",\"mass_kg\":" + kg.ToString(System.Globalization.CultureInfo.InvariantCulture) + "}]}";

        static string Fam(string id, string type, int stn, string[] versions, string[] options, params string[] counts) =>
            "{\"family\":\"" + id + "\",\"name\":\"" + id + "\",\"type\":\"" + type + "\",\"stepper\":" + (counts.Length > 1 ? "true" : "false") + ",\"default\":\"" + versions[0] + "\",\"cap\":" + counts.Length +
            ",\"versions\":[" + string.Join(",", versions.Select(v => "\"" + v + "\"")) + "],\"options\":[" + string.Join(",", options.Select(o => "\"" + o + "\"")) + "],\"counts\":[" + string.Join(",", counts) + "]}";

        static string Stn(int n, string name, string opts, params string[] fams) =>
            "{\"id\":\"W1S" + n + "\",\"order\":" + n + ",\"name\":\"" + name + "\",\"kind\":\"pylon\",\"side\":\"L\",\"pair\":\"\",\"members\":[{\"system\":1,\"station\":" + n + "}],\"options\":[" + Empty + (opts.Length > 0 ? "," + opts : "") + "],\"families\":[" + string.Join(",", fams) + "]}";

        static string Ver(string store, string type, int year, double kg) =>
            "{\"store\":\"" + store + "\",\"label\":\"" + store.ToUpperInvariant() + "\",\"type\":\"" + type + "\",\"year\":" + year + ",\"unit_mass_kg\":" + kg.ToString(System.Globalization.CultureInfo.InvariantCulture) + "}";

        /// W1S1: base MK 82 and its mod copy "Mk-82" in one family (x1 pylon, x2-3 TER) + a mod MK 82 Snakeye; W1S2: the mod copy only;
        /// W1S3: base MK 84 x1, mod MK 84 x1-2 (TER); W1S4: base MK 83 from 1990, mod MK 83 from 1980; W1S5: base MK 46 torpedo, mod
        /// "MK 46" depth bomb. Preset "Strike" loads the mod copy on W1S1.
        static Sheet Dups() => Sheet.Parse(
            "{\"format\":2,\"revision\":11,\"aircraft\":\"test_dups\",\"unit_type\":\"Aircraft\",\"max_takeoff_weight_kg\":0,\"mass\":{\"empty_kg\":0,\"max_fuel_kg\":0},\"stations\":[" +
            Stn(1, "Left 1", Opt(1, "b_mk82", "mk-82", 241) + "," + Opt(1, "m_mk82", "mk-82", 230),
                Fam("mk-82", "bomb", 1, new[] { "b_mk82", "m_mk82" }, new[] { "1.1:b_mk82", "1.1:m_mk82" }, Count(1, 1, 1, "pylon"), Count(1, 1, 2, "TER", "TER", "TER"), Count(1, 1, 3, "TER", "TER", "TER")),
                Fam("snk", "bomb", 1, new[] { "m_snakeye" }, new string[0], Count(1, 1, 1, "pylon"))) + "," +
            Stn(2, "Left 2", "", Fam("m82", "bomb", 2, new[] { "m_mk82" }, new string[0], Count(1, 2, 1, "pylon"))) + "," +
            Stn(3, "Left 3", "", Fam("b84", "bomb", 3, new[] { "b_mk84" }, new string[0], Count(1, 3, 1, "pylon")),
                Fam("m84", "bomb", 3, new[] { "m_mk84" }, new string[0], Count(1, 3, 1, "pylon"), Count(1, 3, 2, "TER", "TER", "TER"))) + "," +
            Stn(4, "Left 4", "", Fam("b83", "bomb", 4, new[] { "b_mk83" }, new string[0], Count(1, 4, 1, "pylon")),
                Fam("m83", "bomb", 4, new[] { "m_mk83" }, new string[0], Count(1, 4, 1, "pylon"))) + "," +
            Stn(5, "Left 5", "", Fam("b46", "torpedo", 5, new[] { "b_tp" }, new string[0], Count(1, 5, 1, "pylon")),
                Fam("m46", "airdepthcharge", 5, new[] { "m_dc" }, new string[0], Count(1, 5, 1, "pylon"))) +
            "],\"families\":[" +
            "{\"id\":\"mk-82\",\"type\":\"bomb\",\"versions\":[" + Ver("b_mk82", "bomb", 0, 241) + "," + Ver("m_mk82", "bomb", 0, 230) + "]}," +
            "{\"id\":\"snk\",\"type\":\"bomb\",\"versions\":[" + Ver("m_snakeye", "bomb", 0, 241) + "]}," +
            "{\"id\":\"m82\",\"type\":\"bomb\",\"versions\":[" + Ver("m_mk82", "bomb", 0, 230) + "]}," +
            "{\"id\":\"b84\",\"type\":\"bomb\",\"versions\":[" + Ver("b_mk84", "bomb", 0, 925) + "]}," +
            "{\"id\":\"m84\",\"type\":\"bomb\",\"versions\":[" + Ver("m_mk84", "bomb", 0, 900) + "]}," +
            "{\"id\":\"b83\",\"type\":\"bomb\",\"versions\":[" + Ver("b_mk83", "bomb", 1990, 460) + "]}," +
            "{\"id\":\"m83\",\"type\":\"bomb\",\"versions\":[" + Ver("m_mk83", "bomb", 1980, 450) + "]}," +
            "{\"id\":\"b46\",\"type\":\"torpedo\",\"versions\":[" + Ver("b_tp", "torpedo", 0, 230) + "]}," +
            "{\"id\":\"m46\",\"type\":\"airdepthcharge\",\"versions\":[" + Ver("m_dc", "airdepthcharge", 0, 136) + "]}]," +
            "\"conflicts\":[],\"parts\":[]," +
            "\"presets\":[{\"name\":\"Strike\",\"nation\":\"\",\"date\":0,\"picks\":[{\"station\":\"W1S1\",\"option\":\"1.1:m_mk82\"}],\"hide\":[]}]}");

        static readonly Dictionary<string, string> TestNames = new Dictionary<string, string>
        {
            ["b_mk82"] = "MK 82,,Bomb", ["m_mk82"] = "Mk-82,,Bomb", ["m_snakeye"] = "MK 82 Snakeye,,Bomb", ["b_mk84"] = "MK 84,,Bomb", ["m_mk84"] = "MK 84,,Bomb",
            ["b_mk83"] = "MK 83,,Bomb", ["m_mk83"] = "MK 83,,Bomb", ["b_tp"] = "MK 46,,ASW Torpedo", ["m_dc"] = "MK 46,,Depth Bomb",
        };
        static GameName TestName(string s) => TestNames.TryGetValue(s ?? "", out var n) ? GameName.Parse(n) : null;
        static string TestOrigin(string s) => s.StartsWith("b_", StringComparison.Ordinal) ? "" : s.StartsWith("m_", StringComparison.Ordinal) ? "Test Mod" : null;
        static Editor TestEditor(Sheet sh, bool hide = true, Func<string, string> origin = null) =>
            new Editor(sh) { Year = 1985, EnforceNations = false, Mirror = false, StoreOrigin = origin ?? TestOrigin, StoreGameNames = TestName, Names = new StoreNames(), HideModDuplicates = hide };
        static List<string> Offered(Editor e, string st) => CloseUp.Items(e, e.Sheet.Find(st), TestName).Select(i => i.Store).ToList();

        // ------------------------------------------------------------------ mod copies behind the same base-game weapon

        [Fact] public void A_mod_copy_is_not_offered_where_the_same_base_weapon_is()
        {
            var s = Dups(); var e = TestEditor(s);
            Assert.Equal(new[] { "b_mk82", "m_snakeye" }, Offered(e, "W1S1"));          // "Mk-82" (230 kg) = "MK 82" (241 kg); the Snakeye is another variant
            Assert.True(e.HidesVersion(s.Find("W1S1"), "m_mk82"));
            Assert.False(e.HidesVersion(s.Find("W1S1"), "m_snakeye"));
            Assert.Equal(new[] { "m_mk82" }, Offered(e, "W1S2"));                        // only the mod store here: kept
            Assert.Equal(new[] { "b_tp", "m_dc" }, Offered(e, "W1S5"));                  // one name, another class: both stay
            var p5 = e.DupPairs(s.Find("W1S5")).Single();
            Assert.False(p5.Hidden); Assert.StartsWith("different class", p5.Why);
            // switched off, or no origin known: every store is offered
            Assert.Equal(new[] { "b_mk82", "m_mk82", "m_snakeye" }, Offered(TestEditor(s, hide: false), "W1S1"));
            Assert.Equal(new[] { "b_mk82", "m_mk82", "m_snakeye" }, Offered(new Editor(s) { Year = 1985, EnforceNations = false, StoreGameNames = TestName, Names = new StoreNames() }, "W1S1"));
            // the family's default version and a family pick never take the hidden copy
            var f = s.Find("W1S1").FindFamily("mk-82");
            Assert.Equal("m_mk82", Picking.DefaultVersion(s, f, 1985));                    // the plain rule takes the later one in the list
            Assert.Equal("b_mk82", e.DefaultVersion(s.Find("W1S1"), f));
            Assert.True(e.SetFamily("W1S1", "mk-82").Ok);
            Assert.Equal("b_mk82", e.Resolved(s.Find("W1S1")).Version);
            // a [Distinct] entry keeps the pair apart
            var d = TestEditor(s); d.Names = StoreNames.Parse("[Distinct]\nm_mk82 = b_mk82 ; size differs\n");
            Assert.Contains("m_mk82", Offered(d, "W1S1"));
            Assert.Equal("MK82", ModDuplicates.Key("Mk-82")); Assert.Equal("MK82SNAKEYE", ModDuplicates.Key("MK 82 Snakeye"));
            Assert.NotEqual(ModDuplicates.Key("AGM-88B"), ModDuplicates.Key("AGM-88C"));
            Assert.NotEqual(ModDuplicates.Key("MK 46 Mod 2"), ModDuplicates.Key("MK 46 Mod 5"));
        }

        [Fact] public void A_mod_copy_that_offers_more_is_not_hidden()
        {
            var s = Dups(); var e = TestEditor(s);
            var p3 = e.DupPairs(s.Find("W1S3")).Single();                                  // the mod MK 84 also goes x2 on a TER
            Assert.False(p3.Hidden); Assert.Null(p3.Why); Assert.Equal("×2 on TER", p3.More);
            Assert.Equal(new[] { "b_mk84", "m_mk84" }, Offered(e, "W1S3"));
            var p4 = e.DupPairs(s.Find("W1S4")).Single();                                  // the mod MK 83 from 1980, the base one from 1990
            Assert.False(p4.Hidden); Assert.Contains("from 1980", p4.More);
            Assert.Equal(new[] { "b_mk83", "m_mk83" }, Offered(e, "W1S4"));
        }

        [Fact] public void A_preset_that_loads_a_hidden_mod_copy_still_loads_and_shows_it()
        {
            var s = Dups(); var e = TestEditor(s);
            e.LoadPreset(s.Presets.First(p => p.Name == "Strike"));
            var r = e.Resolved(s.Find("W1S1"));
            Assert.True(r.Carries); Assert.Equal("m_mk82", r.Version);
            var items = CloseUp.Items(e, s.Find("W1S1"), TestName);
            Assert.Contains(items, i => i.Store == "m_mk82" && i.Loaded);                 // a loaded hidden store still shows on its station
            Assert.Contains(items, i => i.Store == "b_mk82");
            Assert.True(e.HidesVersion(s.Find("W1S1"), "m_mk82"));                         // still not offered for a new pick
        }

        static IEnumerable<(string ac, Sheet sh)> AllSheets()
        {
            foreach (var f in Directory.GetFiles(Dir, "*.json").OrderBy(x => x, StringComparer.Ordinal))
            {
                Sheet sh;
                try { sh = Sheet.Parse(File.ReadAllText(f)); } catch { continue; }
                if (sh == null || sh.Stations.Count == 0) continue;
                yield return (Path.GetFileNameWithoutExtension(f), sh);
            }
        }

        [Fact] public void Known_hidden_pairs_stay_hidden_and_no_station_shows_one_name_twice()
        {
            if (!HaveSheets) return;
            var known = new HashSet<string>(Tsv("mod_duplicates.tsv").Select(a => string.Join("|", a.Take(4))), StringComparer.OrdinalIgnoreCase);
            var exceptions = Tsv("same_name_exceptions.tsv").Select(a => (a[0], a[1])).ToList();
            bool Reviewed(IEnumerable<string> stores) => exceptions.Any(x => stores.All(s => string.Equals(s, x.Item1, StringComparison.OrdinalIgnoreCase) || string.Equals(s, x.Item2, StringComparison.OrdinalIgnoreCase)));
            var hidden = new List<string>(); var notHidden = new List<string>(); var same = new List<string>(); var bad = new List<string>();
            int sheets = 0, stations = 0;
            foreach (var (ac, sh) in AllSheets())
            {
                sheets++;
                var e = DevEditor(sh);
                foreach (var st in sh.Stations)
                {
                    if (st.Families.Count == 0) continue;
                    stations++;
                    foreach (var p in e.DupPairs(st))
                        (p.Hidden ? hidden : notHidden).Add(ac + "\t" + st.Id + "\t" + st.Name + "\t" + p.Mod + "\t" + p.ModOrigin + "\t" + p.Base + "\t" + p.Name + "\t" + (p.Hidden ? "hidden" : p.Why ?? "offers more: " + p.More));
                    var items = CloseUp.Items(e, st, Game);
                    foreach (var g in items.GroupBy(i => i.N.Name, StringComparer.OrdinalIgnoreCase))
                    {
                        var stores = g.Select(i => i.Store).Distinct(StringComparer.OrdinalIgnoreCase).ToList();
                        if (stores.Count < 2) continue;
                        string line = ac + "\t" + st.Id + "\t" + g.Key + "\t" + string.Join(", ", stores);
                        if (Reviewed(stores)) same.Add(line); else bad.Add(line);
                    }
                }
            }
            var hiddenKeys = new HashSet<string>(hidden.Select(h => { var a = h.Split('\t'); return a[0] + "|" + a[1] + "|" + a[3] + "|" + a[5]; }), StringComparer.OrdinalIgnoreCase);
            var lost = known.Where(k => !hiddenKeys.Contains(k)).ToList();
            _o.WriteLine(sheets + " sheets, " + stations + " stations: " + hidden.Count + " hidden pairs, " + notHidden.Count + " same-name pairs not hidden, " + same.Count + " reviewed same-name groups, " + bad.Count + " unreviewed");
            foreach (var b in bad.Take(30)) _o.WriteLine("same name: " + b);
            foreach (var l in lost.Take(10)) _o.WriteLine("no longer hidden: " + l);
            if (Report.Length > 0)
            {
                File.WriteAllLines(Path.Combine(Report, "hidden.tsv"), hidden);
                File.WriteAllLines(Path.Combine(Report, "not_hidden.tsv"), notHidden);
                File.WriteAllLines(Path.Combine(Report, "same_name.tsv"), same.Concat(bad.Select(b => "UNREVIEWED\t" + b)));
            }
            Assert.Empty(lost);
            Assert.Empty(bad);
            Assert.True(hidden.Count >= known.Count && sheets > 400);
        }

        [Fact] public void A_stock_preset_with_a_hidden_mod_copy_still_shows_it_on_the_installed_sheets()
        {
            if (!HaveSheets) return;
            int checkedPresets = 0;
            foreach (var (ac, sh) in AllSheets())
            {
                var e0 = DevEditor(sh);
                foreach (var p in sh.Presets)
                    foreach (var kv in p.Picks)
                    {
                        var st = sh.Find(kv.Key);
                        var op = st?.Find(kv.Value);
                        if (op == null || op.IsEmpty) continue;
                        var v = Rules.Resolve(op, Rules.NoYear);
                        var store = v == null ? "" : v.Store.Length > 0 && v.Round.Length > 0 ? v.Round : v.Store;   // a rack container: its rounds
                        if (store.Length == 0 || !e0.HidesVersion(st, store)) continue;
                        var e = DevEditor(sh);
                        e.LoadPreset(p);
                        var r = e.Resolved(st);
                        Assert.True(r.Carries, ac + " " + p.Key + " " + st.Id);
                        Assert.Equal(store, r.Version, StringComparer.OrdinalIgnoreCase);
                        Assert.Contains(CloseUp.Items(e, st, Game), i => string.Equals(i.Store, store, StringComparison.OrdinalIgnoreCase) && i.Loaded);
                        checkedPresets++;
                    }
            }
            _o.WriteLine(checkedPresets + " stock preset picks load a hidden mod copy; each still loads and shows it");
            Assert.True(checkedPresets > 0);
        }

        // ------------------------------------------------------------------ [Prefer] lines

        const string French = "usa_agm-114k", Usna = "alm_agm-114k";   // 2026-12-24: ALM's own AGM-114K takes the place of the US Naval Aviation copy (usa_agm-114k_hh)

        /// An editor as the game makes one (HideModDuplicates on), with the dev setup's origins and names and ALM's shipped names file.
        static Editor DevEditor(Sheet sh, int year = Rules.NoYear) => new Editor(sh) { Year = year, EnforceNations = false, Mirror = false, StoreOrigin = Origin, StoreGameNames = Game, Names = Alm };

        static string PreferCount(int stn, int n, string carriage, string rack = "", string label = "") =>
            "{\"count\":" + n + ",\"offered\":true,\"system\":1,\"station\":" + stn + ",\"carriage\":\"" + carriage + "\",\"rack\":\"" + rack + "\",\"rack_label\":\"" + label +
            "\",\"mount\":\"group\",\"group\":\"\",\"in_memory\":" + (n > 1 ? "true" : "false") + ",\"unit_positions\":[" + string.Join(",", Enumerable.Range(0, n).Select(i => "[0," + (-0.004 * (i + 1)).ToString(System.Globalization.CultureInfo.InvariantCulture) + ",0]")) + "],\"source\":\"derived\"}";

        static string PreferFam(string id, string[] versions, string[] options, params string[] counts) =>
            "{\"family\":\"" + id + "\",\"name\":\"" + id + "\",\"type\":\"missile\",\"stepper\":" + (counts.Length > 1 ? "true" : "false") + ",\"default\":\"" + versions[0] + "\",\"cap\":" + counts.Length +
            ",\"versions\":[" + string.Join(",", versions.Select(v => "\"" + v + "\"")) + "],\"options\":[" + string.Join(",", options.Select(o => "\"" + o + "\"")) + "],\"counts\":[" + string.Join(",", counts) + "]}";

        static string PreferStn(int n, string opts, params string[] fams) =>
            "{\"id\":\"W1S" + n + "\",\"order\":" + n + ",\"name\":\"Left " + n + "\",\"kind\":\"pylon\",\"side\":\"L\",\"pair\":\"\",\"members\":[{\"system\":1,\"station\":" + n + "}],\"options\":[" + Empty + (opts.Length > 0 ? "," + opts : "") + "],\"families\":[" + string.Join(",", fams) + "]}";

        static string PreferVer(string store, int year, double kg) =>
            "{\"store\":\"" + store + "\",\"label\":\"" + store.ToUpperInvariant() + "\",\"type\":\"missile\",\"year\":" + year + ",\"unit_mass_kg\":" + kg.ToString(System.Globalization.CultureInfo.InvariantCulture) + "}";

        static string SheetFam(string id, params string[] versions) => "{\"id\":\"" + id + "\",\"type\":\"missile\",\"versions\":[" + string.Join(",", versions) + "]}";

        /// W1S1: x_fr and x_us in one family (x1 pylon, x2 TER; stock option = x_fr, which preset "Strike" loads); W1S2: x_fr only;
        /// W1S3: x_fr from 1990, x_us from 2000; W1S4: x_fr and x_us in two families; W1S5: x_a, x_b, x_c in one family (a chain);
        /// W1S6: base b_mk82 and its mod copy m_mk82 (the same weapon, ModDuplicates).
        static Sheet Prefers() => Sheet.Parse(
            "{\"format\":2,\"revision\":11,\"aircraft\":\"test_prefer\",\"unit_type\":\"Aircraft\",\"max_takeoff_weight_kg\":0,\"mass\":{\"empty_kg\":0,\"max_fuel_kg\":0},\"stations\":[" +
            PreferStn(1, Opt(1, "x_fr", "h", 45.7), PreferFam("h", new[] { "x_fr", "x_us" }, new[] { "1.1:x_fr" }, PreferCount(1, 1, "pylon"), PreferCount(1, 2, "TER", "TER", "TER"))) + "," +
            PreferStn(2, "", PreferFam("hf", new[] { "x_fr" }, new string[0], PreferCount(2, 1, "pylon"))) + "," +
            PreferStn(3, "", PreferFam("hy", new[] { "x_fr", "x_us" }, new string[0], PreferCount(3, 1, "pylon"))) + "," +
            PreferStn(4, "", PreferFam("f1", new[] { "x_fr" }, new string[0], PreferCount(4, 1, "pylon")), PreferFam("f2", new[] { "x_us" }, new string[0], PreferCount(4, 1, "pylon"))) + "," +
            PreferStn(5, "", PreferFam("abc", new[] { "x_a", "x_b", "x_c" }, new string[0], PreferCount(5, 1, "pylon"))) + "," +
            PreferStn(6, "", PreferFam("mk-82", new[] { "b_mk82", "m_mk82" }, new string[0], PreferCount(6, 1, "pylon"))) +
            "],\"families\":[" +
            SheetFam("h", PreferVer("x_fr", 0, 45.7), PreferVer("x_us", 0, 45.7)) + "," + SheetFam("hf", PreferVer("x_fr", 0, 45.7)) + "," +
            SheetFam("hy", PreferVer("x_fr", 1990, 45.7), PreferVer("x_us", 2000, 45.7)) + "," + SheetFam("f1", PreferVer("x_fr", 0, 45.7)) + "," + SheetFam("f2", PreferVer("x_us", 0, 45.7)) + "," +
            SheetFam("abc", PreferVer("x_a", 0, 45.7), PreferVer("x_b", 0, 45.7), PreferVer("x_c", 0, 45.7)) + "," + SheetFam("mk-82", PreferVer("b_mk82", 0, 241), PreferVer("m_mk82", 0, 230)) + "]," +
            "\"conflicts\":[],\"parts\":[]," +
            "\"presets\":[{\"name\":\"Strike\",\"nation\":\"\",\"date\":0,\"picks\":[{\"station\":\"W1S1\",\"option\":\"1.1:x_fr\"}],\"hide\":[]}]}");

        static GameName PreferTestName(string s) => s == "x_fr" || s == "x_us" ? GameName.Parse("AGM-114K,Hellfire II,ASM") : s.EndsWith("mk82", StringComparison.Ordinal) ? GameName.Parse("MK 82,,Bomb") : null;
        static string PreferTestOrigin(string s) => s.StartsWith("b_", StringComparison.Ordinal) ? "" : "Test Mod";
        static readonly StoreNames PreferUs = StoreNames.Parse("[Prefer]\nx_fr = x_us ; test\nx_a = x_b\nx_b = x_c\n");
        static Editor Ed(Sheet s, int year = 2005, bool hide = true, StoreNames names = null) =>
            new Editor(s) { Year = year, EnforceNations = false, Mirror = false, StoreGameNames = PreferTestName, Names = names ?? PreferUs, HideModDuplicates = hide };
        static List<string> PreferOffered(Editor e, string st) => CloseUp.Items(e, e.Sheet.Find(st), PreferTestName).Select(i => i.Store).ToList();

        [Fact] public void A_prefer_line_hides_the_other_store_where_the_preferred_one_is_offered()
        {
            var s = Prefers(); var e = Ed(s);                                                // no store origin: the rule needs none
            var w1 = s.Find("W1S1");
            Assert.Equal(new[] { "x_us" }, PreferOffered(e, "W1S1"));
            Assert.True(e.HidesVersion(w1, "x_fr")); Assert.Equal("x_us", e.PreferredOver(w1, "x_fr"));
            Assert.False(e.HidesVersion(w1, "x_us")); Assert.Null(e.PreferredOver(w1, "x_us"));
            Assert.Equal(new[] { "x_fr" }, PreferOffered(e, "W1S2"));                            // a station without the preferred store keeps the other
            Assert.Equal(new[] { "x_us" }, PreferOffered(e, "W1S4"));                            // the other one's own family is not listed either
            Assert.Equal(new[] { "x_c" }, PreferOffered(e, "W1S5"));                             // x_a < x_b < x_c: only the top one
            Assert.Equal("x_c", e.PreferredOver(s.Find("W1S5"), "x_a"));                   // through x_b, itself hidden behind x_c
            // the year: the other one stays while only it is in service (x_fr from 1990, x_us from 2000); before both, only x_us (grayed)
            Assert.Equal(new[] { "x_fr", "x_us" }, PreferOffered(Ed(s, 1995), "W1S3"));
            Assert.Equal(new[] { "x_us" }, PreferOffered(Ed(s, 2005), "W1S3"));
            var early = CloseUp.Items(Ed(s, 1985), s.Find("W1S3"), PreferTestName);
            Assert.Equal("x_us", early.Single().Store); Assert.False(early.Single().Available);
            // a family pick, its default version and count (the count options follow the version picked)
            var f = w1.FindFamily("h");
            Assert.Equal("x_us", e.DefaultVersion(w1, f));
            Assert.Equal(2, e.DefaultCount(w1, f));
            Assert.True(e.SetFamily("W1S1", "h").Ok);
            var r = e.Resolved(w1);
            Assert.Equal("x_us", r.Version); Assert.Equal(2, r.Count);
            Assert.All(e.CountOptions(w1, f, r.Version), o => Assert.Null(o.Why));
            Assert.True(e.SetCount("W1S1", 1).Ok); Assert.Equal("x_us", e.Resolved(w1).Version);
            // switched off (config.ini HideModDuplicates=false) or no [Prefer] line: both are offered
            Assert.Equal(new[] { "x_fr", "x_us" }, PreferOffered(Ed(s, hide: false), "W1S1"));
            Assert.Null(Ed(s, hide: false).PreferredOver(w1, "x_fr"));
            Assert.Equal(new[] { "x_fr", "x_us" }, PreferOffered(Ed(s, names: new StoreNames()), "W1S1"));
            Assert.Equal(new[] { "x_a", "x_b", "x_c" }, PreferOffered(Ed(s, names: new StoreNames()), "W1S5"));
        }

        [Fact] public void A_preferred_store_that_does_not_fit_gives_way_to_the_other()
        {
            // 2.0.8: ALM's AIM-120A on W1S23 / W1S24 of the Block III Super Hornets: its fin meets the rail, the mod's copy fits
            var s = Prefers(); var e = Ed(s); var w1 = s.Find("W1S1"); var f = w1.FindFamily("h");
            f.Counts[0].NotFitting.Add("x_us");
            Assert.Equal(new[] { "x_us" }, PreferOffered(e, "W1S1"));                            // it still fits as x2
            f.Counts[1].NotFitting.Add("x_us");
            Assert.Equal(new[] { "x_fr" }, PreferOffered(e, "W1S1"));
            Assert.Null(e.PreferredOver(w1, "x_fr")); Assert.True(e.HidesVersion(w1, "x_us")); Assert.Equal("x_fr", e.DefaultVersion(w1, f));
            foreach (var c in f.Counts) c.NotFitting.Add("x_fr");                                 // neither fits: the usual rule
            Assert.Equal(new[] { "x_us" }, PreferOffered(e, "W1S1"));
        }

        [Fact] public void A_NotOffered_store_is_picked_nowhere_and_a_preset_still_loads_it()
        {
            // 2.0.7 (Brikan 2026-12-20): cargo and paratroopers leave the hand-built loadouts; the premade ones keep them
            var names = StoreNames.Parse("[NotOffered]\nx_fr = cargo\n");
            Assert.Empty(names.Problems); Assert.True(names.NotOffered("X_FR")); Assert.False(names.NotOffered("x_us")); Assert.Equal(1, names.NotOfferedCount);
            var s = Prefers(); var e = Ed(s, names: names);
            Assert.Equal(new[] { "x_us" }, PreferOffered(e, "W1S1"));
            Assert.Empty(PreferOffered(e, "W1S2"));                                         // a station with nothing else offers nothing
            Assert.True(e.HidesVersion(s.Find("W1S2"), "x_fr"));
            Assert.Equal("x_us", e.DefaultVersion(s.Find("W1S1"), s.Find("W1S1").FindFamily("h")));
            e.LoadPreset(s.Presets.First(p => p.Name == "Strike"));
            var r = e.Resolved(s.Find("W1S1"));
            Assert.True(r.Carries); Assert.Equal("x_fr", r.Version); Assert.Null(r.Why);
            Assert.Contains(CloseUp.Items(e, s.Find("W1S1"), PreferTestName), i => i.Store == "x_fr" && i.Loaded);
            // ALM's own file lists the seven cargo stores
            var alm = AlmTable.Value;
            foreach (var c in new[] { "fs", "fs2", "para", "supply", "vehicle", "nato_paratrooper", "nato_paratrooper2" }) Assert.True(alm.NotOffered(c), c);
            Assert.Equal(8, alm.NotOfferedCount); Assert.True(alm.NotOffered("swe_ls_bomb100"));
        }

        [Fact] public void A_NotOffered_line_can_name_stations_of_one_aircraft()
        {
            var s = Prefers(); string ac = s.Aircraft;
            var names = StoreNames.Parse("[NotOffered]\nx_fr@" + ac + ":W1S2,W1S9 = why\n");
            Assert.Empty(names.Problems); Assert.Equal(0, names.NotOfferedCount); Assert.Equal(2, names.NotOfferedAtCount);
            Assert.False(names.NotOffered("x_fr")); Assert.True(names.NotOffered("X_FR", ac, "w1s2")); Assert.False(names.NotOffered("x_fr", ac, "W1S1")); Assert.False(names.NotOffered("x_fr", "other", "W1S2"));
            var e = Ed(s, names: names);
            Assert.Empty(PreferOffered(e, "W1S2")); Assert.False(e.HidesVersion(s.Find("W1S1"), "x_fr"));
            Assert.Single(StoreNames.Parse("[NotOffered]\nx_fr@ab = why\n").Problems); Assert.Single(StoreNames.Parse("[NotOffered]\nx_fr@ab: = why\n").Problems);
            foreach (var w in new[] { "W1S1", "W1S2", "W1S4", "W1S5" }) Assert.True(AlmTable.Value.NotOffered("plaaf_ls-6_250", "plan_j-35", w), w);
            Assert.Equal(27, AlmTable.Value.NotOfferedAtCount); Assert.True(AlmTable.Value.NotOffered("plaaf_ls-6_500_zc", "plan_j-35", "W1S6")); Assert.False(AlmTable.Value.NotOffered("alm_ls-6-500kg-er", "plan_j-35", "W1S4")); Assert.False(AlmTable.Value.NotOffered("plaaf_ls-6_500_zc", "plaaf_j-16", "W1S9")); Assert.True(AlmTable.Value.NotOffered("plaaf_ld-8a_s", "plan_j-35", "W1S6")); Assert.False(AlmTable.Value.NotOffered("plaaf_ld-8a", "plaaf_j-16d", "W1S12")); Assert.True(AlmTable.Value.NotOffered("swe_lp_pod_mera", "swe_j32e", "W1S5")); Assert.False(AlmTable.Value.NotOffered("plaaf_ls-6_250", "plan_j-35", "W1S9"));
        }

        [Fact] public void A_preset_that_loads_the_other_store_still_loads_and_shows_it()
        {
            var s = Prefers(); var e = Ed(s);
            e.LoadPreset(s.Presets.First(p => p.Name == "Strike"));
            var w1 = s.Find("W1S1"); var r = e.Resolved(w1);
            Assert.True(r.Carries); Assert.Equal("x_fr", r.Version);
            var items = CloseUp.Items(e, w1, PreferTestName);
            Assert.Contains(items, i => i.Store == "x_fr" && i.Loaded);                    // the loaded one still shows on its station
            Assert.Contains(items, i => i.Store == "x_us" && !i.Loaded);
            Assert.True(e.HidesVersion(w1, "x_fr"));                                        // and is still not offered for a new pick
            Assert.True(e.PickStore("W1S1", "h", "x_us").Ok);                               // picking the preferred one replaces it
            Assert.Equal("x_us", e.Resolved(w1).Version);
            Assert.Equal(new[] { "x_us" }, PreferOffered(e, "W1S1"));                             // and the other one is not in the list
        }

        [Fact] public void A_prefer_line_ranks_a_mod_copy_above_the_base_store_too()
        {
            var s = Prefers(); var w6 = s.Find("W1S6");
            var dup = Ed(s); dup.StoreOrigin = PreferTestOrigin;
            Assert.Equal(new[] { "b_mk82" }, PreferOffered(dup, "W1S6"));                          // the mod-copy rule: the mod copy behind the base store
            var pref = Ed(s, names: StoreNames.Parse("[Prefer]\nb_mk82 = m_mk82\n")); pref.StoreOrigin = PreferTestOrigin;
            Assert.Equal(new[] { "m_mk82" }, PreferOffered(pref, "W1S6"));                         // the user's line wins for its pair
            Assert.Contains(pref.DupPairs(w6), p => p.Mod == "m_mk82" && !p.Hidden && p.Why.Contains("[Prefer]"));
        }

        [Fact] public void The_bay_Add_list_leaves_out_a_family_ranked_below_one_the_bay_offers()
        {
            var s = LoadoutTabTests.Tracker();
            Editor Bay(string prefer, bool hide = true) => new Editor(s) { Year = 1985, Nation = "US", EnforceNations = true, HideModDuplicates = hide, Names = StoreNames.Parse("[Prefer]\n" + prefer + "\n") };
            var e = Bay("usn_mk-81 = usn_mk-44");
            Assert.DoesNotContain(e.BayFamilies(), f => f.Family == "mk-81");
            Assert.Contains(e.BayFamilies(), f => f.Family == "mk-44");
            Assert.Contains(Bay("usn_mk-81 = usn_mk-44", hide: false).BayFamilies(), f => f.Family == "mk-81");
            Assert.Contains(Bay("usn_mk-81 = ara_a244").BayFamilies(), f => f.Family == "mk-81");   // ranked below a store only Argentina loads: kept
        }

        [Fact] public void Prefer_lines_parse_cleanly_and_refuse_cycles()
        {
            var t = StoreNames.Parse("[Prefer]\na = b ; why\na = c\nb = c\nc = a\nb = a\nd = d\ne = f, g\na = b\nh =\n[StoreNames]\nx_s = Store X\n");
            Assert.Equal(3, t.PreferCount); Assert.Equal(1, t.Count);
            Assert.Equal(6, t.Problems.Count);                                                // c = a, b = a (cycles), d = d, e = f, g, a = b again, h =
            Assert.Equal(new[] { "b", "c" }, t.PreferredTo("A")); Assert.Equal(new[] { "c" }, t.PreferredTo("b"));
            Assert.True(t.Prefers("b", "a")); Assert.False(t.Prefers("a", "b"));
            Assert.Empty(t.PreferredTo("c")); Assert.Empty(t.PreferredTo(null));
            Assert.Equal(new[] { "b", "c" }, t.RankedAbove("a")); Assert.Empty(t.RankedAbove("c"));
            var chain = StoreNames.Parse("[Prefer]\nx = y\ny = z\nz = x\n");                   // z = x would close x < y < z
            Assert.Equal(new[] { "y", "z" }, chain.RankedAbove("x")); Assert.Single(chain.Problems);
            Assert.Equal("Store X", t.Find("x_s").Name); Assert.Null(t.Find("a"));        // [Prefer] lines are no store names
        }

        // ------------------------------------------------------------------ [Prefer] lines of the shipped names file, on the installed sheets

        [Fact] public void The_names_file_prefers_the_US_Naval_Aviation_AGM_114K()
        {
            Assert.Empty(Alm.Problems);
            Assert.Equal(232, Alm.PreferCount);                                                   // the AGM-114K, Mk 46 Mod 5, Kh-58, AIM-120C-5, OFAB-250-270, HVAR, four Balk G, six Swedish bomb nine AIM-120, nine Hellfire, one PL-15, three R-37, six R-77, four Kh-35, three JSOW, two R-23, one Python 3, two PL-8, one Kh-35U and three AGM-158 lines
            Assert.Equal(new[] { "alm_ofab-250-270" }, Alm.PreferredTo("sov_il102_fab250"));   // 2.0.8: ALM's OFAB-250-270 replaces the mod's copy
            Assert.Equal(new[] { "alm_hvar_m34" }, Alm.PreferredTo("gre_hvar"));
            Assert.Equal(new[] { "alm_lp_rb04c_left", "alm_lp_rb04c_right" }, Alm.PreferredTo("swe_lp_rb04c"));   // 2.0.8: the A 32A's Balk G, one per side
            Assert.Equal(new[] { "usa_agm-114k_hh", Usna }, Alm.PreferredTo(French));
            Assert.Empty(Alm.PreferredTo(Usna));
            Assert.Equal("AGM-114K", CloseUp.Named(Game(French), null, null, French, Alm).Name);   // still one name: the French copy is hidden, not renamed
            Assert.Equal("AGM-114K", CloseUp.Named(Game(Usna), null, null, Usna, Alm).Name);
        }

        /// 2.0.8: a store with its own model for each wing (Python 4 of the F-5E wing tips, Rb 04 of the A 32A) mirrors to its twin, not to the mod's copy.
        [Fact] public void A_store_made_for_one_wing_mirrors_to_its_twin()
        {
            Assert.Equal("a_right", Picking.OtherSide("a_left")); Assert.Equal("a_left", Picking.OtherSide("a_right")); Assert.Null(Picking.OtherSide("a"));
            if (!HaveSheets) return;
            int seen = 0;
            foreach (var (ac, sh) in AllSheets().Where(x => x.Item1 == "ch_f-5e" || x.Item1 == "swe_a32a"))
                foreach (var st in sh.PylonStations)
                    foreach (var f in st.Families)
                        foreach (var v in f.Versions.Where(v => v.StartsWith("alm_") && Picking.OtherSide(v) != null))
                        {
                            string m = Picking.MirrorPick(sh, sh.Find(st.Pair), Picking.Code(f.Family, v, 1), 2005);
                            Assert.True(Picking.TryParse(m, out _, out string got, out _));
                            Assert.Equal(Picking.OtherSide(v), got); seen++;
                        }
            Assert.Equal(6, seen);                                                             // Python 4, Rb 04C and Rb 04D, left and right
        }

        /// Brikan 2026-12-13 ("use euromod MK 46 M5"): of the two Mk 46 Mod 5 copies, the Euromod Main Pack's usn_mk46_5_air is offered and
        /// the base game's usn_mk46_mod5_air is not, where a station has both. Before, the mod-copy rule hid the Euromod one behind the base one.
        const string Mk46Base = "usn_mk46_mod5_air", Mk46Euromod = "usn_mk46_5_air";

        [Fact] public void The_names_file_prefers_the_Euromod_Mk_46_Mod_5()
        {
            Assert.Empty(Alm.Problems);
            Assert.Equal(new[] { Mk46Euromod }, Alm.PreferredTo(Mk46Base));
            Assert.Empty(Alm.PreferredTo(Mk46Euromod));
        }

        [Fact] public void No_station_offers_both_Mk_46_Mod_5_copies_and_each_offers_the_Euromod_one()
        {
            if (!HaveSheets) return;
            var known = new HashSet<string>(Tsv("prefer_mk46_stations.tsv").Select(a => a[0] + "|" + a[1]), StringComparer.OrdinalIgnoreCase);
            var found = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
            var both = new List<string>(); var lost = new List<string>(); var baseOnly = new List<string>(); var aircraft = new HashSet<string>();
            int sheets = 0;
            foreach (var (ac, sh) in AllSheets())
            {
                sheets++;
                var eds = new[] { DevEditor(sh), DevEditor(sh, 1985), DevEditor(sh, 2010) };   // no date, and years when both copies are in service
                foreach (var st in sh.Stations)
                {
                    bool b = st.Families.Any(f => Has(f, Mk46Base)), m = st.Families.Any(f => Has(f, Mk46Euromod));
                    if (!b && !m) continue;
                    foreach (var e in eds)
                    {
                        var items = CloseUp.Items(e, st, Game).Select(i => i.Store).ToList();
                        bool ob = items.Contains(Mk46Base, StringComparer.OrdinalIgnoreCase), om = items.Contains(Mk46Euromod, StringComparer.OrdinalIgnoreCase);
                        if (ob && om) both.Add(ac + " " + st.Id + " (" + e.Year + ")");
                        if (m && !om) lost.Add(ac + " " + st.Id + " (" + e.Year + "): no " + Mk46Euromod);
                        if (b && !m && !ob) lost.Add(ac + " " + st.Id + " (" + e.Year + "): the base-only station lost " + Mk46Base);
                    }
                    if (b && m)
                    {
                        found.Add(ac + "|" + st.Id); aircraft.Add(ac);
                        var e = eds[0];
                        Assert.Equal(Mk46Euromod, e.PreferredOver(st, Mk46Base));
                        Assert.True(e.HidesVersion(st, Mk46Base)); Assert.False(e.HidesVersion(st, Mk46Euromod));
                        Assert.Contains(e.DupPairs(st), p => p.Mod == Mk46Euromod && !p.Hidden && p.Why != null && p.Why.Contains("[Prefer]"));
                    }
                    else if (b) baseOnly.Add(ac + " " + st.Id);
                }
            }
            _o.WriteLine(sheets + " sheets: " + found.Count + " stations of " + aircraft.Count + " aircraft offer both copies - each now offers the Euromod one; " +
                         baseOnly.Count + " base-only stations (kept); " + both.Count + " show both");
            foreach (var x in both.Take(20)) _o.WriteLine("both: " + x);
            foreach (var x in lost.Take(20)) _o.WriteLine("lost: " + x);
            Assert.Empty(both);
            Assert.Empty(lost);
            Assert.Equal(known.OrderBy(x => x, StringComparer.OrdinalIgnoreCase), found.OrderBy(x => x, StringComparer.OrdinalIgnoreCase));
            Assert.True(sheets > 400);
        }

        /// Brikan 2026-12-13 card ("only the base game's Kh-58"): of the base game's Kh-58 (wp_as-11) and the Ulyanovsk mod's AS-11A (wp_as-11a), a station whose
        /// AS-11 family lists both offers only the base game's (the Su-24KM's W1S1 / W1S4 list both as options; its other stations and the other 7 aircraft list both as versions).
        /// Brikan 2026-12-13 ("AIM-120 is a United States designed weapon"): of the two AIM-120C-5 copies on the spa_f-18a (W1S3, W1S4,
        /// W1S7, W1S8) the usn_aim-120c5 is offered and the Spanish Navy mod's spa_aim-120c is not; the Spanish copy, renamed AIM-120C-5,
        /// stays on the AV-8B Plus, EF2000 and F-18M, which offer only it.
        [Fact] public void The_names_file_prefers_the_US_AIM_120C_5()
        {
            Assert.Empty(Alm.Problems);
            Assert.Equal(new[] { "usn_aim-120c5", "alm_aim-120c-5" }, Alm.PreferredTo("spa_aim-120c"));   // 2.0.8: ALM's own model above both
            Assert.Equal(new[] { "alm_aim-120c-5" }, Alm.PreferredTo("usn_aim-120c5"));
        }

        const string Kh58Base = "wp_as-11", Kh58Mod = "wp_as-11a";

        [Fact] public void The_names_file_prefers_the_base_game_Kh_58()
        {
            Assert.Empty(Alm.Problems);
            Assert.Equal(new[] { Kh58Base }, Alm.PreferredTo(Kh58Mod));
            Assert.Empty(Alm.PreferredTo(Kh58Base));
        }

        [Fact] public void No_station_offers_both_Kh_58_copies_and_each_offers_the_base_game_one()
        {
            if (!HaveSheets) return;
            var known = new HashSet<string>(Tsv("prefer_kh58_stations.tsv").Select(a => a[0] + "|" + a[1]), StringComparer.OrdinalIgnoreCase);
            var found = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
            var both = new List<string>(); var lost = new List<string>(); var modOnly = new List<string>(); var baseOnly = new List<string>();
            int sheets = 0;
            foreach (var (ac, sh) in AllSheets())
            {
                sheets++;
                var eds = new[] { DevEditor(sh), DevEditor(sh, 1985), DevEditor(sh, 2010) };
                var plain = new[] { DevEditor(sh), DevEditor(sh, 1985), DevEditor(sh, 2010) };      // the same without [Prefer]: what the station offers
                foreach (var p in plain) p.Names = new StoreNames();
                for (int i = 0; i < eds.Length; i++)
                    foreach (var st in sh.Stations)
                    {
                        var before = CloseUp.Items(plain[i], st, Game).Select(x => x.Store).ToList();
                        bool b = before.Contains(Kh58Base, StringComparer.OrdinalIgnoreCase), m = before.Contains(Kh58Mod, StringComparer.OrdinalIgnoreCase);
                        if (!b && !m) continue;
                        var items = CloseUp.Items(eds[i], st, Game).Select(x => x.Store).ToList();
                        bool ob = items.Contains(Kh58Base, StringComparer.OrdinalIgnoreCase), om = items.Contains(Kh58Mod, StringComparer.OrdinalIgnoreCase);
                        string at = ac + " " + st.Id + " (" + eds[i].Year + ")";
                        if (ob && om) both.Add(at);
                        if (b && !ob) lost.Add(at + ": no " + Kh58Base);
                        if (m && !b && !om) lost.Add(at + ": the AS-11A-only station lost " + Kh58Mod);
                        if (i != 0) continue;
                        if (b && m) { found.Add(ac + "|" + st.Id); Assert.False(om); Assert.True(ob); }
                        else if (m) modOnly.Add(ac + " " + st.Id);
                        else baseOnly.Add(ac + " " + st.Id);
                    }
            }
            _o.WriteLine(sheets + " sheets: " + found.Count + " stations offer both Kh-58 copies - each now offers the base game one; " + modOnly.Count + " AS-11A-only stations (kept): " +
                         string.Join(", ", modOnly) + "; " + baseOnly.Count + " Kh-58-only; " + both.Count + " show both");
            foreach (var x in both.Take(20)) _o.WriteLine("both: " + x);
            foreach (var x in lost.Take(20)) _o.WriteLine("lost: " + x);
            Assert.Empty(both);
            Assert.Empty(lost);
            Assert.Equal(known.OrderBy(x => x, StringComparer.OrdinalIgnoreCase), found.OrderBy(x => x, StringComparer.OrdinalIgnoreCase));
            Assert.True(sheets > 400);                                                       // no station offers the AS-11A alone, so it is hidden wherever it is listed
        }

        static bool Has(StationFamily f, string store) => (f.Versions.Count > 0 ? f.Versions : new List<string> { f.Default }).Contains(store, StringComparer.OrdinalIgnoreCase);

        [Fact] public void No_station_offers_both_AGM_114K_copies_and_each_offers_the_US_Naval_Aviation_one()
        {
            if (!HaveSheets) return;
            var known = new HashSet<string>(Tsv("prefer_stations.tsv").Select(a => a[0] + "|" + a[1]), StringComparer.OrdinalIgnoreCase);
            var found = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
            var both = new List<string>(); var frOnly = new List<string>(); var lost = new List<string>(); var aircraft = new HashSet<string>();
            int sheets = 0, usna = 0;
            foreach (var (ac, sh) in AllSheets())
            {
                sheets++;
                if (ac == "usn_sh-60b_late") continue;                // a leftover sheet: its mod replaced it by usn_sh-60b_y2k on 2026-12-23
                var eds = new[] { DevEditor(sh), DevEditor(sh, 1985), DevEditor(sh, 1994), DevEditor(sh, 2010) };   // no date, before / from 1994
                foreach (var st in sh.Stations)
                {
                    bool fr = st.Families.Any(f => Has(f, French)), us = st.Families.Any(f => Has(f, Usna));
                    if (!fr && !us) continue;
                    foreach (var e in eds)
                    {
                        var items = CloseUp.Items(e, st, Game).Select(i => i.Store).ToList();
                        bool ofr = items.Contains(French, StringComparer.OrdinalIgnoreCase), ous = items.Contains(Usna, StringComparer.OrdinalIgnoreCase);
                        if (ofr && ous) both.Add(ac + " " + st.Id + " (" + e.Year + ")");
                        if (us && !ous) lost.Add(ac + " " + st.Id + " (" + e.Year + "): no " + Usna);
                        if (fr && !us && !ofr) lost.Add(ac + " " + st.Id + " (" + e.Year + "): the French-only station lost " + French);
                    }
                    if (fr && us)
                    {
                        found.Add(ac + "|" + st.Id); aircraft.Add(ac);
                        var e = eds[0];
                        Assert.Equal(Usna, e.PreferredOver(st, French));
                        Assert.True(e.HidesVersion(st, French)); Assert.False(e.HidesVersion(st, Usna));
                        foreach (var f in st.Families.Where(f => Has(f, French)))
                        {
                            Assert.NotEqual(French, e.DefaultVersion(st, f), StringComparer.OrdinalIgnoreCase);   // a family pick never takes it
                            var p = DevEditor(sh);
                            var r = p.PickStore(st.Id, f.Family, Usna);
                            Assert.True(r.Ok, ac + " " + st.Id + ": " + r.Message);
                            Assert.Equal(Usna, p.Resolved(st).Version, StringComparer.OrdinalIgnoreCase);
                        }
                        usna++;
                    }
                    else if (fr) frOnly.Add(ac + " " + st.Id);
                }
            }
            _o.WriteLine(sheets + " sheets: " + found.Count + " stations of " + aircraft.Count + " aircraft offer both copies - " + usna + " offer only the US Naval Aviation one; " +
                         frOnly.Count + " French-only stations (kept): " + string.Join(", ", frOnly) + "; " + both.Count + " show both");
            foreach (var b in both.Take(20)) _o.WriteLine("both: " + b);
            foreach (var l in lost.Take(20)) _o.WriteLine("lost: " + l);
            Assert.Empty(both);
            Assert.Empty(lost);
            Assert.Equal(known.OrderBy(x => x, StringComparer.OrdinalIgnoreCase), found.OrderBy(x => x, StringComparer.OrdinalIgnoreCase));
            // 2.0.4: + fr_mq-9a W1S1 / W1S2 (71 -> 73 stations, 18 -> 19 aircraft): the French Air Force MQ-9A's stock uav_agm-114k is swapped to usa_agm-114k_hh
            // (OUTDATED_SWAPS, Dec 8 choice), so the station holds the US Naval Aviation copy while its agm-114 family still lists the French one; the [Prefer] rule hides it (checked above).
            Assert.Equal(29, usna); Assert.Equal(11, aircraft.Count);   // 2026-12-24: only stations that still list the French copy; on the others ALM's AGM-114K took its place in the list
              // 2026-12-23: + usn_sh-60b_y2k W1S1-W1S4
                                 // the AH-1Z's four universal stations among them
            Assert.True(sheets > 400);
        }

        [Fact] public void Stock_presets_that_load_the_French_AGM_114K_still_load_and_show_it()
        {
            if (!HaveSheets) return;
            var known = new HashSet<string>(Tsv("prefer_presets.tsv").Select(a => a[0] + "|" + a[1] + "|" + a[2]), StringComparer.OrdinalIgnoreCase);
            var found = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
            foreach (var (ac, sh) in AllSheets())
                foreach (var p in sh.Presets)
                    foreach (var kv in p.Picks)
                    {
                        var st = sh.Find(kv.Key); var op = st?.Find(kv.Value);
                        if (op == null || op.IsEmpty) continue;
                        var v = Rules.Resolve(op, Rules.NoYear);
                        var store = v == null ? "" : v.Store.Length > 0 && v.Round.Length > 0 ? v.Round : v.Store;
                        if (!string.Equals(store, French, StringComparison.OrdinalIgnoreCase)) continue;
                        var e = DevEditor(sh);
                        Assert.True(e.HidesVersion(st, French), ac + " " + st.Id);                // not offered for a new pick here
                        e.LoadPreset(p);
                        var r = e.Resolved(st);
                        Assert.True(r.Carries, ac + " " + p.Key + " " + st.Id);
                        Assert.Equal(French, r.Version, StringComparer.OrdinalIgnoreCase);       // the preset still loads the French copy
                        Assert.Equal(op.Id, e.Picks[st.Id]);                                       // verbatim stock
                        Assert.Contains(CloseUp.Items(e, st, Game), i => string.Equals(i.Store, French, StringComparison.OrdinalIgnoreCase) && i.Loaded);
                        found.Add(ac + "|" + p.Name + "|" + st.Id);
                    }
            _o.WriteLine(found.Count + " stock preset picks load the French AGM-114K: each still loads and shows it (" + string.Join(", ", found.Select(x => x.Split('|')[0]).Distinct()) + ")");
            Assert.Equal(known.OrderBy(x => x, StringComparer.OrdinalIgnoreCase), found.OrderBy(x => x, StringComparer.OrdinalIgnoreCase));
            Assert.Equal(16, found.Count);
        }

    }
}
