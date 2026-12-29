using Alm.Core;
using Xunit;

namespace Alm.Tests
{
    /// Wing-spanning racks / rails split per side (AV-8B+), and the F/A-18D composite-rack stations that mirror completion
    /// adds on the left wing (generated sheets; the generated-sheet tests return early without ALM2_STATIONS).
    public class SideSplitTests
    {
        static Sheet Gen(string name)
        {
            string dir = Environment.GetEnvironmentVariable(TestEnv.Stations);
            string f = string.IsNullOrEmpty(dir) ? "" : Path.Combine(dir, name + ".json");
            return File.Exists(f) ? Sheet.Parse(File.ReadAllText(f)) : null;
        }

        static (double[], double[]) B(double x, double y, double z, double s) => (new[] { x - s, y - s, z - s }, new[] { x + s, y + s, z + s });

        static SplitLod Halves(int pieces, double lx, double rx) => new SplitLod
        {
            Lod = 0, Mesh = "Ter2",
            Islands = new List<SplitIsland>
            {
                new SplitIsland { Side = "L", Stations = new List<string> { "W1S13", "W1S26" }, Center = new[] { lx, -0.012, -0.012 }, Pieces = pieces },
                new SplitIsland { Side = "R", Stations = new List<string> { "W1S14", "W1S29" }, Center = new[] { rx, -0.012, -0.012 }, Pieces = pieces },
            },
        };

        [Fact] public void Side_halves_group_islands_by_side_and_check_them_against_the_sheet()
        {
            // three pieces per wing (rack body + two sway braces), mesh-local game units
            var boxes = new List<(double[], double[])> { B(-0.050, -0.012, -0.012, 0.002), B(-0.048, -0.013, -0.012, 0.001), B(-0.046, -0.012, -0.012, 0.001),
                                                         B(0.050, -0.012, -0.012, 0.002), B(0.048, -0.013, -0.012, 0.001), B(0.046, -0.012, -0.012, 0.001) };
            var keys = Islands.MatchSides(boxes, Halves(3, -0.048, 0.048));
            Assert.Equal(new[] { "L", "L", "L", "R", "R", "R" }, keys);
            Assert.Null(Islands.MatchSides(boxes, Halves(4, -0.048, 0.048)));                       // another island count: refused
            Assert.Null(Islands.MatchSides(boxes, Halves(3, -0.030, 0.030)));                       // another mesh (centers moved)
            boxes.Add(B(0.0, -0.012, -0.012, 0.001));                                              // an island on the centerline
            Assert.Null(Islands.MatchSides(boxes, Halves(0, -0.048, 0.048)));
            // the islands of one side become one half: shown while a station of THAT side shows the part
            var s = new Sheet();
            var part = new PartRule { Name = "Ter2", Mode = "shown_when", DefaultHidden = true,
                Split = new PartSplit { By = "side", Lods = { Halves(3, -0.048, 0.048) } } };
            part.ShownWhen.Add(new PartCond { Station = "W1S26", Group = "*" });
            part.ShownWhen.Add(new PartCond { Station = "W1S29", Group = "*" });
            s.Parts.Add(part);
            var def = new LoadoutDef();
            var loaded = new Dictionary<string, PartPick> { ["W1S26"] = new PartPick { Option = "1.26:usn_mk-82" } };
            Assert.Equal(new[] { "L" }, SplitRules.Shown(s, def, null, loaded)["Ter2"]);
            loaded["W1S29"] = new PartPick { Option = "1.29:usn_mk-82" };
            Assert.Equal(new[] { "L", "R" }, SplitRules.Shown(s, def, null, loaded)["Ter2"].OrderBy(x => x));
        }

        [Fact] public void A_side_split_without_two_halves_is_not_read_as_a_station_split()
        {
            var o = Json.Parse("{\"by\": \"side\", \"mesh\": \"Ter\", \"lods\": [{\"lod\": 0, \"mesh\": \"Ter\", \"islands\": [{\"station\": \"W1S18\", \"centre\": [0,0,0], \"size\": [0,0,0]}]}]}");
            Assert.Null(PartSplit.Parse(o));
            var ok = PartSplit.Parse(Json.Parse("{\"by\": \"side\", \"mesh\": \"Ter\", \"lods\": [{\"lod\": 0, \"mesh\": \"Ter\", \"halves\": [" +
                "{\"side\": \"L\", \"stations\": [\"W1S18\"], \"centre\": [-0.03,0,0], \"size\": [0,0,0], \"triangles\": 1, \"pieces\": 10}," +
                "{\"side\": \"R\", \"stations\": [\"W1S21\"], \"centre\": [0.03,0,0], \"size\": [0,0,0], \"triangles\": 1, \"pieces\": 10}]}]}"));
            Assert.True(ok.BySide);
            Assert.Equal(new[] { "L", "R" }, ok.Lods[0].Islands.Select(i => i.Key()));
            Assert.Equal(new[] { "W1S18" }, ok.Lods[0].Islands[0].Stations);
        }

        static LoadoutDef Def(Sheet s, string basePreset, params (string Station, string Option)[] picks)
        {
            var e = new Editor(s) { Year = 2005, Mirror = false, EnforceNations = false };
            e.Clear();
            foreach (var (st, op) in picks) Assert.True(e.Pick(st, op).Ok, st + " " + op);
            var d = e.ToDef();
            d.BasePreset = basePreset;
            return d;
        }

        [Fact] public void Generated_av8b_racks_and_rails_show_only_on_their_own_wing()
        {
            foreach (var name in new[] { "usmc_av-8b+", "mm_av-8b_plus" })
            {
                var s = Gen(name);
                if (s == null) return;
                var ter2 = s.Parts.Single(p => p.Name == "Ter2");
                if (ter2.Split == null) return;                                      // sheets without side splits
                foreach (var n in new[] { "Ter", "Ter2", "Rail", "Rail2", "Rail_117_1", "Rail_117_2" })
                {
                    var p = s.Parts.Single(x => x.Name == n);
                    Assert.True(p.Split != null && p.Split.BySide, name + " " + n);
                    var h = p.Split.Find(0).Islands;
                    Assert.Equal(new[] { "L", "R" }, h.Select(i => i.Side));
                    Assert.True(h[0].Center[0] < 0 && h[1].Center[0] > 0);
                    Assert.All(h[0].Stations, st => Assert.NotEqual("R", s.Find(st).Side));
                    Assert.All(h[1].Stations, st => Assert.NotEqual("L", s.Find(st).Side));
                }
                // the user's photo: left mid pylon TER with Mk 82 on both shoulders, right mid pylon AIM-9 on its LAU-7 rail ->
                // the outer TER only on the left wing, the mid rail only on the right wing
                string op(string st, string store) => s.Find(st).Options.First(o => !o.IsEmpty && o.Id.Contains(store)).Id;
                LoadoutDef def;
                if (s.Revision >= 11)   // the TER positions are members of the pylon - two Mk 82 on the shoulders = x2
                {
                    var e2 = new Editor(s) { Year = 2005, Mirror = false };
                    Assert.True(e2.Pick("W1S25", Picking.Code("mk-82", "usn_mk-82", 2)).Ok);
                    Assert.True(e2.Pick("W1S4", op("W1S4", "1.4:usn_aim-9")).Ok);
                    def = e2.ToDef(); def.BasePreset = "Strike";
                }
                else def = Def(s, "Strike", ("W1S13", op("W1S13", "1.24:usn_mk-82")), ("W1S26", op("W1S26", "usn_mk-82")),
                               ("W1S4", op("W1S4", "1.4:usn_aim-9")));
                var plan = Plan.Build(s, def, 2005);
                // 2026-12-21 (FORMAT.md 3p): the two Mk 82 hang on the base game TER, so the mod's outer rack shows on neither wing
                Assert.True(!plan.SplitShown.ContainsKey("Ter2") || plan.SplitShown["Ter2"].Count == 0);
                Assert.Equal(new[] { "R" }, plan.SplitShown["Rail2"]);
                Assert.True(!plan.SplitShown.ContainsKey("Ter") || plan.SplitShown["Ter"].Count == 0);
                Assert.Contains("Ter2", plan.Hide);
                Assert.Contains("Ter", plan.Hide);
                // a stock loadout unchanged: left alone (looks like stock)
                var e = new Editor(s) { Year = 2005 };
                e.LoadPreset(s.FindPreset("Strike"));
                Assert.Empty(Plan.Build(s, e.ToDef(), 2005).SplitShown);
            }
        }

        [Fact] public void A_half_never_hides_a_part_its_rule_shows_without_a_store()
        {
            // the generator splits only mode shown_when / default hidden rules; a sheet that splits another rule shows both
            // halves whenever the part is visible without a holding shown_when condition (no half of a default-visible part vanishes)
            var s = new Sheet();
            var part = new PartRule { Name = "Pyl", Mode = "hidden_when", DefaultHidden = false,
                Split = new PartSplit { By = "side", Lods = { Halves(1, -0.048, 0.048) } } };
            part.Split.Lods[0].Islands[0].Stations = new List<string> { "L1" };
            part.Split.Lods[0].Islands[1].Stations = new List<string> { "R1" };
            part.ShownWhen.Add(new PartCond { Station = "L1", Group = "*" });
            part.ShownWhen.Add(new PartCond { Station = "R1", Group = "*" });
            part.HiddenWhen.Add(new PartCond { Station = "C1", Group = "*" });
            s.Parts.Add(part);
            var def = new LoadoutDef();
            var loaded = new Dictionary<string, PartPick> { ["L1"] = new PartPick { Option = "x" } };
            Assert.Equal(new[] { "L", "R" }, SplitRules.Shown(s, def, null, loaded)["Pyl"].OrderBy(x => x));
            Assert.Equal(new[] { "L", "R" }, SplitRules.Shown(s, def, null, new Dictionary<string, PartPick>())["Pyl"].OrderBy(x => x));
            Assert.Empty(SplitRules.Shown(s, def, null, new Dictionary<string, PartPick> { ["C1"] = new PartPick { Option = "y" } })["Pyl"]);
            part.Mode = "shown_when"; part.DefaultHidden = true; part.HiddenWhen.Clear();
            Assert.Equal(new[] { "L" }, SplitRules.Shown(s, def, null, loaded)["Pyl"]);
        }

        static IEnumerable<Sheet> GenAll()
        {
            string dir = Environment.GetEnvironmentVariable(TestEnv.Stations);
            if (string.IsNullOrEmpty(dir) || !Directory.Exists(dir)) yield break;
            foreach (var f in Directory.GetFiles(dir, "*.json").OrderBy(x => x, StringComparer.Ordinal))
                yield return Sheet.Parse(File.ReadAllText(f));
        }

        [Fact] public void Generated_side_split_parts_show_only_on_the_wing_of_the_store()
        {
            // every side-split part of every generated sheet - one store of a station that shows the part shows the
            // half of that station's wing only (a centerline station both halves), and every stock loadout as it is stays whole
            int parts = 0, sheets = 0, picks = 0, presets = 0;
            foreach (var s in GenAll())
            {
                var split = s.Parts.Where(p => p.Split != null && p.Split.BySide).ToList();
                if (split.Count == 0) continue;
                sheets++;
                var def = new LoadoutDef();
                def.Picks["__none__"] = "x";                                            // differs from every stock loadout
                foreach (var p in split)
                {
                    parts++;
                    var h = p.Split.Find(0).Islands;
                    Assert.Equal(new[] { "L", "R" }, h.Select(i => i.Side));
                    Assert.True(h[0].Center[0] < 0 && h[1].Center[0] > 0, s.Aircraft + " " + p.Name);
                    foreach (var half in h)
                        foreach (var sid in half.Stations)
                        {
                            var st = s.Find(sid);
                            Assert.True(st != null, s.Aircraft + " " + p.Name + " " + sid);
                            Assert.NotEqual(half.Side == "L" ? "R" : "L", st.Side);
                            var op = st.Options.FirstOrDefault(o => !o.IsEmpty && p.ShownWhen.Exists(c => c.Station == sid
                                && c.Holds(new Dictionary<string, PartPick> { [sid] = PartPick.Of(o) })));
                            if (op == null) continue;
                            var shown = SplitRules.Shown(s, def, null, new Dictionary<string, PartPick> { [sid] = PartPick.Of(op) })[p.Name];
                            var want = st.Side == "L" || st.Side == "R" ? new[] { st.Side } : new[] { "L", "R" };
                            if (p.Split.HasBeam) want = want.Concat(want.Select(x => x + PartSplit.Beam)).ToArray();   // a stock option hides no beam
                            Assert.True(want.OrderBy(x => x, StringComparer.Ordinal).SequenceEqual(shown.OrderBy(x => x, StringComparer.Ordinal)), s.Aircraft + " " + p.Name + " " + sid + " " + op.Id + ": " + string.Join(",", shown));
                            picks++;
                        }
                }
                foreach (var pr in s.Presets)
                {
                    var e = new Editor(s) { Year = pr.Date > 0 ? pr.Date : 2000 };
                    e.LoadPreset(pr);
                    var d = e.ToDef();
                    if (!Editor.SamePicks(s, d, pr)) continue;                          // a preset the editor cannot reproduce here
                    Assert.Empty(SplitRules.Shown(s, d, pr, new Dictionary<string, PartPick>()));
                    presets++;
                }
            }
            if (sheets == 0) return;                                                    // no generated sheets
            Assert.True(picks >= 2 * parts && presets >= sheets, parts + " parts, " + picks + " picks, " + presets + " presets");
        }

        [Fact] public void Generated_fa18d_left_composite_rack_mirrors_the_right_one()
        {
            foreach (var name in new[] { "usn_fa-18d", "usn_fa-18a+" })
            {
                var s = Gen(name);
                if (s == null) return;
                var l5 = s.Stations.FirstOrDefault(x => x.Id == "W1S9");
                if (l5 == null) return;                                              // sheets without side splits
                var row = s.Layout.Row.Select(r => r.Short + (r.Slots.Count > 0 ? "[" + string.Join("|", r.Slots.Select(x => s.Find(x).Short)) + "]" : ""));
                Assert.Equal("L6 L4[L5|L3] L2 L1 C R1 R2 R4[R3|R5] R6", string.Join(" ", row));
                Assert.Equal("W1S10", l5.Pair);
                Assert.Equal("W1S12", s.Find("W1S11").Pair);
                // every AIM-9 version of the right composite rack loads on the left one too, through its count table
                var e = new Editor(s) { Year = 2010, Mirror = true, EnforceNations = false };
                e.Clear();
                var r = e.Pick("W1S10", "@aim-9|usn_aim-9x|1");
                Assert.True(r.Ok, r.Message);
                Assert.True(e.Resolved(l5).Carries);                                  // Mirror: the left station takes it
                Assert.Equal("usn_aim-9x", e.Resolved(l5).Version);
                Assert.Equal("usn_aim-9x|AIM-9_l", e.Resolved(l5).Value);
                // both composite stations of one side together, as stock carries them on the right (AirToAir)
                Assert.True(e.Pick("W1S11", "@aim-9|usn_aim-9m|1").Ok);
                Assert.True(e.Resolved(l5).Carries && e.Resolved(s.Find("W1S11")).Carries);
                // the composite rack shows its own pylon parts on the left: pyl_aa_2_l + pyl_aa_1, not the BRU-55
                var plan = Plan.Build(s, e.ToDef(), 2010);
                Assert.DoesNotContain("pyl_aa_2_l", plan.Hide);
                Assert.DoesNotContain("pyl_aa_1", plan.Hide);
                Assert.Contains("BRU_55_Left", plan.Hide);
            }
        }
    }
}
