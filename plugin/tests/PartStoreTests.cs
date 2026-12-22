using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Runtime.CompilerServices;
using System.Text.RegularExpressions;
using Alm.Core;
using Xunit;
using Xunit.Abstractions;

namespace Alm.Tests
{
    /// Part stores: sub-models of a weapon station that are picked like stores - the EA-6B's AN/ALQ-99 pods, the MD 500's MAD
    /// bird, the Su-27 family / J-11 wingtip ECM pods and the EA-18G wing pods (two half options that share one sensor), the F/A-18
    /// targeting pods, the Alouette III's MAD - and launchers or adapters that come with their store (the Ko-45's AKU-58, the
    /// MiG-23 / MiG-27 `wp_ua` adapter with its tank). A sensor in a pod that is no part store follows the pod (`part_sensors`).
    /// A sheet that replaces an earlier layout names its stations hash (`brought_over_from`), and loadouts saved for that layout
    /// are brought over. The sheets are read from ALM2_STATIONS; without them, or when they have no part stores, the tests return.
    public class PartStoreTests
    {
        readonly ITestOutputHelper _o;
        public PartStoreTests(ITestOutputHelper o) { _o = o; }

        // ------------------------------------------------------------------ EA-6B pods, MD 500 MAD, Ko-45 launchers

        static string Dir => TestEnv.Get(TestEnv.Stations);
        static bool HaveEa6bSheet => Dir.Length > 0 && File.Exists(Path.Combine(Dir, "usn_ea-6b.json"));
        static string Here([CallerFilePath] string f = "") => Path.GetDirectoryName(f) ?? ".";
        static string Plugin(string rel) => File.ReadAllText(Path.Combine(Here(), "..", rel));
        static Sheet Load(string a) => Sheet.Parse(File.ReadAllText(Path.Combine(Dir, a + ".json")));
        const string L = "part:ALQ-99_Pod_L", C = "part:ALQ-99_Pod_C", R = "part:ALQ-99_Pod_R", Harm = "1.5:usn_agm-88a|AGM88";

        static (Plan Plan, Editor Ed) Custom(Sheet sh, string basePreset, params (string St, string Pick)[] picks)
        {
            var e = new Editor(sh) { Mirror = false }; e.StartEmpty(); e.BasePreset = basePreset;
            foreach (var (st, pick) in picks) { var r = e.Pick(st, pick); Assert.True(r.Ok, st + " " + pick + ": " + r.Message); }
            var def = e.ToDef("t");
            var plan = Plan.Build(sh, def, Rules.NoYear);
            Assert.Empty(plan.Errors);
            return (plan, e);
        }
        static string Sensors(Plan p) => p.Keys.Where(k => k.Key.EndsWith("_SensorsToRemove", StringComparison.Ordinal)).Select(k => k.Value).FirstOrDefault() ?? "(no key)";
        static string Mass(Plan p) => p.Sections.Values.Where(d => d.ContainsKey("AdditionalMass")).Select(d => d["AdditionalMass"]).DefaultIfEmpty("(no key)").Aggregate((a, b) => a + "+" + b);
        static List<string> SectionLines(Plan p) => p.Sections.SelectMany(s => s.Value.Where(kv => kv.Key.StartsWith("Station", StringComparison.Ordinal)).Select(kv => s.Key + ": " + kv.Key + "=" + kv.Value)).OrderBy(x => x, StringComparer.Ordinal).ToList();
        string Show(string what, Plan p)
        {
            string t = what + ": hide [" + string.Join(", ", p.Hide) + "]; SensorsToRemove " + Sensors(p) + "; AdditionalMass " + Mass(p) + "; " + string.Join(" | ", SectionLines(p));
            _o.WriteLine(t); return t;
        }

        [Fact]
        public void The_four_sheets_parse_and_a_part_option_is_a_real_pick()
        {
            if (!HaveEa6bSheet) { _o.WriteLine("not checked: ALM2_STATIONS not set"); return; }
            foreach (var a in new[] { "usn_ea-6b", "spa_md500", "wp_taifun", "wp_taifun_ew" }) { var s = Load(a); Assert.True(s.Problems.Count == 0, a + ": " + string.Join("; ", s.Problems.Take(3))); }
            var sh = Load("usn_ea-6b");
            Assert.NotNull(sh.PartStores); Assert.Equal(new[] { 5, 6, 7 }, sh.PartStores.Sensors.ToArray()); Assert.Equal(1, sh.PartStores.MassSystem);
            var op = sh.Find("W1S1").Find(L);
            Assert.False(op.IsEmpty); Assert.Equal("", op.Value); Assert.Equal("AN/ALQ-99", op.Part.Label); Assert.Equal(435, op.Part.MassKg); Assert.Equal(R, op.Part.Mirror);
            var r = Picking.Resolve(sh, sh.Find("W1S1"), L, Rules.NoYear, "x", true);
            Assert.False(r.IsEmpty); Assert.True(r.Carries); Assert.Null(r.Why); Assert.Same(op, r.PartStore); Assert.Equal("", r.Value); Assert.Equal(0, r.MassKg); Assert.Equal("", r.Carriage);
            Assert.Null(Rules.InstalledReason(op, Rules.NoYear));
            Assert.Null(Load("wp_taifun").PartStores);                               // launchers only: no part stores
            Assert.True(new Option { Id = "empty" }.IsEmpty); Assert.True(new Option { Id = "x", Value = "" }.IsEmpty);   // any other option: empty by the id "empty" or an empty value
        }

        [Fact]
        public void EA6B_the_pods_come_and_go_with_the_picks()
        {
            if (!HaveEa6bSheet) { _o.WriteLine("not checked: ALM2_STATIONS not set"); return; }
            var sh = Load("usn_ea-6b");
            var none = Custom(sh, "Default");
            Show("no pods", none.Plan);
            Assert.Equal("5,6,7", Sensors(none.Plan)); Assert.Equal("(no key)", Mass(none.Plan));
            foreach (var pod in new[] { "ALQ-99_Pod_L", "ALQ-99_Pod_C", "ALQ-99_Pod_R" }) Assert.Contains(pod, none.Plan.Hide);
            Assert.Empty(SectionLines(none.Plan));

            var two = Custom(sh, "Default", ("W1S1", L), ("W1S3", C), ("W1S5", Harm));
            Show("pods L and C, HARM on R2", two.Plan);
            Assert.Contains("ALQ-99_Pod_R", two.Plan.Hide); Assert.DoesNotContain("ALQ-99_Pod_L", two.Plan.Hide); Assert.DoesNotContain("ALQ-99_Pod_C", two.Plan.Hide);
            Assert.Equal(string.Join(",", sh.Find("W1S5").Find(R).Part.Sensors), Sensors(two.Plan)); Assert.Equal("870", Mass(two.Plan));
            Assert.Single(SectionLines(two.Plan)); Assert.EndsWith("Station5=usn_agm-88a|AGM88", SectionLines(two.Plan)[0]);   // no line for the pods' stations
            double with = two.Ed.Weigh().StoresKg, without = Custom(sh, "Default", ("W1S5", Harm)).Ed.Weigh().StoresKg;
            Assert.Equal(870, with - without, 6);                                    // the readout counts what the plan writes, once

            var stock = sh.FindPreset("Default");
            var def = Custom(sh, "Default", stock.Picks.Where(kv => kv.Value != "empty").Select(kv => (kv.Key, kv.Value)).ToArray());
            Show("the stock Default picks", def.Plan);
            Assert.Equal(stock.Hide.OrderBy(x => x), def.Plan.Hide.OrderBy(x => x));
            Assert.Equal(stock.SensorsToRemove.Length == 0 ? "(no key)" : stock.SensorsToRemove, Sensors(def.Plan));
            Assert.Equal(stock.Extras.Where(x => x.Key == "AdditionalMass").Select(x => x.Value).DefaultIfEmpty("(no key)").First(), Mass(def.Plan));
        }

        [Fact]
        public void Every_stock_preset_of_the_four_sheets_is_reproduced_and_equals_itself()
        {
            if (!HaveEa6bSheet) { _o.WriteLine("not checked: ALM2_STATIONS not set"); return; }
            int n = 0;
            foreach (var a in new[] { "usn_ea-6b", "spa_md500", "wp_taifun", "wp_taifun_ew" })
            {
                var sh = Load(a);
                foreach (var p in sh.Presets)
                {
                    var e = new Editor(sh) { Mirror = false }; e.StartEmpty(); e.BasePreset = p.Key;
                    foreach (var kv in p.Picks) if (kv.Value != "empty" && !(sh.Find(kv.Key).IsBuoy && sh.Buoys.HasPool)) Assert.True(e.Pick(kv.Key, kv.Value).Ok, a + " " + p.Key + " " + kv.Key + " " + kv.Value);
                    var d = e.ToDef("t");
                    Assert.True(Editor.SamePicks(sh, d, p), a + " " + p.Key + ": the preset's own picks are not the preset");
                    var plan = Plan.Build(sh, d, Rules.NoYear);
                    Assert.True(plan.Errors.Count == 0, a + " " + p.Key + ": " + string.Join("; ", plan.Errors));
                    if (sh.PartStores != null)
                    {
                        Assert.Equal(p.SensorsToRemove.Length == 0 ? "(no key)" : p.SensorsToRemove, Sensors(plan));
                        double want = p.Extras.Where(x => x.Key == "AdditionalMass").Sum(x => double.Parse(x.Value, System.Globalization.CultureInfo.InvariantCulture));
                        Assert.Equal(want == 0 ? "(no key)" : want.ToString("0.###", System.Globalization.CultureInfo.InvariantCulture), Mass(plan));
                        Assert.Equal(p.Hide.OrderBy(x => x), plan.Hide.OrderBy(x => x));
                    }
                    n++;
                }
            }
            _o.WriteLine(n + " stock presets of the four sheets: picks equal themselves; sensors, mass and hide list as the stock loadout on the two part-store sheets");
        }

        [Fact]
        public void The_mirror_of_a_pod_is_the_pair_stations_pod()
        {
            if (!HaveEa6bSheet) { _o.WriteLine("not checked: ALM2_STATIONS not set"); return; }
            var sh = Load("usn_ea-6b");
            Assert.Equal(R, Rules.Mirror(sh.Find("W1S5"), sh.Find("W1S1").Find(L)).Id);
            Assert.Equal(R, Picking.MirrorPick(sh, sh.Find("W1S5"), L, Rules.NoYear));
            var fam = sh.Find("W1S1").Families.First(f => f.Versions.Contains(L));
            string code = Picking.Code(fam.Family, L, 1);
            Assert.Same(sh.Find("W1S1").Find(L), Picking.PartStoreOf(sh.Find("W1S1"), code));
            string m = Picking.MirrorPick(sh, sh.Find("W1S5"), code, Rules.NoYear);
            Assert.Same(sh.Find("W1S5").Find(R), Picking.PartStoreOf(sh.Find("W1S5"), m));
            var r = Picking.Resolve(sh, sh.Find("W1S1"), code, Rules.NoYear);       // the type list's pick: the same store, no mass, no reason
            Assert.Same(sh.Find("W1S1").Find(L), r.PartStore); Assert.Null(r.Why); Assert.Equal(0, r.MassKg); Assert.True(r.Carries);
            var e = new Editor(sh) { Mirror = true }; e.StartEmpty();
            Assert.True(e.Pick("W1S1", L).Ok);
            Assert.NotNull(Picking.PartStoreOf(sh.Find("W1S5"), e.Pick(sh.Find("W1S5"))));
        }

        [Fact]
        public void Ko45_the_launcher_comes_with_its_missile()
        {
            if (!HaveEa6bSheet) { _o.WriteLine("not checked: ALM2_STATIONS not set"); return; }
            var sh = Load("wp_taifun");
            Assert.Null(sh.Find("W2S11")); Assert.Null(sh.Find("W2S12"));          // no launcher squares
            var op = sh.Find("W2S5").Find("2.5:wp_as-13|AS13");
            Assert.Equal("wp_aku-58", op.Companion.File); Assert.Equal("wp_aku-58|AKU58", op.Companion.Value); Assert.Equal(11, op.Companion.Station);
            var r = Picking.Resolve(sh, sh.Find("W2S5"), op.Id, Rules.NoYear);
            Assert.Same(op.Companion, r.Companion); Assert.Equal(930 + 186, r.MassKg, 6); Assert.Equal("AKU58", r.RackLabel);
            var p = Custom(sh, "Default", ("W2S5", op.Id)).Plan;
            Show("Ko-45 L1 = AS-13", p);
            Assert.Equal(2, SectionLines(p).Count);
            Assert.Contains(SectionLines(p), l => l.EndsWith("Station5=wp_as-13|AS13", StringComparison.Ordinal)); Assert.Contains(SectionLines(p), l => l.EndsWith("Station11=wp_aku-58|AKU58", StringComparison.Ordinal));
            var fam = sh.Find("W2S5").Families.First(f => f.Family == "as-13");     // the type list's pick writes the same two lines
            var q = Custom(sh, "Default", ("W2S5", Picking.Code(fam.Family, fam.Versions[0], 1))).Plan;
            Assert.Equal(SectionLines(p).Select(l => l.Substring(l.IndexOf(": ", StringComparison.Ordinal))), SectionLines(q).Select(l => l.Substring(l.IndexOf(": ", StringComparison.Ordinal))));   // the loadout's name differs, the lines do not
            var no = sh.Find("W2S5").Options.First(o => !o.IsEmpty && o.Companion == null);
            Assert.Single(SectionLines(Custom(sh, "Default", ("W2S5", no.Id)).Plan));      // a store without a launcher: one line
        }

        [Fact]
        public void A_loadout_saved_for_the_replaced_sheet_is_brought_over()
        {
            if (!HaveEa6bSheet) { _o.WriteLine("not checked: ALM2_STATIONS not set"); return; }
            var ko = Load("wp_taifun");
            var d = new LoadoutDef { Aircraft = "wp_taifun", Label = "old", StationsHash = "1d8da03eb26f1ef5", BasePreset = "Default" };
            d.Picks["W2S5"] = "2.5:wp_as-13|AS13"; d.Picks["W2S11"] = "2.11:wp_aku-58|AKU58";
            Assert.True(d.StaleFor(ko)); Assert.True(PartStores.BringOver(d, ko)); Assert.False(d.StaleFor(ko));
            Assert.Equal(new[] { "W2S5" }, d.Picks.Keys.ToArray());                // the launcher's own pick is dropped, the missile's stays
            Assert.Empty(Plan.Build(ko, d, Rules.NoYear).Errors);
            var ea = Load("usn_ea-6b");
            var o = new LoadoutDef { Aircraft = "usn_ea-6b", Label = "old", StationsHash = "8c8a4647bfd1e74b", BasePreset = "Default" };
            o.Picks["W1S5"] = Harm;
            Assert.True(PartStores.BringOver(o, ea));
            Assert.Equal(Harm, o.Picks["W1S5"]);                                    // its own pick stays
            foreach (var kv in ea.FindPreset("Default").Picks.Where(kv => kv.Value.StartsWith("part:", StringComparison.Ordinal) && kv.Key != "W1S5")) Assert.Equal(kv.Value, o.Picks[kv.Key]);
            var other = new LoadoutDef { Aircraft = "usn_ea-6b", StationsHash = "0123456789abcdef" };
            Assert.False(PartStores.BringOver(other, ea)); Assert.True(other.StaleFor(ea));   // stale for another reason: refused
            Assert.False(PartStores.BringOver(o, ea));                              // once
        }

        [Fact]
        public void The_plugin_brings_saved_loadouts_over_before_it_calls_them_stale()
        {
            foreach (var f in new[] { "Presets.cs", "Builder.cs", "Deck.cs" })
            {
                string s = Plugin(Path.Combine("src", "Game", f));
                Assert.True(s.IndexOf("PartStores.BringOver(", StringComparison.Ordinal) >= 0 && s.IndexOf("PartStores.BringOver(", StringComparison.Ordinal) < s.IndexOf(".StaleFor(sheet)", StringComparison.Ordinal), f);
            }
        }

        // ------------------------------------------------------------------ Su-27 family, EA-18G / F/A-18, MiG-23 / MiG-27, Alouette III

        static bool HaveSu27PartStores => Dir.Length > 0 && File.Exists(Path.Combine(Dir, "wp_su-27.json")) && Load("wp_su-27").PartStores != null;
        const string EcmL = "part:ECM#L", EcmR = "part:ECM#R";
        static readonly string[] Replacing = { "ch_sa-319", "fr_sa-319", "plaaf_j-11", "plaaf_j-11a", "wp_su-27", "wp_su-27sm", "wp_su-30m", "wp_su-30mkk", "wp_su-30sm", "wp_su-35s",
            "raaf_ea-18g", "raaf_ea-18g_2026", "raaf_fa-18f", "usn_fa-18f", "usn_fa-18e", "usn_fa-18c(n)",
            "wp_mig-23a", "wp_mig-23m", "wp_mig-23mf", "wp_mig-23ml", "wp_mig-23mla", "wp_mig-23mld", "wp_mig-23ms", "wp_mig-27" };

        static Plan CustomPlan(Sheet sh, string basePreset, params (string St, string Pick)[] picks)
        {
            var e = new Editor(sh) { Mirror = false }; e.StartEmpty(); e.BasePreset = basePreset;
            foreach (var (st, pick) in picks) { var r = e.Pick(st, pick); Assert.True(r.Ok, st + " " + pick + ": " + r.Message); }
            var plan = Plan.Build(sh, e.ToDef("t"), Rules.NoYear);
            Assert.Empty(plan.Errors);
            return plan;
        }
        static Plan Copy(Sheet sh, string preset)
        {
            var pr = sh.FindPreset(preset); Assert.NotNull(pr);
            var e = new Editor(sh) { Year = pr.Date > 0 ? pr.Date : 2000 }; e.LoadPreset(pr);
            var d = e.ToDef("t");
            Assert.True(Editor.SamePicks(sh, d, pr), sh.Aircraft + " " + preset + ": the editor does not reproduce the preset");
            return Plan.Build(sh, d, Rules.NoYear);
        }
        static List<string> Lines(Plan p) => p.Sections.SelectMany(s => s.Value.Where(kv => kv.Key.StartsWith("Station", StringComparison.Ordinal)).Select(kv => kv.Key + "=" + kv.Value)).OrderBy(x => x, StringComparer.Ordinal).ToList();
        static string[] Sides(Plan p, string part) => p.SplitShown.TryGetValue(part, out var s) ? s.OrderBy(x => x).ToArray() : new[] { "whole" };

        [Fact]
        public void The_replacing_sheets_parse_and_name_the_hash_they_replace()
        {
            if (!HaveSu27PartStores) { _o.WriteLine("not checked: no sheets with part stores"); return; }
            foreach (var a in Replacing.Concat(new[] { "plan_j-15dt", "plaaf_j-16d", "fr_ec_725" }))
            {
                var s = Load(a);
                Assert.True(s.Problems.Count == 0, a + ": " + string.Join("; ", s.Problems.Take(3)));
                if (Replacing.Contains(a)) { Assert.Single(s.BroughtOverFrom); Assert.NotEqual(s.StationsHash, s.BroughtOverFrom[0]); Assert.Empty(s.PartSensors); }
                else { Assert.Empty(s.BroughtOverFrom); Assert.Single(s.PartSensors); Assert.Null(s.PartStores); }
            }
            var su = Load("wp_su-27");
            var l = su.Find("W2S1").Find(EcmL); var r = su.Find("W2S2").Find(EcmR);
            Assert.Equal("ECM", l.Part.Submodel); Assert.Equal("ECM", r.Part.Submodel); Assert.Equal(EcmR, l.Part.Mirror); Assert.Equal(EcmL, r.Part.Mirror);
            Assert.Equal(new[] { 4 }, l.Part.Sensors.ToArray()); Assert.Equal(new[] { 4 }, r.Part.Sensors.ToArray()); Assert.Equal(new[] { 4 }, su.PartStores.Sensors.ToArray());
            Assert.Equal("2562b6cd1142252d", su.BroughtOverFrom[0]);
            Assert.True(su.Parts.Find(p => p.Name == "ECM").IsPartStoreRule);
            Assert.Null(Load("wp_mig-27").PartStores);
        }

        [Fact]
        public void Su27_a_wingtip_pod_shows_only_while_it_is_picked_and_the_jammer_stays_while_one_pod_is_on()
        {
            if (!HaveSu27PartStores) { _o.WriteLine("not checked: no sheets with part stores"); return; }
            var sh = Load("wp_su-27");
            string r73 = sh.Find("W2S1").Options.First(o => !o.IsEmpty && o.Part == null).Id;
            var both = CustomPlan(sh, "AirToAirLongRange", ("W2S1", EcmL), ("W2S2", EcmR));
            Assert.DoesNotContain("ECM", both.Hide); Assert.Equal("(no key)", Sensors(both));
            Assert.Contains("aam1", both.Hide);                                    // a pod hangs on no missile rail: "any store on the tip" does not hold for it
            var left = CustomPlan(sh, "AirToAirLongRange", ("W2S1", EcmL));
            Assert.DoesNotContain("ECM", left.Hide); Assert.Equal(new[] { "L" }, Sides(left, "ECM")); Assert.Equal("(no key)", Sensors(left));   // one pod: its half, the jammer stays
            var mixed = CustomPlan(sh, "AirToAirLongRange", ("W2S1", r73), ("W2S2", EcmR));
            Assert.Equal(new[] { "R" }, Sides(mixed, "ECM")); Assert.Equal("(no key)", Sensors(mixed)); Assert.DoesNotContain("aam1", mixed.Hide);
            var none = CustomPlan(sh, "AirToAirLongRange");
            Assert.Contains("ECM", none.Hide); Assert.Equal("4", Sensors(none));    // no pod: no jammer, whatever the base loadout keeps
            var missiles = CustomPlan(sh, "AirToAirLongRange", ("W2S1", r73), ("W2S2", sh.Find("W2S2").Options.First(o => !o.IsEmpty && o.Part == null).Id));
            Assert.Contains("ECM", missiles.Hide); Assert.Equal("4", Sensors(missiles));
            // stock Default shows the pods beside the R-73 on the tips; its unchanged copy does not
            Assert.DoesNotContain("ECM", sh.FindPreset("Default").Hide);
            var copy = Copy(sh, "Default");
            Assert.Contains("ECM", copy.Hide); Assert.Equal("4", Sensors(copy));
            var copy2 = Copy(sh, "AirToAirLongRange");                              // a stock loadout with both pods: as stock, the whole part
            Assert.DoesNotContain("ECM", copy2.Hide); Assert.Equal(new[] { "whole" }, Sides(copy2, "ECM")); Assert.Equal("(no key)", Sensors(copy2));
        }

        [Fact]
        public void EA18G_and_the_F18_targeting_pod_empty_is_empty()
        {
            if (!HaveSu27PartStores) { _o.WriteLine("not checked: no sheets with part stores"); return; }
            var ea = Load("raaf_ea-18g");
            var none = CustomPlan(ea, "Default");
            Assert.Contains("ALQ-99", none.Hide); Assert.Equal("6", Sensors(none));
            var one = CustomPlan(ea, "Default", ("W1S6", "part:ALQ-99#L"));
            Assert.DoesNotContain("ALQ-99", one.Hide); Assert.Equal(new[] { "L" }, Sides(one, "ALQ-99")); Assert.Equal("(no key)", Sensors(one));
            var two = CustomPlan(ea, "SEADAdvanced", ("W1S6", "part:ALQ-99#L"), ("W1S5", "part:ALQ-99#R"));   // the base loadout removes sensor 6: the pods bring it back
            Assert.DoesNotContain("ALQ-99", two.Hide); Assert.Equal("(no key)", Sensors(two));
            var fa = Load("usn_fa-18c(n)");
            var with = CustomPlan(fa, "Strike", ("W1S7", "part:pod"));
            Assert.DoesNotContain("pod", with.Hide); Assert.DoesNotContain("pod_glass", with.Hide); Assert.Equal("(no key)", Sensors(with));
            var without = CustomPlan(fa, "Strike");
            Assert.Contains("pod", without.Hide); Assert.Contains("pod_glass", without.Hide); Assert.Equal("5", Sensors(without));
            var al = Load("fr_sa-319");
            Assert.DoesNotContain("MAD", CustomPlan(al, "ASW", ("W1S1", "part:MAD")).Hide); Assert.Contains("MAD", CustomPlan(al, "ASW").Hide);
        }

        [Fact]
        public void MiG_the_adapter_comes_with_its_tank()
        {
            if (!HaveSu27PartStores) { _o.WriteLine("not checked: no sheets with part stores"); return; }
            var sh = Load("wp_mig-27");
            Assert.Null(sh.Find("W1S8")); Assert.Null(sh.Find("W1S9")); Assert.Null(sh.Find("W1S10"));
            Assert.Equal(new[] { "Station6=wp_fueltank800_w", "Station8=wp_ua" }, Lines(CustomPlan(sh, "Default", ("W1S6", "1.6:wp_fueltank800_w"))));
            Assert.Equal(new[] { "Station10=wp_ua", "Station5=wp_fueltank800_f" }, Lines(CustomPlan(sh, "Default", ("W1S5", "1.5:wp_fueltank800_f"))));
            Assert.Single(Lines(CustomPlan(sh, "Default", ("W1S5", "1.5:wp_pod_delta_fcr|Delta"))));
            foreach (var a in Replacing.Where(a => a.StartsWith("wp_mig-23", StringComparison.Ordinal)))
            {
                var m = Load(a);
                Assert.Null(m.Find("W1S10"));
                var tank = m.Find("W1S5").Options.First(o => o.Id == "1.5:wp_fueltank800_f");
                Assert.NotNull(tank.Companion); Assert.Equal(10, tank.Companion.Station); Assert.Equal("wp_ua", tank.Companion.Value);
                foreach (var pr in m.Presets) Assert.DoesNotContain(pr.Picks, kv => kv.Key == "W1S10");
            }
        }

        [Fact]
        public void A_sensor_in_a_pod_that_cannot_be_picked_follows_the_pod()
        {
            if (!HaveSu27PartStores) { _o.WriteLine("not checked: no sheets with part stores"); return; }
            var j15 = Load("plan_j-15dt");
            Assert.Contains("ECM_Pod", CustomPlan(j15, "Ferry").Hide); Assert.Equal("4,5,6", Sensors(CustomPlan(j15, "Ferry")));
            Assert.DoesNotContain("ECM_Pod", CustomPlan(j15, "Default").Hide); Assert.Equal("(no key)", Sensors(CustomPlan(j15, "Default")));
            var j16 = Load("plaaf_j-16d");
            Assert.Equal("4", Sensors(CustomPlan(j16, "Ferry"))); Assert.Equal("4", Sensors(CustomPlan(j16, "Empty")));
            var def = CustomPlan(j16, "Default");                                       // no PL-10 picked: the pods stay (they follow the base loadout), and so does the jammer
            Assert.DoesNotContain("ECM_Pod", def.Hide); Assert.Equal("(no key)", Sensors(def));
            var ec = Load("fr_ec_725");
            Assert.Equal("5,6,7", Sensors(CustomPlan(ec, "AntiShip"))); Assert.Equal("2,5", Sensors(CustomPlan(ec, "Default")));
        }

        [Fact]
        public void Saved_loadouts_of_the_replaced_sheets_are_brought_over()
        {
            if (!HaveSu27PartStores) { _o.WriteLine("not checked: no sheets with part stores"); return; }
            var mig = Load("wp_mig-27");
            var d = new LoadoutDef { Aircraft = "wp_mig-27", Label = "old", StationsHash = "231f94d2db5ea2f7", BasePreset = "Default" };
            d.Picks["W1S5"] = "1.5:wp_fueltank800_f"; d.Picks["W1S10"] = "1.10:wp_ua";
            Assert.True(d.StaleFor(mig)); Assert.True(PartStores.BringOver(d, mig)); Assert.False(d.StaleFor(mig));
            Assert.Equal(new[] { "W1S5" }, d.Picks.Keys.ToArray());
            var plan = Plan.Build(mig, d, Rules.NoYear); Assert.Empty(plan.Errors);
            Assert.Equal(new[] { "Station10=wp_ua", "Station5=wp_fueltank800_f" }, Lines(plan));
            // F/A-18F: the replaced sheet shows the pod on the empty station and the laser follows the base loadout (Default keeps it): the pod is picked
            var fa = Load("usn_fa-18f");
            var f = new LoadoutDef { Aircraft = "usn_fa-18f", Label = "old", StationsHash = fa.BroughtOverFrom[0], BasePreset = "Default" };
            Assert.True(PartStores.BringOver(f, fa)); Assert.Equal("part:Targeting_Pod", f.Picks["W1S12"]);
            Assert.Equal("(no key)", Sensors(Plan.Build(fa, f, Rules.NoYear)));
            // Su-27 on Default (stock removes the jammer there): no pod appears, on empty tips or beside the missiles
            var su = Load("wp_su-27");
            var s = new LoadoutDef { Aircraft = "wp_su-27", Label = "old", StationsHash = su.BroughtOverFrom[0], BasePreset = "Default" };
            Assert.True(PartStores.BringOver(s, su)); Assert.False(s.Picks.ContainsKey("W2S1")); Assert.False(s.Picks.ContainsKey("W2S2"));
            var t = new LoadoutDef { Aircraft = "wp_su-27", Label = "old", StationsHash = su.BroughtOverFrom[0], BasePreset = "AirToAirLongRange" };
            Assert.True(PartStores.BringOver(t, su)); Assert.Equal(EcmL, t.Picks["W2S1"]); Assert.Equal(EcmR, t.Picks["W2S2"]);
            var other = new LoadoutDef { Aircraft = "wp_su-27", StationsHash = "0123456789abcdef" };
            Assert.False(PartStores.BringOver(other, su)); Assert.True(other.StaleFor(su));
        }
        static bool HaveMasses => HaveSu27PartStores && Load("wp_su-27").Find("W2S1").Find(EcmL)?.Part?.MassKg > 0;

        [Fact]
        public void The_pods_weigh_what_the_sources_say()
        {
            if (!HaveMasses) { _o.WriteLine("not checked: no pod masses in these sheets"); return; }
            var su = Load("wp_su-27");
            Assert.Equal(200, su.Find("W2S1").Find(EcmL).Part.MassKg); Assert.Equal(200, su.Find("W2S2").Find(EcmR).Part.MassKg);
            Assert.Equal("400", Mass(CustomPlan(su, "AirToAirLongRange", ("W2S1", EcmL), ("W2S2", EcmR))));
            Assert.Equal("200", Mass(CustomPlan(su, "AirToAirLongRange", ("W2S2", EcmR))));
            Assert.Equal("(no key)", Mass(CustomPlan(su, "AirToAirLongRange")));
            Assert.Equal("400", Mass(Copy(su, "AirToAirLongRange")));                // a copy of a stock loadout with both pods carries their weight
            var ea = Load("raaf_ea-18g");
            Assert.Equal("862", Mass(CustomPlan(ea, "Default", ("W1S6", "part:ALQ-99#L"), ("W1S5", "part:ALQ-99#R"))));
            var ng = Load("raaf_ea-18g_2026");
            Assert.Equal("544", Mass(CustomPlan(ng, "Default", ("W1S6", "part:ALQ-249#L"))));
            Assert.Equal("200", Mass(CustomPlan(Load("usn_fa-18e"), "Strike", ("W1S12", "part:Targeting_Pod"))));
            Assert.Equal("172.5", Mass(CustomPlan(Load("usn_fa-18c(n)"), "Strike", ("W1S7", "part:pod"))));
            Assert.Equal("(no key)", Mass(CustomPlan(Load("fr_sa-319"), "ASW", ("W1S1", "part:MAD"))));   // no published weight: none added
            foreach (var a in new[] { "wp_su-27sm", "wp_su-30m", "wp_su-30mkk", "plaaf_j-11", "plaaf_j-11a" })
                foreach (var op in PartStores.All(Load(a))) Assert.Equal(200, op.Part.MassKg);
            foreach (var a in new[] { "wp_su-30sm", "wp_su-35s" })
                foreach (var op in PartStores.All(Load(a))) Assert.Equal(300, op.Part.MassKg);
            var e6 = Load("usn_ea-6b");                                             // the EA-6B keeps the game's own figure
            foreach (var op in PartStores.All(e6)) Assert.Equal(435, op.Part.MassKg);
        }

        [Fact]
        public void Su30SM_only_the_right_pod_jams()
        {
            if (!HaveMasses) { _o.WriteLine("not checked: no pod masses in these sheets"); return; }
            var sh = Load("wp_su-30sm");
            var l = sh.Find("W2S1").Find(EcmL); var r = sh.Find("W2S2").Find(EcmR);
            Assert.Empty(l.Part.Sensors); Assert.Equal(new[] { 4 }, r.Part.Sensors.ToArray()); Assert.Equal(new[] { 4 }, sh.PartStores.Sensors.ToArray());
            var left = CustomPlan(sh, "AirToAirLongRange", ("W2S1", EcmL));
            Assert.DoesNotContain("ECM", left.Hide); Assert.Equal(new[] { "L" }, Sides(left, "ECM")); Assert.Equal("4", Sensors(left));   // the receiver alone: no jammer
            var right = CustomPlan(sh, "AirToAirLongRange", ("W2S2", EcmR));
            Assert.Equal(new[] { "R" }, Sides(right, "ECM")); Assert.Equal("(no key)", Sensors(right));
            Assert.Equal("(no key)", Sensors(CustomPlan(sh, "AirToAirLongRange", ("W2S1", EcmL), ("W2S2", EcmR))));
            Assert.Equal("4", Sensors(CustomPlan(sh, "AirToAirLongRange")));
            Assert.Equal("600", Mass(CustomPlan(sh, "AirToAirLongRange", ("W2S1", EcmL), ("W2S2", EcmR))));
        }

        [Fact]
        public void ALQ167_is_offered_only_where_a_source_shows_the_station()
        {
            if (!HaveSu27PartStores || !Load("usn_f-14a").Stations.Exists(st => st.Options.Exists(o => o.Id.Contains(":usn_alq-167")))) { _o.WriteLine("not checked: no ALQ-167 options in these sheets"); return; }
            var want = new Dictionary<string, string[]>
            {
                ["usn_f-14a"] = new[] { "W2S1", "W2S2", "W2S3", "W2S4" }, ["usn_f-14b"] = new[] { "W2S1", "W2S2", "W2S3", "W2S4" },
                ["usn_a-6e"] = new[] { "W1S4", "W1S5" }, ["usn_fa-18a"] = new[] { "W1S3", "W1S4" }, ["usn_fa-18a+"] = new[] { "W1S3", "W1S4" },
                ["usn_fa-18c(n)"] = new[] { "W1S3", "W1S4" }, ["usn_fa-18d"] = new[] { "W1S3", "W1S4" }, ["rn_sea_lynx_has3"] = new[] { "W1S5" },
                ["usn_ea-6b"] = new[] { "W1S1" },                                   // NARA photo 330-CFD-DN-SC-83-10468: left outboard
            };
            foreach (var kv in want)
            {
                var sh = Load(kv.Key);
                Assert.True(sh.Problems.Count == 0, kv.Key + ": " + string.Join("; ", sh.Problems.Take(3)));
                var got = sh.Stations.Where(st => st.Options.Exists(o => o.Id.Contains(":usn_alq-167"))).Select(st => st.Id).OrderBy(x => x, StringComparer.Ordinal).ToArray();
                Assert.Equal(kv.Value.OrderBy(x => x, StringComparer.Ordinal).ToArray(), got);
                Assert.Single(sh.BroughtOverFrom);
            }
            foreach (var a in new[] { "rn_lynx_has2", "rn_sea_lynx_mk8", "rn_sea_king_has5", "usn_fa-18e", "usn_fa-18f" })
                Assert.DoesNotContain(Load(a).Stations, st => st.Options.Exists(o => o.Id.Contains(":usn_alq-167")));
            var f14 = Load("usn_f-14a");
            var op = f14.Find("W2S2").Options.First(o => o.Id.Contains(":usn_alq-167"));
            Assert.Contains(Lines(CustomPlan(f14, f14.Presets[0].Name, ("W2S2", op.Id))), l => l.EndsWith("=usn_alq-167", StringComparison.Ordinal));
            var d = new LoadoutDef { Aircraft = "usn_f-14a", Label = "old", StationsHash = f14.BroughtOverFrom[0], BasePreset = f14.Presets[0].Name };
            Assert.True(d.StaleFor(f14)); Assert.True(PartStores.BringOver(d, f14)); Assert.False(d.StaleFor(f14));   // a loadout saved for the replaced F-14A sheet comes over
            // EA-6B: a loadout saved for the replaced sheet chose its pods itself - the pod station it left empty stays empty
            var ea = Load("usn_ea-6b");
            Assert.Equal(new[] { "1fdd018d0756a491" }, ea.BroughtOverFrom.ToArray());
            var e = new LoadoutDef { Aircraft = "usn_ea-6b", Label = "old", StationsHash = "1fdd018d0756a491", BasePreset = "Default" };
            e.Picks["W1S3"] = "part:ALQ-99_Pod_C"; e.Picks["W1S5"] = "1.5:usn_agm-88a|AGM88";
            Assert.True(PartStores.BringOver(e, ea)); Assert.False(e.StaleFor(ea));
            Assert.False(e.Picks.ContainsKey("W1S1"));
            Assert.Equal("part:ALQ-99_Pod_C", e.Picks["W1S3"]);
            Assert.Contains("ALQ-99_Pod_L", Plan.Build(ea, e, Rules.NoYear).Hide);
        }
    }
}
