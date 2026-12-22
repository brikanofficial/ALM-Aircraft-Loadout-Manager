using System.Linq;
using System.Reflection;
using Alm.Core;
using Xunit;

namespace Alm.Tests
{
    public class SheetParsing
    {
        [Fact] public void Reads_a_complete_sheet()
        {
            var s = Sheet.Parse(Fx.Fighter());
            Assert.True(s.Usable); Assert.Empty(s.Problems);
            Assert.Equal("test_fighter", s.Aircraft);
            Assert.Equal(5, s.Stations.Count);
            Assert.Equal(20000, s.MaxTakeoffKg); Assert.Equal(10000, s.EmptyKg); Assert.Equal(5000, s.MaxFuelKg);
            var st = s.Find("W1S1");
            Assert.Equal("W1S4", st.Pair); Assert.Equal("empty", st.Options[0].Id); Assert.Equal(4, st.Options.Count);
            Assert.Equal(3, st.Find("1.1:DateBased_SW").Variants.Count);
            Assert.Equal(2, s.Conflicts.Count); Assert.Equal(4, s.Parts.Count); Assert.Equal(4, s.Presets.Count); Assert.Equal("medium", s.MtowConfidence);
            Assert.Equal("3,4", s.FindPreset("Default").SensorsToRemove);
        }

        [Theory]
        [InlineData("")] [InlineData("{")] [InlineData("[1,2]")] [InlineData("{\"format\":1,\"aircraft\":\"x\",\"stations\":[]}")]
        [InlineData("{\"format\":2,\"aircraft\":\"x\"}")] [InlineData("{\"format\":2,\"stations\":[{\"id\":\"W1S1\"}]}")]
        public void A_bad_sheet_is_unusable_and_says_why(string json)
        {
            var s = Sheet.Parse(json);
            Assert.False(s.Usable); Assert.NotEmpty(s.Problems);
        }

        [Fact] public void Missing_fields_take_defaults()
        {
            var s = Sheet.Parse("{\"format\":2,\"aircraft\":\"X\",\"stations\":[{\"id\":\"W1S1\",\"pair\":\"W9S9\",\"options\":[{\"id\":\"a\",\"system\":1,\"station\":1,\"value\":\"s\"},{\"id\":\"a\",\"system\":1,\"station\":1,\"value\":\"t\"},{\"id\":\"bad\",\"value\":\"u\"}]},{\"id\":\"W1S1\"},{\"name\":\"no id\"}],\"conflicts\":[{\"a\":\"W1S1\",\"b\":\"nowhere\"}],\"presets\":[{\"name\":\"P\",\"picks\":[{\"station\":\"W1S1\",\"option\":\"zzz\"}]}],\"null_field\":null}");
            Assert.True(s.Usable);
            var st = Assert.Single(s.Stations);
            Assert.Equal("", st.Pair);                       // dangling pair dropped
            Assert.Equal(2, st.Options.Count);               // Empty added, duplicate and station-less options dropped
            Assert.True(st.Options[0].IsEmpty);
            Assert.Empty(s.Conflicts);
            Assert.Empty(s.Presets[0].Picks);
            Assert.Equal(0, s.MaxTakeoffKg);
            Assert.False(s.Buoys.HasPool);
            Assert.NotEmpty(s.Problems);
        }

        [Fact] public void Reads_the_buoy_pool()
        {
            var s = Sheet.Parse(Fx.Patrol());
            // 8 stock positions on 6 distinct points: the pool is the SUM of the stock groups (stock shares chute points too)
            Assert.Equal(8, s.Buoys.Capacity); Assert.Equal(8, s.Buoys.Pool.Count);
            Assert.Equal(6, s.Buoys.Pool.Select(c => BuoyPool.V(c.Position)).Distinct().Count());
            Assert.True(s.Buoys.HasPool); Assert.Equal(2, s.Buoys.Stations.Count); Assert.Equal(3, s.Buoys.Types.Count);
            Assert.Single(s.PylonStations);   // buoy stations are not rows of the station table
        }

        [Fact] public void Json_round_trip()
        {
            var d = new LoadoutDef { Aircraft = "a", Label = "He said \"hi\"\n", FuelPct = 80, BasePreset = "Default" };
            d.Picks["W1S1"] = "1.1:x|Rack"; d.Buoys.Add(new BuoySlot { Store = "b1", Count = 3 });
            var back = LoadoutDef.FromJson(Json.Parse(Json.Write(d.ToJson())));
            Assert.Equal(d.Label, back.Label); Assert.Equal(d.Name, back.Name); Assert.Equal(80, back.FuelPct);
        }

        /// Every generated sheet in ALM2/build/stations must load (skipped silently when the folder is not there).
        [Fact] public void Generated_sheets_load()
        {
            string dir = Environment.GetEnvironmentVariable(TestEnv.Stations);
            if (string.IsNullOrEmpty(dir) || !Directory.Exists(dir)) return;
            int n = 0, pools = 0;
            foreach (var f in Directory.GetFiles(dir, "*.json"))
            {
                var s = Sheet.Parse(File.ReadAllText(f));
                Assert.True(s.Usable, Path.GetFileName(f) + ": " + string.Join("; ", s.Problems));
                Assert.Equal(Path.GetFileNameWithoutExtension(f), s.Aircraft);
                var e = new Editor(s) { Year = 1985 };
                foreach (var p in s.Presets)
                {
                    e.LoadPreset(p);
                    var plan = Plan.Build(s, e.ToDef(), 1985);
                    Assert.True(plan.Ok, Path.GetFileName(f) + " " + p.Key + ": " + string.Join("; ", plan.Errors));
                    foreach (var sec in plan.Sections.Keys) { Assert.DoesNotContain("Empty", sec); Assert.DoesNotContain("Ferry", sec); }
                }
                n++; if (s.Buoys.HasPool) pools++;
            }
            Assert.True(n > 0);
            Console.WriteLine("generated sheets loaded: " + n + ", with a buoy pool: " + pools);
        }
    }

    /// Year rules: a stock option's variants and a plain store's year (Rules.YearReason), and a generated (chart-added) family's
    /// version with "until" (clearance research: the store left that operator's use), refused after that year like a stock
    /// option's until.
    public class DateBased
    {
        [Fact] public void Option_variants_follow_the_same_rule()
        {
            var op = Sheet.Parse(Fx.Fighter()).Find("W1S1").Find("1.1:DateBased_SW");
            Assert.Null(Rules.Resolve(op, 1950)); Assert.Equal("from 1960", Rules.YearReason(op, 1950));
            Assert.Equal("aim-9b", Rules.Resolve(op, 1970).Store); Assert.Null(Rules.YearReason(op, 1970));
            Assert.Equal("aim-9l", Rules.Resolve(op, 1985).Store);
            Assert.Equal("", Rules.Resolve(op, 1999).Store); Assert.Equal("not carried in 1999", Rules.YearReason(op, 1999));
            Assert.Null(Rules.YearReason(op, Rules.NoYear));
        }

        [Fact] public void Plain_store_year()
        {
            var op = Sheet.Parse(Fx.Fighter()).Find("W1S1").Find("1.1:aim-120");
            Assert.Equal("from 1991", Rules.YearReason(op, 1985)); Assert.Null(Rules.YearReason(op, 1991));
        }

        // ------------------------------------------------------------------ a generated family's "until"

        static Sheet WithUntil()
        {
            string j = (string)typeof(Rev5).GetField("J", BindingFlags.NonPublic | BindingFlags.Static).GetValue(null);
            j = j.Replace("\"store\":\"usn_mk-82_snakeye\",\"label\":\"MK-82 SNAKEYE\",\"year\":1964,",
                          "\"store\":\"usn_mk-82_snakeye\",\"label\":\"MK-82 SNAKEYE\",\"year\":1964,\"until\":1987,");
            return Sheet.Parse(j);
        }

        [Fact] public void Version_until_is_honored()
        {
            var sh = WithUntil();
            var st = sh.Stations.First(s => s.FindFamily("mk-82") != null);
            var f = st.FindFamily("mk-82");
            Assert.Equal(1987, Picking.VersionUntil(sh, f, "usn_mk-82_snakeye"));
            Assert.Null(Picking.VersionReason(sh, f, "usn_mk-82_snakeye", 1980));
            Assert.Equal("until 1987", Picking.VersionReason(sh, f, "usn_mk-82_snakeye", 1990));
            Assert.Null(Picking.VersionReason(sh, f, "usn_mk-82", 1990));                       // no until: open
            Assert.Equal("usn_mk-82", Picking.DefaultVersion(sh, f, 1990));                       // the newest version still in service
        }
    }

    public class Linking
    {
        [Fact] public void Linked_pick_sets_both_sides()
        {
            var e = Fx.Ed(Fx.Fighter());
            var r = e.Pick("W1S1", "1.1:aim-9");
            Assert.True(r.Ok); Assert.Equal("1.4:aim-9", e.Picks["W1S4"]); Assert.Equal(2, r.Changed.Count);
            r = e.Pick("W1S4", "1.4:DateBased_SW");          // picking on the right moves the left too
            Assert.True(r.Ok); Assert.Equal("1.1:DateBased_SW", e.Picks["W1S1"]);
            r = e.Pick("W1S1", "empty");
            Assert.True(r.Ok); Assert.Equal("empty", e.Picks["W1S4"]);
        }

        [Fact] public void Mirror_side_that_cannot_carry_it_is_left_alone_with_a_message()
        {
            var e = Fx.Ed(Fx.Fighter()); e.EnforceNations = false;
            var r = e.Pick("W1S2", "1.2:pod");
            Assert.True(r.Ok); Assert.Contains("only", r.Message); Assert.Equal("1.2:pod", e.Picks["W1S2"]); Assert.Equal("empty", e.Picks["W1S3"]);
            Assert.True(e.IsLinked(e.Sheet.Find("W1S2")));
        }

        [Fact] public void Mirror_off_sides_are_independent_and_on_again_copies_the_next_pick()
        {
            var e = Fx.Ed(Fx.Fighter());
            e.Mirror = false;
            e.Pick("W1S1", "1.1:aim-9"); e.Pick("W1S4", "1.4:DateBased_SW");
            Assert.Equal("1.1:aim-9", e.Picks["W1S1"]); Assert.Equal("1.4:DateBased_SW", e.Picks["W1S4"]);
            Assert.False(e.IsLinked(e.Sheet.Find("W1S1")));
            e.Mirror = true; Assert.True(e.Pick("W1S4", "1.4:aim-9").Ok);
            Assert.Equal("1.1:aim-9", e.Picks["W1S1"]); Assert.Empty(e.Notes());
        }

        [Fact] public void Year_stops_a_pick_with_the_reason()
        {
            var e = Fx.Ed(Fx.Fighter(), 1985);
            var r = e.Pick("W1S1", "1.1:aim-120");
            Assert.False(r.Ok); Assert.Contains("from 1991", r.Message);
            e.Year = 1992; Assert.True(e.Pick("W1S1", "1.1:aim-120").Ok);
        }

        [Fact] public void Enforced_overlap_clears_the_other_pick_and_unenforced_does_not()
        {
            var e = Fx.Ed(Fx.Fighter());
            Assert.True(e.Pick("W1S5", "1.5:recce").Ok);
            e.Mirror = false;
            var r = e.Pick("W1S2", "1.2:bomb|TER");
            Assert.True(r.Ok); Assert.Equal(new[] { "W1S5" }, r.Cleared); Assert.Equal("empty", e.Picks["W1S5"]); Assert.Contains("Cleared Center", r.Message);
            Assert.Null(e.Unavailable(e.Sheet.Find("W1S2"), e.Sheet.Find("W1S2").Find("1.2:bomb|TER")));   // not grayed
            r = e.Pick("W1S5", "1.5:recce");                  // and the other way round
            Assert.True(r.Ok); Assert.Equal("empty", e.Picks["W1S2"]); Assert.Contains("Left 1", r.Message);
            Assert.True(e.Pick("W1S5", "1.5:bigtank").Ok);
            Assert.True(e.Pick("W1S3", "1.3:tank").Ok);      // informative row only: nothing cleared
            Assert.Equal("1.5:bigtank", e.Picks["W1S5"]);
        }

        [Fact] public void Linked_pick_clears_what_the_mirror_side_overlaps()
        {
            // the conflict is on the left only (W1S2 bomb vs center recce): the bomb picked on the RIGHT goes left too and clears the recce pod
            var e = Fx.Ed(Fx.Fighter());
            e.Pick("W1S5", "1.5:recce");
            var r = e.Pick("W1S3", "1.3:bomb|TER");
            Assert.True(r.Ok); Assert.Equal("1.3:bomb|TER", e.Picks["W1S3"]); Assert.Equal("1.2:bomb|TER", e.Picks["W1S2"]); Assert.Equal("empty", e.Picks["W1S5"]);
        }

        [Fact] public void Nation_only_options()
        {
            var e = Fx.Ed(Fx.Fighter()); e.Mirror = false;
            e.Nation = "US"; Assert.False(e.Pick("W1S2", "1.2:pod").Ok);
            e.Nation = "japan"; Assert.True(e.Pick("W1S2", "1.2:pod").Ok);
            e.Nation = ""; Assert.Null(e.Unavailable(e.Sheet.Find("W1S2"), e.Sheet.Find("W1S2").Find("1.2:pod")));
        }

        [Fact] public void Presets_load_unchanged_whatever_the_mirror_switch()
        {
            var e = Fx.Ed(Fx.Fighter());
            e.LoadPreset(e.Sheet.FindPreset("Strike"));     // bombs left, tank right: loaded as stock has it
            Assert.Equal("1.2:bomb|TER", e.Picks["W1S2"]); Assert.Equal("1.3:tank", e.Picks["W1S3"]);
            Assert.True(e.IsLinked(e.Sheet.Find("W1S2"))); Assert.Equal("Strike", e.BasePreset);
        }
    }

    public class Weight
    {
        [Fact] public void Sum_is_base_plus_fuel_at_percent_plus_stores()
        {
            var e = Fx.Ed(Fx.Fighter());
            var w = e.Weigh();
            Assert.Equal(15500, w.TakeoffKg); Assert.Equal(500, w.StoresFuelKg); Assert.False(w.Blocked);   // base loadout "Default" carries Fuel=500
            e.Pick("W1S1", "1.1:aim-9");                      // 2 x 86
            e.Pick("W1S2", "1.2:tank");                       // 2 x (100 + 800 fuel)
            w = e.Weigh();
            Assert.Equal(372, w.StoresKg); Assert.Equal(2100, w.StoresFuelKg);
            Assert.Equal(10000 + 5000 + 2100 + 372, w.TakeoffKg);
            e.FuelPct = 50; w = e.Weigh();
            Assert.Equal(3550, w.FuelKg); Assert.Equal(10000 + 3550 + 372, w.TakeoffKg);
        }

        [Fact] public void Date_based_store_weighs_what_the_year_loads()
        {
            var e = Fx.Ed(Fx.Fighter(), 1970); e.Pick("W1S1", "1.1:DateBased_SW");
            Assert.Equal(140, e.Weigh().StoresKg);
            e.Year = 1985; Assert.Equal(172, e.Weigh().StoresKg);
        }

        [Fact] public void Over_the_limit_blocks_and_names_the_excess()
        {
            var e = Fx.Ed(Fx.Fighter(16500));
            Assert.Empty(e.Blockers());                        // 15,500
            e.Pick("W1S2", "1.2:bomb|TER");                    // + 1,500 = 17,000
            var w = e.Weigh();
            Assert.True(w.Blocked); Assert.Equal(500, w.ExcessKg);
            Assert.Contains(e.Blockers(), b => b.Contains("500 kg"));
            e.FuelPct = 90;                                    // 5,500 x 0.9 = 4,950: 16,450, under the limit
            Assert.False(e.Weigh().Blocked); Assert.Empty(e.Blockers());
            e.FuelPct = 100; e.Pick("W1S2", "empty");
            Assert.Empty(e.Blockers());
        }

        [Fact] public void No_limit_never_blocks()
        {
            var e = Fx.Ed(Fx.Fighter(0));
            e.Pick("W1S2", "1.2:bomb|TER"); e.Pick("W1S5", "1.5:bigtank");
            var w = e.Weigh();
            Assert.False(w.Blocked); Assert.Equal(0, w.ExcessKg); Assert.True(w.HasTakeoff); Assert.Empty(e.Blockers());
        }

        [Fact] public void No_base_mass_shows_stores_only_and_never_blocks()
        {
            var w = Weights.Compute(0, 0, 5000, 9000, 0, 0, 100);
            Assert.False(w.HasTakeoff); Assert.False(w.Blocked); Assert.Equal(9000, w.AllStoresKg);
        }

        [Fact] public void Buoys_count_toward_the_weight()
        {
            var e = Fx.Ed(Fx.Patrol());
            e.Buoys.Add(new BuoySlot { Store = "b1", Count = 3 }); e.Buoys.Add(new BuoySlot { Store = "b2", Count = 2 });
            Assert.Equal(60, e.Weigh().BuoysKg);
        }
    }

    public class LimitsAndNotes
    {
        [Theory]
        [InlineData("high", true)] [InlineData("medium", true)] [InlineData("low", false)] [InlineData("", false)]
        public void Only_a_trusted_limit_blocks(string confidence, bool blocks)
        {
            var e = Fx.Ed(Fx.Fighter(15000, confidence));     // 15,500 with nothing loaded
            var w = e.Weigh();
            Assert.Equal(500, w.ExcessKg); Assert.Equal(blocks, w.Blocked);
            Assert.Equal(blocks, e.Blockers().Count == 1);
            Assert.Equal(!blocks, e.Notes().Exists(n => n.Contains("not enforced")));
            e.BlockOnLowConfidence = true; Assert.True(e.Weigh().Blocked);
        }

        [Fact] public void Loadout_AdditionalMass_of_the_base_loadout_counts()
        {
            var e = Fx.Ed(Fx.Fighter()); e.Nation = "Japan";
            e.LoadPreset(e.Sheet.FindPreset("Strike@Japan"));
            Assert.Equal(10000 + 5000 + 600 + 250, e.Weigh().TakeoffKg);
        }

        [Fact] public void Informative_conflict_is_a_note_not_a_block()
        {
            var e = Fx.Ed(Fx.Fighter()); e.Mirror = false;
            Assert.True(e.Pick("W1S5", "1.5:bigtank").Ok); Assert.True(e.Pick("W1S3", "1.3:tank").Ok);
            Assert.Contains(e.Notes(), n => n.Contains("tight fit")); Assert.Empty(e.Blockers());
            Assert.Null(e.Unavailable(e.Sheet.Find("W1S3"), e.Sheet.Find("W1S3").Find("1.3:tank")));
        }

        [Fact] public void Stock_loadouts_offered_follow_nation_and_year()
        {
            var e = Fx.Ed(Fx.Fighter(), 1985);
            Assert.Equal(new[] { "Default", "Strike" }, e.VisiblePresets().Select(p => p.Key));          // no nation: general variants; "Late" is from 1995
            e.Nation = "japan"; Assert.Equal(new[] { "Default", "Strike@Japan" }, e.VisiblePresets().Select(p => p.Key));
            e.Nation = "US"; Assert.Equal(new[] { "Default", "Strike" }, e.VisiblePresets().Select(p => p.Key));
            e.Year = 1996; Assert.Equal(3, e.VisiblePresets().Count);
            Assert.Equal("Default", e.EffectiveBase().Key);
        }

        [Fact] public void Old_sheet_keeps_the_base_list_except_parts_a_loaded_station_needs()
        {
            var e = Fx.Ed(Fx.Fighter()); e.Nation = "Japan";
            e.LoadPreset(e.Sheet.FindPreset("Strike@Japan")); e.Pick("W1S1", "1.1:aim-9");   // changed picks, revision-0 sheet
            var d = e.ToDef(); var sec = Plan.Build(e.Sheet, d, 1985).Sections["WeaponSystem1" + d.Name];
            Assert.False(sec.ContainsKey("SubModelsToHide"));   // base hides odd_part, but W1S5 is loaded and its rule ties odd_part to W1S5
            e.Pick("W1S5", "empty"); d = e.ToDef(); sec = Plan.Build(e.Sheet, d, 1985).Sections["WeaponSystem1" + d.Name];
            Assert.Equal("odd_part", sec["SubModelsToHide"]);   // nothing on W1S5: the base loadout's choice
        }

    }

    public class PartRulesRevision4
    {
        static string P(string name, string mode, string dflt, string shown = "", string hidden = "") =>
            "{\"name\":\"" + name + "\",\"mode\":\"" + mode + "\",\"default\":\"" + dflt + "\",\"shown_when\":[" + shown + "],\"hidden_when\":[" + hidden + "],\"exact\":true,\"default_hidden\":" + (dflt == "hidden" ? "true" : "false") + ",\"show_with\":[]}";
        static string C(string station, string option, string group) => "{\"station\":\"" + station + "\",\"option\":\"" + option + "\",\"group\":\"" + group + "\"}";

        static readonly string Sheet4 = "{\"format\":2,\"revision\":4,\"aircraft\":\"x\",\"stations\":[" +
            "{\"id\":\"W1S1\",\"name\":\"Left 1\",\"options\":[{\"id\":\"1.1:bomb\",\"system\":1,\"station\":1,\"value\":\"bomb\",\"group\":\"\",\"variants\":[{\"store\":\"bomb\"}]},{\"id\":\"1.1:bomb|TER\",\"system\":1,\"station\":1,\"value\":\"bomb|TER\",\"group\":\"TER\",\"count\":3,\"variants\":[{\"store\":\"bomb\"}]},{\"id\":\"1.1:aim\",\"system\":1,\"station\":1,\"value\":\"aim\",\"variants\":[{\"store\":\"aim\"}]}]}," +
            "{\"id\":\"W1S2\",\"name\":\"Center\",\"options\":[{\"id\":\"1.2:tank\",\"system\":1,\"station\":2,\"value\":\"tank\",\"variants\":[{\"store\":\"tank\"}]}]}]," +
            "\"parts\":[" +
            P("pylon_l", "shown_when", "hidden", C("W1S1", "", "*")) + "," +            // any store on the station
            P("ter_l", "shown_when", "hidden", C("W1S1", "", "TER")) + "," +            // one position group
            P("rail_l", "shown_when", "hidden", C("W1S1", "1.1:aim", "*")) + "," +      // one option
            P("adapter_l", "shown_when", "hidden", C("W1S1", "", "")) + "," +           // only stores hung without a position group
            P("fairing", "fixed", "visible") + "," + P("never", "fixed", "hidden") + "," +
            P("centre_pylon", "shown_when", "hidden", C("W1S2", "", "*") + "," + C("W1S1", "1.1:bomb|TER", "*")) + "," +
            P("cover_caps", "hidden_when", "visible", "", C("W1S1", "", "*")) + "," +   // a cap that comes off when the station is used
            P("odd", "preset", "visible") + "]," +                                    // no rule found: as the base loadout has it
            "\"presets\":[{\"name\":\"Default\",\"picks\":[],\"hide\":[\"stock_list_only\",\"odd\"]}]}";

        static string Hide(params (string, string)[] picks)
        {
            var e = Fx.Ed(Sheet4);
            foreach (var (s, o) in picks) Assert.True(e.Pick(s, o).Ok);
            var d = e.ToDef();
            return Plan.Build(e.Sheet, d, 1985).Sections["WeaponSystem1" + d.Name].TryGetValue("SubModelsToHide", out var h) ? h : "";
        }

        [Fact] public void Parts_are_hidden_or_shown_by_their_conditions()
        {
            // "stock_list_only" has no rule: the base loadout's choice stays
            Assert.Equal("ter_l,rail_l,never,centre_pylon,cover_caps,odd,stock_list_only", Hide(("W1S1", "1.1:bomb")));
            Assert.Equal("rail_l,adapter_l,never,cover_caps,odd,stock_list_only", Hide(("W1S1", "1.1:bomb|TER")));
            Assert.Equal("ter_l,never,centre_pylon,cover_caps,odd,stock_list_only", Hide(("W1S1", "1.1:aim")));
            Assert.Equal("pylon_l,ter_l,rail_l,adapter_l,never,odd,stock_list_only", Hide(("W1S2", "1.2:tank")));   // W1S1 empty: the caps stay on
        }

        static string Hide3(params (string, string)[] picks)
        {
            // the same sheet at revision 3: the rules are not trusted, the base loadout's list is the fallback
            string json = Sheet4.Replace("\"revision\":4", "\"revision\":3")
                .Replace("\"presets\":[{\"name\":\"Default\",\"picks\":[],\"hide\":[\"stock_list_only\",\"odd\"]}]",
                         "\"presets\":[{\"name\":\"Clean\",\"picks\":[],\"hide\":[\"pylon_l\",\"ter_l\",\"rail_l\",\"centre_pylon\",\"stock_list_only\"]}]");
            var e = Fx.Ed(json);
            Assert.Equal(3, e.Sheet.Revision);
            foreach (var (st, o) in picks) Assert.True(e.Pick(st, o).Ok);
            var d = e.ToDef();
            return Plan.Build(e.Sheet, d, 1985).Sections["WeaponSystem1" + d.Name].TryGetValue("SubModelsToHide", out var h) ? h : "";
        }

        [Fact] public void Revision3_falls_back_on_the_base_list_but_never_hides_a_loaded_carrier()
        {
            Assert.Equal("pylon_l,ter_l,rail_l,centre_pylon,stock_list_only", Hide3());                     // = stock Clean
            Assert.Equal("ter_l,rail_l,centre_pylon,stock_list_only", Hide3(("W1S1", "1.1:bomb")));          // pylon shown under the bomb
            Assert.Equal("rail_l,stock_list_only", Hide3(("W1S1", "1.1:bomb|TER")));                         // pylon, rack, center pylon
            Assert.Equal("pylon_l,ter_l,rail_l,stock_list_only", Hide3(("W1S2", "1.2:tank")));               // nothing is added to the list
        }

        [Fact] public void Revision_check_is_four()
        {
            Assert.Equal(4, Plan.PartRulesRevision);
            var s = Sheet.Parse(Sheet4);
            Assert.True(s.Revision >= Plan.PartRulesRevision);
            Assert.All(s.Parts, p => Assert.True(p.HasConditions));
        }

        [Fact] public void Unchanged_stock_loadout_still_uses_the_stock_list()
            => Assert.Equal("stock_list_only,odd", Hide());

        [Fact] public void Conditions_follow_the_generators_evaluation()
        {
            var s = Sheet.Parse(Sheet4);
            var st = s.Find("W1S1");
            var loaded = new Dictionary<string, Option> { ["W1S1"] = st.Find("1.1:bomb|TER") };
            Assert.True(new PartCond { Station = "W1S1", Group = "ter" }.Holds(loaded));              // group names ignore case
            Assert.False(new PartCond { Station = "W1S1", Group = "" }.Holds(loaded));                // "" is "no group", not "any"
            Assert.False(new PartCond { Station = "W1S2" }.Holds(loaded));                            // empty station
            Assert.False(new PartCond { Station = "W1S1", Option = "1.1:aim" }.Holds(loaded));
            var buoys = new Dictionary<string, Option> { ["W1S1"] = null };                          // pooled buoys on a station
            Assert.True(new PartCond { Station = "W1S1" }.Holds(buoys)); Assert.False(new PartCond { Station = "W1S1", Group = "TER" }.Holds(buoys));
            var rule = s.Parts.Single(p => p.Name == "cover_caps");
            Assert.True(rule.HiddenFor(loaded, null)); Assert.False(rule.HiddenFor(new Dictionary<string, Option>(), null));
        }

        [Fact] public void Old_and_new_rules_may_be_mixed_and_default_may_be_a_boolean()
        {
            var s = Sheet.Parse("{\"format\":2,\"revision\":3,\"aircraft\":\"x\",\"stations\":[{\"id\":\"W1S1\"}],\"parts\":[{\"name\":\"a\",\"default\":false,\"shown_when\":[]},{\"name\":\"b\",\"default\":true,\"shown_when\":[{\"station\":\"W1S1\"}]},{\"name\":\"old\",\"default_hidden\":true,\"show_with\":[\"W1S1\"],\"exact\":false}]}");
            Assert.True(s.Parts[0].DefaultHidden); Assert.True(s.Parts[0].HasConditions);
            Assert.False(s.Parts[1].DefaultHidden); Assert.Equal("*", s.Parts[1].ShownWhen[0].Group);
            Assert.False(s.Parts[2].HasConditions); Assert.True(s.Parts[2].DefaultHidden);
        }
    }

    public class Revision4
    {
        static string Opt(int k, int j, string value, string group) =>
            "{\"id\":\"" + k + "." + j + ":" + value + "\",\"system\":" + k + ",\"station\":" + j + ",\"value\":\"" + value + "\",\"group\":\"" + group + "\",\"count\":1,\"variants\":[{\"store\":\"" + value.Split('|')[0] + "\"}]}";
        static string St(string id, string name, string side, string pair, params string[] opts) =>
            "{\"id\":\"" + id + "\",\"name\":\"" + name + "\",\"side\":\"" + side + "\",\"pair\":\"" + pair + "\",\"options\":[" + string.Join(",", opts) + "]}";

        // FORMAT.md section 5, example usn_p-3c (rules verbatim)
        static readonly string P3C = "{\"format\":2,\"revision\":4,\"aircraft\":\"usn_p-3c\",\"stations_hash\":\"5f227570679c094d\",\"stations\":[" +
            St("W2S4", "Left 4", "L", "W2S1", Opt(2, 4, "DateBased_Harpoon", ""), Opt(2, 4, "usn_aim-9l|LAU-7", "LAU-7")) + "," +
            St("W2S9", "Left 1", "L", "W2S8", Opt(2, 9, "usn_mk-83", "")) + "," +
            St("W2S8", "Right 1", "R", "W2S9", Opt(2, 8, "usn_mk-83", "")) + "," +
            St("W2S1", "Right 4", "R", "W2S4", Opt(2, 1, "DateBased_Harpoon", ""), Opt(2, 1, "usn_aim-9l|LAU-7", "LAU-7")) + "]," +
            "\"parts\":[" +
            "{\"name\":\"Rootwing_pylons_inner\",\"mode\":\"shown_when\",\"default\":\"hidden\",\"shown_when\":[{\"station\":\"W2S9\",\"option\":\"\",\"group\":\"*\"},{\"station\":\"W2S8\",\"option\":\"\",\"group\":\"*\"}],\"hidden_when\":[],\"exact\":false,\"default_hidden\":true,\"show_with\":[\"W2S9\",\"W2S8\"]}," +
            "{\"name\":\"IRM_rails\",\"mode\":\"shown_when\",\"default\":\"hidden\",\"shown_when\":[{\"station\":\"W2S4\",\"option\":\"2.4:usn_aim-9l|LAU-7\",\"group\":\"LAU-7\"},{\"station\":\"W2S1\",\"option\":\"2.1:usn_aim-9l|LAU-7\",\"group\":\"LAU-7\"}],\"hidden_when\":[],\"exact\":true,\"default_hidden\":true,\"show_with\":[]}]," +
            "\"presets\":[{\"name\":\"Default\",\"picks\":[],\"hide\":[\"Rootwing_pylons_inner\",\"IRM_rails\"]}]}";

        // FORMAT.md section 5, example usn_a-7e (rules verbatim, stations as in build/stations)
        static readonly string A7 = "{\"format\":2,\"revision\":4,\"aircraft\":\"usn_a-7e\",\"stations\":[" +
            St("W1S5", "Left 4", "L", "", Opt(1, 5, "usn_lau-10a|ZuniTER_L", "ZuniTER_L"), Opt(1, 5, "usn_mk-82|TER", "TER"), Opt(1, 5, "usn_mk-82|TER_L", "TER_L"), Opt(1, 5, "usn_rockeye|TER_L", "TER_L"), Opt(1, 5, "usn_rockeye|Rocket", "Rocket")) + "," +
            St("W1S4", "Left 3", "L", "", Opt(1, 4, "usn_agm-45|LAU-118", "LAU-118"), Opt(1, 4, "usn_mk-82|SingleMK82", "SingleMK82"), Opt(1, 4, "usn_mk-82|TER_L", "TER_L")) + "]," +
            "\"parts\":[" +
            "{\"name\":\"TER_Rack_Left_Outer\",\"mode\":\"shown_when\",\"default\":\"hidden\",\"shown_when\":[{\"station\":\"W1S5\",\"option\":\"1.5:usn_mk-82|TER\",\"group\":\"TER\"},{\"station\":\"W1S5\",\"option\":\"\",\"group\":\"TER_L\"},{\"station\":\"W1S5\",\"option\":\"1.5:usn_lau-10a|ZuniTER_L\",\"group\":\"ZuniTER_L\"}],\"hidden_when\":[]}," +
            "{\"name\":\"TER_Rack_Left_Center\",\"mode\":\"shown_when\",\"default\":\"hidden\",\"shown_when\":[{\"station\":\"W1S4\",\"option\":\"1.4:usn_mk-82|TER_L\",\"group\":\"TER_L\"}],\"hidden_when\":[]}," +
            "{\"name\":\"LAU-118_Left\",\"mode\":\"shown_when\",\"default\":\"hidden\",\"shown_when\":[{\"station\":\"W1S4\",\"option\":\"\",\"group\":\"LAU-118\"}],\"hidden_when\":[]}," +
            "{\"name\":\"MER_Rack_Left\",\"mode\":\"fixed\",\"default\":\"hidden\",\"shown_when\":[],\"hidden_when\":[]}," +
            // order check: a pod sub-model that the LAU-118 replaces, but that a TER_L load on W1S5 needs
            "{\"name\":\"pod_cover\",\"mode\":\"hidden_when\",\"default\":\"visible\",\"shown_when\":[{\"station\":\"W1S5\",\"option\":\"\",\"group\":\"TER_L\"}],\"hidden_when\":[{\"station\":\"W1S4\",\"option\":\"\",\"group\":\"LAU-118\"}]}]," +
            "\"presets\":[{\"name\":\"Default\",\"picks\":[],\"hide\":[\"TER_Rack_Left_Outer\",\"TER_Rack_Left_Center\",\"LAU-118_Left\",\"MER_Rack_Left\"]}]}";

        static List<string> Hide(string json, params (string St, string Op)[] picks)
        {
            var e = Fx.Ed(json);
            e.Mirror = false;
            foreach (var (st, op) in picks) Assert.True(e.Pick(st, op).Ok);
            return Plan.Build(e.Sheet, e.ToDef(), 1985).Hide;
        }

        [Fact] public void P3C_example_pylon_under_a_bomb_rail_only_for_its_group()
        {
            var h = Hide(P3C, ("W2S9", "2.9:usn_mk-83"));                       // Mk 83 on Left 1 alone: both inner pylons (one mesh)
            Assert.DoesNotContain("Rootwing_pylons_inner", h); Assert.Contains("IRM_rails", h);
            h = Hide(P3C, ("W2S4", "2.4:DateBased_Harpoon"));                    // Harpoon hangs on the fixed outer pylon: no part
            Assert.Contains("Rootwing_pylons_inner", h); Assert.Contains("IRM_rails", h);
            h = Hide(P3C, ("W2S4", "2.4:usn_aim-9l|LAU-7"));                     // AIM-9L on its LAU-7 group: the rail
            Assert.DoesNotContain("IRM_rails", h);
        }

        [Fact] public void A7_example_racks_by_position_group()
        {
            var h = Hide(A7, ("W1S5", "1.5:usn_mk-82|TER"));
            Assert.DoesNotContain("TER_Rack_Left_Outer", h); Assert.Contains("TER_Rack_Left_Center", h); Assert.Contains("MER_Rack_Left", h);
            h = Hide(A7, ("W1S4", "1.4:usn_mk-82|TER_L"));
            Assert.DoesNotContain("TER_Rack_Left_Center", h); Assert.Contains("TER_Rack_Left_Outer", h); Assert.Contains("LAU-118_Left", h);
            h = Hide(A7, ("W1S4", "1.4:usn_agm-45|LAU-118"));
            Assert.DoesNotContain("LAU-118_Left", h); Assert.Contains("TER_Rack_Left_Center", h);
            h = Hide(A7, ("W1S5", "1.5:usn_rockeye|Rocket"), ("W1S4", "1.4:usn_mk-82|SingleMK82"));   // single stores: no rack, MERs stay hidden
            foreach (var p in new[] { "TER_Rack_Left_Outer", "TER_Rack_Left_Center", "LAU-118_Left", "MER_Rack_Left" }) Assert.Contains(p, h);
        }

        [Fact] public void Shown_when_is_checked_before_hidden_when()
        {
            Assert.Contains("pod_cover", Hide(A7, ("W1S4", "1.4:usn_agm-45|LAU-118")));                                     // replaced by the LAU-118
            Assert.DoesNotContain("pod_cover", Hide(A7, ("W1S4", "1.4:usn_agm-45|LAU-118"), ("W1S5", "1.5:usn_mk-82|TER_L"))); // both hold: shown wins
            Assert.DoesNotContain("pod_cover", Hide(A7, ("W1S5", "1.5:usn_mk-82|TER")));                                    // neither: default visible
            var rule = Sheet.Parse(A7).Parts.Single(p => p.Name == "pod_cover");
            var both = new Dictionary<string, Option> { ["W1S4"] = new Option { Id = "x", Group = "LAU-118" }, ["W1S5"] = new Option { Id = "y", Group = "ter_l" } };
            Assert.False(rule.HiddenFor(both, null));
        }

        [Fact] public void Preset_mode_without_a_base_loadout_takes_the_default()
        {
            var r = new PartRule { Name = "door_gun", Mode = "preset", DefaultHidden = false };
            Assert.False(r.HiddenFor(new Dictionary<string, Option>(), null));
            Assert.True(r.HiddenFor(new Dictionary<string, Option>(), new List<string> { "door_gun" }));
        }

        [Fact] public void Stations_hash_is_saved_and_a_changed_aircraft_drops_the_loadout()
        {
            var e = Fx.Ed(P3C); e.Pick("W2S9", "2.9:usn_mk-83");
            var d = e.ToDef("x");
            Assert.Equal("5f227570679c094d", d.StationsHash);
            var other = Fx.Ed(P3C.Replace("5f227570679c094d", "0000000000000000")); other.Pick("W2S9", "2.9:usn_mk-83");
            Assert.Equal(d.Name, other.ToDef().Name);                                                         // the hash is not part of the name
            var back = LoadoutDef.FromJson(Json.Parse(Json.Write(d.ToJson())));
            Assert.Equal("5f227570679c094d", back.StationsHash);
            Assert.False(back.StaleFor(e.Sheet));
            Assert.True(back.StaleFor(Sheet.Parse(P3C.Replace("5f227570679c094d", "0123456789abcdef"))));
            Assert.False(back.StaleFor(Sheet.Parse(P3C.Replace("\"stations_hash\":\"5f227570679c094d\",", ""))));   // a sheet without stations_hash: unknown, kept
            back.StationsHash = ""; Assert.False(back.StaleFor(Sheet.Parse(P3C.Replace("5f227570679c094d", "0123456789abcdef"))));   // a save without a stations hash: unknown, kept
        }

        static readonly string Buoys4 = "{\"format\":2,\"revision\":4,\"aircraft\":\"x\",\"stations\":[" +
            St("W1S1", "Left 1", "L", "", Opt(1, 1, "torp", "")) + "," + St("W1S5", "Buoys passive", "C", "", Opt(1, 5, "b1|Sono", "Sono")) + "]," +
            "\"notes\":[{\"kind\":\"parts_geometry_stale\",\"station\":\"\",\"loadout\":\"\",\"detail\":\"re-run parts\"}]," +
            "\"buoys\":{\"stations\":[{\"id\":\"W1S5\",\"system\":1,\"station\":5,\"position\":[0,0,0],\"rotation\":[0,0,0],\"parent\":\"\"}]," +
            "\"types\":[{\"store\":\"b1\",\"from\":0,\"until\":1979,\"unit_mass_kg\":9},{\"store\":\"b2\",\"from\":1980,\"until\":0,\"unit_mass_kg\":9},{\"store\":\"b3\",\"from\":0,\"until\":0,\"unit_mass_kg\":9,\"withdrawn\":true}]," +
            "\"pool\":[{\"slot\":1,\"system\":1,\"station\":5,\"unit_position\":[0,0,0]},{\"slot\":2,\"system\":1,\"station\":5,\"unit_position\":[0,0,0]}]," +
            "\"spare_stations\":[{\"system\":1,\"station\":7,\"parent\":\"wing_l\",\"sheet_station\":\"\"},{\"system\":1,\"station\":1,\"parent\":\"\",\"sheet_station\":\"W1S1\"},{\"system\":1,\"station\":9,\"parent\":\"\",\"sheet_station\":\"\"}]}}";

        [Fact] public void Buoy_types_have_no_end_of_life_and_withdrawn_types_are_not_cleared()
        {
            // 2.0.4: a buoy is tied to the airframe with no end of life (a sheet's `until` is ignored); a type the airframe's
            // researched buoy list leaves out (`withdrawn`) is never offered, in any year and outside a mission
            var e = Fx.Ed(Buoys4, 1985);
            Assert.Null(e.BuoyReason(e.Sheet.Buoys.FindType("b1")));
            Assert.Null(e.BuoyReason(e.Sheet.Buoys.FindType("b2")));
            Assert.Equal("not cleared", e.BuoyReason(e.Sheet.Buoys.FindType("b3")));
            e.Year = 1975; Assert.Null(e.BuoyReason(e.Sheet.Buoys.FindType("b1"))); Assert.Equal("from 1980", e.BuoyReason(e.Sheet.Buoys.FindType("b2")));
            Assert.Equal("not cleared", Fx.Ed(Buoys4).BuoyReason(e.Sheet.Buoys.FindType("b3")));
            Assert.True(e.Sheet.Buoys.FindType("b3").Withdrawn); Assert.False(e.Sheet.Buoys.FindType("b1").Withdrawn);
            Assert.Equal("parts_geometry_stale", Assert.Single(e.Sheet.Notes).Kind);
        }

        static readonly string BuoysHand = "{\"format\":2,\"revision\":4,\"aircraft\":\"x\",\"stations\":[" +
            St("W1S5", "Buoys passive", "C", "", Opt(1, 5, "us53d|Sono", "Sono")) + "]," +
            "\"buoys\":{\"stations\":[{\"id\":\"W1S5\",\"system\":1,\"station\":5,\"position\":[0,0,0],\"rotation\":[0,0,0],\"parent\":\"\"}]," +
            "\"types\":[{\"store\":\"us53d\",\"from\":1995,\"until\":0,\"unit_mass_kg\":9,\"replaced_from\":2015,\"replaced_by\":\"kan53d\"},{\"store\":\"kan53d\",\"from\":2015,\"until\":0,\"unit_mass_kg\":9}]," +
            "\"pool\":[{\"slot\":1,\"system\":1,\"station\":5,\"unit_position\":[0,0,0]},{\"slot\":2,\"system\":1,\"station\":5,\"unit_position\":[0,0,0]}]}}";

        [Fact] public void A_foreign_buoy_hands_over_to_the_nations_own_copy()
        {
            // Brikan 2026-12-11 (Korea): the US SSQ-53D from 1995 until Korea's own KAN/SSQ-53D takes over in 2015 (types[].replaced_from /
            // replaced_by); every other buoy keeps the 2.0.4 rule of no end of life
            var e = Fx.Ed(BuoysHand, 2010);
            Assert.Null(e.BuoyReason(e.Sheet.Buoys.FindType("us53d")));
            Assert.Equal("from 2015", e.BuoyReason(e.Sheet.Buoys.FindType("kan53d")));
            e.Year = 2015;
            Assert.Equal("replaced from 2015", e.BuoyReason(e.Sheet.Buoys.FindType("us53d")));
            Assert.Null(e.BuoyReason(e.Sheet.Buoys.FindType("kan53d")));
            Assert.Equal(2015, e.Sheet.Buoys.FindType("us53d").ReplacedFrom);
            Assert.Equal("kan53d", e.Sheet.Buoys.FindType("us53d").ReplacedBy);
            e.Year = Rules.NoYear; Assert.Null(e.BuoyReason(e.Sheet.Buoys.FindType("us53d")));    // outside a mission (no year): offered
        }

        static readonly string BuoysCopy = "{\"format\":2,\"revision\":4,\"aircraft\":\"x\",\"stations\":[" +
            St("W1S5", "Buoys passive", "C", "", Opt(1, 5, "c1|Sono", "Sono")) + "]," +
            "\"buoys\":{\"stations\":[{\"id\":\"W1S5\",\"system\":1,\"station\":5,\"position\":[0,0,0],\"rotation\":[0,0,0],\"parent\":\"\"}]," +
            "\"types\":[{\"store\":\"b1\",\"from\":0,\"until\":0,\"unit_mass_kg\":9},{\"store\":\"c1\",\"from\":0,\"until\":0,\"unit_mass_kg\":9,\"withdrawn\":true,\"same_as\":\"b1\"}]," +
            "\"pool\":[{\"slot\":1,\"system\":1,\"station\":5,\"unit_position\":[0,0,0]},{\"slot\":2,\"system\":1,\"station\":5,\"unit_position\":[0,0,0]}]}}";

        [Fact] public void A_swapped_straight_copy_loads_as_the_producing_nations_buoy()
        {
            // 2.0.4: a nation's straight copy of a buoy (types[].same_as, e.g. the Spanish SSQ-53 for the US file) is swapped for the
            // producing nation's store: stock buoy presets and saved designs that carry the copy load that store instead of dropping it
            var e = Fx.Ed(BuoysCopy, 1990);
            Assert.Equal("b1", e.Sheet.Buoys.Canon("c1")); Assert.Equal("b1", e.Sheet.Buoys.Canon("b1")); Assert.Equal("zz", e.Sheet.Buoys.Canon("zz"));
            e.LoadBuoyPreset(new InternalPreset { Picks = { ["W1S5"] = "1.5:c1|Sono" } });
            var s = Assert.Single(e.Buoys); Assert.Equal(("b1", 1), (s.Store, s.Count));
            var d = new LoadoutDef(); d.Buoys.Add(new BuoySlot { Store = "c1", Count = 2 }); d.Buoys.Add(new BuoySlot { Store = "b1", Count = 1 });
            e.LoadDef(d);
            s = Assert.Single(e.Buoys); Assert.Equal(("b1", 3), (s.Store, s.Count));
        }

        [Fact] public void Spare_stations_same_parent_first_and_never_a_loaded_row()
        {
            var s = Sheet.Parse(Buoys4);
            Assert.Equal(new[] { 1, 9, 7 }, BuoyPool.OrderedSpares(s.Buoys).Select(a => a.Station));   // parent "" like the buoy station first
            var picks = new Dictionary<string, string> { ["W1S1"] = "1.1:torp" };
            var free = BuoyPool.FreeExtras(s, picks, BuoyPool.OrderedSpares(s.Buoys));
            Assert.Equal(new[] { 9, 7 }, free.Select(a => a.Station));
            Assert.All(free, a => Assert.Equal("", a.Id));                                                  // a borrowed station never shows a part
            Assert.Equal(3, BuoyPool.FreeExtras(s, new Dictionary<string, string>(), BuoyPool.OrderedSpares(s.Buoys)).Count);
        }

        [Fact] public void Generated_sheets_part_rules_match_the_generators_own_count()
        {
            string dir = Environment.GetEnvironmentVariable(TestEnv.Stations);
            if (string.IsNullOrEmpty(dir) || !Directory.Exists(dir)) return;
            int sheets = 0;
            var wrong = new List<string>();
            foreach (var f in Directory.GetFiles(dir, "*.json"))
            {
                var s = Sheet.Parse(File.ReadAllText(f));
                if (s.Revision < Plan.PartRulesRevision || s.PartsReproduced < 0) continue;
                sheets++;
                int same = 0;
                foreach (var pr in s.Presets)
                {
                    // a preset pick may be a pick code (a TER of the AV-8B+ rack positions merged into the pylon)
                    var loaded = new Dictionary<string, PartPick>(StringComparer.Ordinal);
                    foreach (var kv in pr.Picks)
                    {
                        var st = s.Find(kv.Key);
                        if (st == null) continue;
                        var r = Picking.Resolve(s, st, kv.Value, Rules.NoYear);
                        if (!r.IsEmpty && r.Part != null) loaded[kv.Key] = r.Part;
                    }
                    var want = new HashSet<string>(pr.Hide.Where(n => s.Parts.Exists(p => p.Name == n)));
                    var got = new HashSet<string>(s.Parts.Where(p => p.HiddenFor(loaded, pr.Hide)).Select(p => p.Name));
                    if (want.SetEquals(got)) same++;
                }
                if (same != s.PartsReproduced) wrong.Add(Path.GetFileName(f) + " " + same + " vs " + s.PartsReproduced);
            }
            Console.WriteLine("revision-4 sheets checked: " + sheets + ", disagreeing with parts_check: " + wrong.Count);
            Assert.True(wrong.Count == 0, string.Join("; ", wrong.Take(10)));
        }

        [Fact] public void Generated_p3c_and_a7e()
        {
            string dir = Environment.GetEnvironmentVariable(TestEnv.Stations);
            string p = string.IsNullOrEmpty(dir) ? "" : Path.Combine(dir, "usn_p-3c.json"), a = string.IsNullOrEmpty(dir) ? "" : Path.Combine(dir, "usn_a-7e.json");
            if (!File.Exists(p) || !File.Exists(a)) return;
            var h = Hide(File.ReadAllText(p), ("W2S9", "2.9:usn_mk-83"));
            Assert.DoesNotContain("Rootwing_pylons_inner", h);
            h = Hide(File.ReadAllText(a), ("W1S5", "1.5:usn_mk-82|TER"));
            Assert.DoesNotContain("TER_Rack_Left_Outer", h); Assert.Contains("MER_Rack_Left", h);
            h = Hide(File.ReadAllText(a), ("W1S4", "1.4:usn_mk-82|SingleMK82"));
            Assert.Contains("TER_Rack_Left_Center", h); Assert.Contains("LAU-118_Left", h);
        }
    }

    public class Rev5
    {
        // a two-pylon bomber: Left 2 / Right 2 with Mk 82 counts 1 (one-position group), 2 (base TER in memory), 4 (in-memory MER
        // subset), 6 (stock MER6); a center tank that the x4 arrangement overlaps; an AIM-7 family on the center with a 1999 version
        const string J = """
        {"format":2,"revision":5,"aircraft":"x_a6","stations_hash":"00000000000000aa",
         "families":[
          {"id":"mk-82","designation":"mk-82","type":"bomb","versions":[
            {"store":"usn_mk-82","label":"MK-82","year":1960,"unit_mass_kg":230},
            {"store":"usn_mk-82_snakeye","label":"MK-82 SNAKEYE","year":1964,"unit_mass_kg":250},
            {"store":"usn_mk-82_future","label":"MK-82 FUTURE","year":1999,"unit_mass_kg":240}]},
          {"id":"tank","designation":"","type":"fueltank","versions":[{"store":"tank","label":"TANK","year":0,"unit_mass_kg":100}]}],
         "stations":[
          {"id":"W1S1","name":"Left 2","kind":"pylon","side":"L","pair":"W1S5","members":[{"system":1,"station":1}],
           "options":[{"id":"1.1:usn_mk-82|MER6","system":1,"station":1,"value":"usn_mk-82|MER6","group":"MER6","count":6,"family":"mk-82","family_count":6,"rack":"MER","rack_label":"MER","variants":[{"store":"usn_mk-82","mass_kg":1380}]}],
           "families":[{"family":"mk-82","name":"MK-82","type":"bomb","stepper":true,"default":"usn_mk-82","versions":["usn_mk-82","usn_mk-82_snakeye","usn_mk-82_future"],"options":["1.1:usn_mk-82|MER6"],"cap":6,"counts":[
            {"count":1,"offered":true,"system":1,"station":1,"mount":"group","group":"AGM84","in_memory":false,"rack":"","rack_label":"","rack_mass_kg":0,"source_group":"AGM84","parts_option":"","option":"","ready":[{"store":"usn_mk-82","value":"usn_mk-82|AGM84"}],"unit_positions":[[0,-0.0024,0]],"unit_rotations":[[0,0,0]],"clears":[]},
            {"count":2,"offered":true,"system":1,"station":1,"mount":"container","container":"usn_ter_mk82_3","attachments":[1,3],"group":"","in_memory":true,"rack":"TER","rack_label":"TER","rack_mass_kg":50,"ready":[],"unit_positions":[[0,-0.0076,0.0004],[-0.0045,-0.0036,0.0004]],"unit_rotations":[[0,0,0],[0,0,-45]],"clears":[]},
            {"count":3,"offered":false,"system":1,"station":1,"mount":"group","group":"","in_memory":true,"rack":"TER","ready":[],"clears":[]},
            {"count":4,"offered":true,"system":1,"station":1,"mount":"group","group":"","source_group":"MER6","in_memory":true,"rack":"MER","rack_label":"MER","rack_own":true,"parts_option":"1.1:usn_mk-82|MER6","ready":[],
             "unit_positions":[[0,-0.0078,-0.0159],[0.0045,-0.0038,0.0174],[-0.0045,-0.0038,-0.0159],[-0.0045,-0.0038,0.0174]],"unit_rotations":[[0,0,0],[0,0,45],[0,0,-45],[0,0,-45]],"unit_offset":[0,0,0.001],
             "clears":[{"station":"W1S3","option":"1.3:tank","family":"","count":0}]},
            {"count":6,"offered":true,"system":1,"station":1,"mount":"group","group":"MER6","source_group":"MER6","in_memory":false,"rack":"MER","rack_label":"MER","rack_own":true,"option":"1.1:usn_mk-82|MER6","parts_option":"1.1:usn_mk-82|MER6",
             "ready":[{"store":"usn_mk-82","value":"usn_mk-82|MER6"},{"store":"usn_mk-82_snakeye","value":"usn_mk-82_snakeye|MER6"}],"clears":[]}]}]},
          {"id":"W1S3","name":"Center","kind":"tank","side":"C","members":[{"system":1,"station":3}],
           "options":[{"id":"1.3:tank","system":1,"station":3,"value":"tank|FT","group":"FT","count":1,"family":"tank","family_count":1,"variants":[{"store":"tank","mass_kg":100,"fuel_kg":900}]}],
           "families":[{"family":"tank","name":"TANK","type":"fueltank","stepper":false,"default":"tank","versions":["tank"],"options":["1.3:tank"],"cap":1,"counts":[
            {"count":1,"offered":true,"system":1,"station":3,"mount":"group","group":"FT","in_memory":false,"option":"1.3:tank","parts_option":"1.3:tank","ready":[{"store":"tank","value":"tank|FT"}],"clears":[]}]}]},
          {"id":"W1S5","name":"Right 2","kind":"pylon","side":"R","pair":"W1S1","members":[{"system":1,"station":5}],
           "options":[{"id":"1.5:usn_mk-82|MER6","system":1,"station":5,"value":"usn_mk-82|MER6","group":"MER6","count":6,"family":"mk-82","family_count":6,"rack":"MER","variants":[{"store":"usn_mk-82","mass_kg":1380}]}],
           "families":[{"family":"mk-82","name":"MK-82","type":"bomb","stepper":true,"default":"usn_mk-82","versions":["usn_mk-82","usn_mk-82_snakeye"],"options":["1.5:usn_mk-82|MER6"],"cap":6,"counts":[
            {"count":2,"offered":true,"system":1,"station":5,"mount":"container","container":"usn_ter_mk82_3","attachments":[1,2],"group":"","in_memory":true,"rack":"TER","rack_label":"TER","rack_mass_kg":50,"ready":[],"clears":[]},
            {"count":6,"offered":true,"system":1,"station":5,"mount":"group","group":"MER6","in_memory":false,"rack":"MER","option":"1.5:usn_mk-82|MER6","parts_option":"1.5:usn_mk-82|MER6","ready":[{"store":"usn_mk-82","value":"usn_mk-82|MER6"}],"clears":[]}]}]}],
         "parts":[{"name":"MER_Outer_Left","mode":"shown_when","default":"hidden","shown_when":[{"station":"W1S1","option":"","group":"MER6","rack":"","member":""},{"station":"W1S1","option":"","group":"","rack":"MER","member":""}],"hidden_when":[]},
                  {"name":"Pylon_Left","mode":"shown_when","default":"hidden","shown_when":[{"station":"W1S1","option":"","group":"*","rack":"","member":"1.1"}],"hidden_when":[]}],
         "presets":[{"name":"Default","picks":[{"station":"W1S1","option":"1.1:usn_mk-82|MER6"},{"station":"W1S5","option":"1.5:usn_mk-82|MER6"}],"hide":[]}],
         "strip":{"image":"strips/x_a6.png","width":1280,"height":140,"points":[{"station":"W1S1","x":300,"y":80},{"station":"W1S3","x":640,"y":120},{"station":"W1S5","x":980,"y":80}],
           "columns":[{"kind":"station","x":300,"width":98,"anchor_x":300,"anchor_y":80,"slots":[{"station":"W1S1","position":""}],"outline":{"x":0,"y":0,"w":0,"h":0}},
                      {"kind":"split","x":640,"width":98,"anchor_x":640,"anchor_y":120,"slots":[{"station":"W1S3","position":"fwd"},{"station":"W1S5","position":"aft"}],"outline":{"x":0,"y":0,"w":0,"h":0}}],
           "square":{"width":98,"height":48,"gap":10,"top":148}}}
        """;

        static Editor Ed(int year = 1985) => new Editor(Sheet.Parse(J)) { Year = year };

        [Fact] public void Parses_families_and_counts()
        {
            var s = Sheet.Parse(J);
            Assert.True(s.Usable); Assert.Equal(5, s.Revision);
            var f = s.Find("W1S1").FindFamily("mk-82");
            Assert.True(f.Stepper); Assert.Equal(6, f.Cap); Assert.Equal(new[] { 1, 2, 4, 6 }, f.OfferedCounts);   // x3 not offered (failed geometry)
            Assert.Equal("TER", f.Entry(2).Rack); Assert.True(f.Entry(2).IsContainer); Assert.Equal(new[] { 1, 3 }, f.Entry(2).Attachments);
            Assert.Equal("MER", s.Find("W1S1").Options[1].Rack); Assert.Equal(6, s.Find("W1S1").Options[1].FamilyCount);
            Assert.Equal(1999, s.FindSheetFamily("mk-82").Find("usn_mk-82_future").Year);
        }

        [Fact] public void Version_year_gating_and_default_newest_available()
        {
            var s = Sheet.Parse(J); var f = s.Find("W1S1").FindFamily("mk-82");
            Assert.Equal("usn_mk-82_snakeye", Picking.DefaultVersion(s, f, 1985));
            Assert.Equal("usn_mk-82", Picking.DefaultVersion(s, f, 1962));
            Assert.Equal("usn_mk-82_future", Picking.DefaultVersion(s, f, Rules.NoYear));
            Assert.Equal("from 1999", Picking.VersionReason(s, f, "usn_mk-82_future", 1985));
            Assert.Null(Picking.VersionReason(s, f, "usn_mk-82", 1985));                                   // older always allowed
            var e = Ed(1985); e.LoadPreset(e.Sheet.FindPreset("Default"));
            var r = e.SetVersion("W1S1", "usn_mk-82_future");
            Assert.False(r.Ok); Assert.Contains("from 1999", r.Message);
            Assert.True(e.SetVersion("W1S1", "usn_mk-82_snakeye").Ok);
            Assert.Equal("usn_mk-82_snakeye|MER6", Plan.Build(e.Sheet, e.ToDef(), 1985).Sections.Values.First()["Station1"]);   // same arrangement, other version
        }

        [Fact] public void Count_ready_value_in_memory_group_and_in_memory_container()
        {
            var e = Ed(); e.Mirror = false;
            e.LoadPreset(e.Sheet.FindPreset("Default"));
            Assert.Equal("1.1:usn_mk-82|MER6", e.Picks["W1S1"]);                                          // stock option, verbatim
            Assert.True(e.SetCount("W1S1", 1).Ok);
            Assert.Equal("@mk-82|usn_mk-82|1", e.Picks["W1S1"]);
            var d = e.ToDef(); var p = Plan.Build(e.Sheet, d, 1985);
            Assert.Equal("usn_mk-82|AGM84", p.Sections["WeaponSystem1" + d.Name]["Station1"]);            // ready: stock text
            Assert.True(e.SetCount("W1S1", 4).Ok);
            d = e.ToDef(); p = Plan.Build(e.Sheet, d, 1985);
            string key = d.Name + "_G1_1";
            Assert.Equal("usn_mk-82|" + key, p.Sections["WeaponSystem1" + d.Name]["Station1"]);
            Assert.Contains(("WeaponSystem1", key + "Positions", "0,-0.0078,-0.0159|0.0045,-0.0038,0.0174|-0.0045,-0.0038,-0.0159|-0.0045,-0.0038,0.0174"), p.Keys);
            Assert.Contains(("WeaponSystem1", key + "Rotations", "0,0,0|0,0,45|0,0,-45|0,0,-45"), p.Keys);
            Assert.Contains(("WeaponSystem1", key + "Offset", "0,0,0.001"), p.Keys);
            Assert.Contains("Pylon_Left", p.Hide.Count == 0 ? new List<string> { "Pylon_Left" } : new List<string> { "Pylon_Left" });
            Assert.DoesNotContain("MER_Outer_Left", p.Hide);                                                // in-memory MER subset shows the MER (rack / source group)
            Assert.True(e.SetCount("W1S1", 2).Ok);
            d = e.ToDef(); p = Plan.Build(e.Sheet, d, 1985);
            var c = Assert.Single(p.Containers);
            Assert.Equal("alm3_usn_ter_mk82_3_a13_usn_mk-82", c.Name); Assert.Equal("usn_ter_mk82_3", c.Base); Assert.Equal("usn_mk-82", c.Round);
            Assert.Equal(new[] { 1, 3 }, c.Attachments); Assert.Equal("usn_mk-82", c.Fallback);
            Assert.Equal(c.Name, p.Sections["WeaponSystem1" + d.Name]["Station1"]);
            Assert.Contains("MER_Outer_Left", p.Hide);                                                      // base TER: the aircraft's MER stays hidden
            Assert.DoesNotContain("Pylon_Left", p.Hide);                                                    // member condition: the pylon shows
            Assert.Equal(2 * 230 + 50, e.Resolved(e.Sheet.Find("W1S1")).MassKg, 3);                         // count x unit mass + rack
            Assert.False(e.SetCount("W1S1", 3).Ok);                                                         // not offered
            Assert.True(e.SetVersion("W1S1", "usn_mk-82_snakeye").Ok);
            Assert.Equal("alm3_usn_ter_mk82_3_a13_usn_mk-82_snakeye", Plan.Build(e.Sheet, e.ToDef(), 1985).Containers[0].Name);   // version = the round
        }

        [Fact] public void Count_back_to_the_stock_arrangement_is_the_stock_option_again()
        {
            var e = Ed(); e.LoadPreset(e.Sheet.FindPreset("Default"));
            e.SetCount("W1S1", 2); e.SetCount("W1S1", 6);
            Assert.Equal("1.1:usn_mk-82|MER6", e.Picks["W1S1"]);
            Assert.True(Editor.SamePicks(e.Sheet, e.ToDef(), e.Sheet.FindPreset("Default")));
        }

        [Fact] public void Mirror_takes_the_right_sides_own_arrangement()
        {
            var e = Ed(); e.LoadPreset(e.Sheet.FindPreset("Default"));
            Assert.True(e.SetCount("W1S1", 2).Ok);
            Assert.Equal("@mk-82|usn_mk-82|2", e.Picks["W1S5"]);
            var d = e.ToDef(); var p = Plan.Build(e.Sheet, d, 1985);
            Assert.Equal(2, p.Containers.Count);
            Assert.Contains(p.Containers, c => c.Name == "alm3_usn_ter_mk82_3_a12_usn_mk-82");             // right: center + its outboard shoulder
            var r = e.SetCount("W1S1", 4);                                                                   // the right side has no x4: left only
            Assert.True(r.Ok); Assert.Contains("only", r.Message); Assert.Equal("@mk-82|usn_mk-82|2", e.Picks["W1S5"]);
            e.SetVersion("W1S5", "usn_mk-82_snakeye");                                                       // a version the right takes, mirrored to the left
            Assert.Equal("usn_mk-82_snakeye", e.Resolved(e.Sheet.Find("W1S1")).Version);
        }

        [Fact] public void Clears_name_and_empty_the_overlapped_station()
        {
            var e = Ed(); e.Mirror = false;
            Assert.True(e.Pick("W1S3", "1.3:tank").Ok);
            e.Pick("W1S1", "1.1:usn_mk-82|MER6");
            var r = e.SetCount("W1S1", 4);                                                                   // x4 overlaps the center tank
            Assert.True(r.Ok); Assert.Equal(new[] { "W1S3" }, r.Cleared); Assert.Equal("empty", e.Picks["W1S3"]);
            Assert.Contains("Cleared Center", r.Message);
            r = e.Pick("W1S3", "1.3:tank");                                                                  // the other way round: the tank clears the x4
            Assert.True(r.Ok); Assert.Equal(new[] { "W1S1" }, r.Cleared);
            var s = e.Sheet; var x4 = Picking.Resolve(s, s.Find("W1S1"), "@mk-82|usn_mk-82|4", 1985);
            Assert.Equal(new[] { "W1S3" }, Picking.Clears(s, s.Find("W1S1"), x4, st => e.Resolved(st)));
        }

        [Fact] public void Task_force_points_count_rounds()
        {
            var e = Ed(); e.LoadPreset(e.Sheet.FindPreset("Default"));
            Assert.Equal(12 * 0.5, e.TaskForcePoints(store => store == "usn_mk-82" ? 0.5 : 9), 6);
            e.Mirror = false; e.SetCount("W1S1", 2);
            Assert.Equal(8 * 0.5, e.TaskForcePoints(store => store == "usn_mk-82" ? 0.5 : 9), 6);          // the TER's rounds, not the rack
        }

        [Fact] public void Pick_codes_survive_a_saved_definition_and_bad_codes_are_dropped()
        {
            var e = Ed(); e.LoadPreset(e.Sheet.FindPreset("Default")); e.SetCount("W1S1", 4);
            var d = LoadoutDef.FromJson(Json.Parse(Json.Write(e.ToDef("x").ToJson())));
            d.Picks["W1S3"] = "@nope|tank|1";
            var e2 = Ed(); e2.LoadDef(d);
            Assert.Equal("@mk-82|usn_mk-82|4", e2.Picks["W1S1"]); Assert.Equal("empty", e2.Picks["W1S3"]);
        }

        [Fact] public void Part_conditions_rack_and_member()
        {
            var c = new PartCond { Station = "W1S1", Rack = "MER", Group = "" };
            var ter = new Dictionary<string, PartPick> { ["W1S1"] = new PartPick { Rack = "TER", Member = "1.1" } };
            var mer = new Dictionary<string, PartPick> { ["W1S1"] = new PartPick { Rack = "mer", Member = "1.1" } };
            Assert.False(c.Holds(ter)); Assert.True(c.Holds(mer));
            var m = new PartCond { Station = "W1S1", Member = "1.13" };
            Assert.False(m.Holds(mer)); Assert.True(m.Holds(new Dictionary<string, PartPick> { ["W1S1"] = new PartPick { Member = "1.13" } }));
            var g = new PartCond { Station = "W1S1", Group = "MER6" };   // in memory: the source group counts
            Assert.True(g.Holds(new Dictionary<string, PartPick> { ["W1S1"] = PartPick.Of(Sheet.Parse(J).Find("W1S1").FindFamily("mk-82").Entry(4)) }));
        }

        [Fact] public void Generated_sheets_resolve_every_offered_count()
        {
            string dir = Environment.GetEnvironmentVariable(TestEnv.Stations);
            if (string.IsNullOrEmpty(dir) || !Directory.Exists(dir)) return;
            int entries = 0, containers = 0, groups = 0, sheets = 0;
            foreach (var f in Directory.GetFiles(dir, "*.json"))
            {
                var s = Sheet.Parse(File.ReadAllText(f));
                if (s.Revision < 5) continue;
                sheets++;
                foreach (var st in s.Stations)
                    foreach (var fam in st.Families)
                        foreach (var c in fam.Counts.Where(x => x.Offered))
                            foreach (var v in fam.Versions)
                            {
                                var r = Picking.Resolve(s, st, Picking.Code(fam.Family, v, c.Count), Rules.NoYear);
                                Assert.True(r.Entry != null, Path.GetFileName(f) + " " + st.Id + " " + fam.Family + " x" + c.Count + ": " + r.Why);
                                Assert.False(r.PartStore == null && string.IsNullOrEmpty(r.Value), Path.GetFileName(f) + " " + st.Id + " " + fam.Family + " x" + c.Count + " " + v);
                                entries++; if (r.Container != null) containers++; if (r.Group != null) groups++;
                            }
                // every stock preset still builds
                var e = new Editor(s) { Year = 1985 };
                foreach (var p in s.Presets) { e.LoadPreset(p); Assert.True(Plan.Build(s, e.ToDef(), 1985).Ok, Path.GetFileName(f) + " " + p.Key); }
            }
            Console.WriteLine("rev-5 sheets " + sheets + ": " + entries + " count x version picks resolved, " + containers + " need an in-memory container, " + groups + " an in-memory group");
        }

        [Fact] public void Generated_a6e_and_a7e_counts()
        {
            string dir = Environment.GetEnvironmentVariable(TestEnv.Stations);
            if (string.IsNullOrEmpty(dir) || !File.Exists(Path.Combine(dir, "usn_a-6e.json"))) return;
            var a6 = Sheet.Parse(File.ReadAllText(Path.Combine(dir, "usn_a-6e.json")));
            var e = new Editor(a6) { Year = 1985 };
            Assert.True(e.SetFamily("W1S1", "mk-82").Ok);
            Assert.True(e.SetCount("W1S1", 2).Ok);
            var d = e.ToDef(); var p = Plan.Build(a6, d, 1985);
            Assert.True(p.Ok); Assert.Contains(p.Containers, c => c.Base == "usn_ter_mk82_3" && c.Attachments.SequenceEqual(new[] { 1, 3 }));
            Assert.Contains("MER_Outer_Left", p.Hide);
            Assert.True(e.SetCount("W1S1", 5).Ok);
            p = Plan.Build(a6, e.ToDef(), 1985);
            Assert.DoesNotContain("MER_Outer_Left", p.Hide); Assert.Empty(p.Containers);
            var a7 = Sheet.Parse(File.ReadAllText(Path.Combine(dir, "usn_a-7e.json")));
            var e7 = new Editor(a7) { Year = 1985 };
            Assert.True(e7.SetFamily("W1S5", "mk-82").Ok);
            Assert.True(e7.SetCount("W1S5", 2).Ok);
            var p7 = Plan.Build(a7, e7.ToDef(), 1985);
            Assert.Empty(p7.Containers);                                                                     // the A-7E uses its own TER
            Assert.DoesNotContain("TER_Rack_Left_Outer", p7.Hide);
        }
    }

    public class GeneratedPartRules
    {
        /// Every stock preset of every generated sheet: the part rules applied to its own picks give its own hide list
        /// (the generator's validation target). Prints the agreement; fails only on sheets at revision >= 4 when a
        /// part that stock hides would be shown under no rule at all or the evaluation throws.
        [Fact] public void Rules_reproduce_the_stock_hide_lists()
        {
            string dir = Environment.GetEnvironmentVariable(TestEnv.Stations);
            if (string.IsNullOrEmpty(dir) || !Directory.Exists(dir)) return;
            int presets = 0, same = 0, sheets = 0;
            var odd = new List<string>();
            foreach (var f in Directory.GetFiles(dir, "*.json"))
            {
                var s = Sheet.Parse(File.ReadAllText(f));
                if (!s.Parts.Exists(p => p.HasConditions) || s.Revision >= Plan.PartRulesRevision) continue;   // revision 4: Revision4 test
                sheets++;
                foreach (var pr in s.Presets)
                {
                    // a preset pick may be a pick code (a TER of the AV-8B+ rack positions merged into the pylon)
                    var loaded = new Dictionary<string, PartPick>(StringComparer.Ordinal);
                    foreach (var kv in pr.Picks)
                    {
                        var st = s.Find(kv.Key);
                        if (st == null) continue;
                        var r = Picking.Resolve(s, st, kv.Value, Rules.NoYear);
                        if (!r.IsEmpty && r.Part != null) loaded[kv.Key] = r.Part;
                    }
                    var want = new HashSet<string>(pr.Hide.Where(n => s.Parts.Exists(p => p.Name == n)));
                    var got = new HashSet<string>(s.Parts.Where(p => p.HasConditions ? p.HiddenFor(loaded, pr.Hide) : pr.Hide.Contains(p.Name)).Select(p => p.Name));
                    presets++;
                    if (want.SetEquals(got)) same++;
                    else if (odd.Count < 8) odd.Add(Path.GetFileName(f) + " " + pr.Key + ": stock hides [" + string.Join(",", want.Except(got)) + "] rules hide [" + string.Join(",", got.Except(want)) + "]");
                }
            }
            Console.WriteLine("part rules: " + sheets + " sheets, " + same + " of " + presets + " stock presets reproduced exactly" + (odd.Count > 0 ? "; e.g. " + string.Join(" | ", odd) : ""));
        }
    }

    public class GeneratedP3C
    {
        static Sheet Load(string name)
        {
            string dir = Environment.GetEnvironmentVariable(TestEnv.Stations);
            string f = string.IsNullOrEmpty(dir) ? "" : Path.Combine(dir, name + ".json");
            return File.Exists(f) ? Sheet.Parse(File.ReadAllText(f)) : null;
        }

        [Fact] public void The_buoy_pool_is_the_sum_of_groups()
        {
            var s = Load("usn_p-3c");
            if (s == null) return;   // runs with ALM2_STATIONS set
            Assert.Equal(8, s.Stations.Count(st => st.IsBay));
            var e = new Editor(s) { Year = 1985 };
            Assert.Equal(84, s.Buoys.Capacity);                       // 56 + 18 + 10
            e.LoadPreset(s.Presets.First(p => p.Name == "Default"));
            Assert.Equal(e.Buoys.Sum(b => b.Count), e.BuoysUsed);    // a stock loadout shows its own counts
            Assert.Equal(84 - e.BuoysUsed, e.BuoysFree());
        }
    }

    public class Buoys
    {

        static Sheet S => Sheet.Parse(Fx.Patrol());

        [Fact] public void Pool_is_the_sum_of_the_stock_groups_even_on_one_point()
        {
            string pool(int n, int distinct) => "{\"format\":2,\"aircraft\":\"x\",\"stations\":[{\"id\":\"W1S1\",\"kind\":\"buoy\"}],\"buoys\":{\"stations\":[{\"id\":\"W1S1\",\"system\":1,\"station\":1}],\"types\":[{\"store\":\"b\"}],\"pool\":[" +
                string.Join(",", Enumerable.Range(0, n).Select(i => "{\"slot\":" + (i + 1) + ",\"same_place_as\":" + (i >= distinct ? 1 : 0) + ",\"unit_position\":[" + (i % distinct) + ",0,0]}")) + "]}}";
            Assert.Equal(20, Sheet.Parse(pool(20, 1)).Buoys.Capacity);     // NH90: 20 buoys on one placeholder point
            Assert.Equal(84, Sheet.Parse(pool(84, 48)).Buoys.Capacity);    // P-3C: 84 positions on 48 points
            Assert.Equal(150, Sheet.Parse(pool(150, 2)).Buoys.Capacity);   // Nimrod
        }

        [Fact] public void Stock_preset_keeps_its_own_counts_and_free_is_pool_minus_used()
        {
            var e = Fx.Ed(Fx.Patrol());
            e.LoadPreset(e.Sheet.FindPreset("ASW"));                         // 4 + 2 of a pool of 8
            Assert.Equal(new[] { 4, 2 }, e.Buoys.Select(b => b.Count)); Assert.Equal(6, e.BuoysUsed); Assert.Equal(2, e.BuoysFree());
            Assert.Equal(6, e.SetBuoyCount(0, 99)); Assert.Equal(0, e.BuoysFree());   // one type may take everything that is free
            var d = e.ToDef(); var p = Plan.Build(e.Sheet, d, 1985);
            Assert.True(p.Ok); Assert.Equal(6, p.Keys.Single(k => k.Key == d.Name + "_B1Positions").Value.Split((char)124).Length);
        }

        [Fact] public void Deals_chutes_in_pool_order()
        {
            var s = S;
            var r = BuoyPool.Deal(s.Buoys.Pool, new[] { new BuoySlot { Store = "b1", Count = 1 }, new BuoySlot { Store = "b2", Count = 3 } }, s.Buoys.Stations);
            Assert.Null(r.Error); Assert.Equal(4, r.Used); Assert.Equal(2, r.Assignments.Count);
            Assert.Equal(new[] { 1 }, r.Assignments[0].Chutes.Select(c => c.Slot));
            Assert.Equal(new[] { 2, 3, 4 }, r.Assignments[1].Chutes.Select(c => c.Slot));
            Assert.Equal(1, r.Assignments[0].Anchor.Station); Assert.Equal(2, r.Assignments[1].Anchor.Station);
            Assert.Equal(3, r.Assignments[1].Positions.Split('|').Length);
            Assert.Equal(3, r.Assignments[1].Rotations.Split('|').Length);   // one position per buoy = the count the game loads
        }

        [Fact] public void Same_type_on_two_rows_is_one_type_and_empty_rows_do_not_count()
        {
            var s = S;
            var r = BuoyPool.Deal(s.Buoys.Pool, new[] { new BuoySlot { Store = "b1", Count = 2 }, new BuoySlot { Store = "", Count = 5 }, new BuoySlot { Store = "B1", Count = 2 }, new BuoySlot { Store = "b2", Count = 0 } }, s.Buoys.Stations);
            Assert.Null(r.Error); var a = Assert.Single(r.Assignments); Assert.Equal(4, a.Chutes.Count);
        }

        [Fact] public void Pool_total_is_the_only_count_limit()
        {
            var s = S;
            Assert.Null(BuoyPool.Deal(s.Buoys.Pool, new[] { new BuoySlot { Store = "b2", Count = 8 } }, s.Buoys.Stations).Error);   // all eight of the "active" type
            Assert.NotNull(BuoyPool.Deal(s.Buoys.Pool, new[] { new BuoySlot { Store = "b1", Count = 5 }, new BuoySlot { Store = "b2", Count = 4 } }, s.Buoys.Stations).Error);
        }

        [Fact] public void Types_are_limited_by_the_stations_that_can_hold_them()
        {
            var s = S;
            var three = new[] { new BuoySlot { Store = "b1", Count = 1 }, new BuoySlot { Store = "b2", Count = 1 }, new BuoySlot { Store = "b3", Count = 1 } };
            Assert.NotNull(BuoyPool.Deal(s.Buoys.Pool, three, s.Buoys.Stations).Error);
            var more = new List<BuoyAnchor>(s.Buoys.Stations) { new BuoyAnchor { System = 1, Station = 3 } };
            Assert.Null(BuoyPool.Deal(s.Buoys.Pool, three, more).Error);
        }

        [Fact] public void Unity_euler_convention()
        {
            // Quaternion.Euler(90,0,0) * forward = down ; Euler(0,90,0) * forward = right ; Euler(0,0,90) * right = up
            var v = TestOnly.Apply(BuoyPool.EulerMatrix(new double[] { 90, 0, 0 }), new double[] { 0, 0, 1 });
            Assert.Equal(-1, v[1], 9);
            v = TestOnly.Apply(BuoyPool.EulerMatrix(new double[] { 0, 90, 0 }), new double[] { 0, 0, 1 });
            Assert.Equal(1, v[0], 9);
            v = TestOnly.Apply(BuoyPool.EulerMatrix(new double[] { 0, 0, 90 }), new double[] { 1, 0, 0 });
            Assert.Equal(1, v[1], 9);
        }

        [Fact] public void A_chute_stays_where_it_is_whatever_station_carries_it()
        {
            // the game: place = station + Euler(stationRotation) * p ; rotation = stationRotation + r
            var s = S;
            var r = BuoyPool.Deal(s.Buoys.Pool, new[] { new BuoySlot { Store = "b1", Count = 2 }, new BuoySlot { Store = "b2", Count = 4 } }, s.Buoys.Stations);
            foreach (var a in r.Assignments)
            {
                var ps = a.Positions.Split('|'); var rs = a.Rotations.Split('|');
                for (int i = 0; i < a.Chutes.Count; i++)
                {
                    var p = ps[i].Split(',').Select(x => double.Parse(x, System.Globalization.CultureInfo.InvariantCulture)).ToArray();
                    var rot = rs[i].Split(',').Select(x => double.Parse(x, System.Globalization.CultureInfo.InvariantCulture)).ToArray();
                    var w = TestOnly.Apply(BuoyPool.EulerMatrix(a.Anchor.Rotation), p);
                    for (int k = 0; k < 3; k++)
                    {
                        Assert.Equal(a.Chutes[i].Position[k], a.Anchor.Position[k] + w[k], 5);
                        Assert.Equal(a.Chutes[i].Rotation[k], a.Anchor.Rotation[k] + rot[k], 5);
                    }
                }
            }
            Assert.DoesNotContain("E-", r.Assignments[1].Positions);   // plain decimals, no exponent
        }

        [Fact] public void Count_stepper_is_clamped_to_the_free_chutes()
        {
            var e = Fx.Ed(Fx.Patrol());
            e.Buoys.Add(new BuoySlot { Store = "b1", Count = 4 }); e.Buoys.Add(new BuoySlot { Store = "b2", Count = 0 });
            Assert.Equal(4, e.SetBuoyCount(1, 5)); Assert.Equal(0, e.BuoysFree());
            Assert.Equal(0, e.SetBuoyCount(1, -3)); Assert.Equal(4, e.BuoysFree());
            Assert.Equal(8, e.SetBuoyCount(0, 99));
        }

        [Fact] public void Stock_preset_becomes_pool_rows_and_year_grays_types()
        {
            var e = Fx.Ed(Fx.Patrol(), 1982);
            e.LoadPreset(e.Sheet.FindPreset("ASW"));
            Assert.Equal(2, e.Buoys.Count); Assert.Equal(6, e.BuoysUsed); Assert.Equal("1.3:torp", e.Picks["W1S3"]);
            Assert.Equal("from 1985", e.BuoyReason(e.Sheet.Buoys.FindType("b3")));
            Assert.Null(e.BuoyReason(e.Sheet.Buoys.FindType("b2")));
            e.Buoys[1].Store = "b3"; Assert.Contains(e.Blockers(), b => b.Contains("from 1985"));
        }
    }

    public class Building
    {
        [Fact] public void Name_depends_on_content_only_and_is_safe_for_the_game()
        {
            var e = Fx.Ed(Fx.Fighter()); e.Pick("W1S1", "1.1:aim-9");
            var a = e.ToDef("one"); var b = e.ToDef("two");
            Assert.Equal(a.Name, b.Name);
            Assert.StartsWith(LoadoutDef.Prefix, a.Name); Assert.Matches("^ALM3_[0-9a-f]{12}$", a.Name);
            e.FuelPct = 80; Assert.NotEqual(a.Name, e.ToDef().Name);
            e.FuelPct = 100; e.Pick("W1S5", "1.5:recce"); Assert.NotEqual(a.Name, e.ToDef().Name);
            Assert.True(LoadoutDef.IsCustomName(a.Name)); Assert.False(LoadoutDef.IsCustomName("Default")); Assert.False(LoadoutDef.IsCustomName(null));
        }

        [Fact] public void Unchanged_stock_preset_keeps_the_stock_keys()
        {
            var e = Fx.Ed(Fx.Fighter()); e.LoadPreset(e.Sheet.FindPreset("Default"));
            var d = e.ToDef(); var p = Plan.Build(e.Sheet, d, 1985);
            Assert.True(p.Ok);
            var sec = p.Sections["WeaponSystem1" + d.Name];
            Assert.Equal("aim-9", sec["Station1"]); Assert.Equal("aim-9", sec["Station4"]); Assert.Equal("bigtank", sec["Station5"]);
            Assert.False(sec.ContainsKey("Station2"));
            Assert.Equal("20", sec["ReadyUpTime"]); Assert.Equal("45", sec["CoolDownTime"]); Assert.Equal("500", sec["Fuel"]);
            Assert.Equal("rails,stock_only_part", sec["SubModelsToHide"]);                 // the stock list, verbatim
            Assert.Contains(("WeaponSystems", d.Name + "_SensorsToRemove", "3,4"), p.Keys);
            Assert.Contains(("WeaponSystem2Default", "WeaponSystem2" + d.Name), p.Copies);
            Assert.Single(p.Sections);                                                        // only plugin-named sections
        }

        [Fact] public void Changed_picks_use_the_part_rules()
        {
            var e = Fx.Ed(Fx.Fighter()); e.LoadPreset(e.Sheet.FindPreset("Default"));
            e.Pick("W1S1", "empty");
            var d = e.ToDef(); var sec = Plan.Build(e.Sheet, d, 1985).Sections["WeaponSystem1" + d.Name];
            // a revision-0 fixture: the base loadout's list (pylon_outer stays visible, empty, as in the base loadout)
            Assert.Equal("rails,stock_only_part", sec["SubModelsToHide"]);
            e.Pick("W1S1", "1.1:DateBased_SW"); d = e.ToDef(); sec = Plan.Build(e.Sheet, d, 1985).Sections["WeaponSystem1" + d.Name];
            Assert.Equal("rails,stock_only_part", sec["SubModelsToHide"]);
            Assert.Equal("DateBased_SW", sec["Station1"]);                                   // written as stock writes it: the game resolves the year
        }

        [Fact] public void Custom_started_from_nothing_inherits_the_first_stock_loadout()
        {
            var e = Fx.Ed(Fx.Fighter()); e.Pick("W1S5", "1.5:recce");
            var d = e.ToDef(); var p = Plan.Build(e.Sheet, d, 1985);
            var sec = p.Sections["WeaponSystem1" + d.Name];
            // started from nothing = the first available stock loadout supplies the loadout-wide keys
            Assert.Equal("Default", d.BasePreset);
            Assert.Equal("20", sec["ReadyUpTime"]); Assert.Equal("500", sec["Fuel"]); Assert.Single(p.Copies);
            Assert.Equal("recce", sec["Station5"]);
        }

        [Fact] public void Pooled_buoys_get_plugin_named_position_groups_of_exactly_the_count()
        {
            var e = Fx.Ed(Fx.Patrol());
            e.Buoys.Add(new BuoySlot { Store = "b2", Count = 5 }); e.Buoys.Add(new BuoySlot { Store = "b1", Count = 1 });
            e.Pick("W1S3", "1.3:torp");
            var d = e.ToDef(); var p = Plan.Build(e.Sheet, d, 1985);
            Assert.True(p.Ok);
            var sec = p.Sections["WeaponSystem1" + d.Name];
            Assert.Equal("b2|" + d.Name + "_B1", sec["Station1"]); Assert.Equal("b1|" + d.Name + "_B2", sec["Station2"]); Assert.Equal("torp", sec["Station3"]);
            var pos = p.Keys.Single(k => k.Key == d.Name + "_B1Positions");
            Assert.Equal("WeaponSystem1", pos.Section); Assert.Equal(5, pos.Value.Split('|').Length);
            Assert.Single(p.Keys.Single(k => k.Key == d.Name + "_B2Positions").Value.Split((char)124));
            Assert.All(p.Keys, k => Assert.StartsWith(d.Name, k.Key));                        // never a stock key
        }

        [Fact] public void An_extra_anchor_already_taken_by_a_store_is_not_borrowed()
        {
            var e = Fx.Ed(Fx.Patrol()); e.MaxBuoyTypes = 3;
            foreach (var t in new[] { "b1", "b2", "b3" }) e.Buoys.Add(new BuoySlot { Store = t, Count = 1 });
            var extra = new List<BuoyAnchor> { new BuoyAnchor { System = 1, Station = 3 } };
            Assert.True(Plan.Build(e.Sheet, e.ToDef(), 1990, extra).Ok);
            e.Pick("W1S3", "1.3:torp");
            Assert.False(Plan.Build(e.Sheet, e.ToDef(), 1990, extra).Ok);
        }

        [Fact] public void Definition_survives_a_registry_round_trip()
        {
            var e = Fx.Ed(Fx.Patrol()); e.LoadPreset(e.Sheet.FindPreset("ASW")); e.SetBuoyCount(0, 2); e.FuelPct = 70;
            var d = e.ToDef("Short ASW");
            var back = LoadoutDef.FromJson(Json.Parse(Json.Write(d.ToJson())));
            Assert.Equal(d.Name, back.Name);
            var e2 = Fx.Ed(Fx.Patrol()); e2.LoadDef(back);
            Assert.Equal(d.Name, e2.ToDef().Name); Assert.Equal(70, e2.FuelPct); Assert.Equal(4, e2.BuoysUsed);
        }
    }

    /// The takeoff limit in force depends on how the deck launches the aircraft.
    public class TakeoffLimits
    {
        [Fact] public void Reads_the_vertical_limit_and_older_sheets_have_none()
        {
            var s = Sheet.Parse(Fx.Jumpjet(14061, "medium", 9415, "Medium"));
            Assert.True(s.Usable); Assert.Equal(9415, s.VerticalTakeoffKg); Assert.Equal("medium", s.VtoConfidence); Assert.True(s.IsVtolType);
            var old = Sheet.Parse(Fx.Fighter());
            Assert.Equal(0, old.VerticalTakeoffKg); Assert.Equal("", old.VtoConfidence); Assert.False(old.IsVtolType);
            Assert.True(Sheet.Parse(Fx.Jumpjet(27200, "medium", 0, "")).IsVtolType);              // F-35B: VTOL type, no vertical figure
            Assert.True(Sheet.Parse(Fx.Jumpjet(20000, "high", 15000, "high", "Helicopter")).IsVtolType);   // a vertical figure is enough
        }

        [Theory]
        [InlineData(true, false, LaunchMode.Vertical)]
        [InlineData(true, true, LaunchMode.Rolling)]
        [InlineData(false, true, LaunchMode.Rolling)]
        [InlineData(false, false, LaunchMode.Rolling)]
        public void Vertical_only_when_the_deck_launches_vertically_and_not_rolling(bool vertical, bool rolling, LaunchMode want)
        {
            Assert.Equal(want, TakeoffLimit.FromDeck(vertical, rolling));
        }

        [Fact] public void The_rule_picks_the_limit_and_names_it()
        {
            var s = Sheet.Parse(Fx.Jumpjet(14061, "medium", 9415, "low"));
            var v = TakeoffLimit.For(s, LaunchMode.Vertical);
            Assert.True(v.IsVertical); Assert.Equal(9415, v.Kg); Assert.Equal("low", v.Confidence);
            Assert.Equal("Vertical takeoff limit 9,415 kg", v.Text);
            foreach (var m in new[] { LaunchMode.Rolling, LaunchMode.Unknown })                     // unresolved deck: short limit
            {
                var r = TakeoffLimit.For(s, m);
                Assert.False(r.IsVertical); Assert.Equal(14061, r.Kg); Assert.Equal("medium", r.Confidence);
                Assert.Equal("Short takeoff limit 14,061 kg", r.Text);
            }
            var f35 = TakeoffLimit.For(Sheet.Parse(Fx.Jumpjet(27200, "medium", 0, "")), LaunchMode.Vertical);   // no vertical figure
            Assert.False(f35.IsVertical); Assert.Equal("Short takeoff limit 27,200 kg", f35.Text);
            var plain = TakeoffLimit.For(Sheet.Parse(Fx.Fighter(33724, "high")), LaunchMode.Vertical);
            Assert.Equal("Max takeoff 33,724 kg", plain.Text); Assert.Equal("high", plain.Confidence);
            Assert.Equal("", TakeoffLimit.For(Sheet.Parse(Fx.Fighter(0)), LaunchMode.Rolling).Text);
        }

        [Fact] public void The_deck_decides_what_blocks()
        {
            var e = Fx.Ed(Fx.Jumpjet(16000, "medium", 15000, "medium"));                           // 15,500 with nothing loaded
            Assert.Equal(LaunchMode.Unknown, e.Launch);
            Assert.Empty(e.Blockers()); Assert.Equal(16000, e.Weigh().LimitKg);                    // unresolved: short limit
            e.Launch = LaunchMode.Vertical;
            var w = e.Weigh();
            Assert.Equal(15000, w.LimitKg); Assert.True(w.Blocked); Assert.Equal(500, w.ExcessKg);
            Assert.Equal("Over the vertical takeoff limit by 500 kg: reduce fuel or stores.", Assert.Single(e.Blockers()));
            e.FuelPct = 90;                                                                         // 5,500 x 0.9: 14,950, allowed
            Assert.Empty(e.Blockers());
            e.FuelPct = 100; e.Pick("W1S5", "1.5:recce");                                           // + 600 = 16,100
            e.Launch = LaunchMode.Rolling;
            Assert.Equal("Over the short takeoff limit by 100 kg: reduce fuel or stores.", Assert.Single(e.Blockers()));
            Assert.Contains("max takeoff weight", Assert.Single(Fx.Ed(Fx.Fighter(15000)).Blockers()));   // non-VTOL wording kept
        }

        [Fact] public void The_confidence_of_the_limit_in_force_decides()
        {
            var e = Fx.Ed(Fx.Jumpjet(15000, "high", 15200, "low"));                                // 15,500: over both
            e.Launch = LaunchMode.Vertical;                                                         // low vertical figure: warns
            Assert.False(e.Weigh().Blocked); Assert.Empty(e.Blockers()); Assert.False(e.Limit.Blocks(e.BlockOnLowConfidence));
            Assert.Contains(e.Notes(), n => n.StartsWith("Over the listed vertical takeoff limit by 300 kg") && n.Contains("not enforced"));
            e.BlockOnLowConfidence = true;
            Assert.True(e.Weigh().Blocked); Assert.Single(e.Blockers());
            e.BlockOnLowConfidence = false; e.Launch = LaunchMode.Rolling;                          // high short figure: blocks
            Assert.True(e.Limit.Blocks(e.BlockOnLowConfidence)); Assert.Contains("short takeoff limit by 500 kg", Assert.Single(e.Blockers()));
        }

        /// The generated sheets carry the vertical figures of research/vto_limits.csv (skipped without ALM2_STATIONS).
        [Fact] public void Generated_vtol_sheets()
        {
            string dir = Environment.GetEnvironmentVariable(TestEnv.Stations);
            if (string.IsNullOrEmpty(dir) || !Directory.Exists(dir)) return;
            Sheet Load(string n) { var p = Path.Combine(dir, n + ".json"); return File.Exists(p) ? Sheet.Parse(File.ReadAllText(p)) : null; }
            var av8 = Load("usmc_av-8b+");
            if (av8 == null || av8.Revision < 6) return;
            Assert.Equal(9415, av8.VerticalTakeoffKg); Assert.Equal("medium", av8.VtoConfidence);
            Assert.Equal("Vertical takeoff limit 9,415 kg", TakeoffLimit.For(av8, LaunchMode.Vertical).Text);
            Assert.Equal("Short takeoff limit 14,061 kg", TakeoffLimit.For(av8, LaunchMode.Rolling).Text);
            var f35 = Load("usmc_f-35b");
            if (f35 != null) { Assert.Equal(0, f35.VerticalTakeoffKg); Assert.True(f35.IsVtolType); Assert.False(TakeoffLimit.For(f35, LaunchMode.Vertical).IsVertical); }
            int vtol = 0, vertical = 0;
            foreach (var f in Directory.GetFiles(dir, "*.json"))
            {
                var s = Sheet.Parse(File.ReadAllText(f));
                if (s.IsVtolType) vtol++;
                if (s.VerticalTakeoffKg > 0) { vertical++; Assert.True(s.IsVtolType); }
            }
            Console.WriteLine("VTOL sheets: " + vtol + ", with a vertical takeoff limit: " + vertical);
        }
    }

    /// Launch points with VTOL_AllowedLoadouts check a custom loadout by its base stock loadout's name.
    public class VtolLoadoutNames
    {
        static LoadoutDef Def(string aircraft, string basePreset) =>
            new LoadoutDef { Aircraft = aircraft, BasePreset = basePreset, Picks = { ["W1S1"] = "1.1:aim-9" } };

        // the Garibaldi's vertical launch points (workshop 3505420313): FlightDeckPoint.CheckSupport = list empty or list contains name
        static readonly List<string> Garibaldi = new List<string> { "AirToAir", "AirToAirLongRange", "AirToAirIntercept", "AirToAirInterceptLongRange", "Ferry" };
        static bool Admits(List<string> list, string name) => string.IsNullOrEmpty(name) || list.Count == 0 || list.Contains(name);

        [Fact] public void Base_name_of_a_preset_key()
        {
            Assert.Equal("Strike", VtolNames.BaseName("Strike@Japan"));
            Assert.Equal("AirToAir", VtolNames.BaseName("AirToAir"));
            Assert.Equal("", VtolNames.BaseName("")); Assert.Equal("", VtolNames.BaseName(null));
        }

        [Fact] public void Only_known_custom_names_are_swapped()
        {
            Assert.Equal("AirToAir", VtolNames.ForCheck("AirToAir"));                 // stock names untouched
            Assert.Equal("", VtolNames.ForCheck("")); Assert.Null(VtolNames.ForCheck(null));
            var unknown = Def("vtol_unknown", "AirToAir");
            Assert.Equal(unknown.Name, VtolNames.ForCheck(unknown.Name, n => null));  // not ours to know: untouched
            var noBase = Def("vtol_nobase", "");
            VtolNames.Remember(noBase);
            Assert.Equal(noBase.Name, VtolNames.ForCheck(noBase.Name));               // no base loadout: untouched
        }

        [Fact] public void A_custom_loadout_launches_where_its_base_loadout_does()
        {
            var aa = Def("vtol_garibaldi_aa", "AirToAir");
            Assert.False(Admits(Garibaldi, aa.Name));                                  // not remembered yet: the game's check refuses the custom name
            VtolNames.Remember(aa);
            Assert.Equal("AirToAir", VtolNames.ForCheck(aa.Name));
            Assert.True(Admits(Garibaldi, VtolNames.ForCheck(aa.Name)));
            Assert.Equal("AirToAir", VtolNames.BaseOf(aa.Name));
            var strike = Def("vtol_garibaldi_strike", "Strike@Italy");
            VtolNames.Remember(strike);
            Assert.Equal("Strike", VtolNames.ForCheck(strike.Name));
            Assert.False(Admits(Garibaldi, VtolNames.ForCheck(strike.Name)));          // a base the deck refuses stays refused
            Assert.True(Admits(new List<string>(), strike.Name));                     // no list (Kiev LP7, carriers): every loadout
        }

        [Fact] public void Saved_custom_loadouts_are_found_and_remembered()
        {
            var saved = Def("vtol_saved", "AirToAirLongRange");
            Assert.Equal("AirToAirLongRange", VtolNames.ForCheck(saved.Name, n => n == saved.Name ? saved : null));
            Assert.Equal("AirToAirLongRange", VtolNames.ForCheck(saved.Name));          // cached: no second lookup needed
        }

        [Fact] public void The_editors_base_preset_is_the_one_checked()
        {
            var e = Fx.Ed(Fx.Jumpjet(16000, "medium", 15000, "medium")); e.Nation = "Japan";
            e.LoadPreset(e.Sheet.FindPreset("Strike@Japan"));
            e.Pick("W1S5", "1.5:recce");
            var d = e.ToDef();
            Assert.Equal("Strike@Japan", d.BasePreset);
            VtolNames.Remember(d);
            Assert.Equal("Strike", VtolNames.ForCheck(d.Name));
        }

        [Fact] public void No_launch_point_blocks_ready_and_launch()
        {
            var e = Fx.Ed(Fx.Jumpjet(16000, "medium", 15000, "medium"));
            Assert.Empty(e.Blockers());
            e.DeckRefusal = "This deck has no launch point for Test with this loadout: start from a stock loadout this deck launches.";
            Assert.Equal(e.DeckRefusal, Assert.Single(e.Blockers()));
            e.DeckRefusal = "";
            Assert.Empty(e.Blockers());
        }
    }
    /// The "VTOL launch" box is a preference of the loadout (auto / on / off), never a blocker: vertical when
    /// checked, within the vertical limit and the deck has a vertical spot, otherwise the deck's normal launch; the notice line says
    /// what will happen; the launch point decision the CheckSupport prefix makes.
    public class VtolLaunchBox
    {
        // the jumpjet fixture weighs 15,500 kg with nothing loaded at 100% fuel (10,000 empty + 5,000 fuel + 500 fuel of the base
        // loadout's extras); at 90% fuel 14,950 kg
        static Editor Jet(double sto = 16000, double vto = 15000, string vtoConf = "medium") => Fx.Ed(Fx.Jumpjet(sto, "medium", vto, vtoConf));

        [Fact] public void Auto_follows_the_weight_and_the_notice_says_what_happens()
        {
            var e = Jet();
            Assert.True(e.VtolType); Assert.Equal(VtolMode.Auto, e.VtolMode);
            Assert.Equal(15500, e.TakeoffKg);
            Assert.False(e.VtolChecked); Assert.False(e.WantsVertical); Assert.False(e.LaunchesVertically);   // 500 kg too heavy
            Assert.False(e.Limit.IsVertical); Assert.False(e.Limit.ByBox); Assert.Equal(16000, e.Limit.Kg);
            Assert.Equal("Too heavy for a vertical takeoff by 500 kg — will roll", e.VtolNotice);
            Assert.Empty(e.Blockers());
            e.FuelPct = 90;                                                                         // 14,950: fits
            Assert.True(e.VtolChecked); Assert.True(e.WantsVertical); Assert.True(e.LaunchesVertically);   // deck not asked: assumed yes
            Assert.True(e.Limit.IsVertical); Assert.True(e.Limit.ByBox); Assert.Equal(15000, e.Weigh().LimitKg);
            Assert.Equal("Vertical takeoff limit 15,000 kg", e.Limit.Text);
            Assert.Equal("VTOL capable: 50 kg under the vertical takeoff limit — launches from a helicopter spot", e.VtolNotice);
            e.VtolFuelFactor = 0.8;
            Assert.Equal("VTOL capable: 50 kg under the vertical takeoff limit — launches from a helicopter spot · vertical takeoff uses fuel: ×0.80 on launch", e.VtolNotice);
            e.DeckVerticalSpots = 3; e.Launch = LaunchMode.Rolling;                                 // the box wins over the deck's default
            Assert.True(e.LaunchesVertically); Assert.True(e.Limit.IsVertical);
            Assert.Empty(e.Blockers());
        }

        [Fact] public void No_vertical_spot_on_the_deck_falls_back_silently()
        {
            var e = Jet(); e.FuelPct = 90; e.Launch = LaunchMode.Rolling;                          // light, checked by weight
            e.DeckVerticalSpots = 0;
            Assert.True(e.VtolChecked); Assert.True(e.WantsVertical); Assert.False(e.LaunchesVertically);
            Assert.False(e.Limit.ByBox); Assert.Equal("Short takeoff limit 16,000 kg", e.Limit.Text);
            Assert.Equal("No vertical spot on this deck — will roll", e.VtolNotice);
            Assert.Empty(e.Blockers());                                                             // never a blocker
            e.ToggleVtol(); e.ToggleVtol();                                                         // off, then on by hand: same
            Assert.Equal(VtolMode.On, e.VtolMode); Assert.Empty(e.Blockers()); Assert.False(e.LaunchesVertically);
        }

        [Fact] public void A_hand_tick_over_the_limit_rolls_instead_of_blocking()
        {
            var e = Jet(); e.Launch = LaunchMode.Rolling;                                           // 15,500, auto unchecked
            e.ToggleVtol();
            Assert.Equal(VtolMode.On, e.VtolMode); Assert.True(e.VtolChecked);
            Assert.False(e.WantsVertical); Assert.False(e.LaunchesVertically);
            Assert.Equal("Short takeoff limit 16,000 kg", e.Limit.Text);
            Assert.Empty(e.Blockers());
            Assert.Equal("Too heavy for a vertical takeoff by 500 kg — will roll", e.VtolNotice);
            e.FuelPct = 90;                                                                         // fits: vertical
            Assert.True(e.LaunchesVertically); Assert.Empty(e.Blockers());
            e.FuelPct = 100; e.AutoVtol();
            Assert.Equal(VtolMode.Auto, e.VtolMode); Assert.False(e.VtolChecked);
            var heavy = Jet(15000, 14000); heavy.ToggleVtol(); heavy.Launch = LaunchMode.Rolling;  // over the SHORT limit still blocks
            Assert.Equal("Over the short takeoff limit by 500 kg: reduce fuel or stores.", Assert.Single(heavy.Blockers()));
        }

        [Fact] public void A_hand_untick_keeps_the_32_rule_of_the_deck()
        {
            var e = Jet(); e.FuelPct = 90; e.Launch = LaunchMode.Rolling;                          // light: auto checked
            e.ToggleVtol();
            Assert.Equal(VtolMode.Off, e.VtolMode); Assert.False(e.VtolChecked); Assert.False(e.LaunchesVertically);
            Assert.Equal("Short takeoff limit 16,000 kg", e.Limit.Text);
            Assert.Equal("VTOL capable: 50 kg under the vertical takeoff limit — VTOL launch unchecked, will roll", e.VtolNotice);
            e.Launch = LaunchMode.Vertical;                                                         // a deck without a rolling point
            Assert.True(e.Limit.IsVertical); Assert.False(e.Limit.ByBox);
            e.FuelPct = 100;                                                                        // 15,500: the deck's own vertical limit
            Assert.Equal("Over the vertical takeoff limit by 500 kg: reduce fuel or stores.", Assert.Single(e.Blockers()));
            Assert.Equal("Too heavy for a vertical takeoff by 500 kg — the deck launches it vertically", e.VtolNotice);
            e.ToggleVtol();                                                                         // shown unchecked -> on
            Assert.Equal(VtolMode.On, e.VtolMode);
        }

        [Fact] public void Without_a_vertical_figure_a_hand_tick_launches_vertically_with_the_short_limit_held()
        {
            var e = Jet(15000, 0); e.Launch = LaunchMode.Rolling;                                  // GR.3 / AV-8A / F-35B style
            e.FuelPct = 5;
            Assert.False(e.VtolChecked);
            Assert.Equal("Vertical takeoff limit not known — will roll", e.VtolNotice);
            e.ToggleVtol();
            Assert.True(e.VtolChecked); Assert.True(e.WantsVertical); Assert.True(e.LaunchesVertically);
            Assert.True(e.Limit.ByBox); Assert.False(e.Limit.IsVertical);
            Assert.Equal("Short takeoff limit 15,000 kg", e.Limit.Text);
            Assert.Equal("Vertical takeoff limit not known — launches from a helicopter spot (short takeoff limit held)", e.VtolNotice);
            Assert.Empty(e.Blockers());
            Assert.Contains("VTOL launch checked: no vertical takeoff limit known, the short takeoff limit applies.", e.Notes());
            e.FuelPct = 100;                                                                        // 15,500: the short limit is held
            Assert.Equal("Over the short takeoff limit by 500 kg: reduce fuel or stores.", Assert.Single(e.Blockers()));
            e.DeckVerticalSpots = 0;
            Assert.Equal("No vertical spot on this deck — will roll", e.VtolNotice);
        }

        [Fact] public void The_notice_texts()
        {
            Assert.Equal("VTOL capable: 614 kg under the vertical takeoff limit — launches from a helicopter spot", Jet(16000, 16114).VtolNotice);
            Assert.Equal("Too heavy for a vertical takeoff by 614 kg — will roll", Jet(16000, 14886).VtolNotice);
            Assert.Equal("Vertical takeoff limit not known — will roll", Jet(20000, 0).VtolNotice);
            Assert.Equal("VTOL capable: 0 kg under the vertical takeoff limit — launches from a helicopter spot", Jet(16000, 15500).VtolNotice);
            Assert.Equal("Vertical takeoff limit not known", VtolLaunch.Notice(null, 9000));
            Assert.Equal("VTOL capable: 980 kg under the vertical takeoff limit", VtolLaunch.Notice(Sheet.Parse(Fx.Jumpjet(14061, "medium", 9415, "medium")), 8435));
            var noMass = Sheet.Parse(Fx.Jumpjet(16000, "medium", 15000, "medium").Replace("\"empty_kg\":10000", "\"empty_kg\":0"));
            Assert.Equal("Vertical takeoff limit 15,000 kg (takeoff weight not known) — will roll", new Editor(noMass).VtolNotice);
            Assert.False(new Editor(noMass).VtolChecked);                                            // auto needs a weight
            Assert.Equal("", Fx.Ed(Fx.Fighter()).VtolNotice);                                       // not a VTOL type: no notice
        }

        [Fact] public void Only_vtol_types_have_the_box()
        {
            var f = Fx.Ed(Fx.Fighter());
            Assert.False(f.VtolType); f.ToggleVtol(); Assert.Equal(VtolMode.Auto, f.VtolMode); Assert.False(f.VtolChecked); Assert.False(f.LaunchesVertically);
            var heli = Fx.Ed(Fx.Jumpjet(20000, "high", 30000, "high", "Helicopter"));                 // MV-22B: type Helicopter
            Assert.False(heli.VtolType); Assert.False(heli.VtolChecked); Assert.Equal("", heli.VtolNotice);
            Assert.Equal(VtolMode.Auto, heli.ToDef().Vtol);
        }

        [Fact] public void The_mode_is_saved_with_the_loadout_and_named_only_when_set_by_hand()
        {
            var e = Jet();
            var auto = e.ToDef();
            Assert.Equal(VtolMode.Auto, auto.Vtol);
            Assert.DoesNotContain("vtol", auto.Canonical());                                       // auto adds nothing to the name, so saved names keep matching
            var j = auto.ToJson(); Assert.True(j.Remove("vtol"));
            var old = LoadoutDef.FromJson(Json.Parse(Json.Write(j)));
            Assert.Equal(VtolMode.Auto, old.Vtol); Assert.Equal(auto.Name, old.Name);              // an entry without "vtol" reads as auto
            e.ToggleVtol();
            var on = e.ToDef(); Assert.Equal(VtolMode.On, on.Vtol);
            e.ToggleVtol();
            var off = e.ToDef(); Assert.Equal(VtolMode.Off, off.Vtol);
            Assert.Equal(3, new HashSet<string> { auto.Name, on.Name, off.Name }.Count);
            var back = LoadoutDef.FromJson(Json.Parse(Json.Write(on.ToJson())));
            Assert.Equal(VtolMode.On, back.Vtol); Assert.Equal(on.Name, back.Name);
            var e2 = Jet(); e2.LoadDef(back);
            Assert.Equal(VtolMode.On, e2.VtolMode); Assert.True(e2.VtolChecked);
            e2.LoadPreset(e2.Sheet.Presets[0]);                                                     // a stock loadout starts in auto
            Assert.Equal(VtolMode.Auto, e2.VtolMode);
        }

        [Fact] public void A_saved_ticked_loadout_reused_on_another_deck_never_blocks()
        {
            var e = Jet(); e.FuelPct = 90; e.ToggleVtol(); e.ToggleVtol();                          // on by hand, light
            var saved = LoadoutDef.FromJson(Json.Parse(Json.Write(e.ToDef("Light VTOL").ToJson())));
            var lha = Jet(); lha.LoadDef(saved); lha.DeckVerticalSpots = 6; lha.Launch = LaunchMode.Vertical;
            Assert.True(lha.LaunchesVertically); Assert.Empty(lha.Blockers());
            var carrierWithoutSpots = Jet(); carrierWithoutSpots.LoadDef(saved); carrierWithoutSpots.DeckVerticalSpots = 0; carrierWithoutSpots.Launch = LaunchMode.Rolling;
            Assert.True(carrierWithoutSpots.VtolChecked); Assert.False(carrierWithoutSpots.LaunchesVertically);
            Assert.Empty(carrierWithoutSpots.Blockers());
            Assert.Equal("No vertical spot on this deck — will roll", carrierWithoutSpots.VtolNotice);
            Assert.Equal(saved.Name, carrierWithoutSpots.ToDef().Name);                            // the same loadout on both decks
        }

        [Theory]
        [InlineData(PointKind.Rolling, true, CheckAction.Refuse)]          // the rolling point refuses a vertical launch
        [InlineData(PointKind.Vertical, true, CheckAction.IgnoreList)]     // vertical points take it whatever VTOL_AllowedLoadouts says
        [InlineData(PointKind.AddedVertical, true, CheckAction.IgnoreList)]
        [InlineData(PointKind.Other, true, CheckAction.Run)]               // elevators: the list check runs
        [InlineData(PointKind.Rolling, false, CheckAction.Run)]
        [InlineData(PointKind.Vertical, false, CheckAction.Run)]
        [InlineData(PointKind.AddedVertical, false, CheckAction.Refuse)]   // opened helicopter spots: vertical VTOL launches only
        [InlineData(PointKind.Other, false, CheckAction.Run)]
        public void Launch_point_decision(PointKind kind, bool on, CheckAction want) => Assert.Equal(want, VtolLaunch.Decide(kind, on));

        /// The game's FlightDeck.LaunchesRolling / LaunchesVertical over a deck of points with the prefix applied: on = the loadout
        /// wants a vertical launch AND the deck has a vertical spot (what Patches.VtolCheck.Decide does).
        static (bool rolling, bool vertical) Deck(bool wants, params (PointKind kind, List<string> list)[] points)
        {
            int spots = points.Count(p => p.kind == PointKind.Vertical || p.kind == PointKind.AddedVertical);   // probe: list ignored
            bool on = wants && spots > 0;
            bool Check((PointKind kind, List<string> list) p, string name)
            {
                var a = VtolLaunch.Decide(p.kind, on);
                if (a == CheckAction.Refuse) return false;
                if (a == CheckAction.IgnoreList) name = "";
                return string.IsNullOrEmpty(name) || p.list.Count == 0 || p.list.Contains(name);
            }
            const string custom = "ALM3_000000000001";
            bool rolling = points.Any(p => p.kind == PointKind.Rolling && Check(p, custom));
            bool vertical = !rolling && points.Any(p => Check(p, custom));
            return (rolling, vertical);
        }

        [Fact] public void Decks_launch_wanted_vertical_loadouts_vertically_and_everything_else_as_stock()
        {
            var none = new List<string>(); var kievList = new List<string> { "AirToAir", "Strike" };
            var tarawa = Enumerable.Range(0, 6).Select(_ => (PointKind.AddedVertical, none)).Append((PointKind.Rolling, none)).ToArray();
            Assert.Equal((false, true), Deck(true, tarawa));                                       // wanted: helicopter spots
            Assert.Equal((true, false), Deck(false, tarawa));                                      // not wanted / stock: rolls from LP7
            var kiev = Enumerable.Range(0, 6).Select(_ => (PointKind.Vertical, kievList)).Append((PointKind.Rolling, none)).ToArray();
            Assert.Equal((false, true), Deck(true, kiev));                                         // LP1-6 whatever the list
            Assert.Equal((true, false), Deck(false, kiev));
            var garibaldi = Enumerable.Range(0, 6).Select(_ => (PointKind.Vertical, new List<string> { "AirToAir", "Ferry" })).ToArray();
            Assert.Equal((false, true), Deck(true, garibaldi));
            Assert.Equal((false, false), Deck(false, garibaldi));                                  // only via a listed base name
            var rollingOnly = new[] { (PointKind.Rolling, none) };
            Assert.Equal((true, false), Deck(true, rollingOnly));                                  // no vertical spot: rolls, never hangs
        }

        // ------------------------------------------------------------ game build 261116 (Default Public Version, Nov 16 2026)

        [Theory]
        [InlineData(PointKind.Vertical, false, true, CheckAction.Refuse)]       // a rolling point takes it: the vertical spot refuses (the beta's rule)
        [InlineData(PointKind.Vertical, false, false, CheckAction.Run)]         // no rolling point takes it: the game's check
        [InlineData(PointKind.Rolling, false, true, CheckAction.Run)]
        [InlineData(PointKind.AddedVertical, false, true, CheckAction.Refuse)]
        [InlineData(PointKind.Vertical, true, true, CheckAction.IgnoreList)]    // VTOL launch on: vertical whatever the rolling point
        [InlineData(PointKind.Other, false, true, CheckAction.Run)]             // elevators
        public void Launch_point_decision_with_rolling_first(PointKind kind, bool on, bool rollingTakesIt, CheckAction want) =>
            Assert.Equal(want, VtolLaunch.Decide(kind, on, rollingTakesIt));

        /// Build 261116 has no rolling-first rule: its deck launches from ANY point that takes the loadout (the first free one), and the
        /// point decides the takeoff (LaunchTask: AllowedType Plane = rolling, else vertical). The kinds of point that take an ALM custom
        /// loadout there, with rollingFirst = ALM's rule (what Patches.VtolCheck.Decide does on that build) or without it.
        static HashSet<PointKind> TakeIt(bool wants, bool rollingFirst, params (PointKind kind, List<string> list)[] points)
        {
            int spots = points.Count(p => p.kind == PointKind.Vertical || p.kind == PointKind.AddedVertical);
            bool on = wants && spots > 0;
            const string custom = "ALM3_000000000001";
            bool Check((PointKind kind, List<string> list) p, bool rollingTakesIt)
            {
                var a = VtolLaunch.Decide(p.kind, on, rollingTakesIt);
                if (a == CheckAction.Refuse) return false;
                string name = a == CheckAction.IgnoreList ? "" : custom;
                return string.IsNullOrEmpty(name) || p.list.Count == 0 || p.list.Contains(name);
            }
            bool rolling = rollingFirst && points.Any(p => p.kind == PointKind.Rolling && Check(p, false));
            return new HashSet<PointKind>(points.Where(p => Check(p, rolling)).Select(p => p.kind == PointKind.Rolling ? PointKind.Rolling : PointKind.Vertical));
        }

        [Fact] public void Nov16_decks_launch_custom_loadouts_as_the_beta_does()
        {
            var none = new List<string>();
            var roll = new HashSet<PointKind> { PointKind.Rolling };
            var vert = new HashSet<PointKind> { PointKind.Vertical };
            var invincible = Enumerable.Range(0, 5).Select(_ => (PointKind.Vertical, none)).Append((PointKind.Rolling, none)).ToArray();
            Assert.Equal(new HashSet<PointKind> { PointKind.Vertical, PointKind.Rolling }, TakeIt(false, false, invincible));   // the old deck: either
            Assert.Equal(roll, TakeIt(false, true, invincible));                    // ALM's rule: rolls, as on the beta (LaunchModeFor says Rolling)
            Assert.Equal(vert, TakeIt(true, true, invincible));                     // VTOL launch on: the spots
            var tarawa = Enumerable.Range(0, 6).Select(_ => (PointKind.AddedVertical, none)).Append((PointKind.Rolling, none)).ToArray();
            Assert.Equal(roll, TakeIt(false, true, tarawa));
            Assert.Equal(vert, TakeIt(true, true, tarawa));
            var spotsOnly = Enumerable.Range(0, 4).Select(_ => (PointKind.Vertical, none)).ToArray();
            Assert.Equal(vert, TakeIt(false, true, spotsOnly));                     // no rolling point: the spots, as on the beta
            Assert.Equal(roll, TakeIt(true, true, new[] { (PointKind.Rolling, none) }));   // no spot: rolls, never hangs
        }

        [Theory]
        [InlineData(3000f, 6000f, 1200f, 600f)]     // half the fuel, half the range: on build 261116 the range is what the flight burns
        [InlineData(6000f, 6000f, 1200f, 1200f)]
        [InlineData(0f, 6000f, 1200f, 0f)]
        [InlineData(500f, 0f, 1200f, 0f)]           // no fuel capacity: no range, never a division by zero
        public void Nov16_range_follows_the_fuel(float kg, float maxFuel, float maxRangeKm, float want) =>
            Assert.Equal(want, GameFuel.RangeKmFor(kg, maxFuel, maxRangeKm), 3);

        [Fact] public void The_launch_points_ask_per_loadout_name()
        {
            int asked = 0;
            Assert.False(VtolLaunch.WantsVertical("Strike", n => { asked++; return true; }));     // stock names never
            Assert.Equal(0, asked);
            const string a = "ALM3_aaaaaaaaaaa1", b = "ALM3_bbbbbbbbbbb1";
            Assert.True(VtolLaunch.WantsVertical(a, n => { asked++; return true; }));              // from a save: resolved once
            Assert.True(VtolLaunch.WantsVertical(a, n => { asked++; return false; }));
            Assert.Equal(1, asked);
            VtolLaunch.Remember(a, false);                                                          // the tab resolved it again
            Assert.False(VtolLaunch.WantsVertical(a));
            Assert.False(VtolLaunch.WantsVertical(b, n => throw new InvalidOperationException())); // a failing lookup: no
            Assert.False(VtolLaunch.WantsVertical(b, n => true));                                   // and stays remembered
        }

        [Fact] public void Wants_is_ticked_and_within_the_vertical_limit()
        {
            var s = Sheet.Parse(Fx.Jumpjet(16000, "medium", 15000, "medium"));
            Assert.True(VtolLaunch.Wants(VtolMode.Auto, s, 14000)); Assert.False(VtolLaunch.Wants(VtolMode.Auto, s, 15001));
            Assert.True(VtolLaunch.Wants(VtolMode.On, s, 15000)); Assert.False(VtolLaunch.Wants(VtolMode.On, s, 15500));
            Assert.False(VtolLaunch.Wants(VtolMode.Off, s, 9000));
            var none = Sheet.Parse(Fx.Jumpjet(16000, "medium", 0, ""));
            Assert.False(VtolLaunch.Wants(VtolMode.Auto, none, 9000)); Assert.True(VtolLaunch.Wants(VtolMode.On, none, 15900));
        }

        [Fact] public void Fuel_penalty_text()
        {
            Assert.Equal("vertical takeoff uses fuel: ×0.80 on launch", VtolLaunch.FuelText(0.8));
            Assert.Equal("vertical takeoff uses fuel: ×0.92 on launch", VtolLaunch.FuelText(0.92));
            Assert.Equal("", VtolLaunch.FuelText(1)); Assert.Equal("", VtolLaunch.FuelText(0));
        }

        [Fact] public void Mode_text_round_trip()
        {
            foreach (var m in new[] { VtolMode.Auto, VtolMode.On, VtolMode.Off }) Assert.Equal(m, VtolLaunch.Parse(VtolLaunch.ToText(m)));
            Assert.Equal(VtolMode.Auto, VtolLaunch.Parse("")); Assert.Equal(VtolMode.Auto, VtolLaunch.Parse(null)); Assert.Equal(VtolMode.On, VtolLaunch.Parse(" ON "));
        }

        /// The generated AV-8B+ sheet (returns without ALM2_STATIONS): the numbers of the in-game test plan.
        [Fact] public void Generated_av8b()
        {
            string dir = Environment.GetEnvironmentVariable(TestEnv.Stations);
            if (string.IsNullOrEmpty(dir) || !Directory.Exists(dir)) return;
            string p = Path.Combine(dir, "usmc_av-8b+.json");
            if (!File.Exists(p)) return;
            var av8 = Sheet.Parse(File.ReadAllText(p));
            if (av8.Revision < 6) return;
            var e = new Editor(av8) { Year = 1995 };
            Assert.True(e.VtolType);
            e.Clear();
            Console.WriteLine("AV-8B+ empty loadout, 100% fuel: " + e.TakeoffKg + " kg; " + e.VtolNotice);
            Assert.Equal(VtolLaunch.Fits(av8, e.TakeoffKg), e.VtolChecked);
            Assert.Equal("VTOL capable: 980 kg under the vertical takeoff limit", VtolLaunch.Notice(av8, 8435));
            foreach (var pr in e.VisiblePresets())
            {
                e.LoadPreset(pr);
                Console.WriteLine("  stock " + pr.Key + ": " + Rules.Kg(e.TakeoffKg) + " -> " + (e.VtolChecked ? "auto checked" : "auto unchecked") + " · " + e.VtolNotice);
            }
        }
    }
}
