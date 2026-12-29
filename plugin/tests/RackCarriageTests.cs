using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using Alm.Core;
using Xunit;
using Xunit.Abstractions;

namespace Alm.Tests
{
    /// One station per pylon with store and count: the carriage (pylon / adapter / TER / MER) follows the count, the close-up count
    /// stepper follows the cross-out model, Mirror copies store and count. A first pick on a preset's stock rack resolves like
    /// choosing that count again, and the stepper and the carriage text name the rack of each count. A count entry's
    /// `over_max_kg` versions (pylon / rack weight limits from research) cannot be loaded at that count. Sheet-wide tests run
    /// with ALM2_STATIONS (the installed sheets) and return without it.
    public class RackCarriageTests
    {
        readonly ITestOutputHelper _o;
        public RackCarriageTests(ITestOutputHelper o) { _o = o; }
        static string Ent(int count, string carriage, string extra) =>
            "{\"count\":" + count + ",\"offered\":true,\"system\":1,\"station\":3,\"carriage\":\"" + carriage + "\"," + extra + "}";

        static string Fam(string fam, string stn, string side, string rail, string railOpt) =>
            "{\"family\":\"" + fam + "\",\"name\":\"" + fam.ToUpperInvariant() + "\",\"type\":\"bomb\",\"stepper\":true,\"default\":\"usn_" + fam + "\",\"cap\":3," +
            "\"versions\":[\"usn_" + fam + "\",\"usn_" + fam + "_snakeye\"],\"options\":[\"1." + stn + ":usn_" + fam + "|TER\"],\"counts\":[" +
            Ent(1, "pylon", "\"rack\":\"\",\"mount\":\"group\",\"group\":\"\",\"in_memory\":false,\"unit_positions\":[],\"ready\":[{\"store\":\"usn_" + fam + "\",\"value\":\"usn_" + fam + "\"}]," +
                "\"adapter\":{\"count\":1,\"offered\":true,\"system\":1,\"station\":3,\"carriage\":\"adapter\",\"rack\":\"\",\"mount\":\"group\",\"group\":\"GBU10\",\"in_memory\":false,\"when\":[\"" + rail + "\"]," +
                "\"ready\":[{\"store\":\"usn_" + fam + "\",\"value\":\"usn_" + fam + "|GBU10\"}]}").Replace("\"station\":3", "\"station\":" + stn) + "," +
            Ent(2, "TER", "\"rack\":\"TER\",\"rack_label\":\"TER\",\"mount\":\"group\",\"group\":\"\",\"source_group\":\"TER\",\"in_memory\":true,\"unit_positions\":[[0,-0.0077,0],[-0.0045,-0.0037,0]],\"unit_rotations\":[[0,0,0],[0,0,-45]]," +
                "\"clears\":[{\"station\":\"" + rail + "\",\"option\":\"" + railOpt + "\",\"family\":\"\",\"count\":0}]").Replace("\"station\":3", "\"station\":" + stn) + "," +
            Ent(3, "TER", "\"rack\":\"TER\",\"rack_label\":\"TER\",\"mount\":\"group\",\"group\":\"TER\",\"in_memory\":false,\"source\":\"stock\",\"option\":\"1." + stn + ":usn_" + fam + "|TER\"," +
                "\"stock_options\":[\"1." + stn + ":usn_" + fam + "|TER\"],\"ready\":[{\"store\":\"usn_" + fam + "\",\"value\":\"usn_" + fam + "|TER\"}],\"clears\":[{\"station\":\"" + rail + "\",\"option\":\"" + railOpt + "\",\"family\":\"\",\"count\":0}]").Replace("\"station\":3", "\"station\":" + stn) +
            "]}";

        static string Opt(string id, int stn, string value, int count, string rack, string family, int fcount) =>
            "{\"id\":\"" + id + "\",\"system\":1,\"station\":" + stn + ",\"value\":\"" + value + "\",\"group\":\"" + (value.Contains("|") ? value.Split('|')[1] : "") + "\",\"count\":" + count +
            ",\"kind\":\"weapon\",\"family\":\"" + family + "\",\"family_count\":" + fcount + ",\"rack\":\"" + rack + "\",\"variants\":[{\"from\":0,\"store\":\"" + value.Split('|')[0] + "\",\"mass_kg\":" + (240 * count) + "}]}";

        const string Empty = "{\"id\":\"empty\",\"system\":0,\"station\":0,\"value\":\"\",\"variants\":[]}";

        static string Pylon(string id, int order, string name, string side, string pair, int stn, string rail, string railOpt) =>
            "{\"id\":\"" + id + "\",\"order\":" + order + ",\"name\":\"" + name + "\",\"kind\":\"pylon\",\"side\":\"" + side + "\",\"pair\":\"" + pair + "\",\"members\":[{\"system\":1,\"station\":" + stn + "}]," +
            "\"options\":[" + Empty + "," + Opt("1." + stn + ":usn_mk-82|TER", stn, "usn_mk-82|TER", 3, "TER", "mk-82", 3) + "," + Opt("1." + stn + ":usn_mk-83|TER", stn, "usn_mk-83|TER", 3, "TER", "mk-83", 3) + "]," +
            "\"families\":[" + Fam("mk-82", stn.ToString(), side, rail, railOpt) + "," + Fam("mk-83", stn.ToString(), side, rail, railOpt).Replace("usn_mk-82", "usn_mk-83") + "]}";

        static string Rail(string id, int order, string name, string side, string pair, int stn) =>
            "{\"id\":\"" + id + "\",\"order\":" + order + ",\"name\":\"" + name + "\",\"kind\":\"pylon\",\"side\":\"" + side + "\",\"pair\":\"" + pair + "\",\"members\":[{\"system\":1,\"station\":" + stn + "}]," +
            "\"options\":[" + Empty + "," + Opt("1." + stn + ":usn_aim-9m", stn, "usn_aim-9m", 1, "", "aim-9", 1) + "],\"families\":[]}";

        /// A USAF-type F-4 inboard pair: pylon (count 1 direct with an adapter alternative, 2-3 TER that clear the rail) and its rail.
        static Sheet Phantom() => Sheet.Parse(
            "{\"format\":2,\"revision\":11,\"aircraft\":\"test_phantom\",\"unit_type\":\"Aircraft\",\"max_takeoff_weight_kg\":0,\"mass\":{\"empty_kg\":0,\"max_fuel_kg\":0}," +
            "\"stations\":[" + Rail("W1S10", 1, "Left 2", "L", "W1S11", 10) + "," + Pylon("W1S3", 2, "Left 1", "L", "W1S4", 3, "W1S10", "1.10:usn_aim-9m") + "," +
            Pylon("W1S4", 3, "Right 1", "R", "W1S3", 4, "W1S11", "1.11:usn_aim-9m") + "," + Rail("W1S11", 4, "Right 2", "R", "W1S10", 11) + "]," +
            "\"families\":[{\"id\":\"mk-82\",\"type\":\"bomb\",\"versions\":[{\"store\":\"usn_mk-82\",\"label\":\"MK-82\",\"unit_mass_kg\":240},{\"store\":\"usn_mk-82_snakeye\",\"label\":\"MK-82 SNAKEYE\",\"unit_mass_kg\":250}]}," +
            "{\"id\":\"mk-83\",\"type\":\"bomb\",\"versions\":[{\"store\":\"usn_mk-83\",\"label\":\"MK-83\",\"unit_mass_kg\":450}]}]," +
            "\"conflicts\":[],\"parts\":[" +
            "{\"name\":\"MAU-12\",\"mode\":\"shown_when\",\"default\":\"hidden\",\"shown_when\":[{\"station\":\"W1S3\",\"option\":\"\",\"group\":\"\"},{\"station\":\"W1S4\",\"option\":\"\",\"group\":\"\"}],\"hidden_when\":[]}," +
            "{\"name\":\"MAU-12_Adapter\",\"mode\":\"shown_when\",\"default\":\"hidden\",\"shown_when\":[{\"station\":\"W1S3\",\"option\":\"\",\"group\":\"GBU10\"},{\"station\":\"W1S3\",\"option\":\"\",\"group\":\"\",\"rack\":\"TER\"},{\"station\":\"W1S4\",\"option\":\"\",\"group\":\"GBU10\"}],\"hidden_when\":[]}]," +
            "\"presets\":[{\"name\":\"Strike\",\"nation\":\"\",\"date\":0,\"picks\":[{\"station\":\"W1S3\",\"option\":\"1.3:usn_mk-82|TER\"},{\"station\":\"W1S4\",\"option\":\"1.4:usn_mk-82|TER\"}],\"hide\":[\"MAU-12\"],\"sensors_to_remove\":\"\",\"extras\":[],\"other_systems\":[]}]}");

        static Editor Ed(Sheet s, bool mirror) => new Editor(s) { Year = 1985, EnforceNations = false, Mirror = mirror };

        [Fact] public void The_version_button_loads_one_store_on_the_pylon_and_the_stepper_goes_to_the_TER()
        {
            var s = Phantom(); var e = Ed(s, false);
            Assert.True(e.PickStore("W1S3", "mk-82", "usn_mk-82").Ok);
            // a new pick starts at the highest allowed count (x3 = the stock TER verbatim); the stepper goes down from there
            Assert.Equal("1.3:usn_mk-82|TER", e.Pick(s.Find("W1S3")));
            Assert.True(e.SetCount("W1S3", 1).Ok);
            var r = e.Resolved(s.Find("W1S3"));
            Assert.Equal(1, r.Count); Assert.Equal("pylon", r.Carriage); Assert.Equal("usn_mk-82", r.Value);
            var sp = CloseUp.Stepper(e, s.Find("W1S3"));
            Assert.NotNull(sp);
            Assert.Equal("on the pylon", sp.CarriageText);
            Assert.False(sp.Minus.Enabled); Assert.True(sp.Plus.Enabled); Assert.Equal(2, sp.Plus.To); Assert.Equal("TER", sp.Plus.Carriage);
            Assert.True(e.StepCount("W1S3", 1).Ok);
            Assert.Equal(2, e.Resolved(s.Find("W1S3")).Count); Assert.Equal("TER", e.Resolved(s.Find("W1S3")).Carriage);
            Assert.True(e.StepCount("W1S3", 1).Ok);
            Assert.Equal("1.3:usn_mk-82|TER", e.Pick(s.Find("W1S3")));                     // x3 is the stock TER verbatim
            Assert.False(e.StepCount("W1S3", 1).Ok);                                         // the most this pylon takes
            // the same family again (another version) keeps the count
            Assert.True(e.PickStore("W1S3", "mk-82", "usn_mk-82_snakeye").Ok);
            Assert.Equal(3, e.Resolved(s.Find("W1S3")).Count);
            Assert.Equal("usn_mk-82_snakeye", e.Resolved(s.Find("W1S3")).Version);
        }

        [Fact] public void One_store_type_per_rack()
        {
            var s = Phantom(); var e = Ed(s, false);
            Assert.True(e.PickStore("W1S3", "mk-82", "usn_mk-82").Ok);
            Assert.True(e.SetCount("W1S3", 2).Ok);
            // another family replaces the whole rack and starts again, at its highest allowed count
            Assert.True(e.PickStore("W1S3", "mk-83", "usn_mk-83").Ok);
            var r = e.Resolved(s.Find("W1S3"));
            Assert.Equal("mk-83", r.Fam.Family); Assert.Equal(s.Find("W1S3").FindFamily("mk-83").OfferedCounts.Max(), r.Count);
            // a pick is one family / one version / one count: a mixed rack cannot even be written
            Assert.False(Picking.TryParse("@mk-82|usn_mk-82|2|usn_mk-83", out _, out _, out _));
        }

        [Fact] public void A_single_store_moves_to_the_adapter_while_the_rails_are_loaded()
        {
            var s = Phantom(); var e = Ed(s, false);
            Assert.True(e.PickStore("W1S3", "mk-82", "usn_mk-82").Ok);
            Assert.True(e.SetCount("W1S3", 1).Ok);                                          // the pick starts at x3; one store here
            var plan = Plan.Build(s, e.ToDef(), 1985);
            Assert.Equal("usn_mk-82", plan.Sections["WeaponSystem1" + plan.Name]["Station3"]);
            Assert.DoesNotContain("MAU-12", plan.Hide); Assert.Contains("MAU-12_Adapter", plan.Hide);
            // the Sidewinder on the pylon's rail: no clear, the bomb goes onto the adapter
            Assert.Empty(e.SideClears(x => x.Pick("W1S10", "1.10:usn_aim-9m")));
            var res = e.Pick("W1S10", "1.10:usn_aim-9m");
            Assert.True(res.Ok); Assert.Empty(res.Cleared);
            Assert.Contains("adapter", res.Message);
            var r = e.Resolved(s.Find("W1S3"));
            Assert.True(r.OnAdapter); Assert.Equal("adapter", r.Carriage); Assert.Equal(1, r.Count);
            plan = Plan.Build(s, e.ToDef(), 1985);
            Assert.Equal("usn_mk-82|GBU10", plan.Sections["WeaponSystem1" + plan.Name]["Station3"]);
            Assert.Contains("MAU-12", plan.Hide); Assert.DoesNotContain("MAU-12_Adapter", plan.Hide);
            Assert.Equal("on the adapter", CloseUp.Stepper(e, s.Find("W1S3")).CarriageText);
            // rails empty again: back onto the pylon
            Assert.True(e.Pick("W1S10", "empty").Ok);
            Assert.False(e.Resolved(s.Find("W1S3")).OnAdapter);
            // rails first, then the bomb: straight onto the adapter
            var e2 = Ed(s, false);
            Assert.True(e2.Pick("W1S10", "1.10:usn_aim-9m").Ok);
            Assert.True(e2.PickStore("W1S3", "mk-82", "usn_mk-82").Ok);
            Assert.True(e2.SetCount("W1S3", 1).Ok);
            Assert.True(e2.Resolved(s.Find("W1S3")).OnAdapter);
            Assert.Equal("1.10:usn_aim-9m", e2.Pick(s.Find("W1S10")));
            // a saved loadout comes back with the carriage its picks give
            var d = e2.ToDef(); d.Picks["W1S3"] = Picking.Plain(d.Picks["W1S3"]);
            var e3 = Ed(s, false); e3.LoadDef(d);
            Assert.True(e3.Resolved(s.Find("W1S3")).OnAdapter);
        }

        [Fact] public void Stepper_plus_that_would_clear_a_rail_is_crossed_out_and_needs_a_double_click()
        {
            var s = Phantom(); var e = Ed(s, false);
            Assert.True(e.Pick("W1S10", "1.10:usn_aim-9m").Ok);
            Assert.True(e.PickStore("W1S3", "mk-82", "usn_mk-82").Ok);
            Assert.True(e.SetCount("W1S3", 1).Ok);                                          // on the adapter, clear of the rail
            Func<Editor, PickResult> plus = x => x.StepCount("W1S3", 1), minus = x => x.StepCount("W1S3", -1);
            Assert.Equal(new[] { "W1S10" }, e.PickBlockers(plus));                          // x2 = a TER: clears the Sidewinder
            Assert.Equal(new[] { "Left 2 (AIM-9M)" }, e.BlockerNames(e.PickBlockers(plus), r => "AIM-9M"));
            var clicks = new PickClicks();
            string key = CloseUp.Stepper(e, s.Find("W1S3")).Plus.Key;
            Assert.False(clicks.Picks(key, true, 10.0));                                     // single click: explains only
            Assert.Equal(1, e.Resolved(s.Find("W1S3")).Count);
            Assert.True(clicks.Picks(key, true, 10.3));                                      // double-click: applies
            var res = plus(e);
            Assert.True(res.Ok); Assert.Equal(new[] { "W1S10" }, res.Cleared);
            Assert.Equal(2, e.Resolved(s.Find("W1S3")).Count); Assert.Equal("empty", e.Pick(s.Find("W1S10")));
            Assert.Empty(e.PickBlockers(minus));                                             // "-" clears nothing
            Assert.True(minus(e).Ok);
            Assert.False(e.Resolved(s.Find("W1S3")).OnAdapter);                            // rail empty now: on the pylon
        }

        [Fact] public void Mirror_copies_store_and_count()
        {
            var s = Phantom(); var e = Ed(s, true);
            Assert.True(e.PickStore("W1S3", "mk-82", "usn_mk-82_snakeye").Ok);
            Assert.Equal(3, e.Resolved(s.Find("W1S4")).Count);                              // the mirror gets the highest count too
            Assert.True(e.SetCount("W1S3", 1).Ok);
            var m = e.Resolved(s.Find("W1S4"));
            Assert.Equal("usn_mk-82_snakeye", m.Version); Assert.Equal(1, m.Count);
            Assert.True(e.StepCount("W1S3", 1).Ok);
            Assert.Equal(2, e.Resolved(s.Find("W1S4")).Count);
            Assert.Equal("TER", e.Resolved(s.Find("W1S4")).Carriage);
            // the carriage is each side's own: a rail loaded on the left only puts only the left single on the adapter
            Assert.True(e.SetCount("W1S3", 1).Ok);
            var e2 = Ed(s, false); e2.Picks["W1S3"] = e.Picks["W1S3"]; e2.Picks["W1S4"] = e.Picks["W1S4"];
            Assert.True(e2.Pick("W1S10", "1.10:usn_aim-9m").Ok);
            Assert.True(e2.Resolved(s.Find("W1S3")).OnAdapter); Assert.False(e2.Resolved(s.Find("W1S4")).OnAdapter);
        }

        [Fact] public void A_stock_preset_stays_as_stock_has_it()
        {
            var s = Phantom(); var e = Ed(s, true);
            e.LoadPreset(s.FindPreset("Strike"));
            Assert.Equal("1.3:usn_mk-82|TER", e.Pick(s.Find("W1S3")));
            Assert.Equal(3, e.Resolved(s.Find("W1S3")).Count); Assert.Equal("TER", e.Resolved(s.Find("W1S3")).Carriage);
            Assert.True(Editor.SamePicks(s, e.ToDef(), s.FindPreset("Strike")));
        }

        // ------------------------------------------------------------------ generated sheets

        static Sheet Gen(string name)
        {
            string dir = Environment.GetEnvironmentVariable(TestEnv.Stations);
            string f = string.IsNullOrEmpty(dir) ? "" : Path.Combine(dir, name + ".json");
            if (!File.Exists(f)) return null;
            var s = Sheet.Parse(File.ReadAllText(f));
            return s.Revision >= 11 ? s : null;
        }

        /// Every sheet: each bomb family on a rack starts at its highest allowed count from the version button, the stepper walks up and down its
        /// count table, the hover preview of every step equals what the click clears, the carriage text is known, and the plan builds.
        [Fact] public void Generated_every_stepper_walks_its_counts_and_previews_match()
        {
            string dir = Environment.GetEnvironmentVariable(TestEnv.Stations);
            if (string.IsNullOrEmpty(dir) || !Directory.Exists(dir)) return;
            int stations = 0, steps = 0; var bad = new List<string>();
            foreach (var f in Directory.GetFiles(dir, "*.json").OrderBy(x => x, StringComparer.Ordinal))
            {
                var s = Sheet.Parse(File.ReadAllText(f));
                if (s.Revision < 11) return;
                foreach (var st in s.PylonStations)
                {
                    if (st.IsBay) continue;
                    var fam = st.Families.FirstOrDefault(x => x.Stepper && x.OfferedCounts.Count() > 1);
                    if (fam == null) continue;
                    stations++;
                    foreach (bool mirror in new[] { false, true })
                    {
                        var e = new Editor(s) { Year = Rules.NoYear, EnforceNations = false, Mirror = mirror };
                        string v = Picking.DefaultVersion(s, fam, Rules.NoYear);
                        if (!e.PickStore(st.Id, fam.Family, v).Ok) continue;
                        // the version button starts at the highest count allowed (nothing loaded beside it), then the
                        // stepper walks down and up again
                        int top = e.CountOptions(st, fam, v).Where(o => o.Why == null).Select(o => o.Count).DefaultIfEmpty(0).Max();
                        if (e.Resolved(st).Count != top) bad.Add(s.Aircraft + " " + st.Id + " first count " + e.Resolved(st).Count + " not " + top);
                        for (int by = -1; by <= 1; by += 2)
                            for (int k = 0; k < 8; k++)
                            {
                                Func<Editor, PickResult> act = x => x.StepCount(st.Id, by);
                                var before = new Dictionary<string, string>(e.Picks);
                                var preview = e.SideClears(act);
                                var res = act(e);
                                if (!res.Ok) break;
                                steps++;
                                var cleared = before.Where(kv => kv.Value != "empty" && !res.Targets.Contains(kv.Key) && Picking.Plain(e.Picks[kv.Key]) != Picking.Plain(kv.Value)).Select(kv => kv.Key);
                                if (!preview.OrderBy(x => x).SequenceEqual(cleared.OrderBy(x => x))) bad.Add(s.Aircraft + " " + st.Id + " preview");
                                var r = e.Resolved(st);
                                if (CloseUp.CarriageText(r.Carriage, r.RackLabel).Length == 0) bad.Add(s.Aircraft + " " + st.Id + " carriage");
                                var plan = Plan.Build(s, e.ToDef(), Rules.NoYear);
                                if (!plan.Ok) bad.Add(s.Aircraft + " " + st.Id + " plan " + string.Join(";", plan.Errors));
                            }
                    }
                }
            }
            Console.WriteLine("steppers: " + stations + " stations, " + steps + " steps, problems " + bad.Count);
            Assert.True(bad.Count == 0, string.Join("; ", bad.Take(12)));
        }

        [Fact] public void Generated_av8b_merged_ter_pylon_takes_one_to_three()
        {
            foreach (var name in new[] { "usmc_av-8b+", "mm_av-8b_plus" })
            {
                var s = Gen(name);
                if (s == null) return;
                // no square of its own for a TER position: every game station 18-29 is a member of its pylon
                foreach (int j in Enumerable.Range(18, 12))
                    Assert.Single(s.Stations, st => st.Members.Exists(m => m.System == 1 && m.Station == j));
                Assert.Null(s.Find("W1S18")); Assert.Null(s.Find("W1S26"));
                var inner = s.Find("W1S5");
                Assert.Contains(inner.Members, m => m.Station == 18); Assert.Contains(inner.Members, m => m.Station == 20);
                var e = new Editor(s) { Year = 2010, EnforceNations = false, Mirror = true };
                Assert.True(e.PickStore("W1S5", "mk-82", "usn_mk-82").Ok);
                Assert.Equal(3, e.Resolved(inner).Count);                                       // starts at the highest count
                Assert.True(e.SetCount("W1S5", 1).Ok);
                var r = e.Resolved(inner);
                Assert.Equal(1, r.Count); Assert.Equal("pylon", r.Carriage); Assert.Equal(5, r.GameStation);
                Assert.Contains("Ter", Plan.Build(s, e.ToDef(), 2010).Hide);                   // one bomb on the BRU-36: no TER
                Assert.Equal(new[] { 1, 2, 3 }, inner.FindFamily("mk-82").OfferedCounts);
                Assert.True(e.StepCount("W1S5", 1).Ok);
                r = e.Resolved(inner);
                Assert.Equal(2, r.Count); Assert.Equal("TER", r.Carriage);
                Assert.Equal(2, e.Resolved(s.Find("W1S6")).Count);                             // Mirror copies store and count
                Assert.True(e.StepCount("W1S5", 1).Ok);
                r = e.Resolved(inner);
                Assert.Equal(3, r.Count); Assert.Equal(3, r.Entry.UnitPositions.Count);
                var plan = Plan.Build(s, e.ToDef(), 2010);
                // 2026-12-21 (FORMAT.md 3p, Brikan: "replace with a ALM TER rack"): the count hangs on the base game TER on the pylon,
                // raised to it; the mod's own rack part stays hidden
                Assert.Equal("alm_rk_bru42a", r.Entry.Container);                                // 2026-12-22: ALM's BRU-42/A model in its place
                Assert.True(r.Entry.ContainerPlace != null && r.Entry.ContainerPlace[1] > 0);
                Assert.Contains("Ter", plan.Hide);
                Assert.Contains("alm_rk_bru42a", plan.Sections["WeaponSystem1" + plan.Name]["Station5"]);
                Assert.False(plan.Sections["WeaponSystem1" + plan.Name].ContainsKey("Station18"));   // ONE game station per pylon
                Assert.False(e.StepCount("W1S5", 1).Ok);
                // the stock Strike loadout: the TERs come back exactly as stock loads them
                e.LoadPreset(s.FindPreset("Strike"));
                Assert.Equal(3, e.Resolved(inner).Count); Assert.Equal("TER", e.Resolved(inner).Carriage);
                var stock = s.FindPreset("Strike");
                Assert.DoesNotContain("Ter", stock.Hide);                                       // the mod's loadout file shows its rack;
                Assert.Contains("Ter", Plan.Build(s, e.ToDef(), 2010).Hide);                     // read through ALM, the base game TER (3p)
            }
        }

        [Fact] public void Generated_usaf_f4_inboard_single_is_direct_and_moves_to_the_adapter_with_aim9s()
        {
            var s = Gen("usaf_f-4e");
            if (s == null) return;
            var e = new Editor(s) { Year = 1985, EnforceNations = false, Mirror = false };
            var inb = s.Find("W1S3");
            Assert.True(e.PickStore("W1S3", "mk-82", "usn_mk-82").Ok);
            Assert.True(e.SetCount("W1S3", 1).Ok);                                              // the pick starts at the highest count
            var r = e.Resolved(inb);
            Assert.Equal(1, r.Count); Assert.Equal("pylon", r.Carriage); Assert.False(r.OnAdapter);
            Assert.Equal("", r.Entry.Group); Assert.Empty(r.Entry.UnitPositions);                   // directly on the MAU-12
            var plan = Plan.Build(s, e.ToDef(), 1985);
            Assert.DoesNotContain("MAU-12", plan.Hide); Assert.Contains("MAU-12_Adapter", plan.Hide);
            var rail = s.Find("W1S10");
            string aim9 = rail.Options.First(o => !o.IsEmpty).Id;
            var res = e.Pick("W1S10", aim9);
            Assert.True(res.Ok); Assert.DoesNotContain("W1S3", res.Cleared);
            r = e.Resolved(inb);
            Assert.True(r.OnAdapter); Assert.Equal("GBU10", r.Entry.Group);
            plan = Plan.Build(s, e.ToDef(), 1985);
            Assert.DoesNotContain("MAU-12_Adapter", plan.Hide);
            Assert.Equal("usn_mk-82|GBU10", plan.Sections["WeaponSystem1" + plan.Name]["Station3"]);
            // the TER mounts as stock has it (no adapter flag on 2-3)
            Assert.True(e.StepCount("W1S3", 1).Ok);
            Assert.False(e.Resolved(inb).OnAdapter); Assert.Equal("TER", e.Resolved(inb).Carriage);
        }

        [Fact] public void Generated_usn_f4_single_bomb_goes_on_a_ter()
        {
            var s = Gen("usn_f-4j");
            if (s == null) return;
            var e = new Editor(s) { Year = 1985, EnforceNations = false, Mirror = false };
            var inb = s.Find("W1S3");
            Assert.True(e.PickStore("W1S3", "mk-82", "usn_mk-82").Ok);
            Assert.Equal(inb.FindFamily("mk-82").OfferedCounts.Max(), e.Resolved(inb).Count);   // the pick starts at the highest count
            Assert.True(e.SetCount("W1S3", 1).Ok);
            var r = e.Resolved(inb);
            Assert.Equal(1, r.Count);
            if (r.Carriage == "pylon")
            {
                // research (NATOPS armament chart): one store direct on the multiple weapons adapter, 2-3 on the TER
                Assert.Equal("", r.Rack);
                Assert.True(e.StepCount("W1S3", 1).Ok);
                Assert.Equal("TER", e.Resolved(inb).Carriage);
                Assert.True(e.StepCount("W1S3", -1).Ok);
                // the F-4J SAC (NAVAIR 00-110AF4-3, Aug 1973, p.8) gives Mk 83 = 2 on stations 1, 2, 8 and 9 (3 on station 5);
                // x3 is over the inboard station's charted capacity (heaviest 3 x M117A1 = 1,119 kg)
                Assert.Equal(new[] { 1, 2 }, inb.FindFamily("mk-83").OfferedCounts);
            }
            else
            {
                Assert.Equal("TER", r.Carriage); Assert.Equal("TER", r.Rack);
                Assert.Single(r.Entry.UnitPositions);
                Assert.True(r.Entry.UnitPositions[0][1] < -0.006);                                 // the TER's center (bottom) station
                Assert.DoesNotContain("TER_Rack_Left", Plan.Build(s, e.ToDef(), 1985).Hide);
            }
            Assert.Equal(new[] { 1, 2, 3 }, inb.FindFamily("mk-82").OfferedCounts);              // no MER on the inboard pylon
            // the stock StrikeLongRange single Mk 83 stays as stock loads it
            var p = s.FindPreset("StrikeLongRange");
            e.LoadPreset(p);
            Assert.Equal("1.3:usn_mk-83", e.Pick(inb));
        }

        // ------------------------------------------------------------------ a preset's stock TER and ALM's RPK-10 (Mirage 5 inner wing)

        static string Dir => TestEnv.Get(TestEnv.Stations);
        static bool HaveSheets => Dir.Length > 0 && Directory.Exists(Dir);
        const string Ter = "{\"id\":\"1.2:usn_ter_mk82_3|TER\",\"system\":1,\"station\":2,\"value\":\"usn_ter_mk82_3|TER\",\"group\":\"TER\",\"count\":1,\"kind\":\"rack\"," +
                           "\"variants\":[{\"from\":0,\"store\":\"usn_ter_mk82_3\",\"type\":\"container\",\"kind\":\"rack\",\"round\":\"usn_mk-82\",\"rounds\":3,\"mass_kg\":773}]," +
                           "\"family\":\"mk-82\",\"family_count\":3,\"rack\":\"TER\",\"rack_label\":\"TER\"}";

        static string Rpk(int n, string atts, string extra) =>
            "{\"count\":" + n + ",\"offered\":true,\"system\":1,\"station\":2,\"rack\":\"other\",\"rack_label\":\"RPK-10\",\"mount\":\"container\",\"group\":\"\"," +
            "\"source_group\":\"\",\"container\":\"alm_rk_rpk\",\"attachments\":" + atts + ",\"rack_mass_kg\":100,\"source\":\"alm_rack\",\"carriage\":\"rack\"" + extra + "}";

        /// The Mirage 5 inner wing in small: the stock TER x3 (Default preset), the count table x1 on the pylon, x2-x4 on the RPK-10
        /// (x3OnTer: the count table's x3 is the stock TER itself).
        static Sheet Mirage(bool x3OnTer = false) => Sheet.Parse(
            "{\"format\":2,\"revision\":11,\"aircraft\":\"test_mirage5\",\"unit_type\":\"Aircraft\",\"max_takeoff_weight_kg\":0,\"mass\":{\"empty_kg\":7000,\"max_fuel_kg\":2300}," +
            "\"stations\":[{\"id\":\"W1S2\",\"order\":1,\"name\":\"Left 2\",\"kind\":\"pylon\",\"side\":\"L\",\"pair\":\"\",\"members\":[{\"system\":1,\"station\":2}],\"options\":[" + Empty + "," + Ter + "]," +
            "\"families\":[{\"family\":\"mk-82\",\"name\":\"MK-82\",\"type\":\"bomb\",\"stepper\":true,\"default\":\"usn_mk-82\",\"cap\":4,\"versions\":[\"usn_mk-82\",\"usn_mk-82_snakeye\"],\"options\":[\"1.2:usn_ter_mk82_3|TER\"],\"counts\":[" +
            "{\"count\":1,\"offered\":true,\"system\":1,\"station\":2,\"rack\":\"\",\"rack_label\":\"\",\"mount\":\"group\",\"group\":\"\",\"container\":\"\",\"attachments\":[],\"carriage\":\"pylon\",\"source\":\"station_point\"}," +
            Rpk(2, "[2,3]", ",\"in_memory\":true") + "," +
            (x3OnTer ? "{\"count\":3,\"offered\":true,\"system\":1,\"station\":2,\"rack\":\"TER\",\"rack_label\":\"TER\",\"mount\":\"container\",\"group\":\"TER\",\"container\":\"usn_ter_mk82_3\",\"attachments\":[1,2,3],\"carriage\":\"TER\",\"source\":\"stock\",\"option\":\"1.2:usn_ter_mk82_3|TER\",\"in_memory\":false,\"ready\":[{\"store\":\"usn_mk-82\",\"value\":\"usn_ter_mk82_3|TER\"}]}"
                     : Rpk(3, "[1,3,4]", ",\"in_memory\":true,\"stock_options\":[\"1.2:usn_ter_mk82_3|TER\"]")) + "," +
            Rpk(4, "[1,2,3,4]", ",\"in_memory\":false,\"ready\":[{\"store\":\"usn_mk-82\",\"value\":\"alm_rk_rpk\"}]") +
            "]}]}]," +
            "\"families\":[{\"id\":\"mk-82\",\"type\":\"bomb\",\"versions\":[{\"store\":\"usn_mk-82\",\"label\":\"MK-82\",\"unit_mass_kg\":241},{\"store\":\"usn_mk-82_snakeye\",\"label\":\"MK-82 SNAKEYE\",\"unit_mass_kg\":250}]}]," +
            "\"conflicts\":[],\"parts\":[],\"presets\":[{\"name\":\"Default\",\"nation\":\"\",\"date\":0,\"picks\":[{\"station\":\"W1S2\",\"option\":\"1.2:usn_ter_mk82_3|TER\"}],\"hide\":[]}," +
            "{\"name\":\"Strike\",\"nation\":\"\",\"date\":0,\"picks\":[{\"station\":\"W1S2\",\"option\":\"1.2:usn_ter_mk82_3|TER\"}],\"hide\":[]}," +
            "{\"name\":\"Empty\",\"nation\":\"\",\"date\":0,\"picks\":[],\"hide\":[]}]}");

        static string Drawn(Editor e, string sid)
        {
            var r = e.Resolved(e.Sheet.Find(sid));
            return "x" + r.Count + " " + r.Value + " (" + CloseUp.CarriageText(r.Carriage, r.RackLabel) + ")";
        }

        [Fact] public void First_pick_on_a_preset_TER_loads_the_RPK_like_a_count_change()
        {
            var s = Mirage();
            var e = new Editor(s) { Year = 1990, EnforceNations = false };
            e.LoadPreset(e.VisiblePresets().First(p => p.Name == "Default"));
            Assert.Equal("x3 usn_ter_mk82_3|TER (TER)", Drawn(e, "W1S2"));                 // the preset itself stays stock
            Assert.True(e.PickStore("W1S2", "mk-82", "usn_mk-82").Ok);
            string first = Drawn(e, "W1S2");
            Assert.Equal("x3 alm3_alm_rk_rpk_a134_usn_mk-82 (RPK-10)", first);                // the first pick: the RPK-10, as the count table has it
            Assert.True(e.SetCount("W1S2", 2).Ok);
            Assert.True(e.SetCount("W1S2", 3).Ok);
            Assert.Equal(first, Drawn(e, "W1S2"));                                             // choosing x3 again: the same rack
            Assert.True(e.PickStore("W1S2", "mk-82", "usn_mk-82").Ok);
            Assert.Equal(first, Drawn(e, "W1S2"));                                             // a second click changes nothing
        }

        [Fact] public void A_stock_option_the_count_table_keeps_is_left_alone()
        {
            var s = Mirage(x3OnTer: true);
            var e = new Editor(s) { Year = 1990, EnforceNations = false };
            e.LoadPreset(e.VisiblePresets().First(p => p.Name == "Default"));
            Assert.Null(e.AlmRackRepick(s.Find("W1S2"), s.Find("W1S2").FindFamily("mk-82"), "usn_mk-82", e.Resolved(s.Find("W1S2"))));
            Assert.True(e.PickStore("W1S2", "mk-82", "usn_mk-82").Ok);
            Assert.Equal("1.2:usn_ter_mk82_3|TER", e.Pick(s.Find("W1S2")));                   // x3 is the stock TER in the count table too
        }

        [Fact] public void Stepper_buttons_name_the_rack_of_the_count_they_go_to()
        {
            var s = Mirage(); var st = s.Find("W1S2");
            var e = new Editor(s) { Year = 1990, EnforceNations = false };
            e.LoadPreset(e.VisiblePresets().First(p => p.Name == "Default"));
            var sp = CloseUp.Stepper(e, st);                                                   // on the stock TER x3
            Assert.Equal("TER", sp.CarriageText);
            Assert.Equal("RPK-10", CloseUp.CarriageText(sp.Plus.Carriage, sp.Plus.RackLabel));  // x4: the RPK-10, not "TER"
            Assert.Equal("RPK-10", CloseUp.CarriageText(sp.Minus.Carriage, sp.Minus.RackLabel));
            Assert.True(e.SetCount("W1S2", 1).Ok);
            sp = CloseUp.Stepper(e, st);
            Assert.Equal("on the pylon", sp.CarriageText);
            Assert.Equal("RPK-10", CloseUp.CarriageText(sp.Plus.Carriage, sp.Plus.RackLabel)); // the rack's name, not "rack"
        }

        [Fact] public void Carriage_text_names_ALM_MER_racks()
        {
            Assert.Equal("MER-5E", CloseUp.CarriageText("MER", "MER-5E"));
            Assert.Equal("BRU-3A/A", CloseUp.CarriageText("MER", "BRU-3A/A"));
            Assert.Equal("MER", CloseUp.CarriageText("MER", "MER"));
            Assert.Equal("MER", CloseUp.CarriageText("MER", ""));
            Assert.Equal("TER", CloseUp.CarriageText("TER", "TER"));
            Assert.Equal("RPK-10", CloseUp.CarriageText("rack", "RPK-10"));
            Assert.Equal("on the pylon", CloseUp.CarriageText("pylon", "RPK-10"));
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

        /// Re-selecting the current count from another one; null when the station offers no other allowed count.
        static string Reselect(Editor e, Station st)
        {
            var cur = e.Resolved(st);
            if (cur.Fam == null) return null;
            var other = e.CountOptions(st, cur.Fam, cur.Version).Where(o => o.Why == null && o.Count != cur.Count).Select(o => o.Count).ToList();
            if (other.Count == 0) return null;
            int n = cur.Count;
            if (!e.SetCount(st.Id, other[0]).Ok || !e.SetCount(st.Id, n).Ok) return "refused";
            return Drawn(e, st.Id);
        }

        [Fact] public void Every_first_pick_resolves_like_choosing_its_count_again()
        {
            if (!HaveSheets) return;
            int picks = 0, compared = 0, sheets = 0, alm = 0; var bad = new List<string>();
            foreach (var (ac, sh) in AllSheets())
            {
                sheets++;
                foreach (var st in sh.PylonStations)
                    foreach (var f in st.Families)
                    {
                        if (!f.OfferedCounts.Any()) continue;
                        foreach (var v in f.Versions)
                        {
                            var e = new Editor(sh) { Year = Rules.NoYear, EnforceNations = false, Mirror = false };
                            if (!e.PickStore(st.Id, f.Family, v).Ok || !e.Resolved(st).Carries) continue;
                            picks++;
                            string first = Drawn(e, st.Id);
                            string again = Reselect(e, st);
                            if (again == null) continue;
                            compared++;
                            if (first.Contains(" alm")) alm++;
                            if (again != first) bad.Add(ac + " " + st.Id + " " + v + ": " + first + " / again " + again);
                        }
                    }
            }
            _o.WriteLine(sheets + " sheets, " + picks + " first picks, " + compared + " re-selected (" + alm + " on ALM containers), " + bad.Count + " differ");
            foreach (var b in bad.Take(25)) _o.WriteLine(b);
            Assert.Empty(bad);
        }

        [Fact] public void A_preset_rack_under_an_ALM_rack_count_switches_on_the_first_pick()
        {
            if (!HaveSheets) return;
            int cases = 0; var acs = new SortedSet<string>(); var bad = new List<string>();
            foreach (var (ac, sh) in AllSheets())
            {
                var probe = new Editor(sh) { Year = Rules.NoYear, EnforceNations = false, Mirror = false };
                foreach (var p in probe.VisiblePresets())
                {
                    var e0 = new Editor(sh) { Year = Rules.NoYear, EnforceNations = false, Mirror = false };
                    e0.LoadPreset(p);
                    foreach (var st in sh.PylonStations)
                    {
                        var cur = e0.Resolved(st);
                        if (cur.Stock == null || cur.Fam == null || !cur.Carries) continue;
                        var o = e0.CountOptions(st, cur.Fam, cur.Version).Find(x => x.Count == cur.Count && x.Why == null);
                        if (o == null || !Editor.IsAlmRack(o.Fam.Entry(cur.Count))) continue;
                        var e = new Editor(sh) { Year = Rules.NoYear, EnforceNations = false, Mirror = false };
                        e.LoadPreset(p);
                        if (!e.PickStore(st.Id, cur.Fam.Family, cur.Version).Ok) { bad.Add(ac + " " + p.Name + " " + st.Id + ": pick refused"); continue; }
                        string first = Drawn(e, st.Id);
                        string again = Reselect(e, st) ?? first;
                        cases++; acs.Add(ac);
                        if (!first.Contains(" alm")) bad.Add(ac + " " + p.Name + " " + st.Id + ": first pick stays " + first);
                        else if (again != first) bad.Add(ac + " " + p.Name + " " + st.Id + ": " + first + " / again " + again);
                    }
                }
            }
            _o.WriteLine(cases + " preset stations on " + acs.Count + " aircraft: " + string.Join(", ", acs));
            foreach (var b in bad.Take(25)) _o.WriteLine(b);
            Assert.Empty(bad);
            Assert.True(cases > 0);
        }

        // ------------------------------------------------------------------ pylon / rack weight limits (over_max_kg)

        static Sheet OverMaxSheet() => Sheet.Parse(
            "{\"format\":2,\"revision\":11,\"aircraft\":\"test_rack\",\"unit_type\":\"Aircraft\",\"max_takeoff_weight_kg\":0,\"mass\":{\"empty_kg\":0,\"max_fuel_kg\":0}," +
            "\"stations\":[{\"id\":\"W1S1\",\"order\":1,\"name\":\"Left 1\",\"kind\":\"pylon\",\"side\":\"L\",\"pair\":\"\",\"members\":[{\"system\":1,\"station\":1}]," +
            "\"options\":[" + Empty + ",{\"id\":\"1.1:usn_mk-82\",\"system\":1,\"station\":1,\"value\":\"usn_mk-82\",\"group\":\"\",\"count\":1,\"kind\":\"weapon\",\"family\":\"mk-82\",\"family_count\":1,\"rack\":\"\",\"variants\":[{\"from\":0,\"store\":\"usn_mk-82\",\"mass_kg\":241}]}]," +
            "\"families\":[{\"family\":\"mk-82\",\"name\":\"MK-82\",\"type\":\"bomb\",\"stepper\":true,\"default\":\"usn_mk-82\",\"cap\":3,\"versions\":[\"usn_mk-82\",\"usn_mk-82_air\"],\"options\":[\"1.1:usn_mk-82\"],\"counts\":[" +
            "{\"count\":1,\"offered\":true,\"system\":1,\"station\":1,\"carriage\":\"pylon\",\"rack\":\"\",\"mount\":\"group\",\"group\":\"\",\"in_memory\":false,\"unit_positions\":[],\"source\":\"stock\",\"option\":\"1.1:usn_mk-82\",\"ready\":[{\"store\":\"usn_mk-82\",\"value\":\"usn_mk-82\"},{\"store\":\"usn_mk-82_air\",\"value\":\"usn_mk-82_air\"}]}," +
            "{\"count\":2,\"offered\":true,\"system\":1,\"station\":1,\"carriage\":\"TER\",\"rack\":\"TER\",\"rack_label\":\"TER\",\"mount\":\"group\",\"group\":\"\",\"in_memory\":true,\"unit_positions\":[[0,-0.0077,0],[-0.0045,-0.0037,0]],\"unit_rotations\":[[0,0,0],[0,0,-45]],\"source\":\"derived\"}," +
            "{\"count\":3,\"offered\":true,\"system\":1,\"station\":1,\"carriage\":\"TER\",\"rack\":\"TER\",\"rack_label\":\"TER\",\"mount\":\"group\",\"group\":\"\",\"in_memory\":true,\"unit_positions\":[[0,-0.0077,0],[-0.0045,-0.0037,0],[0.0045,-0.0037,0]],\"unit_rotations\":[[0,0,0],[0,0,-45],[0,0,45]],\"source\":\"derived\",\"over_max_kg\":[\"usn_mk-82_air\"]}]}]}]," +
            "\"families\":[{\"id\":\"mk-82\",\"type\":\"bomb\",\"versions\":[{\"store\":\"usn_mk-82\",\"label\":\"MK-82\",\"unit_mass_kg\":241},{\"store\":\"usn_mk-82_air\",\"label\":\"MK-82 AIR\",\"unit_mass_kg\":340}]}]," +
            "\"conflicts\":[],\"parts\":[],\"presets\":[]}");

        static Editor EdIn1990(Sheet s) => new Editor(s) { Year = 1990, EnforceNations = false, Mirror = false };

        [Fact] public void A_version_over_the_pylon_limit_cannot_be_loaded_at_that_count()
        {
            var s = OverMaxSheet(); var e = EdIn1990(s);
            Assert.Equal(new List<string> { "usn_mk-82_air" }, s.Find("W1S1").FindFamily("mk-82").Entry(3).OverMaxKg);
            Assert.True(e.PickStore("W1S1", "mk-82", "usn_mk-82_air").Ok);
            Assert.Equal(2, e.Resolved(s.Find("W1S1")).Count);                               // the most AIR that fits (x3 is over the limit)
            var r = e.StepCount("W1S1", 1);                                                   // x3 AIR is over the limit
            Assert.False(r.Ok);
            Assert.Contains("weight limit", r.Message);
            Assert.Contains("MK-82 AIR", r.Message);
            Assert.Equal(2, e.Resolved(s.Find("W1S1")).Count);
            Assert.True(e.SetVersion("W1S1", "usn_mk-82").Ok);
            Assert.True(e.StepCount("W1S1", 1).Ok);                                          // x3 of the lighter version
            Assert.Equal(3, e.Resolved(s.Find("W1S1")).Count);
            Assert.False(e.SetVersion("W1S1", "usn_mk-82_air").Ok);                           // and back to AIR at x3: refused
            Assert.Equal("usn_mk-82", e.Resolved(s.Find("W1S1")).Version);
        }

        [Fact] public void Entries_without_the_field_accept_every_version()
        {
            var f = OverMaxSheet().Find("W1S1").FindFamily("mk-82");
            Assert.Empty(f.Entry(2).OverMaxKg);
            Assert.False(f.Entry(2).TooHeavy("usn_mk-82_air"));
            Assert.True(f.Entry(3).TooHeavy("USN_MK-82_AIR"));
        }

        /// Every generated sheet: each entry's over_max_kg versions are refused at that count and at least one version fits.
        [Fact] public void Generated_over_max_kg_versions_are_refused()
        {
            string dir = Environment.GetEnvironmentVariable(TestEnv.Stations);
            if (string.IsNullOrEmpty(dir) || !Directory.Exists(dir)) return;
            int n = 0; var bad = new List<string>();
            foreach (var file in Directory.GetFiles(dir, "*.json").OrderBy(x => x, StringComparer.Ordinal))
            {
                var s = Sheet.Parse(File.ReadAllText(file));
                if (s.Revision < 11) return;
                foreach (var st in s.Stations)
                    foreach (var f in st.Families)
                        foreach (var c in f.Counts.Where(c => c.Offered && c.OverMaxKg.Count > 0))
                        {
                            n++;
                            foreach (var v in c.OverMaxKg)
                                if (Picking.Resolve(s, st, Picking.Code(f.Family, v, c.Count), Rules.NoYear).Why == null) bad.Add(s.Aircraft + " " + st.Id + " " + v + " x" + c.Count);
                            if (!f.Versions.Any(v => !c.TooHeavy(v))) bad.Add(s.Aircraft + " " + st.Id + " " + f.Family + " x" + c.Count + ": no version fits");
                        }
            }
            Assert.True(bad.Count == 0, string.Join("; ", bad.Take(10)));
        }
    }
}
