using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using Alm.Core;
using Xunit;

namespace Alm.Tests
{
    /// ALM's own rack and pylon containers (payload/ammunition/alm_rk_*.ini, alm_pyl_*.ini), placed in memory like usn_ter /
    /// usn_mer: the count subsets of a rack are attachment subsets of its container. Racks hang at their `container_place` (a
    /// one-position group of the plugin's own, so the rack meets its pylon and its stores move with it); the RPK-10 carries its
    /// tank fuel as fuel (rack_fuel_kg) and counts as a pylon tank for the drop-tank logic (Core/PylonTanks.cs). On the J-11
    /// family wing stations (FORMAT.md 3j) a single-store pylon (an in-memory copy per store, per store where the versions hang
    /// at different heights: unit_positions_by_store) and the pylon + MBD3-U6-68 combined container hang at their
    /// container_place too. Install-folder tests run with ALM_PAYLOAD (an assembled install folder) and return without it.
    public class RackContainerTests
    {

        // ------------------------------------------------------------------ container names and rack subsets

        static string Payload => TestEnv.Get(TestEnv.Payload);
        static bool HavePayload => Payload.Length > 0 && Directory.Exists(Path.Combine(Payload, "stations"));

        /// FORMAT.md 3zb: the places measured for a store reach the game (until 2026-12-25 the rack file's own were written instead)
        [Fact] public void A_placed_rack_writes_the_sheets_places_and_has_a_name_of_its_own()
        {
            ContainerSpec Rack(double y, bool placed) => new ContainerSpec
            {
                Base = "alm_rk_x", Round = "bomb", Placed = placed, Attachments = { 2 },
                UnitPositions = { new[] { 0.0015923, y, -0.0153943 } }, UnitRotations = { new[] { 0.0, 0, 45 } },
            };
            var file = Rack(-0.003, false); var own = Rack(-0.003, true);
            Assert.Equal("1,2,3", file.PositionText(0, "1,2,3"));
            Assert.Equal("0.001592,-0.003,-0.015394", file.PositionText(0, ""));      // a file without places (ALM's J-11 pylons)
            Assert.Equal("0.001592,-0.003,-0.015394", own.PositionText(0, "1,2,3"));
            Assert.Equal("0,0,45", own.RotationText(0, "0,0,0"));
            Assert.Equal("0,0,0", own.PositionText(1, ""));
            Assert.Equal(Picking.ContainerName("alm_rk_x", new[] { 2 }, "bomb"), file.MakeName());
            Assert.StartsWith(file.MakeName() + "_p", own.MakeName());
            Assert.Equal(own.MakeName(), Rack(-0.003, true).MakeName());
            Assert.NotEqual(own.MakeName(), Rack(-0.004, true).MakeName());
            Assert.True(PylonTanks.IsAlmRack(own.MakeName().Replace("alm_rk_x", "alm_rk_rpk")));
        }

        [Fact] public void Container_names_stay_unique_with_ten_or_more_attachments()
        {
            Assert.Equal("alm3_usn_ter_mk82_3_a13_usn_mk-82", Picking.ContainerName("usn_ter_mk82_3", new[] { 1, 3 }, "usn_mk-82"));   // attachments 1-9: the digits run together
            Assert.Equal("alm3_alm_rk_mbd3_u6_68_a56_wp_fab-250", Picking.ContainerName("alm_rk_mbd3_u6_68", new[] { 5, 6 }, "wp_fab-250"));
            Assert.Equal("alm3_alm_rk_b52_ibeam_a1-10-12_usaf_m117", Picking.ContainerName("alm_rk_b52_ibeam", new[] { 1, 10, 12 }, "usaf_m117"));
            Assert.NotEqual(Picking.ContainerName("alm_rk_b52_ibeam", new[] { 1, 10 }, "usaf_m117"), Picking.ContainerName("alm_rk_b52_ibeam", new[] { 1, 1, 0 }, "usaf_m117"));
        }

        static IEnumerable<(Sheet sh, Station st, StationFamily f, CountEntry e)> AlmEntries()
        {
            foreach (var p in Directory.GetFiles(Path.Combine(Payload, "stations"), "*.json").OrderBy(x => x, StringComparer.Ordinal))
            {
                var sh = Sheet.Parse(File.ReadAllText(p));
                foreach (var st in sh.Stations)
                    foreach (var f in st.Families)
                        foreach (var e in f.Counts)
                            if (e.Offered && e.IsContainer && e.Container.StartsWith("alm_rk_", StringComparison.Ordinal)) yield return (sh, st, f, e);
            }
        }

        static Dictionary<string, string> Ammo(string name)
        {
            var d = new Dictionary<string, string>(StringComparer.OrdinalIgnoreCase);
            foreach (var raw in File.ReadAllLines(Path.Combine(Payload, "ammunition", name + ".ini")))
            {
                var t = raw.Split(new[] { "//" }, StringSplitOptions.None)[0].Trim();
                int eq = t.IndexOf('=');
                if (eq > 0) d[t.Substring(0, eq).Trim()] = t.Substring(eq + 1).Trim();
            }
            return d;
        }

        [Fact] public void Every_alm_rack_entry_names_a_shipped_container_and_its_own_attachments()
        {
            if (!HavePayload) return;
            int n = 0;
            var racks = new HashSet<string>();
            foreach (var (sh, st, f, e) in AlmEntries())
            {
                var ini = Ammo(e.Container);
                Assert.Equal("Container", ini["Type"]);
                int k = int.Parse(ini["NumberOfAttachments"]);
                Assert.Equal(e.Count, e.Attachments.Count);
                Assert.True(e.Attachments.All(a => a >= 1 && a <= k), sh.Aircraft + " " + st.Id + " " + e.Container);
                Assert.Equal(e.Attachments.Count, e.Attachments.Distinct().Count());
                Assert.True(e.RackMassKg > 0);
                Assert.False(string.IsNullOrEmpty(e.RackLabel));
                racks.Add(e.Container);
                n++;
            }
            Assert.True(n > 0, "no ALM rack entry in the sheets");
            Assert.True(racks.Count >= 10, "racks used: " + string.Join(",", racks));
        }

        [Fact] public void A_rack_subset_resolves_to_an_in_memory_copy_and_the_full_rack_with_its_own_round_to_the_file()
        {
            if (!HavePayload) return;
            int sub = 0, full = 0;
            foreach (var (sh, st, f, e) in AlmEntries())
            {
                var ini = Ammo(e.Container);
                int k = int.Parse(ini["NumberOfAttachments"]);
                string version = f.Versions.FirstOrDefault(v => string.Equals(v, ini["Ammunition"], StringComparison.OrdinalIgnoreCase)) ?? f.Versions[0];
                int year = 2025;
                var r = Picking.Resolve(sh, st, Picking.Code(f.Family, version, e.Count), year);
                if (r.Why != null) continue;                                     // year / version gates are tested elsewhere
                // an entry hanging like a single store on a position group (part rules: source_group) is always an in-memory copy
                if (e.Count < k || e.InMemory || !string.Equals(version, ini["Ammunition"], StringComparison.OrdinalIgnoreCase))
                {
                    Assert.NotNull(r.Container);
                    Assert.Equal(e.Container, r.Container.Base);
                    string plain = Picking.ContainerName(e.Container, e.Attachments, version);
                    if (e.Placed) Assert.StartsWith(plain + "_p", r.Value.Split('|')[0]);   // FORMAT.md 3zb
                    else Assert.Equal(plain, r.Value.Split('|')[0]);
                    Assert.Equal(e.Attachments, r.Container.Attachments);
                    sub++;
                }
                else
                {
                    Assert.Equal(e.Container, r.Value.Split('|')[0]);
                    full++;
                }
                Assert.Equal(e.Count * Picking.UnitMass(sh, st, f, version) + e.RackMassKg, r.MassKg, 3);
            }
            Assert.True(sub > 0, "no rack subset resolved");
        }

        // ------------------------------------------------------------------ placement, RPK-10 fuel and pylon tanks

        const string Empty = "{\"id\":\"empty\",\"system\":0,\"station\":0,\"value\":\"\",\"variants\":[]}";

        static string Entry(int n, string atts, string extra) =>
            "{\"count\":" + n + ",\"offered\":true,\"system\":1,\"station\":2,\"rack\":\"other\",\"rack_label\":\"RPK-10\",\"mount\":\"container\",\"group\":\"\"," +
            "\"source_group\":\"\",\"container\":\"alm_rk_rpk\",\"attachments\":" + atts + ",\"rack_mass_kg\":100,\"source\":\"alm_rack\",\"carriage\":\"rack\"" + extra + "}";

        /// A Mirage-like centerline with an RPK-10: x2 in memory and raised 9 cm, x4 = the file with its own round, raised too; x3 at the station point.
        static Sheet Mirage() => Sheet.Parse(
            "{\"format\":2,\"revision\":11,\"aircraft\":\"test_mirage\",\"unit_type\":\"Aircraft\",\"max_takeoff_weight_kg\":0,\"mass\":{\"empty_kg\":7000,\"max_fuel_kg\":2300}," +
            "\"stations\":[{\"id\":\"W1S2\",\"order\":1,\"name\":\"Center\",\"kind\":\"pylon\",\"side\":\"C\",\"pair\":\"\",\"members\":[{\"system\":1,\"station\":2}],\"options\":[" + Empty + "]," +
            "\"families\":[{\"family\":\"mk-82\",\"name\":\"MK-82\",\"type\":\"bomb\",\"stepper\":true,\"default\":\"usn_mk-82\",\"cap\":4,\"versions\":[\"usn_mk-82\",\"usn_mk-82_snakeye\"],\"options\":[],\"counts\":[" +
            Entry(2, "[2,3]", ",\"in_memory\":true,\"unit_positions\":[[-0.00392,-0.00955,-0.01711],[0.00392,-0.00955,0.01265]],\"unit_rotations\":[[0,0,-38],[0,0,38]],\"container_place\":[0,0.001339,0],\"rack_fuel_kg\":390") + "," +
            Entry(3, "[1,2,3]", ",\"in_memory\":true,\"rack_fuel_kg\":390") + "," +
            Entry(4, "[1,2,3,4]", ",\"in_memory\":false,\"container_place\":[0,0.001339,0],\"rack_fuel_kg\":390,\"ready\":[{\"store\":\"usn_mk-82\",\"value\":\"alm_rk_rpk\"}]") +
            "]}]}]," +
            "\"families\":[{\"id\":\"mk-82\",\"type\":\"bomb\",\"versions\":[{\"store\":\"usn_mk-82\",\"label\":\"MK-82\",\"unit_mass_kg\":241},{\"store\":\"usn_mk-82_snakeye\",\"label\":\"MK-82 SNAKEYE\",\"unit_mass_kg\":250}]}]," +
            "\"conflicts\":[],\"parts\":[],\"presets\":[]}");

        [Fact] public void A_placed_rack_hangs_from_a_one_position_group_of_its_own()
        {
            var s = Mirage(); var st = s.Find("W1S2");
            var r = Picking.Resolve(s, st, Picking.Code("mk-82", "usn_mk-82", 2), 1985);
            Assert.Null(r.Why);
            Assert.NotNull(r.Container);
            Assert.Equal("alm3_alm_rk_rpk_a23_usn_mk-82|{G}", r.Value);
            Assert.NotNull(r.Group);
            Assert.Single(r.Group.Positions);
            Assert.Equal(new[] { 0, 0.001339, 0 }, r.Group.Positions[0]);
            Assert.Equal(new double[3], r.Group.Rotations[0]);
            Assert.Equal("usn_mk-82", r.Container.Fallback);              // the single-store fallback stays on the station point
        }

        [Fact] public void The_full_rack_file_is_placed_too_and_an_unplaced_entry_stays_at_the_station_point()
        {
            var s = Mirage(); var st = s.Find("W1S2");
            var full = Picking.Resolve(s, st, Picking.Code("mk-82", "usn_mk-82", 4), 1985);
            Assert.Equal("alm_rk_rpk|{G}", full.Value);
            Assert.Null(full.Container);
            Assert.NotNull(full.Group);
            var three = Picking.Resolve(s, st, Picking.Code("mk-82", "usn_mk-82", 3), 1985);
            Assert.Equal("alm3_alm_rk_rpk_a123_usn_mk-82", three.Value);   // no container_place: an in-memory copy at the station point
            Assert.Null(three.Group);
        }

        [Fact] public void Plan_writes_the_group_under_a_plugin_key_and_the_station_value_names_it()
        {
            var s = Mirage();
            var def = new LoadoutDef { Aircraft = "test_mirage", Picks = { ["W1S2"] = Picking.Code("mk-82", "usn_mk-82", 2) } };
            var plan = Plan.Build(s, def, 1985);
            Assert.True(plan.Ok, string.Join("; ", plan.Errors));
            string key = def.Name + "_G1_2";
            Assert.Contains(plan.Keys, k => k.Section == "WeaponSystem1" && k.Key == key + "Positions" && k.Value == "0,0.001339,0");
            Assert.Contains(plan.Keys, k => k.Section == "WeaponSystem1" && k.Key == key + "Rotations" && k.Value == "0,0,0");
            Assert.Equal("alm3_alm_rk_rpk_a23_usn_mk-82|" + key, plan.Sections["WeaponSystem1" + def.Name]["Station2"]);
            Assert.Single(plan.Containers);
        }

        [Fact] public void The_RPK_tank_is_fuel_not_store_mass()
        {
            var s = Mirage(); var st = s.Find("W1S2");
            var r = Picking.Resolve(s, st, Picking.Code("mk-82", "usn_mk-82", 2), 1985);
            Assert.Equal(2 * 241 + 100, r.MassKg, 3);
            Assert.Equal(390, r.FuelKg, 3);
            var w = Weights.Compute(7000, 2300, 0, r.MassKg, r.FuelKg, 0, 50);
            Assert.Equal((2300 + 390) * 0.5, w.FuelKg, 3);                   // filled with the loadout's fuel percentage, as the game does
        }

        /// An F-5E-like centerline: the stock MER option shows the pylon and the model's MER; the ALM MER-5E entry hangs like that option but
        /// hides the model's MER (parts_hide) - unless another station's pick shows it (W1S3's stock option shares the part here).
        static Sheet Tiger() => Sheet.Parse(
            "{\"format\":2,\"revision\":11,\"aircraft\":\"test_tiger\",\"unit_type\":\"Aircraft\",\"max_takeoff_weight_kg\":0,\"mass\":{\"empty_kg\":0,\"max_fuel_kg\":0}," +
            "\"stations\":[{\"id\":\"W1S2\",\"order\":1,\"name\":\"Center\",\"kind\":\"pylon\",\"side\":\"C\",\"pair\":\"\",\"members\":[{\"system\":1,\"station\":2}]," +
            "\"options\":[" + Empty + ",{\"id\":\"1.2:usn_mk-82|MER\",\"system\":1,\"station\":2,\"value\":\"usn_mk-82|MER\",\"group\":\"MER\",\"count\":5,\"kind\":\"weapon\",\"family\":\"mk-82\",\"family_count\":5,\"rack\":\"MER\",\"variants\":[{\"from\":0,\"store\":\"usn_mk-82\",\"mass_kg\":1205}]}]," +
            "\"families\":[{\"family\":\"mk-82\",\"name\":\"MK-82\",\"type\":\"bomb\",\"stepper\":true,\"default\":\"usn_mk-82\",\"cap\":5,\"versions\":[\"usn_mk-82\"],\"options\":[\"1.2:usn_mk-82|MER\"],\"counts\":[" +
            "{\"count\":4,\"offered\":true,\"system\":1,\"station\":2,\"rack\":\"MER\",\"rack_label\":\"MER-5E\",\"mount\":\"container\",\"group\":\"\",\"source_group\":\"\",\"in_memory\":true," +
            "\"container\":\"alm_rk_mer5e\",\"attachments\":[1,2,3,5],\"rack_mass_kg\":95,\"source\":\"alm_rack\",\"parts_option\":\"1.2:usn_mk-82|MER\",\"parts_hide\":[\"MER_Rack_Center\"],\"container_place\":[0,0.001875,0]}]}]}," +
            "{\"id\":\"W1S3\",\"order\":2,\"name\":\"Other\",\"kind\":\"pylon\",\"side\":\"L\",\"pair\":\"\",\"members\":[{\"system\":1,\"station\":3}]," +
            "\"options\":[" + Empty + ",{\"id\":\"1.3:x\",\"system\":1,\"station\":3,\"value\":\"x\",\"group\":\"\",\"count\":1,\"kind\":\"weapon\",\"family\":\"x\",\"family_count\":1,\"rack\":\"\",\"variants\":[{\"from\":0,\"store\":\"x\",\"mass_kg\":100}]}],\"families\":[]}]," +
            "\"families\":[{\"id\":\"mk-82\",\"type\":\"bomb\",\"versions\":[{\"store\":\"usn_mk-82\",\"label\":\"MK-82\",\"unit_mass_kg\":241}]}],\"conflicts\":[]," +
            "\"parts\":[{\"name\":\"Centerline_Pylon\",\"mode\":\"shown_when\",\"default\":\"hidden\",\"shown_when\":[{\"station\":\"W1S2\",\"option\":\"\",\"group\":\"*\"}],\"hidden_when\":[]}," +
            "{\"name\":\"MER_Rack_Center\",\"mode\":\"shown_when\",\"default\":\"hidden\",\"shown_when\":[{\"station\":\"W1S2\",\"option\":\"1.2:usn_mk-82|MER\",\"group\":\"\"},{\"station\":\"W1S3\",\"option\":\"1.3:x\",\"group\":\"\"}],\"hidden_when\":[]}]," +
            "\"presets\":[]}");

        [Fact] public void An_ALM_rack_hides_the_stock_carriage_its_part_rules_would_show_unless_another_pick_shows_it()
        {
            var s = Tiger();
            var def = new LoadoutDef { Aircraft = "test_tiger", Picks = { ["W1S2"] = Picking.Code("mk-82", "usn_mk-82", 4) } };
            var plan = Plan.Build(s, def, 1985);
            Assert.True(plan.Ok, string.Join("; ", plan.Errors));
            Assert.Contains("MER_Rack_Center", plan.Hide);
            Assert.DoesNotContain("Centerline_Pylon", plan.Hide);
            var stock = Plan.Build(s, new LoadoutDef { Aircraft = "test_tiger", Picks = { ["W1S2"] = "1.2:usn_mk-82|MER" } }, 1985);
            Assert.DoesNotContain("MER_Rack_Center", stock.Hide);          // the stock option keeps its MER
            def.Picks["W1S3"] = "1.3:x";
            var both = Plan.Build(s, def, 1985);
            Assert.DoesNotContain("MER_Rack_Center", both.Hide);           // another station's pick shows it on its own
            Assert.Equal("alm3_alm_rk_mer5e_a1235_usn_mk-82|" + def.Name + "_G1_2", both.Sections["WeaponSystem1" + def.Name]["Station2"]);
        }

        [Fact] public void Only_ALM_rack_containers_count_as_pylon_tanks()
        {
            var fuel = new Dictionary<string, float> { ["alm_rk_rpk"] = 390, ["alm3_alm_rk_rpk_a23_usn_mk-82"] = 390, ["d-704_buddy"] = 1300, ["alm_rk_mbd3_u6_68"] = 0 };
            Func<string, float> of = f => fuel.TryGetValue(f, out var v) ? v : 0f;
            Assert.True(PylonTanks.IsAlmRack("alm3_alm_rk_rpk_a23_usn_mk-82"));
            Assert.False(PylonTanks.IsAlmRack("usn_ter_mk82_3"));
            Assert.Equal(390, PylonTanks.Fuel(new[] { "alm3_alm_rk_rpk_a23_usn_mk-82", "d-704_buddy", "alm_rk_mbd3_u6_68" }, of));
            Assert.Equal(780, PylonTanks.Fuel(new[] { "alm_rk_rpk", "alm_rk_rpk" }, of));   // one entry per loaded container
            Assert.Equal(0, PylonTanks.Fuel(new[] { "d-704_buddy" }, of));
            Assert.Equal(0, PylonTanks.Fuel(null, of));
        }

        [Fact] public void Pylon_tank_fuel_counts_as_internal_with_the_range_scaled()
        {
            var (f, r) = PylonTanks.AsInternal(2300, 1200, 390);
            Assert.Equal(2690, f, 3);
            Assert.Equal(1200 * 2690 / 2300f, r, 2);
            Assert.Equal((2300f, 1200f), PylonTanks.AsInternal(2300, 1200, 0));
            Assert.Equal((0f, 0f), PylonTanks.AsInternal(0, 0, 390));
        }

        [Fact] public void Drop_tank_logic_keeps_the_RPK_and_its_fuel()
        {
            // Mirage IIIE: internal 2300 kg, RPK 390 kg, two 1300 l wing tanks (2 x 1014 kg): max fuel 4718
            float inner = 2300, rpk = 390, max = 2300 + 390 + 2028;
            float seen = PylonTanks.AsInternal(inner, 1200, rpk).Fuel;
            // the wing tanks are empty (and dropped) once the fuel is down to internal + RPK, not after the RPK has burned too
            Assert.True(TestOnly.TanksEmpty(seen, max, 2690));
            Assert.False(TestOnly.TanksEmpty(seen, max, 2700));
            Assert.False(TestOnly.TanksEmpty(inner, max, 2690));           // the game's own test would carry them empty
            // a combat drop with 3500 kg on board: the wing tanks' rest is lost, the RPK's 390 kg stay
            Assert.Equal((2690f, 2690f), TestOnly.AfterDrop(seen, 3500));
            Assert.Equal((2300f, 2300f), TestOnly.AfterDrop(inner, 3500));  // the game alone would delete the RPK's fuel
            // RPK only: nothing to drop, ever
            Assert.False(TestOnly.TanksEmpty(seen, inner + rpk, 100));
            Assert.Equal((1500f, 2690f), TestOnly.AfterDrop(seen, 1500));
        }

        [Fact] public void Shipped_sheets_place_ALM_racks_on_their_pylons_and_carry_RPK_fuel()
        {
            if (!HavePayload) return;
            int placed = 0, rpk = 0, all = 0;
            foreach (var p in Directory.GetFiles(Path.Combine(Payload, "stations"), "*.json"))
            {
                var sh = Sheet.Parse(File.ReadAllText(p));
                foreach (var st in sh.Stations)
                    foreach (var f in st.Families)
                        foreach (var e in f.Counts)
                        {
                            if (e.ContainerPlace != null)
                            {
                                Assert.True(e.IsContainer && (e.Container.StartsWith("alm_rk_", StringComparison.Ordinal) || e.Container.StartsWith("alm_pyl_", StringComparison.Ordinal)), sh.Aircraft + " " + st.Id);   // ALM's pylon containers too
                                Assert.True(Math.Abs(e.ContainerPlace[0]) < 1e-9 && Math.Abs(e.ContainerPlace[2]) < 1e-9, sh.Aircraft + " " + st.Id);
                                Assert.InRange(e.ContainerPlace[1] * 67.2, -1.0001, 0.6001);   // meters along the station's up axis (down to 1 m under a pylon that hangs below the station point)
                                placed++;
                            }
                            if (!e.Offered || !e.IsContainer || !e.Container.StartsWith("alm_rk_", StringComparison.Ordinal)) continue;
                            all++;
                            if (e.Container == "alm_rk_rpk") { Assert.Equal(390, e.RackFuelKg, 3); Assert.Equal(100, e.RackMassKg, 3); rpk++; }
                            else Assert.Equal(0, e.RackFuelKg, 3);
                            var r = Picking.Resolve(sh, st, Picking.Code(f.Family, f.Versions[0], e.Count), 2025);
                            if (r.Why != null) continue;
                            if (e.ContainerPlace != null && e.ContainerPlace[1] != 0) { Assert.NotNull(r.Group); Assert.EndsWith("|{G}", r.Value); }
                            else Assert.Null(r.Group);
                        }
            }
            Assert.True(all > 0 && placed > 0, "ALM rack entries " + all + ", placed " + placed);
            Assert.True(rpk > 0, "no RPK-10 entry");
        }

        // ------------------------------------------------------------------ J-11 family pylon containers

        static Sheet Wing() => Sheet.Parse(
            "{\"format\":2,\"revision\":11,\"aircraft\":\"test_j11\",\"unit_type\":\"Aircraft\",\"max_takeoff_weight_kg\":0,\"mass\":{\"empty_kg\":16000,\"max_fuel_kg\":9000}," +
            "\"stations\":[{\"id\":\"W1S6\",\"order\":1,\"name\":\"Left 4\",\"kind\":\"pylon\",\"side\":\"L\",\"pair\":\"\",\"members\":[{\"system\":1,\"station\":6}],\"options\":[" + Empty + "]," +
            "\"families\":[{\"family\":\"fab-500\",\"name\":\"FAB-500\",\"type\":\"bomb\",\"stepper\":true,\"default\":\"wp_fab-500\",\"cap\":1,\"versions\":[\"wp_fab-500_m54\",\"wp_fab-500\"],\"options\":[],\"counts\":[" +
            "{\"count\":1,\"offered\":true,\"system\":1,\"station\":6,\"rack\":\"\",\"rack_label\":\"pylon\",\"mount\":\"container\",\"group\":\"\",\"source_group\":\"\",\"in_memory\":true," +
            "\"container\":\"alm_pyl_j11_w\",\"attachments\":[1],\"unit_positions\":[[0,-0.007305,0]],\"unit_rotations\":[[0,0,0]],\"rack_mass_kg\":70,\"source\":\"alm_pylon\",\"carriage\":\"pylon\"," +
            "\"container_place\":[0,0.008924,0],\"unit_positions_by_store\":{\"wp_fab-500\":[[0,-0.007305,0]],\"wp_fab-500_m54\":[[0,-0.008112,0]]}}]}]}]," +
            "\"families\":[{\"id\":\"fab-500\",\"type\":\"bomb\",\"versions\":[{\"store\":\"wp_fab-500\",\"label\":\"FAB-500M-62\",\"unit_mass_kg\":500},{\"store\":\"wp_fab-500_m54\",\"label\":\"FAB-500M-54\",\"unit_mass_kg\":500}]}]," +
            "\"conflicts\":[],\"parts\":[],\"presets\":[]}");

        [Fact] public void Each_store_hangs_at_its_own_height_on_the_pylon()
        {
            var s = Wing(); var st = s.Find("W1S6");
            var e = st.FindFamily("fab-500").Entry(1);
            Assert.Equal(-0.008112, e.PositionsFor("wp_fab-500_m54")[0][1], 6);
            Assert.Equal(-0.007305, e.PositionsFor("wp_fab-500")[0][1], 6);
            Assert.Equal(-0.007305, e.PositionsFor("other")[0][1], 6);   // not listed: unit_positions
            var r = Picking.Resolve(s, st, Picking.Code("fab-500", "wp_fab-500_m54", 1), 1999);
            Assert.Null(r.Why);
            Assert.Equal("alm3_alm_pyl_j11_w_a1_wp_fab-500_m54|{G}", r.Value);
            Assert.Equal(-0.008112, r.Container.UnitPositions[0][1], 6);
            Assert.Equal(new[] { 0, 0.008924, 0 }, r.Group.Positions[0]);
            var r2 = Picking.Resolve(s, st, Picking.Code("fab-500", "wp_fab-500", 1), 1999);
            Assert.Equal("alm3_alm_pyl_j11_w_a1_wp_fab-500|{G}", r2.Value);   // in memory even for the pylon file's own round: no ready file
            Assert.Equal(-0.007305, r2.Container.UnitPositions[0][1], 6);
            Assert.Equal(70, r2.MassKg - 500, 3);
        }

        [Fact] public void Shipped_J11_sheets_hang_single_bombs_on_the_pylon_and_the_MBD3_on_the_pylon()
        {
            if (!HavePayload) return;
            int singles = 0, combos = 0;
            foreach (var name in new[] { "plaaf_j-11", "plaaf_j-11a", "plaaf_j-11b", "plaaf_j-11bh", "plaaf_j-11bg", "plaaf_j-11bgh" })
            {
                var p = Path.Combine(Payload, "stations", name + ".json");
                Assert.True(File.Exists(p), name);
                var sh = Sheet.Parse(File.ReadAllText(p));
                foreach (var sid in new[] { "W1S5", "W1S6" })
                {
                    var st = sh.Find(sid);
                    var f = st.Families.First(x => x.Family.StartsWith("fab-250", StringComparison.Ordinal));
                    var one = f.Entry(1); var three = f.Entry(3);
                    Assert.True(one.Offered && one.IsContainer && one.Container.StartsWith("alm_pyl_", StringComparison.Ordinal), name + " " + sid + " x1 " + one.Container);
                    Assert.True(three.Offered && three.IsContainer && three.Container.StartsWith("alm_rk_", StringComparison.Ordinal) && three.Container.EndsWith("_pyl_mbd3", StringComparison.Ordinal), name + " " + sid + " x3 " + three.Container);
                    string locks = string.Join("", three.Attachments);
                    Assert.True(locks == "146" || locks == "236", name + " " + sid + " locks " + locks);   // FAB-250M-62: locks 1, 4, 6 (the mirror station 2, 3, 6)
                    Assert.NotNull(one.ContainerPlace); Assert.True(one.ContainerPlace[1] > 0.005);
                    Assert.Equal(one.ContainerPlace, three.ContainerPlace);
                    var ini = Ammo(one.Container);
                    Assert.Equal("Container", ini["Type"]); Assert.Equal("1", ini["NumberOfAttachments"]);
                    Assert.False(ini.ContainsKey("AttachmentPosition1"), one.Container + ": the sheet gives the store's position");
                    Assert.Equal("6", Ammo(three.Container)["NumberOfAttachments"]);
                    var r = Picking.Resolve(sh, st, Picking.Code(f.Family, "wp_fab-250", 1), 2025);
                    if (r.Why == null) { Assert.EndsWith("|{G}", r.Value); Assert.StartsWith("alm3_" + one.Container + "_a1_", r.Value); singles++; }
                    var r3 = Picking.Resolve(sh, st, Picking.Code(f.Family, "wp_fab-250", 3), 2025);
                    if (r3.Why == null) { Assert.Equal("alm3_" + three.Container + "_a" + locks + "_wp_fab-250|{G}", r3.Value); combos++; }
                }
            }
            Assert.True(singles > 0 && combos > 0, "singles " + singles + ", combos " + combos);
        }
    }
}
